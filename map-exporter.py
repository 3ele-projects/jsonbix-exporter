import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import os
from urllib.parse import urlparse, parse_qs
import click
import re
import base64

def get_base64_from_url(asset_url):
    """Downloads an asset (e.g., an icon) and returns its base64-encoded string."""

    

    try:
        response = requests.get(asset_url)
        response.raise_for_status()
        content_type = response.headers.get('Content-Type')
        base64_data = base64.b64encode(response.content).decode('utf-8')
        return f"data:{content_type};base64,{base64_data}"
    except requests.exceptions.RequestException as e:
        click.echo(f"Warning: Could not download asset from {asset_url}: {e}", err=True)
        return None

def extract_and_inline_section_static(url, target_element_selector, output_html_filename="extracted_section_inlined_static.html"):
    """
    Fetches an HTML page, extracts a specific HTML section, and inlines its resources.
    The script injects a JS block to prevent external requests to jsonbix.com,
    and inlines icons and other assets into CSS and HTML.

    Args:
        url (str): The URL of the HTML page to process.
        target_element_selector (tuple): A tuple (selector_type, selector_string) to find the element
                                         (e.g., ('id', 'chart-17105')).
        output_html_filename (str): The name of the file to save the resulting HTML snippet.
    """
    try:
        response = requests.get(url)
        response.raise_for_status()
    except requests.exceptions.RequestException as e:
        click.echo(f"Error fetching the URL {url}: {e}", err=True)
        return

    soup = BeautifulSoup(response.content, 'html.parser')

    final_combined_div = soup.new_tag("div")
    final_combined_div['id'] = "inlined-and-extracted-content-wrapper"

    inlined_styles = []
    inlined_scripts = []

    # --- INJECT JS BLOCKER ---
    js_blocker_script = """
<script>
    const originalOpen = XMLHttpRequest.prototype.open;
    XMLHttpRequest.prototype.open = function(method, url, async, user, password) {
        if (url.includes("jsonbix.com")) {
            console.warn("Blocked a request to jsonbix.com:", url);
            return;
        }
        originalOpen.apply(this, arguments);
    };

    if (typeof fetch !== 'undefined') {
        const originalFetch = window.fetch;
        window.fetch = function(input, init) {
            let url;
            if (typeof input === 'string') {
                url = input;
            } else if (input instanceof Request) {
                url = input.url;
            }

            if (url && url.includes("jsonbix.com")) {
                console.warn("Blocked a fetch request to jsonbix.com:", url);
                return Promise.resolve(new Response(null, { status: 403 }));
            }
            return originalFetch.apply(this, arguments);
        };
    }
</script>
"""
    js_blocker_tag = BeautifulSoup(js_blocker_script, 'html.parser').find('script')
    inlined_scripts.append(js_blocker_tag)

    # --- Inline CSS and Icons from CSS ---
    for link_tag in soup.find_all('link', rel='stylesheet'):
        css_url = link_tag.get('href')
        if css_url:
            full_css_url = urljoin(url, css_url)
            try:
                css_response = requests.get(full_css_url)
                css_response.raise_for_status()
                css_content = css_response.text

                # Replace icon URLs with base64 data
                urls = re.findall(r'url\([\'"]?(.*?)[\'"]?\)', css_content)
                for asset_url in urls:
                    full_asset_url = urljoin(full_css_url, asset_url)
                    base64_data = get_base64_from_url(full_asset_url)
                    if base64_data:
                        # Use regex to replace the exact URL string, considering optional quotes
                        css_content = re.sub(
                            r'url\([\'"]?' + re.escape(asset_url) + r'[\'"]?\)',
                            f'url("{base64_data}")',
                            css_content
                        )
                        click.echo(f"Inlined asset from: {full_asset_url}")

                style_tag = soup.new_tag("style")
                style_tag.string = css_content
                inlined_styles.append(style_tag)
                link_tag.decompose()
                click.echo(f"Inlined CSS from: {full_css_url}")
            except requests.exceptions.RequestException as e:
                click.echo(f"Warning: Could not inline CSS from {full_css_url}: {e}", err=True)
            except Exception as e:
                click.echo(f"Warning: An unexpected error occurred while inlining CSS from {full_css_url}: {e}", err=True)

    # --- Inline JavaScript ---
    for script_tag in soup.find_all('script', src=True):
        js_url = script_tag.get('src')
        if js_url:
            full_js_url = urljoin(url, js_url)
            try:
                js_response = requests.get(full_js_url)
                js_response.raise_for_status()
                js_content = js_response.text

                # Check for and inline images in JS
                image_urls_in_js = re.findall('marker-icon.png', js_content)
        
                for image_url in image_urls_in_js:
                    base_url = urljoin(full_js_url,'images/')
                    print (url)
                    full_image_url = urljoin(base_url,  image_url)
         
                    base64_data = get_base64_from_url(full_image_url)
               
          
                    if base64_data:
                        js_content = js_content.replace(image_url, base64_data)
                 
                        click.echo(f"Inlined image in JS from: {full_image_url}")

                new_script_tag = soup.new_tag("script")
                new_script_tag.string = js_content
                for attr, value in script_tag.attrs.items():
                    if attr != 'src':
                        new_script_tag[attr] = value
                inlined_scripts.append(new_script_tag)
                script_tag.decompose()
                click.echo(f"Inlined JavaScript from: {full_js_url}")
            except requests.exceptions.RequestException as e:
                click.echo(f"Warning: Could not inline JavaScript from {full_js_url}: {e}", err=True)
            except Exception as e:
                click.echo(f"Warning: An unexpected error occurred while inlining JavaScript from {full_js_url}: {e}", err=True)

    # --- Append inlined styles to the final_combined_div ---
    for style_tag in inlined_styles:
        final_combined_div.append(style_tag)

    # --- Extract and append the target HTML content and inline its images ---
    bs_kwargs = {}
    bs_tag_name = None
    selector_type = target_element_selector[0]
    selector_value = target_element_selector[1]
    if selector_type == 'id':
        bs_kwargs['id'] = selector_value
    elif selector_type == 'class':
        bs_kwargs['class_'] = selector_value
    elif selector_type == 'tag':
        bs_tag_name = selector_value
    else:
        click.echo(f"Error: Unsupported selector type '{selector_type}'. Please use 'id', 'class', or 'tag'.", err=True)
        return

    if bs_tag_name:
        target_element = soup.find(bs_tag_name, **bs_kwargs)
    else:
        target_element = soup.find(**bs_kwargs)

    if target_element:
        # Inline images within the extracted HTML
        for img_tag in target_element.find_all('img'):
            img_src = img_tag.get('src')
            if img_src:
                full_img_url = urljoin(url, img_src)
                base64_data = get_base64_from_url(full_img_url)
                if base64_data:
                    img_tag['src'] = base64_data
                    click.echo(f"Inlined image from: {full_img_url}")

        final_combined_div.append(target_element.extract())
        click.echo(f"Successfully extracted element with selector: {target_element_selector}")
    else:
        click.echo(f"Warning: Target element {target_element_selector} not found on the page.", err=True)
        return

    # --- Append inlined scripts to the final_combined_div (BLOCKER FIRST) ---
    for script_tag in inlined_scripts:
        final_combined_div.append(script_tag)

    # Save to file
    try:
        with open(output_html_filename, 'w', encoding='utf-8') as f:
            f.write(str(final_combined_div.prettify()))
        click.echo(f"\nSuccessfully created inlined section HTML file: {output_html_filename}")
    except IOError as e:
        click.echo(f"Error saving the inlined section content to {output_html_filename}: {e}", err=True)

@click.command()
@click.option('--url', required=True, help='The URL of the jsonbix.com map page to extract.')
@click.option('--map-id', required=True, help='The ID of the map element to extract (e.g., "chart-48658").')
@click.option('--output', default='map_chart_inlined_snippet.html', help='The output HTML filename.')
def cli(url, map_id, output):
    """
    Extracts a specific map element from a jsonbix.com page,
    inlines its CSS and JavaScript, and saves it to a local HTML file.
    """
    click.echo(f"Processing URL: {url}")
    click.echo(f"Target Map ID: {map_id}")
    click.echo(f"Output File: {output}")

    target_selector = ('id', "chart-"+map_id)
    click.echo("\n--- Generating inlined HTML snippet for your map chart ---")
    extract_and_inline_section_static(
        url=url,
        target_element_selector=target_selector,
        output_html_filename=output
    )

if __name__ == "__main__":
    cli()
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import os
from urllib.parse import urlparse, parse_qs
import click # Import the click library

def extract_and_inline_section_static(url, target_element_selector, output_html_filename="extracted_section_inlined_static.html"):
    """
    Fetches an HTML page using requests, extracts a specific HTML section,
    inlines all CSS and JavaScript found in the initial response into that section's context,
    and saves the entire combined block (inlined resources + extracted HTML)
    within a single <div> to an HTML file.

    Args:
        url (str): The URL of the HTML page to process.
        target_element_selector (tuple): A tuple (selector_type, selector_string) to find the element
                                         (e.g., ('id', 'chart-17105')).
        output_html_filename (str): The name of the file to save the resulting HTML snippet.
    """
    try:
        response = requests.get(url)
        response.raise_for_status()  # Raise an exception for HTTP errors
    except requests.exceptions.RequestException as e:
        click.echo(f"Error fetching the URL {url}: {e}", err=True)
        return

    soup = BeautifulSoup(response.content, 'html.parser')

    # Create a new <div> that will be the root of our output
    final_combined_div = soup.new_tag("div")
    final_combined_div['id'] = "inlined-and-extracted-content-wrapper"

    # Lists to hold inlined styles and scripts
    inlined_styles = []
    inlined_scripts = []

    # --- Inline CSS ---
    for link_tag in soup.find_all('link', rel='stylesheet'):
        css_url = link_tag.get('href')
        if css_url:
            full_css_url = urljoin(url, css_url)
            try:
                css_response = requests.get(full_css_url)
                css_response.raise_for_status()
                style_tag = soup.new_tag("style")
                style_tag.string = css_response.text
                inlined_styles.append(style_tag)
                link_tag.decompose() # Remove the original link tag from the soup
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
                new_script_tag = soup.new_tag("script")
                new_script_tag.string = js_response.text
                # Preserve existing attributes (like type, defer, async)
                for attr, value in script_tag.attrs.items():
                    if attr != 'src':
                        new_script_tag[attr] = value
                inlined_scripts.append(new_script_tag)
                script_tag.decompose() # Remove the original script tag from the soup
                click.echo(f"Inlined JavaScript from: {full_js_url}")
            except requests.exceptions.RequestException as e:
                click.echo(f"Warning: Could not inline JavaScript from {full_js_url}: {e}", err=True)
            except Exception as e:
                click.echo(f"Warning: An unexpected error occurred while inlining JavaScript from {full_js_url}: {e}", err=True)

    # --- Append inlined styles to the final_combined_div ---
    for style_tag in inlined_styles:
        final_combined_div.append(style_tag)

    # --- Extract and append the target HTML content ---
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

    # Find the target element using BeautifulSoup
    if bs_tag_name:
        target_element = soup.find(bs_tag_name, **bs_kwargs)
    else:
        target_element = soup.find(**bs_kwargs)

    if target_element:
        final_combined_div.append(target_element.extract())
        click.echo(f"Successfully extracted element with selector: {target_element_selector}")
    else:
        click.echo(f"Warning: Target element {target_element_selector} not found on the page.", err=True)
        # Consider exiting or raising an error if the target element is crucial
        return

    # --- Append inlined scripts to the final_combined_div ---
    for script_tag in inlined_scripts:
        final_combined_div.append(script_tag)

    # Save only the content of the final_combined_div to a file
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

    target_selector = ('id', "chart-"+map_id) # We are always expecting an ID for the map element

    click.echo("\n--- Generating inlined HTML snippet for your map chart ---")
    extract_and_inline_section_static(
        url=url,
        target_element_selector=target_selector,
        output_html_filename=output
    )

if __name__ == "__main__":
    cli()
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import os

def generate_inlined_div_with_content(url, target_div_id, output_filename="inlined_specific_content_div.html"):
    """
    Fetches an HTML page, inlines all external CSS and JavaScript,
    extracts a specific <div> by its ID, and saves all this
    (inlined resources + extracted div) within a new, single <div>.

    Args:
        url (str): The URL of the HTML page to process.
        target_div_id (str): The ID of the <div> element to extract from the original page.
        output_filename (str): The name of the file to save the inlined <div> content.
    """
    try:
        response = requests.get(url)
        response.raise_for_status()  # Raise an exception for HTTP errors
    except requests.exceptions.RequestException as e:
        print(f"Error fetching the URL {url}: {e}")
        return

    soup = BeautifulSoup(response.content, 'html.parser')

    # Create a new <div> that will be the root of our output
    final_output_div = soup.new_tag("div")
    final_output_div['id'] = "all-inlined-and-extracted-content"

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
                link_tag.decompose() # Remove the original link tag
                print(f"Inlined CSS from: {full_css_url}")
            except requests.exceptions.RequestException as e:
                print(f"Warning: Could not inline CSS from {full_css_url}: {e}")
            except Exception as e:
                print(f"Warning: An unexpected error occurred while inlining CSS from {full_css_url}: {e}")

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
                script_tag.decompose() # Remove the original script tag
                print(f"Inlined JavaScript from: {full_js_url}")
            except requests.exceptions.RequestException as e:
                print(f"Warning: Could not inline JavaScript from {full_js_url}: {e}")
            except Exception as e:
                print(f"Warning: An unexpected error occurred while inlining JavaScript from {full_js_url}: {e}")

    # --- Append inlined styles to the final_output_div ---
    # Styles should ideally be at the top of the combined div for correct application
    for style_tag in inlined_styles:
        final_output_div.append(style_tag)

    # --- Extract and append the target div content ---
    target_div = soup.find('div', id=target_div_id)
    if target_div:
        # Append the extracted div content directly to our final output div
        # We use .extract() to remove it from the original soup and move it
        final_output_div.append(target_div.extract())
        print(f"Extracted and appended div with ID: '{target_div_id}'")
    else:
        print(f"Warning: Target div with ID '{target_div_id}' not found on the page.")

    # --- Append inlined scripts to the final_output_div ---
    # Scripts should ideally be at the bottom of the combined div
    for script_tag in inlined_scripts:
        final_output_div.append(script_tag)

    # Save only the content of the final_output_div to a file
    try:
        with open(output_filename, 'w', encoding='utf-8') as f:
            f.write(str(final_output_div.prettify()))
        print(f"\nSuccessfully created inlined <div> file: {output_filename}")
    except IOError as e:
        print(f"Error saving the inlined <div> content to {output_filename}: {e}")

# --- How to Use ---
if __name__ == "__main__":
    # The URL you provided "https://www.jsonbix.com/wp-admin/admin-ajax.php?action=gjme_publish&p=17105&key=oo438g7hme"
    # is an AJAX endpoint returning JSON. It does not contain HTML div elements or external CSS/JS links.
    # To demonstrate this functionality, we need a URL that actually contains HTML with the specified div.

    # Let's use a hypothetical URL that *would* contain such a div.
    # Replace this with the actual URL that has the 'chart-17105' div.
    # For a real test, you'd need a page like:
    # <html><body><div id="chart-17105"><div id="map-17105" class="map"></div><div class="map-loader"></div></div></body></html>
    
    # As an example, let's use realpython.github.io/fake-jobs/ and pick an arbitrary div there
    # since jsonbix.com link doesn't provide the div structure directly.
    # If your original source *does* generate this HTML after JS execution,
    # you might need Selenium.
    
    # For demonstration, let's assume the div is present on a test page:
    # Example 1: Using a placeholder URL (replace with your actual URL)
    # The actual content of this URL will determine if 'chart-17105' is found.
    print("\n--- Attempting to extract 'chart-17105' from a placeholder URL ---")
    generate_inlined_div_with_content(
        url="https://www.jsonbix.com/wp-admin/admin-ajax.php?action=gjme_publish&p=48658&key=kzzuimofpf", # <<< REPLACE WITH YOUR ACTUAL URL
        target_div_id="iframe-map-48658",
        output_filename="inlined_chart_div.html"
    )

 
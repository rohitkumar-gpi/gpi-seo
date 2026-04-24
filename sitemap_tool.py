import streamlit as st
import requests
from bs4 import BeautifulSoup
import pandas as pd

def extract_from_xml(xml_content):
    """Parses XML content and returns a list of URLs from <loc> tags."""
    soup = BeautifulSoup(xml_content, 'xml')
    return [loc.text for loc in soup.find_all('loc')]

def fetch_sitemap(url):
    """Fetches a remote sitemap URL and extracts links."""
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        return extract_from_xml(response.content)
    except Exception as e:
        st.error(f"Error fetching {url}: {e}")
        return []

# --- UI Setup ---
st.set_page_config(page_title="Sitemap Toolkit", page_icon="🔗")
st.title("🔗 Ultimate Sitemap Extractor")
st.markdown("Extract URLs from **Remote Links** or **Uploaded Files** (XML, CSV, XLSX)")

# --- Input Section ---
with st.container():
    st.subheader("1. Provide Sources")
    manual_url = st.text_input("Sitemap URL (e.g., https://example.com/sitemap.xml)")
    
    uploaded_file = st.file_uploader(
        "Upload Sitemap file (XML) or List of Sitemaps (CSV/XLSX)", 
        type=['xml', 'csv', 'xlsx']
    )

# --- Processing Logic ---
all_extracted_urls = []

if st.button("🚀 Extract All URLs"):
    # 1. Handle Manual URL
    if manual_url:
        all_extracted_urls.extend(fetch_sitemap(manual_url))

    # 2. Handle Uploaded File
    if uploaded_file is not None:
        file_ext = uploaded_file.name.split('.')[-1].lower()
        
        if file_ext == 'xml':
            # Direct XML extraction
            all_extracted_urls.extend(extract_from_xml(uploaded_file.read()))
            
        elif file_ext in ['csv', 'xlsx']:
            # Read file to find sitemap links to crawl
            df = pd.read_csv(uploaded_file) if file_ext == 'csv' else pd.read_excel(uploaded_file)
            sitemap_links = df.iloc[:, 0].dropna().tolist()
            
            with st.spinner(f"Crawling {len(sitemap_links)} sitemaps from file..."):
                for link in sitemap_links:
                    all_extracted_urls.extend(fetch_sitemap(link))

    # 3. Store and Display Results
    if all_extracted_urls:
        unique_urls = sorted(list(set(all_extracted_urls)))
        st.session_state['final_urls'] = unique_urls
    else:
        st.warning("No URLs found. Please check your inputs.")

# --- Output Section ---
if 'final_urls' in st.session_state:
    urls = st.session_state['final_urls']
    st.divider()
    st.subheader(f"2. Results ({len(urls)} URLs found)")

    # Text Area for Copying
    url_string = "\n".join(urls)
    st.text_area("Copy URLs below:", value=url_string, height=300)

    # Download Buttons
    col1, col2 = st.columns(2)
    
    # CSV Download
    df_out = pd.DataFrame(urls, columns=["URL"])
    csv_data = df_out.to_csv(index=False).encode('utf-8')
    col1.download_button("📥 Download as CSV", data=csv_data, file_name="urls.csv", mime="text/csv")
    
    # Text Download
    col2.download_button("📄 Download as TXT", data=url_string, file_name="urls.txt", mime="text/plain")
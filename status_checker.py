import streamlit as st
import requests
import pandas as pd

st.title("🔍 Bulk URL Status Checker")

# --- Input Options ---
input_mode = st.radio("Input Method", ["Text Input", "Upload File"])
urls = []

if input_mode == "Text Input":
    raw_input = st.text_area("Enter URLs (One per line)", placeholder="https://goldenpi.com")
    urls = [u.strip() for u in raw_input.split('\n') if u.strip()]
else:
    uploaded_file = st.file_uploader("Upload TXT or CSV", type=['txt', 'csv'])
    if uploaded_file:
        if uploaded_file.name.endswith('.csv'):
            df_upload = pd.read_csv(uploaded_file)
            urls = df_upload.iloc[:, 0].tolist() # Takes first column
        else:
            urls = [line.decode('utf-8').strip() for line in uploaded_file]

# --- Execution ---
if st.button("Check Statuses"):
    if urls:
        results = []
        progress_bar = st.progress(0)
        
        for i, url in enumerate(urls):
            if not url.startswith(('http://', 'https://')):
                url = 'https://' + url
            try:
                # Using HEAD request for speed
                resp = requests.head(url, allow_redirects=False, timeout=5)
                status = resp.status_code
            except:
                status = "Error"
            
            results.append({"URL": url, "Status": status})
            progress_bar.progress((i + 1) / len(urls))

        # --- Output ---
        df = pd.DataFrame(results)
        st.table(df)
        
        # Download Button
        csv = df.to_csv(index=False).encode('utf-8')
        st.download_button("📥 Download Results CSV", data=csv, file_name="status_report.csv", mime="text/csv")
    else:
        st.warning("Please provide URLs first.")
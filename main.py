import streamlit as st

# --- 1. Page Configuration ---
st.set_page_config(
    page_title="GPI Internal Tool Suite",
    page_icon="🛠️",
    layout="wide"
)

# --- 2. Define the Pages ---
# We map your existing filenames to professional titles and icons.
# Make sure these files exist in the same folder as main.py.
pages = {
    "Content & SEO": [
        st.Page("ai_detector.py", title="Ultimate Content Auditor", icon="🎯"),
        st.Page("schema_generator.py", title="Smart Schema Generator", icon="🏗️"),
        st.Page("compliance_auditor.py", title="SEBI Compliance Scanner", icon="🛡️"), 
    ],
    "Fixed Income Tools": [
        st.Page("bond-calculator.py", title="Bond Yield Calculator", icon="📈"),
    ],
    "Technical SEO": [
        st.Page("sitemap_tool.py", title="Sitemap Extractor", icon="🕸️"),
        st.Page("status_checker.py", title="Bulk Status Checker", icon="🚦"),
        st.Page("redirection-checker.py", title="Redirect Chain Checker", icon="🔄"),
    ]
}

# --- 3. Sidebar Brand Header ---
st.sidebar.image("https://d2tfvseypdp8pf.cloudfront.net/assets/img/logo.svg", width=180)
st.sidebar.markdown("### GPI Tool Suite")
st.sidebar.divider()

# --- 4. Initialize Modern Navigation ---
# This replaces the radio button + exec() logic entirely.
pg = st.navigation(pages)

# --- 5. Global Sidebar Footer ---
with st.sidebar:
    st.sidebar.divider()
    st.caption("🚀 **GPI Tech Stack 2026**")
    st.caption("Built with Gemini 3 & RoBERTa")

# --- 6. Run the selected page ---
pg.run()
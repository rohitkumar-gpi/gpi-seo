import streamlit as st

# --- Page Configuration ---
st.set_page_config(page_title="GPI Multi-Tool Dashboard", layout="wide")

# --- Sidebar Navigation ---
st.sidebar.title("🛠️ GPI Tool Suite")

# Added "Bulk Status Checker" to the selection list
selection = st.sidebar.radio("Select a Tool", [
    "Sitemap Extractor", 
    "Redirect Checker", 
    "Bulk Status Checker", # New Tool
    "AI Content Detector", # New selection
    "Bond Calculator"
])

st.sidebar.divider()
st.sidebar.info("Select a tool above to switch instantly.")

# --- Logic with UTF-8 Encoding Fix ---
if selection == "Sitemap Extractor":
    with open("sitemap_tool.py", encoding="utf-8") as f:
        exec(f.read())

elif selection == "Redirect Checker":
    with open("redirection-checker.py", encoding="utf-8") as f:
        exec(f.read())

# --- Integration for the New Tool ---
elif selection == "Bulk Status Checker":
    with open("status_checker.py", encoding="utf-8") as f:
        exec(f.read())

elif selection == "Bond Calculator":
    with open("bond-calculator.py", encoding="utf-8") as f:
        exec(f.read())
        
elif selection == "AI Content Detector":
    with open("ai_detector.py", encoding="utf-8") as f:
        exec(f.read())
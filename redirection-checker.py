import streamlit as st
import requests
import pandas as pd

def check_redirection(url):
    """Tracks the full journey of a URL."""
    # Ensure the URL has a scheme
    if not url.startswith(('http://', 'https://')):
        url = 'https://' + url
        
    journey = []
    # Headers make the request look like it's coming from a browser
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    
    try:
        # Fixed: Removed the 'Label' argument
        response = requests.get(url, headers=headers, allow_redirects=True, timeout=15)
        
        # 1. Capture the Hops (The History)
        for hop in response.history:
            journey.append({
                "Step": len(journey) + 1,
                "Status Code": hop.status_code,
                "URL": hop.url,
                "Type": "Redirect"
            })
        
        # 2. Capture the Final Destination
        journey.append({
            "Step": len(journey) + 1,
            "Status Code": response.status_code,
            "URL": response.url,
            "Type": "Final Destination"
        })
        
        return journey, None
    except Exception as e:
        return None, str(e)

# --- Streamlit UI ---
st.set_page_config(page_title="Redirect Checker", page_icon="🔁")
st.title("🔁 Redirection Journey Checker")

url_input = st.text_input("Enter URL to check:", placeholder="https://example.com")

if st.button("Trace Journey"):
    if url_input:
        with st.spinner("Analyzing redirect path..."):
            journey, error = check_redirection(url_input)
            
            if error:
                st.error(f"Error: {error}")
            else:
                st.success("Analysis Complete!")
                
                # Display Results Table
                df = pd.DataFrame(journey)
                st.table(df)
                
                # Visual Flow Section
                st.subheader("Visual Journey")
                for i, step in enumerate(journey):
                    # Style based on status code
                    status = step["Status Code"]
                    if 300 <= status < 400:
                        st.warning(f"**Step {i+1}**: `{status}` → {step['URL']}")
                        st.markdown("⬇️ *(Redirecting)*")
                    elif status == 200:
                        st.success(f"**Final Step**: `{status}` → {step['URL']}")
                    else:
                        st.error(f"**Step {i+1}**: `{status}` → {step['URL']}")

                # Download Options
                csv = df.to_csv(index=False).encode('utf-8')
                st.download_button(
                    label="📥 Download Journey Log",
                    data=csv,
                    file_name="redirect_path.csv",
                    mime="text/csv"
                )
    else:
        st.warning("Please enter a URL first.")
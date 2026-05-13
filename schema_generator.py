import streamlit as st
from google import genai
from google.genai import types
import anthropic
import json
import re

# --- Author Data ---
AUTHORS = {
    "Rohit Suhag": "https://goldenpi.com/blog/author/rohit_suhag/",
    "Kunal Arora": "https://goldenpi.com/blog/author/kunal_arora/",
    "Deepak Narang": "https://goldenpi.com/blog/author/deepak_narang/"
}

def get_keys():
    return {
        "gemini": st.secrets.get("GEMINI_API_KEY"),
        "anthropic": st.secrets.get("ANTHROPIC_API_KEY")
    }

def repair_json(json_string):
    """Closes unclosed JSON brackets if the AI cuts off due to token limits."""
    brackets = []
    for char in json_string:
        if char == '{': brackets.append('}')
        elif char == '[': brackets.append(']')
        elif char == '}': 
            if brackets and brackets[-1] == '}': brackets.pop()
        elif char == ']': 
            if brackets and brackets[-1] == ']': brackets.pop()
    return json_string + "".join(reversed(brackets))

def generate_seo_schema_with_fallback(content, author_name):
    keys = get_keys()
    author_url = AUTHORS.get(author_name)
    
    # REFINED PROMPT: Forcing Unique Keys and Global IDs
    prompt = f"""
    Act as a Technical SEO Engineer. Parse this content into a VALID JSON-LD @graph.
    
    STRICT ID RULES:
    1. GLOBAL ENTITY IDs: For ALL entities (FinancialProducts, Organizations, Indicators), use their official WIKIDATA URL as the primary '@id'. 
    2. LOCAL IDs: Only use '#blogposting' and 'https://goldenpi.com/about-us' (for Organization) as local IDs.
    3. NO LOCAL ANCHORS: Do not use goldenpi.com URLs with '#' anchors for entities.

    STRICT STRUCTURE RULES:
    1. THE GRAPH: Use a top-level "@graph": [] array.
    2. UNIQUE KEYS: Combine all identified entities into ONE 'about' array and ONE 'mentions' array. DO NOT duplicate these keys in the JSON.
    3. SIBLING STRUCTURE: 'BlogPosting', 'Organization', 'Table', and 'FAQPage' must be separate objects in the array. 
    4. AUTHORITY LINKS: Each entity MUST have 'sameAs' links to BOTH Wikipedia AND Wikidata URLs.
    5. DATA INTEGRITY: Include EVERY row from the tables. 

    Author: {author_name} | URL: {author_url} | Organization: GoldenPi
    CONTENT: 
    {content}
    """

    # 1. PRIMARY: Gemini 3.1 Flash (JSON Mode)
    if keys.get("gemini"):
        try:
            client = genai.Client(api_key=keys["gemini"])
            response = client.models.generate_content(
                model="gemini-3.1-flash-preview", 
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    tools=[types.Tool(google_search=types.GoogleSearch())]
                )
            )
            return response.text
        except Exception as e:
            st.warning(f"Gemini failed: {str(e)[:50]}... trying Anthropic.")

    # 2. FALLBACK: Anthropic Claude 4.6
    if keys.get("anthropic"):
        try:
            client = anthropic.Anthropic(api_key=keys["anthropic"])
            message = client.messages.create(
                model="claude-sonnet-4-6", 
                max_tokens=4000,
                system="Output only raw JSON-LD. No conversation.",
                messages=[{"role": "user", "content": prompt}]
            )
            return message.content[0].text
        except Exception as e:
            return None

# --- UI Layout ---
st.title("🏗️ Smart SEO Graph Generator")
st.info("Entities are mapped to Global Wikidata IDs. JSON is automatically repaired if truncated.")

col_text, col_meta = st.columns([3, 1])

with col_meta:
    st.subheader("Post Metadata")
    author_choice = st.selectbox("Assign Author", list(AUTHORS.keys()))
    st.divider()
    st.markdown("**Publisher:** GoldenPi")
    st.image("https://d2tfvseypdp8pf.cloudfront.net/assets/img/logo.svg", width=150)

with col_text:
    blog_text = st.text_area("Paste Blog Content Here", height=450)

if st.button("Generate Validated Graph Schema"):
    if blog_text:
        with st.spinner("Building Semantic Graph..."):
            raw_output = generate_seo_schema_with_fallback(blog_text, author_choice)
            
            if raw_output:
                # Clean JSON string
                clean_json_str = raw_output.strip()
                if clean_json_str.startswith("```json"):
                    clean_json_str = re.sub(r'```json\s*|\s*```', '', clean_json_str)
                
                try:
                    # Final parsing with repair logic
                    try:
                        parsed_json = json.loads(clean_json_str)
                    except json.JSONDecodeError:
                        repaired = repair_json(clean_json_str)
                        parsed_json = json.loads(repaired)
                        st.warning("⚠️ JSON was repaired (it was likely cut off by the AI limit).")
                    
                    st.divider()
                    st.subheader("📊 Structured JSON-LD Output")
                    st.code(json.dumps(parsed_json, indent=2), language='json')
                    
                    st.download_button(
                        label="📥 Download JSON-LD File",
                        data=json.dumps(parsed_json, indent=2),
                        file_name=f"schema_{author_choice.lower().replace(' ', '_')}.json",
                        mime="application/json"
                    )
                except Exception as e:
                    st.error(f"Critical Parsing Error: {str(e)}")
                    with st.expander("Show Raw Response"):
                        st.text(raw_output)
    else:
        st.error("Please provide content to analyze.")
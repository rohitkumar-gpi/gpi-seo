import streamlit as st
import torch
from transformers import RobertaForSequenceClassification, RobertaTokenizer
import nltk
import re
from google import genai
from google.genai import types
from openai import OpenAI
import anthropic

# --- Setup NLTK ---
try:
    nltk.data.find('tokenizers/punkt_tab')
except LookupError:
    nltk.download('punkt')
    nltk.download('punkt_tab')

# --- API Key Management ---
def get_api_keys():
    # Automatically pulls from .streamlit/secrets.toml
    return {
        "gemini": st.secrets.get("GEMINI_API_KEY"),
        "openai": st.secrets.get("OPENAI_API_KEY"),
        "anthropic": st.secrets.get("ANTHROPIC_API_KEY")
    }

# --- Load Model (Cached) ---
@st.cache_resource
def load_detection_model():
    try:
        tokenizer = RobertaTokenizer.from_pretrained("roberta-base-openai-detector")
        model = RobertaForSequenceClassification.from_pretrained("roberta-base-openai-detector")
    except Exception:
        tokenizer = RobertaTokenizer.from_pretrained("roberta-base")
        model = RobertaForSequenceClassification.from_pretrained("roberta-base")
    return tokenizer, model

# --- Analysis Helper Functions ---
def get_readability_grade(text):
    sentences = nltk.sent_tokenize(text)
    words = re.findall(r'\w+', text)
    if not sentences or not words: return 0
    avg_sent_len = len(words) / len(sentences)
    syllables = sum(len(re.findall(r'[aeiouy]+', w.lower())) for w in words)
    avg_syll_per_word = syllables / len(words)
    grade = 0.39 * avg_sent_len + 11.8 * avg_syll_per_word - 15.59
    return max(1, round(grade))

def analyze_seo(text, keyword):
    words = re.findall(r'\w+', text.lower())
    sentences = nltk.sent_tokenize(text)
    word_count = len(words)
    kw_count = len(re.findall(rf'\b{re.escape(keyword.lower())}\b', text.lower())) if keyword else 0
    density = (kw_count / word_count) * 100 if word_count > 0 else 0
    headings = re.findall(r'(#+\s.*|<h[1-6]>.*</h[1-6]>)', text, re.IGNORECASE)
    # Clean the headings for display (remove # and tags)
    clean_headings = [re.sub(r'<[^>]*>|#+', '', h).strip() for h in headings]
    return {
        "word_count": word_count, "density": density,
        "h_count": len(headings), "grade": get_readability_grade(text),
        "sentences": sentences, "headings_list": clean_headings
    }

# --- UNBREAKABLE MULTI-MODEL FACT CHECKER ---
def check_facts_with_fallback(text):
    keys = get_api_keys()
    prompt = f"Perform a strict 2026 fact-check on this content. Report verified facts vs errors: {text}"

    # 1. PRIMARY: Gemini 3 (with Google Search Grounding)
    if keys.get("gemini"):
        try:
            client = genai.Client(api_key=keys["gemini"])
            response = client.models.generate_content(
                model="gemini-3-flash-preview", 
                contents=prompt,
                config=types.GenerateContentConfig(
                    tools=[types.Tool(google_search=types.GoogleSearch())]
                )
            )
            return f"🟢 **Gemini Grounding:**\n\n{response.text}"
        except Exception as e:
            st.warning("Gemini check failed or limit reached... switching to OpenAI.")

    # 2. FALLBACK: OpenAI GPT-5.5
    if keys.get("openai"):
        try:
            client = OpenAI(api_key=keys["openai"])
            response = client.chat.completions.create(
                model="gpt-5.5-preview", 
                messages=[{"role": "user", "content": prompt}]
            )
            return f"🟡 **OpenAI Fallback (GPT-5.5):**\n\n{response.choices[0].message.content}"
        except Exception:
            st.warning("OpenAI failed... switching to Anthropic.")

    # 3. FINAL FALLBACK: Anthropic Claude 4.6
    if keys.get("anthropic"):
        try:
            client = anthropic.Anthropic(api_key=keys["anthropic"])
            message = client.messages.create(
                model="claude-sonnet-4-6", 
                max_tokens=2000,
                messages=[{"role": "user", "content": prompt}]
            )
            return f"🟣 **Anthropic Fallback (Claude 4.6):**\n\n{message.content[0].text}"
        except Exception as e:
            return f"❌ All AI models failed. Error: {str(e)}"

    return "⚠️ Missing API keys in Secrets.toml"

# --- Main UI Dashboard ---
st.title("🎯 Ultimate Content Auditor (AI + SEO + Facts)")

col_input, col_settings = st.columns([3, 1])

with col_settings:
    st.subheader("⚙️ Config")
    target_keyword = st.text_input("Target Keyword")
    word_goal = st.number_input("Word Goal", value=500)

with col_input:
    input_text = st.text_area("Content Editor", height=400, placeholder="Paste your article draft here...")

if st.button("Run Comprehensive Audit"):
    if not input_text.strip():
        st.error("Please enter some text.")
        st.stop()

    with st.spinner("Analyzing quality, SEO, and verifying facts..."):
        tokenizer, det_model = load_detection_model()
        sentences = nltk.sent_tokenize(input_text)
        
        if sentences:
            inputs = tokenizer(sentences, return_tensors="pt", padding=True, truncation=True)
            with torch.no_grad():
                logits = det_model(**inputs).logits
            probs = torch.softmax(logits, dim=-1)
            # Probability that content is 'Fake' (Index 1)
            ai_scores = [float(p[1]) * 100 for p in probs]
        else:
            ai_scores = []

        avg_ai = sum(ai_scores) / len(ai_scores) if ai_scores else 0
        seo_stats = analyze_seo(input_text, target_keyword)

        score = 100
        if avg_ai > 50: score -= 30
        if seo_stats['density'] < 0.5 or seo_stats['density'] > 3: score -= 15
        if seo_stats['grade'] > 12: score -= 15
        if seo_stats['word_count'] < word_goal: score -= 10
        score = max(score, 0)

        # --- PREVIOUS METRICS BAR (Keep this) ---
        st.divider()
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("SEO Score", f"{score}/100")
        m2.metric("Readability", f"Grade {seo_stats['grade']}")
        m3.metric("AI Risk", f"{avg_ai:.1f}%")
        m4.metric("Words", seo_stats['word_count'])

        # --- NEW SECTION 1: STRUCTURE & FIXES (2 Columns) ---
        st.markdown("### 🛠️ Content Structure & Optimization")
        row1_c1, row1_c2 = st.columns(2)
        
        with row1_c1:
            st.subheader("📋 Headings Audit")
            if seo_stats['h_count']:
                for h in seo_stats['headings_list'][:5]: st.write(f"✅ {h[:50]}...")
            else: st.error("No H2/H3 found.")
            
        with row1_c2:
            st.subheader("💡 Quick Fixes")
            if avg_ai > 60: st.write("❌ Content looks robotic; add human perspective.")
            if seo_stats['grade'] > 12: st.write("❌ Sentences are too complex; simplify.")
            if seo_stats['density'] > 3: st.write("❌ Keyword stuffing detected.")

        # --- NEW SECTION 2: DEDICATED FACT CHECK (Full Width) ---
        st.divider()
        st.markdown("### ⚖️ Live Fact-Check & Accuracy Report")
        
        # We place this in a container to give it a "Section" feel
        with st.container():
            fact_data = check_facts_with_fallback(input_text)
            
            # Stylized border-box using info or custom markdown
            st.info("The following report is generated by cross-referencing your content with live 2026 search data.")
            st.markdown(f"""
            <div style="background-color: #f0f2f6; padding: 20px; border-radius: 10px; border-left: 5px solid #F8D36B;">
                {fact_data}
            </div>
            """, unsafe_allow_html=True)

        # --- NEW SECTION 3: HEATMAP (Full Width) ---
        st.divider()
        st.subheader("🔍 AI Predictability Heatmap")
        html_map = ""
        for i, sent in enumerate(sentences):
            p = ai_scores[i] if i < len(ai_scores) else 0
            color = f"rgba(255,0,0,{p/150})" if p > 70 else "transparent"
            html_map += f'<span style="background-color: {color}; padding: 2px; border-radius: 4px;">{sent}</span> '
        st.markdown(html_map, unsafe_allow_html=True)
    
import streamlit as st
import torch
from transformers import RobertaForSequenceClassification, RobertaTokenizer
import nltk
import re

# --- Setup ---
try:
    nltk.data.find('tokenizers/punkt_tab')
except LookupError:
    nltk.download('punkt')
    nltk.download('punkt_tab')

@st.cache_resource
def load_model():
    tokenizer = RobertaTokenizer.from_pretrained("roberta-base-openai-detector")
    model = RobertaForSequenceClassification.from_pretrained("roberta-base-openai-detector")
    return tokenizer, model

# --- Helper Functions ---
def get_readability_grade(text):
    sentences = nltk.sent_tokenize(text)
    words = re.findall(r'\w+', text)
    if not sentences or not words: return 0
    avg_sent_len = len(words) / len(sentences)
    syllables = sum(len(re.findall(r'[aeiouy]+', w.lower())) for w in words)
    avg_syll_per_word = syllables / len(words)
    grade = 0.39 * (avg_sent_len) + 11.8 * (avg_syll_per_word) - 15.59
    return max(1, round(grade))

def analyze_seo_v2(text, target_keyword):
    words = re.findall(r'\w+', text.lower())
    word_count = len(words)
    sentences = nltk.sent_tokenize(text)
    kw_count = text.lower().count(target_keyword.lower()) if target_keyword else 0
    density = (kw_count / word_count) * 100 if word_count > 0 else 0
    # Pattern to find Markdown (##) or HTML (<h2>)
    headings = re.findall(r'(#+\s.*|<h[1-6]>.*</h[1-6]>)', text, re.IGNORECASE)
    
    return {
        "word_count": word_count,
        "density": density,
        "h_count": len(headings),
        "grade": get_readability_grade(text),
        "sentence_count": len(sentences),
        "headings_list": headings
    }

# --- Sidebar: Rating Guidelines ---
with st.sidebar:
    st.header("📖 Rating Parameters")
    with st.expander("⭐ SEO Score (0-100)"):
        st.caption("""
        **How it's calculated:**
        - Starts at 100.
        - **-30** if AI Risk > 50% (High Penalty).
        - **-15** if Density is outside 0.5% - 3%.
        - **-15** if Readability is > Grade 12.
        - **-10** if Word Goal isn't met.
        """)
    
    with st.expander("🤖 AI Risk"):
        st.caption("""
        Analyzes 'Perplexity' (predictability). 
        - **0-30%:** Likely Human.
        - **31-70%:** Mixed/Heavily Edited.
        - **71%+:️** Likely pure AI.
        """)
        
    with st.expander("📚 Readability Grade"):
        st.caption("""
        **Flesch-Kincaid Scale:**
        - **Grade 8-10:** Perfect for general audiences.
        - **Grade 11-14:** High School/Technical.
        - **Grade 15+:** Academic/Difficult.
        """)

# --- Main UI ---
st.title("🎯 Ultimate Content Auditor")

col_input, col_settings = st.columns([3, 1])

with col_settings:
    st.subheader("Audit Config")
    target_kw = st.text_input("Target Keyword", placeholder="e.g., Senior Secured NCD")
    min_word_goal = st.number_input("Word Goal", value=500)

with col_input:
    input_text = st.text_area("Content Editor", height=400, placeholder="Paste your draft here...")

if st.button("Run Deep Audit"):
    if input_text:
        with st.spinner("Crunching data..."):
            # 1. AI Analysis
            tokenizer, model = load_model()
            sentences = nltk.sent_tokenize(input_text)
            ai_scores = []
            for sent in sentences:
                inputs = tokenizer(sent, return_tensors="pt", truncation=True, max_length=512)
                with torch.no_grad():
                    logits = model(**inputs).logits
                ai_scores.append(torch.softmax(logits, dim=-1)[0][1].item() * 100)
            avg_ai = sum(ai_scores) / len(ai_scores)

            # 2. SEO Analysis
            stats = analyze_seo_v2(input_text, target_kw)
            
            # --- Calculations ---
            seo_score = 100
            if stats['grade'] > 12: seo_score -= 15
            if stats['density'] < 0.5 or stats['density'] > 3: seo_score -= 15
            if stats['word_count'] < min_word_goal: seo_score -= 10
            if avg_ai > 50: seo_score -= 30
            
            # --- Scoreboard ---
            st.divider()
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("SEO Grade", f"{max(seo_score, 0)}/100")
            m2.metric("Readability", f"Grade {stats['grade']}")
            m3.metric("AI Risk", f"{avg_ai:.1f}%")
            m4.metric("Word Count", stats['word_count'])

            # --- Results ---
            c1, c2 = st.columns(2)
            with c1:
                st.subheader("📋 Heading Audit")
                if stats['h_count'] > 0:
                    for h in stats['headings_list'][:5]: # Show first 5 headings
                        st.write(f"✅ {h[:50]}...")
                else:
                    st.error("No H2/H3 headings detected. Use '## Heading' for SEO structure.")

            with c2:
                st.subheader("💡 Quick Fixes")
                if stats['density'] > 3: st.write("❌ Reduce keyword frequency.")
                if stats['grade'] > 12: st.write("❌ Use shorter sentences to improve readability.")
                if avg_ai > 60: st.write("❌ Inject more personal 'human' experience to lower AI Risk.")

            # --- Highlighting ---
            st.markdown("---")
            st.subheader("🔍 AI Predictability Heatmap")
            html_content = ""
            for i, sent in enumerate(sentences):
                prob = ai_scores[i]
                if prob > 70:
                    html_content += f'<span style="background-color: rgba(255, 75, 75, 0.3); border-bottom: 2px solid red;">{sent}</span> '
                else:
                    html_content += f'{sent} '
            st.write(html_content, unsafe_allow_html=True)
            
    else:
        st.warning("Please enter text to start the audit.")
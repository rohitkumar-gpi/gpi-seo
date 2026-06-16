import streamlit as st
import torch
from transformers import RobertaForSequenceClassification, RobertaTokenizer
import nltk
import re
from google import genai
from google.genai import types
from openai import OpenAI
import anthropic
import pandas as pd

# --- Setup NLTK ---
try:
    nltk.data.find('tokenizers/punkt_tab')
except LookupError:
    nltk.download('punkt')
    nltk.download('punkt_tab')

# --- Author & Configurations ---
def get_anthropic_key():
    return st.secrets.get("ANTHROPIC_API_KEY")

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

# --- Structured Rules & Compliance Databases ---

# Category 1: Prohibited Content (Outright Bans under Clause 3)
PROHIBITED_RULES = [
    {
        "id": "Clause 3(x)",
        "name": "Asset Class Comparison",
        "pattern": r"\b(better than fd|better than fixed deposit|beat fd|beat fixed deposit|instead of fd|instead of fixed deposit|compare.*fd|compare.*fixed deposit|diversify.*away from fd|diversify.*away from fixed deposit|do not want to consider equity|consider bonds.*instead of equity|bonds vs equity|equity vs bonds|bonds vs fd|fd vs bonds|savings account vs bonds|bonds vs savings account)\b",
        "reason": "Comparison of bonds with other asset classes is not permitted as it creates a misleading impression between fundamentally different instruments.",
        "fix": "Focus solely on the attributes of bonds without referencing FDs, Equities, or Savings accounts."
    },
    {
        "id": "Clause 3(xi)",
        "name": "Superlative & High descriptors",
        "pattern": r"\b(high(?:er)? yield bonds?|high(?:er)? rated bonds?|high(?:er)? returns?|highest yield|highest rated|highest return|best yield|best return)\b",
        "reason": "SEBI code prohibits terms like 'high yield', 'high returns', or 'high rated' in OBPP advertisements.",
        "fix": "Use neutral terms such as 'Fixed Income Securities' or specify the exact coupon/YTM percentage without qualitative descriptors like 'high'."
    },
    {
        "id": "Clause 3(xii)",
        "name": "Urgency & Inducement (FOMO)",
        "pattern": r"\b(units? left|invest before midnight|lock in this rate|lock in before it is sold out|sold out|% sold|hurry|limited|instant wealth)\b",
        "reason": "Creating artificial urgency, FOMO, or pressure to invest is strictly prohibited.",
        "fix": "Remove all references to limited time, units left, or countdown-style pricing."
    },
    {
        "id": "Clause 3(x) / SEBI Guideline",
        "name": "Goal-Based Investment Links",
        "pattern": r"\b(vacation|holiday|buy(?:ing)? a? (?:house|car|property)|recurring household (?:costs|expenses)|electricity bills?|life goals?|dream home)\b",
        "reason": "Linking bond investments to meeting specific lifestyle or life goals (like vacations, buying houses/cars, or household bills) is prohibited.",
        "fix": "Use generic educational descriptions of regular cash flow rather than linking to consumer goals."
    },
    {
        "id": "Clause 2 & 5",
        "name": "Absolute Promissory Claims",
        "pattern": r"\b(risk[- ]free|zero[- ]risk|guaranteed|assured|safe|beat inflation|inflation[- ]defying)\b",
        "reason": "Bonds carry default, credit, and interest rate risks; claiming they are 'guaranteed', 'risk-free', or 'inflation-defying' is prohibited.",
        "fix": "Refer to them as 'Fixed returns p.a.' with the standard risk disclosure."
    }
]

# Category 2: Conditional Permissions (Permitted with strict Disclaimers)
CONDITIONAL_RULES = [
    {
        "id": "Clause 2(xi)",
        "name": "Fixed Returns Range",
        "pattern": r"\b\d+(?:\.\d+)?\s*(?:-|to|–)\s*\d+(?:\.\d+)?\s*%\s*(?:p\.a\.)?\s*fixed returns?\b|\bfixed returns?\s+(?:of\s+)?\d+(?:\.\d+)?\s*(?:-|to|–)\s*\d+(?:\.\d+)?\s*%\b",
        "required_keywords": ["inventories/bonds on this platform offer", "fixed returns", "describe the general nature of bonds as an asset class", "for detailed calculation of ytm"],
        "disclaimer_text": "Inventories/Bonds on this platform offer %–% p.a. fixed returns. Terms used in this advertisement describe the general nature of bonds as an asset class. For detailed calculation of YTM, please visit [www.obpplatform.com].",
        "reason": "Mentioning a range of fixed returns requires a specific standard disclaimer explaining the nature of bonds and pointing to the YTM calculator."
    },
    {
        "id": "Clause 2(xiv)",
        "name": "Predictable / Scheduled Nature & Volatility",
        "pattern": r"\b(returns on bonds are predictable|passive income from bonds|predictable cash flows|scheduled cash flows|market volatility)\b",
        "required_keywords": ["inventories/bonds on this platform offer", "fixed returns", "describe the general nature of bonds as an asset class", "for detailed calculation of ytm"],
        "disclaimer_text": "Inventories/Bonds on this platform offer %–% p.a. fixed returns. Terms used in this advertisement describe the general nature of bonds as an asset class. For detailed calculation of YTM, please visit [www.obpplatform.com].",
        "reason": "Using terms like predictable returns, passive income, scheduled cash flows, or market volatility is permitted only when supported by the standard fixed-return disclaimer."
    },
    {
        "id": "Third-Party Distributor Circular",
        "name": "Third-Party Regulated Products (SDIs, FDs, MFs)",
        "pattern": r"\b(securitised debt instruments?|sdis?|mutual funds?|mfs?|fixed deposits?|fds?)\b",
        "required_keywords": ["third party products are not exchange traded products", "distributor", "would not have access to exchange investor redressal"],
        "disclaimer_text": "Third party products are not Exchange traded products and Name of the OBPP (trade name) are only distributor/s of such products. All disputes with respect to the distribution activity, would not have access to Exchange investor redressal forum or Arbitration mechanism.",
        "reason": "If FDs, mutual funds, or SDIs are mentioned, the platform must display the standard third-party distributor disclaimer."
    },
    {
        "id": "Clause 2(xv)",
        "name": "Principal Protected Market Linked Debentures (MLDs)",
        "pattern": r"\b(market linked debentures?|mlds?)\b",
        "required_keywords": ["principal protected market linked debentures do not offer", "payout depends on underlying market performance"],
        "disclaimer_text": "Principal Protected Market Linked Debentures do not offer fixed or assured returns. payout depends on underlying market performance.",
        "reason": "MLDs are hybrid instruments and require a disclaimer clarifying they do not offer fixed/assured returns."
    },
    {
        "id": "Clause 2(xvi)",
        "name": "Flexi / Variable Tenure Bonds",
        "pattern": r"\b(flexi tenure|variable tenure|variable tenure bonds?)\b",
        "required_keywords": ["in case client opt to sell before maturity", "subject to availability of buyer and prevailing"],
        "disclaimer_text": "In case client opt to sell before maturity date, the sell transaction will be executed at the rates subject to availability of buyer and prevailing price/interest rate at the time of sell. For detailed calculation of YTM please click [Link].",
        "reason": "Variable or flexi tenure advertisements must warn about secondary market liquidity and pricing risks when selling before maturity."
    }
]

# Category 3: Mandatory Disclosures
MANDATORY_WARNING = "investments in debt securities are subject to risks. read all the offer related documents carefully."
YTM_DISCLAIMER = "for detailed calculation of ytm, please visit"

# --- Analysis & Metric Helpers ---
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
    clean_headings = [re.sub(r'<[^>]*>|#+', '', h).strip() for h in headings]
    return {
        "word_count": word_count, "density": density,
        "h_count": len(headings), "grade": get_readability_grade(text),
        "sentences": sentences, "headings_list": clean_headings
    }

def analyze_ai_predictability(text):
    tokenizer, det_model = load_detection_model()
    sentences = nltk.sent_tokenize(text)
    if not sentences:
        return 0.0, [], []
    
    inputs = tokenizer(sentences, return_tensors="pt", padding=True, truncation=True)
    with torch.no_grad():
        logits = det_model(**inputs).logits
    probs = torch.softmax(logits, dim=-1)
    ai_scores = [float(p[1]) * 100 for p in probs]
    avg_ai = sum(ai_scores) / len(ai_scores) if ai_scores else 0
    return avg_ai, ai_scores, sentences

# --- Live Fact Checker ---
def check_facts_with_fallback(text):
    keys = {
        "gemini": st.secrets.get("GEMINI_API_KEY"),
        "openai": st.secrets.get("OPENAI_API_KEY"),
        "anthropic": st.secrets.get("ANTHROPIC_API_KEY")
    }
    
    prompt = (
        f"Perform a strict 2026 fact-check on the following text. "
        f"Identify key factual claims made in the text. For each claim, evaluate if it is True, False, "
        f"or Unverified based on current facts. You MUST cite your sources (name of source and the URL link) "
        f"directly for each fact check so the user can verify them. \n\n"
        f"Text to check:\n{text}"
    )
    
    sources = []
    
    # 1. PRIMARY: Gemini 3 with Search Grounding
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
            
            # Extract search grounding sources if present in metadata
            try:
                metadata = response.candidates[0].grounding_metadata
                if metadata and metadata.grounding_chunks:
                    for chunk in metadata.grounding_chunks:
                        if chunk.web:
                            sources.append({
                                "title": chunk.web.title,
                                "url": chunk.web.uri
                            })
            except Exception:
                pass
                
            return f"🟢 **Gemini Grounding:**\n\n{response.text}", sources
        except Exception as e:
            st.warning(f"Gemini fact check failed: {str(e)[:100]}... trying OpenAI.")
            
    # 2. FALLBACK: OpenAI GPT-5.5
    if keys.get("openai"):
        try:
            client = OpenAI(api_key=keys["openai"])
            response = client.chat.completions.create(
                model="gpt-5.5-preview", 
                messages=[{"role": "user", "content": prompt}]
            )
            return f"🟡 **OpenAI Fallback (GPT-5.5):**\n\n{response.choices[0].message.content}", []
        except Exception as e:
            st.warning(f"OpenAI fact check failed: {str(e)[:100]}... trying Anthropic.")
            
    # 3. FINAL FALLBACK: Anthropic Claude 4.6
    if keys.get("anthropic"):
        try:
            client = anthropic.Anthropic(api_key=keys["anthropic"])
            message = client.messages.create(
                model="claude-sonnet-4-6", 
                max_tokens=2000,
                messages=[{"role": "user", "content": prompt}]
            )
            return f"🟣 **Anthropic Fallback (Claude 4.6):**\n\n{message.content[0].text}", []
        except Exception as e:
            return f"❌ All AI models failed. Error: {str(e)}", []
            
    return "⚠️ Missing API keys in Secrets.toml to perform live fact-checking.", []

# --- Evaluate with Claude ---
def evaluate_with_claude(content):
    api_key = get_anthropic_key()
    if not api_key:
        return "⚠️ Anthropic API Key missing in secrets.toml. Cannot run deep-dive AI behavioral audit."
        
    prompt = f"""
    You are an expert dual-agent system consisting of a retail investor archetype and a strict Fintech Compliance Head at a SEBI-regulated Online Bond Platform Provider (OBPP).
    Analyze the following blog draft for structural compliance breaches against the SEBI Advertisement Code (incorporating the latest OBPP Association proposals and updates).

    CRITICAL INSTRUCTIONS:
    1. Identify hidden promissory language, subtle urgency, or statements that implicitly pressure or influence a retail user to invest.
    2. Ensure the tone remains completely educational, neutral, and informative.
    3. Pay close attention to recent prohibited areas:
       - Asset class comparisons (bonds vs FDs, equities, mutual funds, or savings accounts) are strictly prohibited under Clause 3(x).
       - Superlatives or quality claims ('high yield', 'high returns', 'high rated' or synonyms) are prohibited under Clause 3(xi).
       - Inducement / FOMO statements ('units left', 'invest before midnight', 'lock in') are prohibited under Clause 3(xii).
       - Linking bond returns to lifestyle goals (vacations, buying cars/houses, paying utility bills) is prohibited.
    4. Output your final audit exactly in this JSON format. Do not include any conversational preamble or markdown code blocks:

    {{
      "user_perception": "Analysis of whether a normal reader would feel subtly induced, rushed, or promised a specific financial outcome.",
      "compliance_verdict": "PASSED or FAILED",
      "promissory_phrases": [
        {{"phrase": "exact phrase", "reason": "why it violates SEBI code", "fix": "compliant educational rewrite"}}
      ],
      "tone_adjustments": [
        {{"original": "original text", "replacement": "educational text"}}
      ]
    }}

    CONTENT TO AUDIT:
    {content}
    """

    try:
        client = anthropic.Anthropic(api_key=api_key)
        message = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=3000,
            system="You are a JSON-only legal compliance processor. Output only raw, valid JSON matching the requested structure.",
            messages=[{"role": "user", "content": prompt}]
        )
        return message.content[0].text
    except Exception as e:
        return f"Error executing Claude behavioral audit: {str(e)}"

# --- UI Setup ---
st.title("🛡️ SEBI Compliance & Tone Auditor")
st.caption("AI-Powered Dual-Perspective Compliance Evaluation for GoldenPi Blog Content")

# Sidebar Configuration
with st.sidebar:
    st.header("⚙️ Configuration")
    target_keyword = st.text_input("Target Keyword (for SEO)", placeholder="bonds")
    word_goal = st.number_input("Word Goal (for SEO)", value=500, min_value=50, step=50)
    st.divider()
    st.caption("💡 Evaluates against SEBI rules, runs an AI writer detector, readability checks, keyword-level SEO audit, and fact grounding checks.")

blog_input = st.text_area("Paste Blog Draft Workspace", height=350, placeholder="Input your drafted content here...")

if st.button("Run Comprehensive Regulatory Audit"):
    if not blog_input.strip():
        st.error("Please enter draft text content to evaluate.")
        st.stop()
        
    content_lower = blog_input.lower()
    
    # --- PHASE 1: Fast Local Scanner ---
    local_violations = []
    local_warnings = []
    
    # 1. Prohibited Scan (Hard Fails)
    for rule in PROHIBITED_RULES:
        matches = list(re.finditer(rule["pattern"], content_lower))
        for match in matches:
            start, end = match.span()
            # Extract sentence context
            sentence_start = max(0, blog_input.rfind('.', 0, start) + 1)
            sentence_end = blog_input.find('.', end)
            if sentence_end == -1:
                sentence_end = len(blog_input)
            else:
                sentence_end += 1
            violating_text = blog_input[sentence_start:sentence_end].strip()
            
            local_violations.append({
                "violating_text": violating_text,
                "clause": rule["id"],
                "rule_name": rule["name"],
                "reason": rule["reason"],
                "fix": rule["fix"]
            })
            
    # 2. Conditional Scan (Disclaimers verification)
    for rule in CONDITIONAL_RULES:
        matches = list(re.finditer(rule["pattern"], content_lower))
        for match in matches:
            missing_keywords = [kw for kw in rule["required_keywords"] if kw not in content_lower]
            
            start, end = match.span()
            sentence_start = max(0, blog_input.rfind('.', 0, start) + 1)
            sentence_end = blog_input.find('.', end)
            if sentence_end == -1:
                sentence_end = len(blog_input)
            else:
                sentence_end += 1
            violating_text = blog_input[sentence_start:sentence_end].strip()
            
            if missing_keywords:
                local_violations.append({
                    "violating_text": violating_text,
                    "clause": rule["id"],
                    "rule_name": rule["name"],
                    "reason": rule["reason"],
                    "fix": f"Add the following disclaimer text: '{rule['disclaimer_text']}'"
                })
            else:
                local_warnings.append({
                    "type": "Conditional Permitted (Validated)",
                    "clause": rule["id"],
                    "name": rule["name"],
                    "trigger": match.group(0),
                    "reason": "Permitted because matching disclaimer was successfully verified."
                })
                
    # 3. Mandatory Disclosures check
    has_warning = MANDATORY_WARNING in content_lower or "investments in debt securities are subject to risks" in content_lower
    has_ytm = "ytm" in content_lower or "yield to maturity" in content_lower
    has_ytm_disclaimer = any(yt_kw in content_lower for yt_kw in ["for detailed calculation of ytm", "ytm please click", "ytm please visit"]) if has_ytm else True
    
    # Specific warnings for items needing CA certification or having pending SEBI guidance
    obpp_invest_match = re.search(r"\b(we invest \d+%\b|our investment in every deal|amount invested by us|amount invested by the obpp)\b", content_lower)
    if obpp_invest_match:
        local_warnings.append({
            "type": "Certification Required",
            "clause": "Clause 4(xix)",
            "name": "OBPP Amount Invested",
            "trigger": obpp_invest_match.group(0),
            "reason": "OBPP advertising the amount invested by them in every deal must provide CA/CS certification and an undertaking regarding prompt notification of change in holdings."
        })
        
    investor_amount_match = re.search(r"\b(amount invested by \w+|my investment|i invested|returns earned from)\b", content_lower)
    if investor_amount_match:
        local_warnings.append({
            "type": "Pending SEBI Guidance",
            "clause": "Sr. No. 6/22",
            "name": "Investor Portfolio / Testimonial Amounts",
            "trigger": investor_amount_match.group(0),
            "reason": "Displaying specific amounts invested by investors or returns earned by them requires further SEBI guidance."
        })
        
    influencer_match = re.search(r"\b(influencer|follower|subscriber|sponsored content)\b", content_lower)
    if influencer_match:
        local_warnings.append({
            "type": "Compliance Verification",
            "clause": "Clause 3(vii)",
            "name": "Sponsored Influencer Content",
            "trigger": influencer_match.group(0),
            "reason": "Ensure sponsored influencers do not exceed 10 Lakh followers on the publishing platform (celebrity endorsement prohibition)."
        })

    # --- Run Advanced Analyzers (AI, SEO, Facts) ---
    with st.spinner("Analyzing quality, AI percentage, SEO metrics and fact-checking..."):
        avg_ai, ai_scores, sentences = analyze_ai_predictability(blog_input)
        seo_stats = analyze_seo(blog_input, target_keyword)
        fact_response, verified_sources = check_facts_with_fallback(blog_input)
        
        # Calculate combined SEO Score out of 100
        score = 100
        if avg_ai > 50: score -= 30
        if seo_stats['density'] < 0.5 or seo_stats['density'] > 3: score -= 15
        if seo_stats['grade'] > 12: score -= 15
        if seo_stats['word_count'] < word_goal: score -= 10
        score = max(score, 0)

    # --- RENDER TABBED ENGINE ---
    tab_compliance, tab_ai, tab_seo, tab_facts = st.tabs([
        "🛡️ Compliance Audit", 
        "✍️ Writing & AI Detector", 
        "📈 SEO Analysis", 
        "⚖️ Fact-Check & Sources"
    ])
    
    # TAB 1: Compliance
    with tab_compliance:
        st.subheader("📊 SEBI compliance Scorecard")
        col_m1, col_m2, col_m3 = st.columns(3)
        col_m1.metric("Prohibited Breaches", f"{len(local_violations)}")
        col_m2.metric("Risk Footer Status", "✅ OK" if has_warning else "❌ Missing")
        col_m3.metric("YTM Disclosure Link", "✅ OK" if has_ytm_disclaimer else "❌ Missing")
        
        st.divider()
        
        if len(local_violations) == 0 and has_warning and has_ytm_disclaimer:
            st.success("🎉 **LOCAL COMPLIANCE VERDICT: PASSED** — Tone is strictly educational and non-promissory.")
        else:
            st.error("🚨 **LOCAL COMPLIANCE VERDICT: REJECTED** — Non-compliant elements or missing disclaimers detected.")
            
        # Display Violations Citation Table
        if local_violations:
            st.subheader("❌ Citations & Policy Breaches")
            df_violations = pd.DataFrame(local_violations)
            
            # Format table columns beautifully
            df_violations.columns = ["Violating Content Segment", "Policy / Clause No.", "Rule Name", "Violation Reason", "Suggested Correction / Fix"]
            st.table(df_violations)
            
        if not has_warning:
            st.error(f"❌ **Missing Standard Risk Warning:** Please add verbatim: \n`{MANDATORY_WARNING.upper()}`")
        if has_ytm and not has_ytm_disclaimer:
            st.warning(f"⚠️ **Missing YTM Calculator Disclaimer:** Stating yields requires the mandatory link text: \n`{MANDATORY_WARNING.upper()}`")
            
        # Display validated alerts & instructions
        if local_warnings:
            st.subheader("ℹ️ Validated conditions & alerts")
            for w in local_warnings:
                with st.expander(f"🔔 {w['name']} ({w['clause']})"):
                    st.markdown(f"**Trigger term:** `{w['matched_phrase'] if 'matched_phrase' in w else w['trigger']}`")
                    st.markdown(f"**Action/Requirement:** {w['reason']}")

    # TAB 2: AI Written Content & Readability
    with tab_ai:
        st.subheader("📝 Writing Style & AI Detector Analysis")
        col_ai1, col_ai2, col_ai3 = st.columns(3)
        col_ai1.metric("AI Predictability", f"{avg_ai:.1f}%")
        col_ai2.metric("Human Written", f"{100 - avg_ai:.1f}%")
        col_ai3.metric("Readability Grade", f"Grade {seo_stats['grade']}")
        
        st.divider()
        
        # Improvement suggestions
        st.subheader("💡 Suggestions for Improvement")
        if avg_ai > 60:
            st.markdown("- ❌ **Reduce AI Predictability**: The content looks highly repetitive or robotic. Add human perspective, anecdotal experience, or vary sentence structures.")
        else:
            st.markdown("- ✅ **Natural Tone**: The text shows a strong human writing pattern.")
            
        if seo_stats['grade'] > 12:
            st.markdown("- ❌ **Complexity Warning**: Flesch-Kincaid Readability is Grade 13+. Try using shorter sentences and simpler financial vocabulary to make it accessible to retail investors.")
        else:
            st.markdown("- ✅ **Accessible Reading Level**: Readability grade matches average retail investor vocabulary requirements.")
            
        # Heatmap
        st.subheader("🔍 Sentence-level AI Predictability Heatmap")
        html_map = ""
        for i, sent in enumerate(sentences):
            p = ai_scores[i] if i < len(ai_scores) else 0
            color = f"rgba(255,0,0,{p/150})" if p > 70 else "transparent"
            html_map += f'<span style="background-color: {color}; padding: 2px; border-radius: 4px;">{sent}</span> '
        st.markdown(html_map, unsafe_allow_html=True)

    # TAB 3: SEO Analysis
    with tab_seo:
        st.subheader("📈 Search Engine Optimization (SEO) Performance")
        col_seo1, col_seo2, col_seo3 = st.columns(3)
        col_seo1.metric("SEO Score", f"{score}/100")
        col_seo2.metric("Word Count", f"{seo_stats['word_count']}")
        col_seo3.metric("Keyword Density", f"{seo_stats['density']:.2f}%")
        
        st.divider()
        
        # Diagnostics
        if seo_stats['word_count'] < word_goal:
            st.warning(f"⚠️ Content is short ({seo_stats['word_count']} words) compared to target goal of {word_goal} words.")
        else:
            st.success(f"✅ Reached word count goal of {word_goal} words.")
            
        if target_keyword:
            if seo_stats['density'] < 0.5:
                st.warning(f"⚠️ Target keyword density is low ({seo_stats['density']:.2f}%). Add references to '{target_keyword}' naturally.")
            elif seo_stats['density'] > 3.0:
                st.error(f"🚨 Keyword stuffing detected! Density is ({seo_stats['density']:.2f}%). Reduce instances of '{target_keyword}'.")
            else:
                st.success(f"✅ Keyword density is optimal ({seo_stats['density']:.2f}%).")
                
        # Headings list
        st.subheader("📋 Headings Structure")
        if seo_stats['headings_list']:
            for h in seo_stats['headings_list']:
                st.write(f"- {h}")
        else:
            st.error("No H1-H6 headings found in the text. Structure your content with headers for search readability.")

    # TAB 4: Fact-Check & Sources
    with tab_facts:
        st.subheader("⚖️ Fact Check & Verification Citations")
        
        # Display Fact Check Report
        st.info("Cross-referencing claims in content with live search engines and academic data.")
        st.markdown(f"""
        <div style="background-color: #f0f2f6; padding: 20px; border-radius: 10px; border-left: 5px solid #F8D36B; color: black;">
            {fact_response}
        </div>
        """, unsafe_allow_html=True)
        
        # Display citations list
        if verified_sources:
            st.subheader("🌐 Verified Reference Sources (Citations)")
            for idx, source in enumerate(verified_sources):
                st.markdown(f"{idx+1}. [{source['title']}]({source['url']})")

    # --- PHASE 2: Deep Behavioral Audit via Claude 4.6 (Runs in background for Tab 1 feedback) ---
    st.markdown("---")
    st.markdown("### 🤖 Behavioral & Promissory Audit (Claude 4.6)")
    
    with st.spinner("Invoking Compliance Head & Retail User review streams..."):
        ai_response = evaluate_with_claude(blog_input)
        
        try:
            clean_json = ai_response.strip()
            if clean_json.startswith("```json"):
                clean_json = re.sub(r'```json\s*|\s*```', '', clean_json)
                
            audit_data = json.loads(clean_json)
            
            # Show Verdict
            if audit_data.get("compliance_verdict") == "PASSED" and len(local_violations) == 0 and has_warning and has_ytm_disclaimer:
                st.success("🎉 **FINAL VERDICT: COMPLIANCE PASSED** — Tone is strictly educational and non-promissory.")
            else:
                st.error("🚨 **FINAL VERDICT: COMPLIANCE REJECTED** — Promissory elements or un-educational triggers detected.")
                
            # Show User Perception Analysis
            st.markdown("#### 👥 Retail Reader Perception Profile")
            st.info(audit_data.get("user_perception"))
            
            # Show Promissory Flaws & Playbook Fixes
            if audit_data.get("promissory_phrases"):
                st.markdown("#### 📝 Prohibited Phrasing Corrections")
                for item in audit_data["promissory_phrases"]:
                    with st.expander(f"Flagged: \"{item['phrase']}\""):
                        st.markdown(f"**Legal Breach:** {item['reason']}")
                        st.markdown(f"💡 **Fix (Educational Alternative):** `{item['fix']}`")
                        
            # Show Tone Adjustments
            if audit_data.get("tone_adjustments"):
                st.markdown("#### ⚖️ Educational Neutrality Adjustments")
                for item in audit_data["tone_adjustments"]:
                    st.markdown(f"**Change:** ~~*{item['original']}*~~ ➔ `{item['replacement']}`")
                    
        except json.JSONDecodeError:
            st.error("Failed to cleanly parse behavioral audit stream details.")
            st.text(ai_response)
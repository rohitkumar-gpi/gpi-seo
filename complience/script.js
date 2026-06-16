// Compliance Guidelines Database
const guidelines = [
  {
    id: 1,
    phrase: "Fixed returns range (e.g., 9-12% fixed returns)",
    status: "allowed",
    description: "Allowed in creatives, but must always display the asterisk and the mandatory Fixed Returns Disclaimer.",
    notes: "Cannot mention fixed returns in isolation without a range and the standard asset class disclaimer.",
    disclaimer: 1
  },
  {
    id: 2,
    phrase: "Returns on Bonds are Predictable",
    status: "allowed",
    description: "Permitted in a generic, non-promissory manner describing the nature of bonds. Must be supported by specific bond details and Disclaimer 1.",
    notes: "Banned if used without stating the specific bond's yield range or in a promissory manner.",
    disclaimer: 1
  },
  {
    id: 3,
    phrase: "Passive income from bonds",
    status: "allowed",
    description: "Permitted to use in generic educational content with Disclaimer 1.",
    notes: "Must not link to life goals (vacations, home buy) or show higher passive income than principal.",
    disclaimer: 1
  },
  {
    id: 4,
    phrase: "Combined Ads (Bonds + FDs + SDIs + MFs)",
    status: "allowed",
    description: "Allowed in combined creatives, provided the specific third-party distributor disclaimer is used.",
    notes: "GoldenPi acts only as a distributor; the client must know they don't have access to Exchange redressal for FD/MF distribution.",
    disclaimer: 2
  },
  {
    id: 5,
    phrase: "Principal Protected Market Linked Debentures (MLDs)",
    status: "allowed",
    description: "Allowed. Copy must not give assured/guaranteed returns, must link to the issuer's offer doc, and carry Disclaimer 3.",
    notes: "Reference to underlying asset for returns is not considered an asset comparison.",
    disclaimer: 3
  },
  {
    id: 6,
    phrase: "Interest Amount Projections",
    status: "allowed",
    description: "Allowed to project interest earned based on amount invested (e.g., 'Invest ₹1 Lakh and earn ₹10,000 p.a.').",
    notes: "Comparison of interest earned with salary or personal expenses is strictly prohibited.",
    disclaimer: null
  },
  {
    id: 7,
    phrase: "Amount/Percentage invested by platform (Co-investing)",
    status: "allowed",
    description: "Allowed to state (e.g., 'We invest 5% with you in every deal'), provided details are certified by CA/CS and an undertaking is submitted.",
    notes: "GoldenPi must immediately inform clients of any change or disposal in platform holdings.",
    disclaimer: null
  },
  {
    id: 8,
    phrase: "Life Goals Association (vacations, house, car, bills)",
    status: "prohibited",
    description: "Banned. Cannot link bond investing/returns to funding life goals or household expenses.",
    notes: "Under SEBI review, but current exchange rules strictly reject these creatives.",
    disclaimer: null
  },
  {
    id: 9,
    phrase: "Flexi / Variable Tenure Bonds",
    status: "allowed",
    description: "Allowed to showcase flexible tenure bonds, but requires Disclaimer 4 on creatives and on-platform client consent.",
    notes: "Must declare that premature sell transaction is subject to buyer availability and market rates.",
    disclaimer: 4
  },
  {
    id: 10,
    phrase: "Comparison of bond returns with FD returns",
    status: "prohibited",
    description: "Banned in promotional ad copy. Cannot directly compare bond returns to FDs or ask users to invest in bonds *instead* of FDs.",
    notes: "Factual historical asset class characteristic charts are currently a Grey Area under SEBI review.",
    disclaimer: null
  },
  {
    id: 11,
    phrase: "Monthly / Quarterly / Annual Interest",
    status: "allowed",
    description: "Allowed, but details of the specific bond (coupon, tenure, ISIN) must be displayed prominently in the main creative font.",
    notes: "Specific details must not be hidden in the disclaimer footnotes.",
    disclaimer: null
  },
  {
    id: 12,
    phrase: "Comparison of bonds with equity",
    status: "grey",
    description: "Allowed only via a standardized factual template pre-approved by the stock exchanges.",
    notes: "No claims of superiority or assured returns. Otherwise prohibited in custom copy.",
    disclaimer: null
  },
  {
    id: 13,
    phrase: "Double digit returns (e.g. 11% fixed yield)",
    status: "allowed",
    description: "Allowed, provided the specific bond name, ISIN, and details are on the ad creative with standard disclaimers.",
    notes: "Cannot claim generic double-digit returns without referencing a specific active bond.",
    disclaimer: 1
  },
  {
    id: 14,
    phrase: "Monthly payout / Annual payout",
    status: "allowed",
    description: "Permitted, subject to displaying specific active bond details in prominent, legible font.",
    notes: "Identical compliance rules as monthly interest (Sr. No. 11).",
    disclaimer: null
  },
  {
    id: 15,
    phrase: "Annual interest",
    status: "allowed",
    description: "Permitted, subject to displaying specific active bond details in prominent, legible font.",
    notes: "Identical compliance rules as monthly interest (Sr. No. 11).",
    disclaimer: null
  },
  {
    id: 16,
    phrase: "Generic term 'Returns' in isolation",
    status: "prohibited",
    description: "Banned. Offering/advertising general 'returns' without providing specific bond details or comparing it with traditional returns is misleading.",
    notes: "Writers must use 'Fixed Returns' with specific % details instead.",
    disclaimer: 1
  },
  {
    id: 17,
    phrase: "Additional yields via discounted price/margin",
    status: "grey",
    description: "Currently pending SEBI guidance. Waiver of brokerage to add YTM is allowed, but pricing margin cuts are under review.",
    notes: "Do not use discounted price margins in ads until SEBI issues final circular.",
    disclaimer: null
  },
  {
    id: 18,
    phrase: "High yield bonds / High yield",
    status: "prohibited",
    description: "Banned. Advertisements shall not include words such as high yield bonds, high returns, and their synonyms.",
    notes: "Guidance is requested for below investment grade bonds, but it remains prohibited for now.",
    disclaimer: null
  },
  {
    id: 19,
    phrase: "High Returns / Higher Returns",
    status: "prohibited",
    description: "Banned. Cannot claim bonds offer 'high returns' or use synonyms.",
    notes: "Use factual interest range percentages instead.",
    disclaimer: null
  },
  {
    id: 20,
    phrase: "High rated bonds / Highly rated",
    status: "prohibited",
    description: "Banned. Do not describe bonds as 'high rated' or 'highly rated'.",
    notes: "Writers should state the exact Credit Rating (e.g., 'AAA Rated by CRISIL') instead of subjective adjectives.",
    disclaimer: null
  },
  {
    id: 21,
    phrase: "Comparison of bond returns with Savings Account",
    status: "prohibited",
    description: "Banned. Comparison of bonds with savings accounts creates a misleading impression as they are fundamentally different capital protection assets.",
    notes: "Subject to SEBI review for historical comparisons, but currently banned in copy.",
    disclaimer: null
  },
  {
    id: 22,
    phrase: "Testimonials showing invested amount/returns",
    status: "prohibited",
    description: "Banned. User testimonials must not highlight amounts invested or returns earned.",
    notes: "Testimonials must focus strictly on platform experience, transparency, ease of access, or customer service.",
    disclaimer: null
  },
  {
    id: 23,
    phrase: "Bonds as alternatives (e.g. 'if not FDs, consider bonds')",
    status: "prohibited",
    description: "Banned. Statements directing investors to consider bonds instead of FDs or Equities are treated as illegal comparisons.",
    notes: "Keep ad focus entirely on bonds as a standalone asset class.",
    disclaimer: null
  },
  {
    id: 24,
    phrase: "Predictable returns",
    status: "allowed",
    description: "Allowed under the same conditions as item 2 (nature of bonds, non-promissory, with Disclaimer 1).",
    notes: "Do not state predictable returns without giving the specific bond's fixed return range.",
    disclaimer: 1
  },
  {
    id: 25,
    phrase: "Scarcity & Urgency (Units left, lock in, sold out, before midnight)",
    status: "prohibited",
    description: "Banned. Phrases like 'Units left', 'Invest before midnight to lock in', or 'Lock in before sold out' are client inducements.",
    notes: "Factual display of inventory ('Units left') on the platform is a Grey Area, but banned in ad copy.",
    disclaimer: null
  },
  {
    id: 26,
    phrase: "Independent platform ad templates",
    status: "allowed",
    description: "Allowed. Templates with placeholders can be submitted and reused with factual updates without new approval each time.",
    notes: "Initial template structures must still go through the OBPP association review.",
    disclaimer: null
  },
  {
    id: 27,
    phrase: "Securitised Debt Instruments (SDIs)",
    status: "allowed",
    description: "Allowed to offer and advertise. Subject to the exact same compliance rules as corporate bonds.",
    notes: "If SDIs are third-party products, Distributor Disclaimer 2 must be included.",
    disclaimer: 2
  },
  {
    id: 28,
    phrase: "Paraphrasing / modifying language of factual sources",
    status: "prohibited",
    description: "Banned. Claims based on independent research or ratings must quote the source verbatim.",
    notes: "Must clearly list the authentic source and the period it relates to. Modifying language is currently under SEBI review.",
    disclaimer: null
  },
  {
    id: 29,
    phrase: "Diversification references",
    status: "allowed",
    description: "Allowed if supported by adequate risk disclosures and without implying assured or guaranteed returns.",
    notes: "Safe to write: 'Bonds help in portfolio diversification.'",
    disclaimer: null
  },
  {
    id: 30,
    phrase: "Yield cuts through margin / spread",
    status: "grey",
    description: "Under SEBI review. Same status as Sr. No. 17.",
    notes: "Brokerage waiver additions are allowed, but margin cuts are grey.",
    disclaimer: null
  },
  {
    id: 31,
    phrase: "Pre Book-Now / Pre-applying",
    status: "prohibited",
    description: "Banned. Terminology does not exist in regulated debt public issue mechanisms.",
    notes: "Currently under discussion with SEBI, but prohibited for active creatives.",
    disclaimer: null
  },
  {
    id: 32,
    phrase: "Subscription progress / % sold in ads",
    status: "prohibited",
    description: "Banned in ad creatives as it creates inducement to buy.",
    notes: "Under discussion with SEBI regarding real-time portal indicators, but banned in copy.",
    disclaimer: null
  },
  {
    id: 33,
    phrase: "Influencers with >10 Lakh (1M) followers",
    status: "prohibited",
    description: "Banned. Celebrity or major influencer promotion/endorsements of regulated products is prohibited.",
    notes: "Currently seeking guidance on platform-by-platform follower counts, but writers must avoid sponsoring major influencers.",
    disclaimer: null
  },
  {
    id: 34,
    phrase: "Payday-linked ads (encouraging salary allocation)",
    status: "allowed",
    description: "Allowed from a generic financial literacy standpoint to encourage periodic savings.",
    notes: "Must have appropriate disclosures and cannot mention specific salary/investment amounts (Grey Area).",
    disclaimer: null
  },
  {
    id: 35,
    phrase: "Reference to issuer promoters",
    status: "allowed",
    description: "Allowed. Neutral factual references to company promoters (even celebrity promoters) in educational copy are allowed.",
    notes: "Must align with public filings and prospectus disclosures.",
    disclaimer: null
  },
  {
    id: 36,
    phrase: "Market volatility references",
    status: "allowed",
    description: "Allowed in generic educational text (e.g. 'Use bonds to cushion market volatility'). Requires Disclaimer 1.",
    notes: "Do not imply that volatility makes bonds risk-free.",
    disclaimer: 1
  },
  {
    id: 37,
    phrase: "Scheduled Cash Flows / Predictable cash flows",
    status: "allowed",
    description: "Allowed. The term 'Scheduled Cash Flows' is preferred by exchanges. Supported by risk disclosures.",
    notes: "'Predictable cash flows' is restricted/discouraged; writers should stick to 'Scheduled Cash Flows'.",
    disclaimer: 1
  },
  {
    id: 38,
    phrase: "Bonds backed by Gold Loans (or other assets)",
    status: "allowed",
    description: "Allowed, provided the exact structural details of the asset backing from the prospectus are mentioned in the disclosures.",
    notes: "Ensure factual alignment with prospectus wording.",
    disclaimer: null
  }
];


// Disclaimers data
const disclaimers = {
  1: {
    name: "Disclaimer 1: Fixed Returns & Asset Nature",
    trigger: "Fixed returns, predictable returns, passive income, volatility, scheduled cash flows",
    text: "Inventories/Bonds on this platform offer %–% p.a. fixed returns. Terms used in this advertisement describe the general nature of bonds as an asset class. For detailed calculation of YTM, please visit [www.goldenpi.com]."
  },
  2: {
    name: "Disclaimer 2: Third Party Products (FDs, SDIs, MFs)",
    trigger: "Combined advertisements mentioning FDs, MFs, or SDIs alongside bonds",
    text: "Third party products are not Exchange traded products and GoldenPi are only distributor/s of such products. All disputes with respect to the distribution activity, would not have access to Exchange investor redressal forum or Arbitration mechanism."
  },
  3: {
    name: "Disclaimer 3: PP-MLDs (Market Linked Debentures)",
    trigger: "Principal Protected MLD advertisements",
    text: "Principal Protected Market Linked Debentures do not offer fixed or assured returns. payout depends on underlying market performance."
  },
  4: {
    name: "Disclaimer 4: Flexi / Variable Tenure Bonds",
    trigger: "Variable tenure bonds, early sell advertisements",
    text: "In case client opt to sell before maturity date, the sell transaction will be executed at the rates subject to availability of buyer and prevailing price/interest rate at the time of sell. For detailed calculation of YTM please click [Link]."
  }
};


// Words to flag in real-time checker
const checkRules = [
  {
    pattern: /\b(high(est)?\s+yield|high(est)?\s+return|high(est)?\s+rated|highly\s+rated)\b/i,
    severity: "prohibited",
    phrase: "High Yield / High Returns / High Rated",
    fix: "Use the exact interest range (e.g. '9.5% p.a. yield') or exact credit rating (e.g. 'AAA Rated by CRISIL') instead of subjective adjectives.",
    notes: "Ad code clause 3(xi) bans terms like high yield, high rated, high returns and their synonyms."
  },
  {
    pattern: /\b(unit(s)?\s+left|before\s+midnight|lock\s+in|sold\s+out|lock\s+in\s+rate|lock-in)\b/i,
    severity: "prohibited",
    phrase: "Urgency / Scarcity Indicators",
    fix: "Remove urgency phrasing. Present the fixed return range neutrally without transaction pressure.",
    notes: "Exchanges view urgency words as illegal client inducements."
  },
  {
    pattern: /\b(pre-book|pre\s+book|pre-apply|pre\s+apply)\b/i,
    severity: "prohibited",
    phrase: "Pre-Book / Pre-Apply",
    fix: "Avoid this terminology entirely. Use standard subscription opening dates instead.",
    notes: "Banned as no such mechanism exists in regulated securities public issues."
  },
  {
    pattern: /\b(\d+%\s+sold|percent(age)?\s+sold|subscription\s+progress)\b/i,
    severity: "prohibited",
    phrase: "Subscription Progress Indicators",
    fix: "Remove percent sold/progress indicators from ad creatives.",
    notes: "Exchanges prohibit subscription volume tickers in external ad copy."
  },
  {
    pattern: /\b(vacation|holiday|maldives|buy\s+house|buy\s+car|pay\s+bill|recurring\s+cost|electricity\s+bill|school\s+fee)\b/i,
    severity: "prohibited",
    phrase: "Life Goal / Financial Outcome Linkage",
    fix: "Describe bonds neutrally as a tool for passive income or scheduled cash flows without linking them to specific personal spending goals.",
    notes: "Banned to prevent implying that bonds are risk-free or guaranteed resources for vital costs."
  },
  {
    pattern: /\b(fixed\s+deposit(s)?|fd(s)?|savings?\s+account(s)?|equity|equities|mutual\s+fund(s)?|mf(s)?)\b/i,
    severity: "grey",
    phrase: "Asset Class Comparison",
    fix: "If comparing characteristics, you must use a standardized, association-approved template. Ensure you include Disclaimer 2 if promoting third-party products, and do not tell users to drop FDs or equity in favor of bonds.",
    notes: "Direct comparison is banned to avoid misleading clients about fundamentally different risk profiles (capital protected bank deposits vs market debt)."
  },
  {
    pattern: /\b(predictable\s+cash\s+flow(s)?)\b/i,
    severity: "grey",
    phrase: "Predictable Cash Flows",
    fix: "Use 'Scheduled Cash Flows' instead, which is approved by the exchanges, along with standard risk disclosures.",
    notes: "Predictable returns can be used generically, but for cash flows, the exchanges explicitly mandate 'Scheduled Cash Flows'."
  },
  {
    pattern: /\b(testimonial|review|invested\s+amount|earned\s+interest|amount\s+invested)\b/i,
    severity: "grey",
    phrase: "Testimonial Money Metrics",
    fix: "Ensure testimonials only praise platform interface, ease of access, transparency, or service, and omit any figures regarding cash invested or returns earned.",
    notes: "Exchanges forbid showing client financial figures in marketing testimonials."
  }
];


// Document Elements
const searchBar = document.getElementById("searchBar");
const filterButtons = document.querySelectorAll(".filter-btn");
const vocabList = document.getElementById("vocabList");
const textarea = document.getElementById("draftText");
const checkerStatus = document.getElementById("checkerStatus");
const issuesList = document.getElementById("issuesList");
const disclaimerDeck = document.getElementById("disclaimerDeck");


let activeFilter = "all";
let searchQuery = "";


// Initialize App
function init() {
  renderVocab();
  renderDisclaimers();
  setupEventListeners();
  checkDraft(""); // Initial check
}


// Render Vocabulary Cards
function renderVocab() {
  vocabList.innerHTML = "";
 
  const filtered = guidelines.filter(item => {
    const matchesSearch = item.phrase.toLowerCase().includes(searchQuery.toLowerCase()) ||
                          item.description.toLowerCase().includes(searchQuery.toLowerCase()) ||
                          (item.notes && item.notes.toLowerCase().includes(searchQuery.toLowerCase()));
   
    const matchesFilter = activeFilter === "all" || item.status === activeFilter;
   
    return matchesSearch && matchesFilter;
  });


  if (filtered.length === 0) {
    vocabList.innerHTML = `
      <div class="empty-state">
        <svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
          <circle cx="11" cy="11" r="8"></circle>
          <line x1="21" y1="21" x2="16.65" y2="16.65"></line>
        </svg>
        <p>No guidelines found matching your search.</p>
      </div>
    `;
    return;
  }


  filtered.forEach(item => {
    const card = document.createElement("div");
    card.className = "vocab-item";
   
    let disclaimerTag = "";
    if (item.disclaimer) {
      disclaimerTag = `<span>Requires Disclaimer ${item.disclaimer}</span>`;
    }


    card.innerHTML = `
      <div class="vocab-header">
        <div class="vocab-phrase">${item.phrase}</div>
        <div class="badge ${item.status}">${item.status}</div>
      </div>
      <div class="vocab-description">${item.description}</div>
      ${item.notes ? `<div class="vocab-description" style="color: var(--text-muted); font-size: 0.8rem; margin-top: 0.25rem;"><strong>Rule Details:</strong> ${item.notes}</div>` : ""}
      <div class="vocab-meta">
        <span>Rule ID: OBPP-${item.id}</span>
        ${disclaimerTag}
      </div>
    `;
    vocabList.appendChild(card);
  });
}


// Render Disclaimers
function renderDisclaimers() {
  disclaimerDeck.innerHTML = "";
  Object.keys(disclaimers).forEach(key => {
    const disc = disclaimers[key];
    const card = document.createElement("div");
    card.className = "disclaimer-card";
    card.innerHTML = `
      <div>
        <div class="disclaimer-header">
          <div class="disclaimer-name">${disc.name}</div>
          <div class="disclaimer-trigger">Triggered by: ${disc.trigger}</div>
        </div>
        <div class="disclaimer-body" id="disclaimer-text-${key}">
          ${disc.text}
        </div>
      </div>
      <button class="copy-btn" onclick="copyDisclaimer(${key})">
        <svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="margin-right: 4px;">
          <rect x="9" y="9" width="13" height="13" rx="2" ry="2"></rect>
          <path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"></path>
        </svg>
        Copy Legal Text
      </button>
    `;
    disclaimerDeck.appendChild(card);
  });
}


// Copy Disclaimer Function
window.copyDisclaimer = function(id) {
  const textEl = document.getElementById(`disclaimer-text-${id}`);
  if (!textEl) return;
 
  const text = textEl.innerText;
  navigator.clipboard.writeText(text).then(() => {
    const btn = textEl.parentElement.nextElementSibling;
    const origText = btn.innerHTML;
    btn.innerHTML = `
      <svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="margin-right: 4px; color: var(--color-white);">
        <polyline points="20 6 9 17 4 12"></polyline>
      </svg>
      Copied!
    `;
    btn.style.background = "var(--color-white-glow)";
    btn.style.color = "var(--color-white)";
    btn.style.border = "1px solid hsla(142, 76%, 40%, 0.3)";
   
    setTimeout(() => {
      btn.innerHTML = origText;
      btn.style.background = "var(--text-primary)";
      btn.style.color = "var(--bg-main)";
      btn.style.border = "none";
    }, 2000);
  }).catch(err => {
    console.error("Clipboard copy failed:", err);
  });
};


// Setup Listeners
function setupEventListeners() {
  // Search
  searchBar.addEventListener("input", (e) => {
    searchQuery = e.target.value;
    renderVocab();
  });
 
  // Filters
  filterButtons.forEach(btn => {
    btn.addEventListener("click", () => {
      filterButtons.forEach(b => b.classList.remove("active"));
      btn.classList.add("active");
      activeFilter = btn.dataset.status;
      renderVocab();
    });
  });
 
  // Real-time Textarea Checker
  textarea.addEventListener("input", (e) => {
    checkDraft(e.target.value);
  });
}


// Real-time compliance checking engine
function checkDraft(text) {
  issuesList.innerHTML = "";
 
  if (!text.trim()) {
    checkerStatus.className = "checker-status status-clean";
    checkerStatus.innerHTML = `
      <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
        <polyline points="20 6 9 17 4 12"></polyline>
      </svg>
      Real-time compliance assistant is active. Paste your draft to check.
    `;
    return;
  }
 
  let flaggedIssues = [];
  let disclaimerTriggers = new Set();
 
  // Check against our rule expressions
  checkRules.forEach(rule => {
    if (rule.pattern.test(text)) {
      flaggedIssues.push(rule);
    }
  });
 
  // Check for disclaimers triggers
  if (/\b(fixed\s+return(s)?|predictable|passive\s+income|volatility|scheduled\s+cash)\b/i.test(text)) {
    disclaimerTriggers.add(1);
  }
  if (/\b(fixed\s+deposit(s)?|fd(s)?|mutual\s+fund(s)?|mf(s)?|sdi(s)?|securitised)\b/i.test(text)) {
    disclaimerTriggers.add(2);
  }
  if (/\b(mld(s)?|market\s+linked)\b/i.test(text)) {
    disclaimerTriggers.add(3);
  }
  if (/\b(flexi|variable|tenure|sell\s+before|maturity)\b/i.test(text)) {
    disclaimerTriggers.add(4);
  }
 
  if (flaggedIssues.length === 0) {
    checkerStatus.className = "checker-status status-clean";
    checkerStatus.innerHTML = `
      <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
        <polyline points="20 6 9 17 4 12"></polyline>
      </svg>
      No prohibited words flagged.
    `;
   
    // Suggest disclaimers if triggered
    if (disclaimerTriggers.size > 0) {
      const suggestCard = document.createElement("div");
      suggestCard.className = "issue-item";
      suggestCard.style.borderLeftColor = "var(--color-white)";
      suggestCard.innerHTML = `
        <div class="issue-title">
          <span>Disclaimer Requirement</span>
          <span class="issue-badge" style="background: var(--color-white-glow); color: var(--color-white);">disclaimer</span>
        </div>
        <div style="color: var(--text-secondary);">Your copy triggers the following disclaimers: <strong>${Array.from(disclaimerTriggers).map(id => `Disclaimer ${id}`).join(", ")}</strong>. Please copy the required legal text from the card deck below.</div>
      `;
      issuesList.appendChild(suggestCard);
    }
  } else {
    checkerStatus.className = "checker-status status-flagged";
    checkerStatus.innerHTML = `
      <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
        <circle cx="12" cy="12" r="10"></circle>
        <line x1="12" y1="8" x2="12" y2="12"></line>
        <line x1="12" y1="16" x2="12.01" y2="16"></line>
      </svg>
      Flagged ${flaggedIssues.length} compliance issue(s) in your copy.
    `;
   
    flaggedIssues.forEach(issue => {
      const itemEl = document.createElement("div");
      itemEl.className = `issue-item ${issue.severity === "grey" ? "warning" : ""}`;
      itemEl.innerHTML = `
        <div class="issue-title">
          <span>${issue.phrase}</span>
          <span class="issue-badge badge-${issue.severity}">${issue.severity}</span>
        </div>
        <div style="color: var(--text-secondary); margin-bottom: 0.25rem;">${issue.notes}</div>
        <div class="suggested-fix">👉 <strong>Fix suggestion:</strong> ${issue.fix}</div>
      `;
      issuesList.appendChild(itemEl);
    });
  }
}


// Start application
window.onload = init;




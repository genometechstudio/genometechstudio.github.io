import streamlit as st
import pandas as pd
import numpy as np

# --- PAGE CONFIGURATION (MUST BE FIRST & ONLY CALL) ---
st.set_page_config(
    page_title="Tier 5 Live Showcase | Microbiome 16S rRNA Profiling — GenomeTech Studio",
    page_icon="🦠",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown(
    """
    <style>
        [data-testid="stSidebar"],
        [data-testid="stSidebarNav"],
        [data-testid="collapsedControl"],
        [data-testid="stSidebarCollapsedControl"] {
            display: none !important;
        }
        .stApp {
            background: radial-gradient(circle at 50% 25%, #3b2308 0%, #141224 55%, #020617 100%);
            color: #f8fafc;
            font-family: "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
        }
        @keyframes floatCenterTier5 {
            0% { transform: translate(-50%, -50%) translateY(0px) scale(1); opacity: 0.08; }
            50% { transform: translate(-50%, -50%) translateY(-18px) scale(1.05); opacity: 0.14; }
            100% { transform: translate(-50%, -50%) translateY(0px) scale(1); opacity: 0.08; }
        }
        .center-tier5-logo {
            position: fixed; top: 52%; left: 50%; font-size: 13rem;
            pointer-events: none; z-index: 0; user-select: none;
            filter: drop-shadow(0 0 40px rgba(245, 158, 11, 0.45));
            animation: floatCenterTier5 10s ease-in-out infinite;
        }
        .t5-card {
            background: rgba(15, 23, 42, 0.86);
            backdrop-filter: blur(14px);
            border: 1px solid rgba(245, 158, 11, 0.35);
            padding: 1.35rem 1.55rem; border-radius: 16px;
            box-shadow: 0 14px 34px rgba(0, 0, 0, 0.45);
            margin-bottom: 1.1rem; position: relative; z-index: 1;
        }
        .t5-kpi {
            background: linear-gradient(135deg, rgba(48, 28, 8, 0.85), rgba(245, 158, 11, 0.16));
            border: 1px solid rgba(251, 191, 36, 0.42);
            padding: 1.1rem; border-radius: 14px; text-align: center;
            position: relative; z-index: 1;
        }
        .cohort-box {
            background: rgba(2, 6, 23, 0.82);
            border: 1px solid rgba(245, 158, 11, 0.30);
            border-radius: 14px; padding: 1rem 1.15rem;
            height: 100%; position: relative; z-index: 1;
        }
        .cohort-box-best {
            background: linear-gradient(160deg, rgba(120, 53, 15, 0.55), rgba(2, 6, 23, 0.92));
            border: 1.5px solid #fbbf24;
            border-radius: 14px; padding: 1rem 1.15rem;
            box-shadow: 0 0 24px rgba(245, 158, 11, 0.22);
            height: 100%; position: relative; z-index: 1;
        }
        .nav-btn-back {
            display: inline-flex; align-items: center; justify-content: center; gap: 6px;
            background: rgba(245, 158, 11, 0.14); color: #fcd34d !important;
            border: 1px solid rgba(245, 158, 11, 0.5); padding: 8px 16px;
            border-radius: 999px; font-size: 0.84rem; font-weight: 800;
            text-decoration: none !important; transition: all 0.2s ease;
        }
        .nav-btn-back:hover { background: #f59e0b; color: #020617 !important; }
        .nav-btn-order {
            display: inline-flex; align-items: center; justify-content: center; gap: 6px;
            background: linear-gradient(90deg, #f59e0b, #10b981); color: #020617 !important;
            padding: 8px 18px; border-radius: 999px; font-size: 0.84rem; font-weight: 900;
            text-decoration: none !important; box-shadow: 0 6px 20px rgba(245, 158, 11, 0.35);
        }
        .cohort-cta {
            display: block; text-align: center; margin-top: 10px;
            background: rgba(245, 158, 11, 0.16); color: #fcd34d !important;
            border: 1px solid rgba(245, 158, 11, 0.45); padding: 7px 12px;
            border-radius: 8px; font-size: 0.8rem; font-weight: 800;
            text-decoration: none !important;
        }
        .cohort-cta:hover { background: #f59e0b; color: #020617 !important; }
        .ecosystem-pill {
            display: inline-block; background: rgba(15, 23, 42, 0.9);
            border: 1px solid rgba(148, 163, 184, 0.28); color: #cbd5e1 !important;
            padding: 6px 13px; border-radius: 999px; font-size: 0.78rem; font-weight: 700;
            text-decoration: none !important; margin: 3px;
        }
        .ecosystem-pill:hover { border-color: #34d399; color: #ffffff !important; }
        div.stDownloadButton > button {
            background: linear-gradient(90deg, #d97706, #f59e0b) !important;
            color: #020617 !important; font-weight: 800 !important;
            border: none !important; border-radius: 10px !important;
        }
        .gts-brand { text-decoration: none; display: flex; align-items: center; gap: 8px; }
        @media (max-width: 768px) {
            .center-tier5-logo { font-size: 7rem !important; }
            .t5-card { padding: 1rem !important; }
            .t5-title { font-size: 1.4rem !important; line-height: 1.2 !important; }
            .cohort-box, .cohort-box-best { margin-bottom: 0.75rem !important; }
            .nav-btn-back, .nav-btn-order { font-size: 0.78rem !important; padding: 7px 12px !important; }
        }
    </style>
    <div class="center-tier5-logo">🦠</div>
    """,
    unsafe_allow_html=True
)

# --- LIVE LINKS ---
MAIN_WEBSITE_URL = "https://genometechstudio.github.io"
CHECKOUT_BASE = "https://genometech-checkout.streamlit.app/?tier=5"
BUILDER_URL = "https://genometechstudio.github.io/builder.html"

# --- DUAL CURRENCY SYNC ---
if "currency" not in st.session_state:
    url_curr = str(st.query_params.get("currency", "USD")).strip().upper()
    st.session_state.currency = "INR" if url_curr == "INR" else "USD"

is_inr = (st.session_state.get("currency", "USD") == "INR")
curr_code = "INR" if is_inr else "USD"

# Winter Launch Sample-Tiered Prices (100% synced with index.html, builder.html & app_checkout.py)
p1_sale, p1_reg = ("₹1,349", "₹1,499") if is_inr else ("$49", "$55")
p3_sale, p3_reg = ("₹3,699", "₹3,949") if is_inr else ("$135", "$145")
p6_sale, p6_reg = ("₹6,499", "₹6,899") if is_inr else ("$229", "$249")
p_extra = "+₹850 / sample" if is_inr else "+$30 / sample"

# À La Carte Module Prices (synced with app_checkout.py)
m1_price = "₹2,499" if is_inr else "$85"
m2_price = "₹2,199" if is_inr else "$75"
m3_price = "₹2,199" if is_inr else "$75"
m4_price = "₹1,699" if is_inr else "$60"
mod_extra_rate = "+₹250 / extra sample / module" if is_inr else "+$8 / extra sample / module"

@st.cache_data
def get_tier5_demo_data():
    taxa = [
        {"OTU_ID": "ASV_001", "Phylum": "Firmicutes", "Family": "Lactobacillaceae", "Genus": "Lactobacillus", "Control_Abundance_pct": 24.5, "Dysbiosis_Abundance_pct": 6.2, "Significance_p": 0.00012},
        {"OTU_ID": "ASV_002", "Phylum": "Bacteroidetes", "Family": "Bacteroidaceae", "Genus": "Bacteroides", "Control_Abundance_pct": 38.2, "Dysbiosis_Abundance_pct": 18.5, "Significance_p": 0.00140},
        {"OTU_ID": "ASV_003", "Phylum": "Firmicutes", "Family": "Ruminococcaceae", "Genus": "Faecalibacterium", "Control_Abundance_pct": 19.8, "Dysbiosis_Abundance_pct": 4.1, "Significance_p": 0.00005},
        {"OTU_ID": "ASV_004", "Phylum": "Proteobacteria", "Family": "Enterobacteriaceae", "Genus": "Escherichia-Shigella", "Control_Abundance_pct": 2.1, "Dysbiosis_Abundance_pct": 28.4, "Significance_p": 0.00001},
        {"OTU_ID": "ASV_005", "Phylum": "Actinobacteria", "Family": "Bifidobacteriaceae", "Genus": "Bifidobacterium", "Control_Abundance_pct": 9.4, "Dysbiosis_Abundance_pct": 3.0, "Significance_p": 0.00820},
        {"OTU_ID": "ASV_006", "Phylum": "Verrucomicrobia", "Family": "Akkermansiaceae", "Genus": "Akkermansia", "Control_Abundance_pct": 4.5, "Dysbiosis_Abundance_pct": 1.2, "Significance_p": 0.01500},
        {"OTU_ID": "ASV_007", "Phylum": "Proteobacteria", "Family": "Desulfovibrionaceae", "Genus": "Desulfovibrio", "Control_Abundance_pct": 1.2, "Dysbiosis_Abundance_pct": 14.6, "Significance_p": 0.00045},
        {"OTU_ID": "ASV_008", "Phylum": "Firmicutes", "Family": "Streptococcaceae", "Genus": "Streptococcus", "Control_Abundance_pct": 0.3, "Dysbiosis_Abundance_pct": 15.8, "Significance_p": 0.00008},
        {"OTU_ID": "ASV_009", "Phylum": "Bacteroidetes", "Family": "Prevotellaceae", "Genus": "Prevotella", "Control_Abundance_pct": 0.0, "Dysbiosis_Abundance_pct": 8.3, "Significance_p": 0.00210},
    ]
    return pd.DataFrame(taxa)

df_taxa = get_tier5_demo_data()

# --- TOP HEADER BAR ---
top_left, top_right = st.columns([3.1, 1.9])
with top_left:
    st.markdown(
        f'<div style="display:flex; flex-wrap:wrap; align-items:center; gap:12px; margin-bottom: 0.8rem;">'
        f'<a href="{MAIN_WEBSITE_URL}" class="gts-brand">'
        f'<svg style="width: 52px; height: 52px; color: #34d399;" fill="none" stroke="currentColor" viewBox="0 0 24 24">'
        f'<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19.428 15.428a2 2 0 00-1.022-.547l-2.387-.477a6 6 0 00-3.86.517l-.318.158a6 6 0 01-3.86.517L6.05 15.21a2 2 0 00-1.806.547M8 4h8l-1 1v5.172a2 2 0 00.586 1.414l5 5c1.26 1.26.367 3.414-1.415 3.414H4.828c-1.782 0-2.674-2.154-1.414-3.414l5-5A2 2 0 009 10.172V5L8 4z"></path>'
        f'</svg>'
        f'</a>'
        f'<div>'
        f'<div style="font-size:0.75rem; text-transform:uppercase; letter-spacing:0.14em; color:#fbbf24; font-weight:800;">❄️ Winter Launch Live Demo • Tier 5 Amplicon • 2–3 Working Days</div>'
        f'<div class="t5-title" style="font-size:1.95rem; font-weight:900; color:#ffffff; letter-spacing:-0.02em;">Microbiome <span style="color:#fbbf24;">(16S rRNA)</span></div>'
        f'</div>'
        f'</div>',
        unsafe_allow_html=True
    )
with top_right:
    curr_choice = st.radio(
        "Currency",
        options=["USD", "INR"],
        index=1 if is_inr else 0,
        format_func=lambda x: "🌐 Global ($ USD)" if x == "USD" else "🇮🇳 India (₹ INR)",
        horizontal=True,
        label_visibility="collapsed",
        key="t5_header_curr"
    )
    if curr_choice != st.session_state.currency:
        st.session_state.currency = curr_choice
        st.query_params["currency"] = curr_choice
        st.rerun()

    st.markdown(
        f'<div style="display:flex; justify-content:flex-end; align-items:center; gap:8px; padding-top:4px; flex-wrap:wrap;">'
        f'<a href="{MAIN_WEBSITE_URL}" target="_blank" rel="noopener noreferrer" class="nav-btn-back">← Website</a>'
        f'<a href="{CHECKOUT_BASE}&samples=6&currency={curr_code}" target="_blank" rel="noopener noreferrer" class="nav-btn-order">Free Spot-QC / Order Tier 5 ({p1_sale}–{p6_sale}) ➔</a>'
        f'</div>',
        unsafe_allow_html=True
    )

st.markdown("<hr style='border-color: rgba(245, 158, 11, 0.28); margin: 0.65rem 0 1rem 0;'>", unsafe_allow_html=True)

# --- WINTER LAUNCH SAMPLE-TIERED PRICING & PAYMENT STRIP ---
st.markdown(
    f'<div class="t5-card" style="background:linear-gradient(90deg, rgba(120,53,15,0.45), rgba(15,23,42,0.92)); padding:1.1rem 1.4rem;">'
    f'<div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; margin-bottom:10px;">'
    f'<span style="font-size:0.86rem; font-weight:900; color:#fcd34d; text-transform:uppercase; letter-spacing:0.08em;">❄️ Tier 5 Winter Launch Pricing (Dec 25 – Jan 15) &bull; Extra Sample: {p_extra}</span>'
    f'<span style="font-size:0.78rem; color:#a7f3d0; font-weight:700;">✓ Free Spot-QC (&le;2 Samples) Before Payment &bull; ✓ 2–3 Working Days &bull; ✓ 1 Free Revision (7 Days)</span>'
    f'</div>'
    f'<div style="font-size:0.78rem; color:#94a3b8;">'
    f'<b style="color:#e2e8f0;">Payment Options:</b> '
    + (
        '🇮🇳 <b>0%-Fee Direct UPI QR / Institutional NEFT</b> (Proforma Invoice available) or Razorpay Card/UPI • <b>30% advance only after Free Spot-QC (&le;2 Samples)</b>, 70% upon completion.'
        if is_inr else
        '🌐 <b>International Cards (Visa / Mastercard / Amex via Razorpay)</b> with auto-currency conversion or Direct Institutional Invoice • <b>30% advance only after Free Spot-QC (&le;2 Samples)</b>, 70% upon completion.'
    )
    + f' &nbsp;|&nbsp; <b style="color:#cbd5e1;">Scope Note:</b> 1-sample tier covers QC &amp; taxonomic profile only; statistical group comparisons require 3+ samples.'
    f'</div>'
    f'</div>',
    unsafe_allow_html=True
)

c1, c3, c6 = st.columns(3)
with c1:
    st.markdown(
        f'<div class="cohort-box">'
        f'<div style="font-size:0.74rem; font-weight:800; color:#fcd34d; text-transform:uppercase;">1 Sample &bull; Pilot</div>'
        f'<div style="font-size:1.55rem; font-weight:900; color:#ffffff; margin:2px 0;">{p1_sale} <span style="font-size:0.85rem; color:#64748b; text-decoration:line-through; font-weight:600;">{p1_reg}</span></div>'
        f'<div style="font-size:0.78rem; color:#94a3b8;"><b style="color:#fcd34d;">Services:</b> QIIME2/DADA2 denoising, chimera removal & SILVA taxonomic profiling<br><span style="display:block; margin-top:4px; color:#a7f3d0;"><b style="color:#34d399;">Files:</b> DADA2 QC .qza/.html, ASV table, SILVA taxonomy .csv/.xlsx, abundance .svg, Methods & QC Verdict</span></div>'
        f'<a href="{CHECKOUT_BASE}&samples=1&currency={curr_code}" target="_blank" rel="noopener noreferrer" class="cohort-cta">Start 1-Sample Pilot ➔</a>'
        f'</div>',
        unsafe_allow_html=True
    )
with c3:
    st.markdown(
        f'<div class="cohort-box">'
        f'<div style="font-size:0.74rem; font-weight:800; color:#fcd34d; text-transform:uppercase;">3 Samples &bull; Small Group</div>'
        f'<div style="font-size:1.55rem; font-weight:900; color:#ffffff; margin:2px 0;">{p3_sale} <span style="font-size:0.85rem; color:#64748b; text-decoration:line-through; font-weight:600;">{p3_reg}</span></div>'
        f'<div style="font-size:0.78rem; color:#94a3b8;"><b style="color:#fcd34d;">Services:</b> Denoising, SILVA taxonomy, Alpha diversity & group abundance profiling<br><span style="display:block; margin-top:4px; color:#a7f3d0;"><b style="color:#34d399;">Files:</b> All 1-sample files + diversity .qza, Alpha diversity & stacked bar .svg plots, Interpretation & Methods</span></div>'
        f'<a href="{CHECKOUT_BASE}&samples=3&currency={curr_code}" target="_blank" rel="noopener noreferrer" class="cohort-cta">Start 3-Sample Cohort ➔</a>'
        f'</div>',
        unsafe_allow_html=True
    )
with c6:
    st.markdown(
        f'<div class="cohort-box-best">'
        f'<div style="font-size:0.74rem; font-weight:800; color:#34d399; text-transform:uppercase;">6 Samples &bull; Best Value (3v3)</div>'
        f'<div style="font-size:1.55rem; font-weight:900; color:#ffffff; margin:2px 0;">{p6_sale} <span style="font-size:0.85rem; color:#64748b; text-decoration:line-through; font-weight:600;">{p6_reg}</span></div>'
        f'<div style="font-size:0.78rem; color:#cbd5e1;"><b style="color:#fcd34d;">Services:</b> Full 3v3 diversity, Bray-Curtis/UniFrac PCoA, PERMANOVA & differential taxa<br><span style="display:block; margin-top:4px; color:#a7f3d0;"><b style="color:#34d399;">Files:</b> All 3-sample files + phyloseq .rds/.biom, PERMANOVA & FDR .xlsx, 300-DPI .svg suite, Full Interpretation & Methods</span></div>'
        f'<a href="{CHECKOUT_BASE}&samples=6&currency={curr_code}" target="_blank" rel="noopener noreferrer" class="cohort-cta" style="background:#f59e0b; color:#020617 !important;">Start 6-Sample Study ➔</a>'
        f'</div>',
        unsafe_allow_html=True
    )

st.write("")

# --- INCLUDED FREE DELIVERABLES ---
st.markdown(
    '<div class="t5-card">'
    '<div style="font-size:1.05rem; font-weight:800; color:#fcd34d; margin-bottom:8px;">🔬 Included Free With Every Tier 5 Delivery (Live Demo: Gut Microbiome Dysbiosis Cohort)</div>'
    '<div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(210px, 1fr)); gap:10px; font-size:0.82rem;">'
    '<div style="background:rgba(2,6,23,0.7); border:1px solid rgba(245,158,11,0.3); padding:10px 12px; border-radius:10px;"><b style="color:#fcd34d;">📝 Biological Interpretation:</b><br><span style="color:#cbd5e1;">Plain-English F/B ratio shift, diversity p-values &amp; key taxon takeaways</span></div>'
    '<div style="background:rgba(2,6,23,0.7); border:1px solid rgba(16,185,129,0.28); padding:10px 12px; border-radius:10px;"><b style="color:#6ee7b7;">📄 Manuscript Methods:</b><br><span style="color:#cbd5e1;">Ready-to-paste QIIME2 v2024.2, DADA2, SILVA v138.1 &amp; PERMANOVA methods</span></div>'
    '<div style="background:rgba(2,6,23,0.7); border:1px solid rgba(245,158,11,0.3); padding:10px 12px; border-radius:10px;"><b style="color:#fcd34d;">📂 Raw Objects + .SVG:</b><br><span style="color:#cbd5e1;"><code>phyloseq.rds</code> / <code>.biom</code> / <code>.qza</code> artifacts, Excel tables &amp; 300-DPI <code>.svg</code> charts</span></div>'
    '<div style="background:rgba(2,6,23,0.7); border:1px solid rgba(16,185,129,0.28); padding:10px 12px; border-radius:10px;"><b style="color:#6ee7b7;">🔒 NDA &amp; Zero Retention:</b><br><span style="color:#cbd5e1;">Default NDA, encrypted private Drive transfer, raw .fastq purged within 24h &amp; objects wiped after 7-day revision</span></div>'
    '</div>'
    '</div>',
    unsafe_allow_html=True
)

# --- OPTION B: À LA CARTE MODULE SAMPLE CAP STRIP ---
st.markdown(
    f'<div class="t5-card" style="padding:0.85rem 1.25rem; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px; background:rgba(2,6,23,0.72);">'
    f'<div style="font-size:0.82rem; color:#e2e8f0;"><b style="color:#fcd34d;">🧩 Need Only 1 or 2 Individual Modules? (Option B À La Carte)</b> &nbsp;&bull;&nbsp; Base module prices below cover <b>Up to 6 samples</b> &nbsp;&bull;&nbsp; Extra samples: <b style="color:#34d399;">{mod_extra_rate}</b></div>'
    f'<a href="{CHECKOUT_BASE}&mode=modules&currency={curr_code}" target="_blank" rel="noopener noreferrer" class="nav-btn-back" style="padding:6px 14px; font-size:0.78rem;">Pick Individual Modules ➔</a>'
    f'</div>',
    unsafe_allow_html=True
)

# --- KPI STRIP ---
k1, k2, k3, k4 = st.columns(4)
with k1:
    st.markdown(f'<div class="t5-kpi"><div style="font-size:0.74rem; text-transform:uppercase; color:#93c5fd; font-weight:700;">Denoised Reads</div><div style="font-size:1.9rem; font-weight:900; color:#ffffff; margin:4px 0;">97.4%</div><div style="font-size:0.76rem; color:#fcd34d;">Module 1 • QIIME2/DADA2 ({m1_price} • ≤6s)</div></div>', unsafe_allow_html=True)
with k2:
    st.markdown(f'<div class="t5-kpi"><div style="font-size:0.74rem; text-transform:uppercase; color:#93c5fd; font-weight:700;">Classified Genera</div><div style="font-size:1.9rem; font-weight:900; color:#ffffff; margin:4px 0;">340+</div><div style="font-size:0.76rem; color:#fcd34d;">Module 2 • SILVA Taxonomy ({m2_price} • ≤6s)</div></div>', unsafe_allow_html=True)
with k3:
    st.markdown(f'<div class="t5-kpi"><div style="font-size:0.74rem; text-transform:uppercase; color:#93c5fd; font-weight:700;">Alpha Diversity</div><div style="font-size:1.9rem; font-weight:900; color:#34d399; margin:4px 0;">p &lt; 0.01</div><div style="font-size:0.76rem; color:#fcd34d;">Module 3 • Diversity ({m3_price} • ≤6s)</div></div>', unsafe_allow_html=True)
with k4:
    st.markdown(f'<div class="t5-kpi"><div style="font-size:0.74rem; text-transform:uppercase; color:#93c5fd; font-weight:700;">Dysbiosis Shift</div><div style="font-size:1.9rem; font-weight:900; color:#fbbf24; margin:4px 0;">4.8x</div><div style="font-size:0.76rem; color:#fcd34d;">Module 4 • .SVG Charts ({m4_price} • ≤6s)</div></div>', unsafe_allow_html=True)

st.write("")

# --- 5-TAB INTERACTIVE DELIVERABLE SHOWCASE ---
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    f"📋 Module 2: Taxonomic Table ({m2_price})",
    f"🧼 Module 1: QIIME2 / DADA2 ({m1_price})",
    f"🧬 Module 3: Alpha/Beta Diversity ({m3_price})",
    f"📊 Module 4: Abundance Charts ({m4_price})",
    "📝 Free Biological Interpretation Preview"
])

with tab1:
    st.markdown('<div class="t5-card"><div style="font-size:1.1rem; font-weight:800; color:#fcd34d; margin-bottom:4px;">📋 Taxonomic Classification &amp; Relative Abundance Table</div><div style="font-size:0.85rem; color:#cbd5e1;">Filter phyla and statistical significance live — delivered with <code>phyloseq</code>/<code>BIOM</code> objects and Excel tables.</div></div>', unsafe_allow_html=True)
    fcol1, fcol2 = st.columns(2)
    with fcol1:
        selected_phyla = st.multiselect("Filter by Phylum:", df_taxa["Phylum"].unique().tolist(), default=df_taxa["Phylum"].unique().tolist())
    with fcol2:
        max_p = st.slider("Maximum p-value (Significance threshold):", 0.00001, 0.02, 0.01, 0.001)

    filtered_taxa = df_taxa[(df_taxa["Phylum"].isin(selected_phyla)) & (df_taxa["Significance_p"] <= max_p)]
    st.dataframe(filtered_taxa, use_container_width=True, hide_index=True)

    dl_col, info_col = st.columns([1.2, 2.8])
    with dl_col:
        st.download_button("📥 Download Sample Taxonomic CSV", filtered_taxa.to_csv(index=False).encode("utf-8"), "GenomeTech_Tier5_Taxonomic_Classification.csv", "text/csv", use_container_width=True)
    with info_col:
        st.caption("💡 Naive Bayes classifier trained against SILVA v138.1 / Greengenes2 with Mann-Whitney FDR statistics.")

with tab2:
    c_left, c_right = st.columns([1.1, 1.4], gap="large")
    with c_left:
        st.markdown(
            f'<div class="t5-card">'
            f'<div style="font-size:1.1rem; font-weight:800; color:#fcd34d; margin-bottom:6px;">🧼 Module 1: QIIME2 &amp; DADA2 Denoising ({m1_price} • ≤6s)</div>'
            f'<div style="font-size:0.88rem; color:#e2e8f0; line-height:1.6;">'
            f'• <b>Raw Reads Processed:</b> 1,240,000 paired-end amplicon reads<br>'
            f'• <b>Non-Chimeric ASVs Retained:</b> 1,207,500 reads (97.4%)<br>'
            f'• <b>Truncation Parameters:</b> Forward 240 bp, Reverse 200 bp<br>'
            f'• <b>Deliverables:</b> QIIME2 <code>.qza</code> feature table, representative sequences &amp; denoising QC'
            f'</div></div>',
            unsafe_allow_html=True
        )
    with c_right:
        st.markdown("##### 📈 DADA2 Quality Filtering & Retention per Sample Group")
        q2_df = pd.DataFrame({"Retained Denoised Reads": [310000, 295000, 302000, 300500], "Filtered Chimera / Low-Q": [8500, 9200, 7800, 8100]}, index=["Sample Group A", "Sample Group B", "Sample Group C", "Sample Group D"])
        st.bar_chart(q2_df, color=["#f59e0b", "#64748b"])

with tab3:
    u_left, u_right = st.columns([1.1, 1.4], gap="large")
    with u_left:
        st.markdown(
            f'<div class="t5-card">'
            f'<div style="font-size:1.1rem; font-weight:800; color:#fcd34d; margin-bottom:6px;">🧬 Module 3: Alpha &amp; Beta Diversity ({m3_price} • ≤6s)</div>'
            f'<div style="font-size:0.88rem; color:#e2e8f0; line-height:1.6;">'
            f'• <b>Alpha Metrics:</b> Shannon Index &amp; Chao1 richness (p &lt; 0.01 drop in dysbiosis)<br>'
            f'• <b>Beta Metrics:</b> Bray-Curtis &amp; UniFrac PCoA with PERMANOVA (999 permutations)<br>'
            f'• <b>Deliverables:</b> Diversity <code>.qza</code> vectors + unbranded 300-DPI PCoA <code>.svg</code>'
            f'</div></div>',
            unsafe_allow_html=True
        )
    with u_right:
        st.markdown("##### 🔬 Alpha Diversity (Shannon Index) Comparison")
        div_df = pd.DataFrame({"Shannon Index (Richness & Evenness)": [6.4, 6.2, 6.5, 3.8, 4.1, 3.6]}, index=["Control_1", "Control_2", "Control_3", "Dysbiosis_1", "Dysbiosis_2", "Dysbiosis_3"])
        st.bar_chart(div_df, color="#fbbf24")

with tab4:
    m_left, m_right = st.columns([1.1, 1.4], gap="large")
    with m_left:
        st.markdown(
            f'<div class="t5-card">'
            f'<div style="font-size:1.1rem; font-weight:800; color:#fcd34d; margin-bottom:6px;">📊 Module 4: Publication Abundance Charts ({m4_price} • ≤6s)</div>'
            f'<div style="font-size:0.88rem; color:#e2e8f0; line-height:1.6;">'
            f'• <b>Plot Types:</b> Phylum/Genus stacked bars, F/B ratio &amp; differential boxplots<br>'
            f'• <b>Key Shift:</b> Firmicutes depletion paired with Proteobacteria bloom in dysbiosis<br>'
            f'• <b>Deliverables:</b> Colorblind-safe, unbranded 300-DPI <code>.svg</code> &amp; <code>.pdf</code> figures'
            f'</div></div>',
            unsafe_allow_html=True
        )
    with m_right:
        st.markdown("##### 📉 Phylum-Level Relative Abundance (%) Across Cohorts")
        abund_df = pd.DataFrame({
            "Firmicutes": [62.5, 24.5],
            "Bacteroidetes": [31.2, 32.1],
            "Proteobacteria": [3.4, 38.6],
            "Others / Actinobacteria": [2.9, 4.8]
        }, index=["Healthy Control Cohort", "Gut Dysbiosis Cohort"])
        st.bar_chart(abund_df, color=["#f59e0b", "#22d3ee", "#ef4444", "#10b981"])

with tab5:
    st.markdown(
        '<div class="t5-card" style="border-color:#10b981;">'
        '<div style="font-size:1.1rem; font-weight:800; color:#34d399; margin-bottom:8px;">📝 Sample Biological &amp; Statistical Interpretation Summary (Included Free)</div>'
        '<div style="font-size:0.88rem; color:#e2e8f0; line-height:1.65;">'
        '<b>1. Denoising QC Verdict (PASS):</b> 97.4% non-chimeric ASV retention confirms clean V3–V4 amplification with uniform sequencing depth across both arms.<br><br>'
        '<b>2. Microbial Dysbiosis Signature:</b> Dysbiosis replicates show a statistically significant drop in Shannon diversity (mean 3.83 vs. 6.37, Kruskal-Wallis <i>p</i> &lt; 0.01), marked depletion of butyrate-producing <code>Faecalibacterium</code> (19.8% &rarr; 4.1%) and <code>Lactobacillus</code> (24.5% &rarr; 6.2%), and an 11-fold Proteobacteria expansion led by <code>Escherichia-Shigella</code> (28.4%).<br><br>'
        '<b>3. Ready for Manuscript:</b> Includes <code>phyloseq.rds</code>, BIOM table, exact QIIME2/SILVA Methods paragraph, and unbranded 300-DPI <code>.SVG</code> figures.'
        '</div></div>',
        unsafe_allow_html=True
    )

# --- ECOSYSTEM FOOTER BAR ---
st.markdown(
    f'<div class="t5-card" style="text-align:center; padding:1rem 1.2rem; border-color:rgba(148,163,184,0.25);">'
    f'<div style="font-size:0.75rem; text-transform:uppercase; letter-spacing:0.12em; color:#94a3b8; font-weight:800; margin-bottom:8px;">Explore All GenomeTech Studio Live Services</div>'
    f'<a href="https://genometech-tier1.streamlit.app/?currency={curr_code}" target="_blank" class="ecosystem-pill">🛡️ Tier 1: Variant Calling</a>'
    f'<a href="https://genometech-tier2.streamlit.app/?currency={curr_code}" target="_blank" class="ecosystem-pill">🧬 Tier 2: Bulk RNA-Seq</a>'
    f'<a href="https://genometech-tier4.streamlit.app/?currency={curr_code}" target="_blank" class="ecosystem-pill">🔬 Tier 4: Single-Cell RNA-Seq</a>'
    f'<a href="{MAIN_WEBSITE_URL}/#crispr-engine" target="_blank" class="ecosystem-pill">✂️ Multiplex PCR &amp; CRISPR Engine</a>'
    f'<a href="https://microtool-omics.streamlit.app/?tool=free1&currency={curr_code}" target="_blank" class="ecosystem-pill">🆓 Free Matrix &amp; Figure Tools</a>'
    f'<a href="https://microtool-omics.streamlit.app/?currency={curr_code}" target="_blank" class="ecosystem-pill">⚡ OmicsExpress (8 Live Demos)</a>'
    f'<a href="{BUILDER_URL}?currency={curr_code}" target="_blank" class="ecosystem-pill">🧮 Interactive Quote Builder</a>'
    f'</div>',
    unsafe_allow_html=True
)

import streamlit as st
import pandas as pd
import numpy as np

# --- PAGE CONFIGURATION (MUST BE FIRST & ONLY CALL) ---
st.set_page_config(
    page_title="Tier 4 Live Showcase | Single-Cell RNA-Seq (scRNA-Seq) — GenomeTech Studio",
    page_icon="🔬",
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
            background: radial-gradient(circle at 50% 25%, #06382b 0%, #051926 55%, #020617 100%);
            color: #f8fafc;
            font-family: "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
        }
        @keyframes floatCenterTier4 {
            0% { transform: translate(-50%, -50%) translateY(0px) scale(1); opacity: 0.08; }
            50% { transform: translate(-50%, -50%) translateY(-18px) scale(1.05); opacity: 0.14; }
            100% { transform: translate(-50%, -50%) translateY(0px) scale(1); opacity: 0.08; }
        }
        .center-tier4-logo {
            position: fixed; top: 52%; left: 50%; font-size: 13rem;
            pointer-events: none; z-index: 0; user-select: none;
            filter: drop-shadow(0 0 40px rgba(16, 185, 129, 0.45));
            animation: floatCenterTier4 10s ease-in-out infinite;
        }
        .t4-card {
            background: rgba(15, 23, 42, 0.86);
            backdrop-filter: blur(14px);
            border: 1px solid rgba(16, 185, 129, 0.35);
            padding: 1.35rem 1.55rem; border-radius: 16px;
            box-shadow: 0 14px 34px rgba(0, 0, 0, 0.45);
            margin-bottom: 1.1rem; position: relative; z-index: 1;
        }
        .t4-kpi {
            background: linear-gradient(135deg, rgba(6, 46, 36, 0.9), rgba(16, 185, 129, 0.18));
            border: 1px solid rgba(52, 211, 153, 0.42);
            padding: 1.1rem; border-radius: 14px; text-align: center;
            position: relative; z-index: 1;
        }
        .cohort-box {
            background: rgba(2, 6, 23, 0.82);
            border: 1px solid rgba(16, 185, 129, 0.30);
            border-radius: 14px; padding: 1rem 1.15rem;
            height: 100%; position: relative; z-index: 1;
        }
        .cohort-box-best {
            background: linear-gradient(160deg, rgba(6, 78, 59, 0.65), rgba(2, 6, 23, 0.92));
            border: 1.5px solid #34d399;
            border-radius: 14px; padding: 1rem 1.15rem;
            box-shadow: 0 0 24px rgba(16, 185, 129, 0.22);
            height: 100%; position: relative; z-index: 1;
        }
        .nav-btn-back {
            display: inline-flex; align-items: center; justify-content: center; gap: 6px;
            background: rgba(16, 185, 129, 0.14); color: #6ee7b7 !important;
            border: 1px solid rgba(16, 185, 129, 0.5); padding: 8px 16px;
            border-radius: 999px; font-size: 0.84rem; font-weight: 800;
            text-decoration: none !important; transition: all 0.2s ease;
        }
        .nav-btn-back:hover { background: #10b981; color: #020617 !important; }
        .nav-btn-order {
            display: inline-flex; align-items: center; justify-content: center; gap: 6px;
            background: linear-gradient(90deg, #10b981, #22d3ee); color: #020617 !important;
            padding: 8px 18px; border-radius: 999px; font-size: 0.84rem; font-weight: 900;
            text-decoration: none !important; box-shadow: 0 6px 20px rgba(16, 185, 129, 0.35);
        }
        .cohort-cta {
            display: block; text-align: center; margin-top: 10px;
            background: rgba(16, 185, 129, 0.16); color: #6ee7b7 !important;
            border: 1px solid rgba(16, 185, 129, 0.45); padding: 7px 12px;
            border-radius: 8px; font-size: 0.8rem; font-weight: 800;
            text-decoration: none !important;
        }
        .cohort-cta:hover { background: #10b981; color: #020617 !important; }
        .ecosystem-pill {
            display: inline-block; background: rgba(15, 23, 42, 0.9);
            border: 1px solid rgba(148, 163, 184, 0.28); color: #cbd5e1 !important;
            padding: 6px 13px; border-radius: 999px; font-size: 0.78rem; font-weight: 700;
            text-decoration: none !important; margin: 3px;
        }
        .ecosystem-pill:hover { border-color: #34d399; color: #ffffff !important; }
        div.stDownloadButton > button {
            background: linear-gradient(90deg, #059669, #10b981) !important;
            color: #020617 !important; font-weight: 800 !important;
            border: none !important; border-radius: 10px !important;
        }
        .gts-brand { text-decoration: none; display: flex; align-items: center; gap: 8px; }
        @media (max-width: 768px) {
            .center-tier4-logo { font-size: 7rem !important; }
            .t4-card { padding: 1rem !important; }
            .t4-title { font-size: 1.4rem !important; line-height: 1.2 !important; }
            .cohort-box, .cohort-box-best { margin-bottom: 0.75rem !important; }
            .nav-btn-back, .nav-btn-order { font-size: 0.78rem !important; padding: 7px 12px !important; }
        }
    </style>
    <div class="center-tier4-logo">🔬</div>
    """,
    unsafe_allow_html=True
)

# --- LIVE LINKS ---
MAIN_WEBSITE_URL = "https://genometechstudio.github.io"
CHECKOUT_BASE = "https://genometech-checkout.streamlit.app/?tier=4"
BUILDER_URL = "https://genometechstudio.github.io/builder.html"

# --- DUAL CURRENCY SYNC ---
if "currency" not in st.session_state:
    url_curr = str(st.query_params.get("currency", "USD")).strip().upper()
    st.session_state.currency = "INR" if url_curr == "INR" else "USD"

is_inr = (st.session_state.get("currency", "USD") == "INR")
curr_code = "INR" if is_inr else "USD"

# Winter Launch Sample-Tiered Prices (100% synced with index.html, builder.html & app_checkout.py)
p1_sale, p1_reg = ("₹7,849", "₹7,999") if is_inr else ("$225", "$240")
p3_sale, p3_reg = ("₹14,499", "₹14,749") if is_inr else ("$425", "$450")
p6_sale, p6_reg = ("₹23,999", "₹24,399") if is_inr else ("$740", "$770")
p_extra = "+₹3,999 / sample" if is_inr else "+$115 / sample"
p_fastq = "+₹2,500 / sample" if is_inr else "+$75 / sample"

# À La Carte Module Prices (synced with app_checkout.py)
m1_price = "₹5,499" if is_inr else "$165"
m2_price = "₹4,999" if is_inr else "$150"
m3_price = "₹3,999" if is_inr else "$125"
m4_price = "₹2,999" if is_inr else "$95"
mod_extra_rate = "+₹1,200 / extra sample / module" if is_inr else "+$35 / extra sample / module"

@st.cache_data
def get_tier4_demo_data():
    cells = [
        {"Cell_ID": "AAACCTGAGCT42", "Cluster_ID": 0, "Cell_Type": "CD4+ Naive T Cells", "UMAP_1": -12.4, "UMAP_2": 8.1, "n_Genes": 1840, "Total_UMI": 4210, "Percent_MT": 3.2, "Marker_Gene": "IL7R"},
        {"Cell_ID": "AAACGGGCAT19", "Cluster_ID": 1, "Cell_Type": "CD14+ Monocytes", "UMAP_1": 14.2, "UMAP_2": -6.5, "n_Genes": 2450, "Total_UMI": 6890, "Percent_MT": 4.1, "Marker_Gene": "CD14"},
        {"Cell_ID": "AAAGATGCTT84", "Cluster_ID": 2, "Cell_Type": "CD8+ Cytotoxic T", "UMAP_1": -8.1, "UMAP_2": 15.6, "n_Genes": 1920, "Total_UMI": 4810, "Percent_MT": 2.8, "Marker_Gene": "CD8A"},
        {"Cell_ID": "AAACCCAGTC03", "Cluster_ID": 3, "Cell_Type": "B Cells (CD19+)", "UMAP_1": 6.5, "UMAP_2": 18.2, "n_Genes": 1650, "Total_UMI": 3940, "Percent_MT": 2.1, "Marker_Gene": "CD79A"},
        {"Cell_ID": "AAAGCGTACC22", "Cluster_ID": 4, "Cell_Type": "NK Cells", "UMAP_1": -15.8, "UMAP_2": 2.4, "n_Genes": 1710, "Total_UMI": 4120, "Percent_MT": 3.6, "Marker_Gene": "NKG7"},
        {"Cell_ID": "AAAGTAGCGA11", "Cluster_ID": 5, "Cell_Type": "Dendritic Cells", "UMAP_1": 18.5, "UMAP_2": -1.2, "n_Genes": 2890, "Total_UMI": 7450, "Percent_MT": 4.8, "Marker_Gene": "FCER1A"},
        {"Cell_ID": "AACAACCGTG56", "Cluster_ID": 0, "Cell_Type": "CD4+ Naive T Cells", "UMAP_1": -11.9, "UMAP_2": 7.5, "n_Genes": 1790, "Total_UMI": 4050, "Percent_MT": 3.4, "Marker_Gene": "IL7R"},
        {"Cell_ID": "AACCGGTTAC89", "Cluster_ID": 1, "Cell_Type": "CD14+ Monocytes", "UMAP_1": 13.8, "UMAP_2": -5.9, "n_Genes": 2390, "Total_UMI": 6710, "Percent_MT": 3.9, "Marker_Gene": "CD14"},
        {"Cell_ID": "AACCTTGGAA33", "Cluster_ID": 2, "Cell_Type": "CD8+ Cytotoxic T", "UMAP_1": -7.6, "UMAP_2": 14.8, "n_Genes": 1880, "Total_UMI": 4720, "Percent_MT": 2.9, "Marker_Gene": "CD8A"},
        {"Cell_ID": "AAGGCCTTAA77", "Cluster_ID": 3, "Cell_Type": "B Cells (CD19+)", "UMAP_1": 7.1, "UMAP_2": 17.5, "n_Genes": 1610, "Total_UMI": 3820, "Percent_MT": 2.3, "Marker_Gene": "CD79A"},
        {"Cell_ID": "AATTCGGCAT44", "Cluster_ID": 4, "Cell_Type": "NK Cells", "UMAP_1": -16.2, "UMAP_2": 3.1, "n_Genes": 1750, "Total_UMI": 4250, "Percent_MT": 3.5, "Marker_Gene": "NKG7"},
        {"Cell_ID": "ACCCGTTAGC99", "Cluster_ID": 5, "Cell_Type": "Dendritic Cells", "UMAP_1": 17.9, "UMAP_2": -0.8, "n_Genes": 2940, "Total_UMI": 7620, "Percent_MT": 4.5, "Marker_Gene": "FCER1A"},
        {"Cell_ID": "ACTGACTGAT21", "Cluster_ID": 0, "Cell_Type": "CD4+ Naive T Cells", "UMAP_1": -13.1, "UMAP_2": 8.9, "n_Genes": 1860, "Total_UMI": 4320, "Percent_MT": 3.1, "Marker_Gene": "IL7R"},
        {"Cell_ID": "AGCTAGCTAG15", "Cluster_ID": 1, "Cell_Type": "CD14+ Monocytes", "UMAP_1": 14.9, "UMAP_2": -7.1, "n_Genes": 2510, "Total_UMI": 7020, "Percent_MT": 4.2, "Marker_Gene": "CD14"},
        {"Cell_ID": "ATCGATCGAT88", "Cluster_ID": 2, "Cell_Type": "CD8+ Cytotoxic T", "UMAP_1": -8.5, "UMAP_2": 16.1, "n_Genes": 1950, "Total_UMI": 4910, "Percent_MT": 2.7, "Marker_Gene": "CD8A"},
    ]
    return pd.DataFrame(cells)

df_cells = get_tier4_demo_data()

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
        f'<div style="font-size:0.75rem; text-transform:uppercase; letter-spacing:0.14em; color:#34d399; font-weight:800;">❄️ Winter Launch Live Demo • Tier 4 Single-Cell • 3–5 Working Days</div>'
        f'<div class="t4-title" style="font-size:1.95rem; font-weight:900; color:#ffffff; letter-spacing:-0.02em;">Single-Cell RNA-Seq <span style="color:#34d399;">(Seurat v5 &amp; UMAP)</span></div>'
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
        key="t4_header_curr"
    )
    if curr_choice != st.session_state.currency:
        st.session_state.currency = curr_choice
        st.query_params["currency"] = curr_choice
        st.rerun()

    st.markdown(
        f'<div style="display:flex; justify-content:flex-end; align-items:center; gap:8px; padding-top:4px; flex-wrap:wrap;">'
        f'<a href="{MAIN_WEBSITE_URL}" target="_blank" rel="noopener noreferrer" class="nav-btn-back">← Website</a>'
        f'<a href="{CHECKOUT_BASE}&samples=6&currency={curr_code}" target="_blank" rel="noopener noreferrer" class="nav-btn-order">Free Spot-QC / Order Tier 4 ({p1_sale}–{p6_sale}) ➔</a>'
        f'</div>',
        unsafe_allow_html=True
    )

st.markdown("<hr style='border-color: rgba(16, 185, 129, 0.28); margin: 0.65rem 0 1rem 0;'>", unsafe_allow_html=True)

# --- WINTER LAUNCH SAMPLE-TIERED PRICING & PAYMENT STRIP ---
st.markdown(
    f'<div class="t4-card" style="background:linear-gradient(90deg, rgba(6,78,59,0.52), rgba(15,23,42,0.92)); padding:1.1rem 1.4rem;">'
    f'<div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; margin-bottom:10px;">'
    f'<span style="font-size:0.86rem; font-weight:900; color:#6ee7b7; text-transform:uppercase; letter-spacing:0.08em;">❄️ Tier 4 Winter Launch Pricing (Dec 25 – Jan 15) &bull; Extra Sample: {p_extra}</span>'
    f'<span style="font-size:0.78rem; color:#a7f3d0; font-weight:700;">✓ Free Spot-QC (&le;2 Samples) Before Payment &bull; ✓ 3–5 Working Days &bull; ✓ 1 Free Revision (7 Days)</span>'
    f'</div>'
    f'<div style="font-size:0.78rem; color:#94a3b8;">'
    f'<b style="color:#e2e8f0;">Payment Options:</b> '
    + (
        '🇮🇳 <b>0%-Fee Direct UPI QR / Institutional NEFT</b> (Proforma Invoice available) or Razorpay Card/UPI • <b>30% advance only after Free Spot-QC (&le;2 Samples)</b>, 70% upon completion.'
        if is_inr else
        '🌐 <b>International Cards (Visa / Mastercard / Amex via Razorpay)</b> with auto-currency conversion or Direct Institutional Invoice • <b>30% advance only after Free Spot-QC (&le;2 Samples)</b>, 70% upon completion.'
    )
    + f' &nbsp;|&nbsp; <b style="color:#cbd5e1;">Scope Guardrail:</b> Starts from CellRanger matrices (<code>.h5</code>/<code>mtx</code>, &le;10k cells/sample). Raw FASTQ &rarr; CellRanger alignment add-on: <b style="color:#6ee7b7;">{p_fastq}</b>.'
    f'</div>'
    f'</div>',
    unsafe_allow_html=True
)

c1, c3, c6 = st.columns(3)
with c1:
    st.markdown(
        f'<div class="cohort-box">'
        f'<div style="font-size:0.74rem; font-weight:800; color:#6ee7b7; text-transform:uppercase;">1 Sample &bull; Single Atlas</div>'
        f'<div style="font-size:1.55rem; font-weight:900; color:#ffffff; margin:2px 0;">{p1_sale} <span style="font-size:0.85rem; color:#64748b; text-decoration:line-through; font-weight:600;">{p1_reg}</span></div>'
        f'<div style="font-size:0.78rem; color:#94a3b8;"><b style="color:#6ee7b7;">Services:</b> Cell QC, doublet filtering, normalization, PCA, Seurat clustering & markers<br><span style="display:block; margin-top:4px; color:#a7f3d0;"><b style="color:#34d399;">Files:</b> Filtered .h5, Seurat .rds, cluster marker .xlsx, UMAP & QC Violin 300-DPI .svg plots, Interpretation & Methods</span></div>'
        f'<a href="{CHECKOUT_BASE}&samples=1&currency={curr_code}" target="_blank" rel="noopener noreferrer" class="cohort-cta">Start 1-Sample Atlas ➔</a>'
        f'</div>',
        unsafe_allow_html=True
    )
with c3:
    st.markdown(
        f'<div class="cohort-box">'
        f'<div style="font-size:0.74rem; font-weight:800; color:#6ee7b7; text-transform:uppercase;">3 Samples &bull; Integrated</div>'
        f'<div style="font-size:1.55rem; font-weight:900; color:#ffffff; margin:2px 0;">{p3_sale} <span style="font-size:0.85rem; color:#64748b; text-decoration:line-through; font-weight:600;">{p3_reg}</span></div>'
        f'<div style="font-size:0.78rem; color:#94a3b8;"><b style="color:#6ee7b7;">Services:</b> Multi-sample Harmony integration, cell-type annotation & cluster DEGs<br><span style="display:block; margin-top:4px; color:#a7f3d0;"><b style="color:#34d399;">Files:</b> Integrated Seurat .rds, annotated metadata .csv, marker & DEG .xlsx, UMAP/DotPlot .svg pack, Interpretation & Methods</span></div>'
        f'<a href="{CHECKOUT_BASE}&samples=3&currency={curr_code}" target="_blank" rel="noopener noreferrer" class="cohort-cta">Start 3-Sample Atlas ➔</a>'
        f'</div>',
        unsafe_allow_html=True
    )
with c6:
    st.markdown(
        f'<div class="cohort-box-best">'
        f'<div style="font-size:0.74rem; font-weight:800; color:#34d399; text-transform:uppercase;">6 Samples &bull; Full Study</div>'
        f'<div style="font-size:1.55rem; font-weight:900; color:#ffffff; margin:2px 0;">{p6_sale} <span style="font-size:0.85rem; color:#64748b; text-decoration:line-through; font-weight:600;">{p6_reg}</span></div>'
        f'<div style="font-size:0.78rem; color:#cbd5e1;"><b style="color:#6ee7b7;">Services:</b> Full case-vs-control integration, cell-proportion shifts & pathway/trajectory<br><span style="display:block; margin-top:4px; color:#a7f3d0;"><b style="color:#34d399;">Files:</b> Full Seurat .rds, proportion & DEG .xlsx, multi-panel 300-DPI .svg figure suite, Full Interpretation & Methods</span></div>'
        f'<a href="{CHECKOUT_BASE}&samples=6&currency={curr_code}" target="_blank" rel="noopener noreferrer" class="cohort-cta" style="background:#10b981; color:#020617 !important;">Start 6-Sample Study ➔</a>'
        f'</div>',
        unsafe_allow_html=True
    )

st.write("")

# --- INCLUDED FREE DELIVERABLES ---
st.markdown(
    '<div class="t4-card">'
    '<div style="font-size:1.05rem; font-weight:800; color:#6ee7b7; margin-bottom:8px;">🔬 Included Free With Every Tier 4 Delivery (Live Demo: 10x Genomics Single-Cell PBMCs)</div>'
    '<div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(210px, 1fr)); gap:10px; font-size:0.82rem;">'
    '<div style="background:rgba(2,6,23,0.7); border:1px solid rgba(16,185,129,0.3); padding:10px 12px; border-radius:10px;"><b style="color:#6ee7b7;">📝 Biological Interpretation:</b><br><span style="color:#cbd5e1;">Lineage identity rationale, marker gene logic &amp; cell-proportion shift summary</span></div>'
    '<div style="background:rgba(2,6,23,0.7); border:1px solid rgba(34,211,238,0.28); padding:10px 12px; border-radius:10px;"><b style="color:#67e8f9;">📄 Manuscript Methods:</b><br><span style="color:#cbd5e1;">Ready-to-paste Seurat v5 / Scanpy QC, Harmony &amp; UMAP methods paragraph</span></div>'
    '<div style="background:rgba(2,6,23,0.7); border:1px solid rgba(16,185,129,0.3); padding:10px 12px; border-radius:10px;"><b style="color:#6ee7b7;">📂 Raw Objects + .SVG:</b><br><span style="color:#cbd5e1;">Annotated <code>Seurat.rds</code> / <code>.h5ad</code>, marker Excel &amp; unbranded 300-DPI <code>.svg</code> plots</span></div>'
    '<div style="background:rgba(2,6,23,0.7); border:1px solid rgba(34,211,238,0.28); padding:10px 12px; border-radius:10px;"><b style="color:#67e8f9;">🔒 NDA &amp; Zero Retention:</b><br><span style="color:#cbd5e1;">Default NDA, encrypted private Drive transfer, raw .fastq/.h5 purged within 24h &amp; objects wiped after 7-day revision</span></div>'
    '</div>'
    '</div>',
    unsafe_allow_html=True
)

# --- OPTION B: À LA CARTE MODULE SAMPLE CAP STRIP ---
st.markdown(
    f'<div class="t4-card" style="padding:0.85rem 1.25rem; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px; background:rgba(2,6,23,0.72);">'
    f'<div style="font-size:0.82rem; color:#e2e8f0;"><b style="color:#6ee7b7;">🧩 Need Only 1 or 2 Individual Modules? (Option B À La Carte)</b> &nbsp;&bull;&nbsp; Base module prices below cover <b>Up to 3 samples (≤30k cells)</b> &nbsp;&bull;&nbsp; Extra samples: <b style="color:#34d399;">{mod_extra_rate}</b></div>'
    f'<a href="{CHECKOUT_BASE}&mode=modules&currency={curr_code}" target="_blank" rel="noopener noreferrer" class="nav-btn-back" style="padding:6px 14px; font-size:0.78rem;">Pick Individual Modules ➔</a>'
    f'</div>',
    unsafe_allow_html=True
)

# --- KPI STRIP ---
k1, k2, k3, k4 = st.columns(4)
with k1:
    st.markdown(f'<div class="t4-kpi"><div style="font-size:0.74rem; text-transform:uppercase; color:#93c5fd; font-weight:700;">Processed Cells</div><div style="font-size:1.9rem; font-weight:900; color:#ffffff; margin:4px 0;">8,450</div><div style="font-size:0.76rem; color:#6ee7b7;">Module 1 • Matrix QC ({m1_price} • ≤3s)</div></div>', unsafe_allow_html=True)
with k2:
    st.markdown(f'<div class="t4-kpi"><div style="font-size:0.74rem; text-transform:uppercase; color:#93c5fd; font-weight:700;">Seurat Clusters</div><div style="font-size:1.9rem; font-weight:900; color:#ffffff; margin:4px 0;">6 Groups</div><div style="font-size:0.76rem; color:#6ee7b7;">Module 2 • Seurat v5 ({m2_price} • ≤3s)</div></div>', unsafe_allow_html=True)
with k3:
    st.markdown(f'<div class="t4-kpi"><div style="font-size:0.74rem; text-transform:uppercase; color:#93c5fd; font-weight:700;">Cell Type Maps</div><div style="font-size:1.9rem; font-weight:900; color:#34d399; margin:4px 0;">Annotated</div><div style="font-size:0.76rem; color:#6ee7b7;">Module 3 • Markers ({m3_price} • ≤3s)</div></div>', unsafe_allow_html=True)
with k4:
    st.markdown(f'<div class="t4-kpi"><div style="font-size:0.74rem; text-transform:uppercase; color:#93c5fd; font-weight:700;">UMAP Projections</div><div style="font-size:1.9rem; font-weight:900; color:#ffffff; margin:4px 0;">2D Space</div><div style="font-size:0.76rem; color:#6ee7b7;">Module 4 • .SVG Pack ({m4_price} • ≤3s)</div></div>', unsafe_allow_html=True)

st.write("")

# --- 5-TAB INTERACTIVE DELIVERABLE SHOWCASE ---
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    f"📋 Module 3: Cell Type Maps ({m3_price})",
    f"🧼 Module 1: Matrix QC ({m1_price})",
    f"🧬 Module 2: Seurat Clustering ({m2_price})",
    f"🗺️ Module 4: UMAP Projections ({m4_price})",
    "📝 Free Biological Interpretation Preview"
])

with tab1:
    st.markdown('<div class="t4-card"><div style="font-size:1.1rem; font-weight:800; color:#6ee7b7; margin-bottom:4px;">📋 Cell Type ID Maps &amp; Metadata Deliverable</div><div style="font-size:0.85rem; color:#cbd5e1;">Filter cell types, detected genes, and mitochondrial fraction live — delivered alongside the full annotated <code>Seurat.rds</code> object.</div></div>', unsafe_allow_html=True)
    fcol1, fcol2, fcol3 = st.columns(3)
    with fcol1:
        selected_types = st.multiselect("Filter by Cell Type:", df_cells["Cell_Type"].unique().tolist(), default=df_cells["Cell_Type"].unique().tolist())
    with fcol2:
        min_genes = st.slider("Minimum Detected Genes (n_Genes):", 1500, 2500, 1600, 100)
    with fcol3:
        max_mt = st.slider("Maximum Mitochondrial % (MT):", 2.0, 6.0, 5.0, 0.5)

    filtered_cells = df_cells[(df_cells["Cell_Type"].isin(selected_types)) & (df_cells["n_Genes"] >= min_genes) & (df_cells["Percent_MT"] <= max_mt)]
    st.dataframe(filtered_cells, use_container_width=True, hide_index=True)

    dl_col, info_col = st.columns([1.2, 2.8])
    with dl_col:
        st.download_button("📥 Download Sample Cell Metadata CSV", filtered_cells.to_csv(index=False).encode("utf-8"), "GenomeTech_Tier4_Cell_Type_ID_Maps.csv", "text/csv", use_container_width=True)
    with info_col:
        st.caption("💡 Processed via Seurat v5 (R) & Scanpy (Python) with reference-atlas cell-type scoring.")

with tab2:
    c_left, c_right = st.columns([1.1, 1.4], gap="large")
    with c_left:
        st.markdown(
            f'<div class="t4-card">'
            f'<div style="font-size:1.1rem; font-weight:800; color:#6ee7b7; margin-bottom:6px;">🧼 Module 1: Matrix QC &amp; Doublet Filtering ({m1_price} • ≤3s)</div>'
            f'<div style="font-size:0.88rem; color:#e2e8f0; line-height:1.6;">'
            f'• <b>Raw Droplets Detected:</b> 9,820 cells<br>'
            f'• <b>Passing QC Singlets:</b> 8,450 high-quality cells retained<br>'
            f'• <b>Mitochondrial Cutoff:</b> &lt; 5.0% UMI fraction + DoubletFinder screening<br>'
            f'• <b>Deliverables:</b> Filtered <code>.h5</code> matrix + QC violin <code>.svg</code> plots'
            f'</div></div>',
            unsafe_allow_html=True
        )
    with c_right:
        st.markdown("##### 📈 Retained Singlets vs. Filtered Doublets/Low-QC Across Batches")
        qc_df = pd.DataFrame({"Passed QC Cells": [2100, 2450, 1920, 1980], "Filtered Out (Dying/Doublet)": [350, 420, 310, 290]}, index=["Batch 1", "Batch 2", "Batch 3", "Batch 4"])
        st.bar_chart(qc_df, color=["#10b981", "#64748b"])

with tab3:
    u_left, u_right = st.columns([1.1, 1.4], gap="large")
    with u_left:
        st.markdown(
            f'<div class="t4-card">'
            f'<div style="font-size:1.1rem; font-weight:800; color:#6ee7b7; margin-bottom:6px;">🧬 Module 2: Seurat v5 / Harmony Integration ({m2_price} • ≤3s)</div>'
            f'<div style="font-size:0.88rem; color:#e2e8f0; line-height:1.6;">'
            f'• <b>Dimensionality Reduction:</b> Top 30 Harmony-corrected PCs<br>'
            f'• <b>Clustering:</b> SNN + Leiden/Louvain (resolution 0.6 &rarr; 6 major lineages)<br>'
            f'• <b>Deliverables:</b> Complete <code>Seurat.rds</code> object + cluster marker Excel workbook'
            f'</div></div>',
            unsafe_allow_html=True
        )
    with u_right:
        st.markdown("##### 🔬 Canonical Marker Gene Scores Across Seurat Clusters")
        marker_summary = pd.DataFrame({"Mean Expression Score": [4.8, 5.2, 4.5, 4.1, 4.9, 5.6]}, index=["IL7R (CD4 T)", "CD14 (Monocyte)", "CD8A (CD8 T)", "CD79A (B Cell)", "NKG7 (NK Cell)", "FCER1A (DC)"])
        st.bar_chart(marker_summary, color="#34d399")

with tab4:
    m_left, m_right = st.columns([1.1, 1.4], gap="large")
    with m_left:
        st.markdown(
            f'<div class="t4-card">'
            f'<div style="font-size:1.1rem; font-weight:800; color:#6ee7b7; margin-bottom:6px;">🗺️ Module 4: UMAP, DotPlot &amp; Violin .SVG Pack ({m4_price} • ≤3s)</div>'
            f'<div style="font-size:0.88rem; color:#e2e8f0; line-height:1.6;">'
            f'• <b>Embedding:</b> 2D UMAP colored by cell type, condition &amp; sample batch<br>'
            f'• <b>Publication Quality:</b> Colorblind-safe palettes &amp; unbranded 300-DPI <code>.svg</code> / <code>.pdf</code><br>'
            f'• <b>Deliverables:</b> UMAP coordinates CSV + multi-panel vector figure pack'
            f'</div></div>',
            unsafe_allow_html=True
        )
    with m_right:
        st.markdown("##### 📉 2D UMAP Spatial Distribution of Major Immune Lineages")
        st.scatter_chart(df_cells, x="UMAP_1", y="UMAP_2", color="Cell_Type", size="n_Genes", height=340)

with tab5:
    st.markdown(
        '<div class="t4-card" style="border-color:#22d3ee;">'
        '<div style="font-size:1.1rem; font-weight:800; color:#67e8f9; margin-bottom:8px;">📝 Sample Biological &amp; Statistical Interpretation Summary (Included Free)</div>'
        '<div style="font-size:0.88rem; color:#e2e8f0; line-height:1.65;">'
        '<b>1. Cell QC Verdict (PASS):</b> Retaining 8,450 singlets (86.0% of raw droplets) with median &lt;3.6% mitochondrial UMI confirms minimal ambient RNA leakage and intact cellular viability across all four batches.<br><br>'
        '<b>2. Lineage Resolution:</b> Unsupervised SNN clustering cleanly resolves lymphoid (<code>IL7R+</code> CD4 T, <code>CD8A+</code> Cytotoxic T, <code>NKG7+</code> NK, <code>CD79A+</code> B cells) from myeloid compartments (<code>CD14+</code> monocytes, <code>FCER1A+</code> dendritic cells) with zero batch-driven cluster artifacts.<br><br>'
        '<b>3. Ready for Manuscript:</b> All cluster-specific Wilcoxon markers, Harmony UMAPs, and cell-type proportion tables ship in unbranded 300-DPI <code>.SVG</code> plus reusable <code>Seurat.rds</code>.'
        '</div></div>',
        unsafe_allow_html=True
    )

# --- ECOSYSTEM FOOTER BAR ---
st.markdown(
    f'<div class="t4-card" style="text-align:center; padding:1rem 1.2rem; border-color:rgba(148,163,184,0.25);">'
    f'<div style="font-size:0.75rem; text-transform:uppercase; letter-spacing:0.12em; color:#94a3b8; font-weight:800; margin-bottom:8px;">Explore All GenomeTech Studio Live Services</div>'
    f'<a href="https://genometech-tier1.streamlit.app/?currency={curr_code}" target="_blank" class="ecosystem-pill">🛡️ Tier 1: Variant Calling</a>'
    f'<a href="https://genometech-tier2.streamlit.app/?currency={curr_code}" target="_blank" class="ecosystem-pill">🧬 Tier 2: Bulk RNA-Seq</a>'
    f'<a href="https://genometech-tier5.streamlit.app/?currency={curr_code}" target="_blank" class="ecosystem-pill">🦠 Tier 5: 16S Microbiome</a>'
    f'<a href="{MAIN_WEBSITE_URL}/#crispr-engine" target="_blank" class="ecosystem-pill">✂️ Multiplex PCR &amp; CRISPR Engine</a>'
    f'<a href="https://microtool-omics.streamlit.app/?tool=free1&currency={curr_code}" target="_blank" class="ecosystem-pill">🆓 Free Matrix &amp; Figure Tools</a>'
    f'<a href="https://microtool-omics.streamlit.app/?currency={curr_code}" target="_blank" class="ecosystem-pill">⚡ OmicsExpress (8 Live Demos)</a>'
    f'<a href="{BUILDER_URL}?currency={curr_code}" target="_blank" class="ecosystem-pill">🧮 Interactive Quote Builder</a>'
    f'</div>',
    unsafe_allow_html=True
)

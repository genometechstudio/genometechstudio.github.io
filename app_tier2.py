import streamlit as st
import pandas as pd
import numpy as np

# --- PAGE CONFIGURATION (MUST BE FIRST & ONLY CALL) ---
st.set_page_config(
    page_title="Tier 2 Live Showcase | Bulk RNA-Seq Transcriptomics — GenomeTech Studio",
    page_icon="🧬",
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
            background: radial-gradient(circle at 50% 25%, #24134a 0%, #0d102b 55%, #020617 100%);
            color: #f8fafc;
            font-family: "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
        }
        @keyframes floatCenterTier2 {
            0% { transform: translate(-50%, -50%) translateY(0px) scale(1); opacity: 0.08; }
            50% { transform: translate(-50%, -50%) translateY(-18px) scale(1.05); opacity: 0.14; }
            100% { transform: translate(-50%, -50%) translateY(0px) scale(1); opacity: 0.08; }
        }
        .center-tier2-logo {
            position: fixed; top: 52%; left: 50%; font-size: 13rem;
            pointer-events: none; z-index: 0; user-select: none;
            filter: drop-shadow(0 0 40px rgba(168, 85, 247, 0.45));
            animation: floatCenterTier2 10s ease-in-out infinite;
        }
        .t2-card {
            background: rgba(15, 23, 42, 0.86);
            backdrop-filter: blur(14px);
            border: 1px solid rgba(168, 85, 247, 0.35);
            padding: 1.35rem 1.55rem; border-radius: 16px;
            box-shadow: 0 14px 34px rgba(0, 0, 0, 0.45);
            margin-bottom: 1.1rem; position: relative; z-index: 1;
        }
        .t2-kpi {
            background: linear-gradient(135deg, rgba(24, 19, 58, 0.92), rgba(126, 34, 206, 0.22));
            border: 1px solid rgba(192, 132, 252, 0.42);
            padding: 1.1rem; border-radius: 14px; text-align: center;
            position: relative; z-index: 1;
        }
        .cohort-box {
            background: rgba(2, 6, 23, 0.82);
            border: 1px solid rgba(168, 85, 247, 0.30);
            border-radius: 14px; padding: 1rem 1.15rem;
            height: 100%; position: relative; z-index: 1;
        }
        .cohort-box-best {
            background: linear-gradient(160deg, rgba(59, 7, 100, 0.65), rgba(2, 6, 23, 0.92));
            border: 1.5px solid #c084fc;
            border-radius: 14px; padding: 1rem 1.15rem;
            box-shadow: 0 0 24px rgba(168, 85, 247, 0.22);
            height: 100%; position: relative; z-index: 1;
        }
        .nav-btn-back {
            display: inline-flex; align-items: center; justify-content: center; gap: 6px;
            background: rgba(168, 85, 247, 0.14); color: #d8b4fe !important;
            border: 1px solid rgba(168, 85, 247, 0.5); padding: 8px 16px;
            border-radius: 999px; font-size: 0.84rem; font-weight: 800;
            text-decoration: none !important; transition: all 0.2s ease;
        }
        .nav-btn-back:hover { background: #a855f7; color: #ffffff !important; }
        .nav-btn-order {
            display: inline-flex; align-items: center; justify-content: center; gap: 6px;
            background: linear-gradient(90deg, #9333ea, #22d3ee); color: #ffffff !important;
            padding: 8px 18px; border-radius: 999px; font-size: 0.84rem; font-weight: 900;
            text-decoration: none !important; box-shadow: 0 6px 20px rgba(168, 85, 247, 0.35);
        }
        .cohort-cta {
            display: block; text-align: center; margin-top: 10px;
            background: rgba(168, 85, 247, 0.16); color: #d8b4fe !important;
            border: 1px solid rgba(168, 85, 247, 0.45); padding: 7px 12px;
            border-radius: 8px; font-size: 0.8rem; font-weight: 800;
            text-decoration: none !important;
        }
        .cohort-cta:hover { background: #a855f7; color: #ffffff !important; }
        .ecosystem-pill {
            display: inline-block; background: rgba(15, 23, 42, 0.9);
            border: 1px solid rgba(148, 163, 184, 0.28); color: #cbd5e1 !important;
            padding: 6px 13px; border-radius: 999px; font-size: 0.78rem; font-weight: 700;
            text-decoration: none !important; margin: 3px;
        }
        .ecosystem-pill:hover { border-color: #34d399; color: #ffffff !important; }
        div.stDownloadButton > button {
            background: linear-gradient(90deg, #9333ea, #a855f7) !important;
            color: #ffffff !important; font-weight: 800 !important;
            border: none !important; border-radius: 10px !important;
        }
        .gts-brand { text-decoration: none; display: flex; align-items: center; gap: 8px; }
        @media (max-width: 768px) {
            .center-tier2-logo { font-size: 7rem !important; }
            .t2-card { padding: 1rem !important; }
            .t2-title { font-size: 1.4rem !important; line-height: 1.2 !important; }
            .cohort-box, .cohort-box-best { margin-bottom: 0.75rem !important; }
            .nav-btn-back, .nav-btn-order { font-size: 0.78rem !important; padding: 7px 12px !important; }
        }
    </style>
    <div class="center-tier2-logo">🧬</div>
    """,
    unsafe_allow_html=True
)

# --- LIVE LINKS ---
MAIN_WEBSITE_URL = "https://genometechstudio.github.io"
CHECKOUT_BASE = "https://genometech-checkout.streamlit.app/?tier=2"
BUILDER_URL = "https://genometechstudio.github.io/builder.html"

# --- DUAL CURRENCY SYNC ---
if "currency" not in st.session_state:
    url_curr = str(st.query_params.get("currency", "USD")).strip().upper()
    st.session_state.currency = "INR" if url_curr == "INR" else "USD"

is_inr = (st.session_state.get("currency", "USD") == "INR")
curr_code = "INR" if is_inr else "USD"

# Winter Launch Sample-Tiered Prices (100% synced with index.html, builder.html & app_checkout.py)
p1_sale, p1_reg = ("₹2,349", "₹2,499") if is_inr else ("$79", "$85")
p3_sale, p3_reg = ("₹6,699", "₹6,949") if is_inr else ("$210", "$225")
p6_sale, p6_reg = ("₹12,499", "₹12,899") if is_inr else ("$390", "$410")
p_extra = "+₹1,800 / sample" if is_inr else "+$55 / sample"

# À La Carte Module Prices (synced with app_checkout.py)
m1_price = "₹4,499" if is_inr else "$150"
m2_price = "₹2,699" if is_inr else "$85"
m3_price = "₹4,199" if is_inr else "$135"
m4_price = "₹2,699" if is_inr else "$80"
mod_extra_rate = "+₹450 / extra sample / module" if is_inr else "+$15 / extra sample / module"

@st.cache_data
def get_tier2_demo_data():
    genes = [
        {"Gene_Symbol": "MYC", "Ensembl_ID": "ENSG00000136997", "baseMean": 4820.5, "log2FoldChange": 3.42, "pvalue": 1.2e-18, "padj": 4.5e-16, "Regulation": "Upregulated", "Pathway": "Cell Cycle & Proliferation", "CTRL_Mean_TPM": 42.1, "TUMOR_Mean_TPM": 451.8},
        {"Gene_Symbol": "VEGFA", "Ensembl_ID": "ENSG00000112715", "baseMean": 3190.2, "log2FoldChange": 2.89, "pvalue": 3.4e-15, "padj": 8.1e-13, "Regulation": "Upregulated", "Pathway": "Angiogenesis Signaling", "CTRL_Mean_TPM": 38.4, "TUMOR_Mean_TPM": 284.6},
        {"Gene_Symbol": "EGFR", "Ensembl_ID": "ENSG00000146648", "baseMean": 5640.8, "log2FoldChange": 2.64, "pvalue": 2.1e-14, "padj": 3.9e-12, "Regulation": "Upregulated", "Pathway": "RTK / MAPK Cascade", "CTRL_Mean_TPM": 64.0, "TUMOR_Mean_TPM": 398.5},
        {"Gene_Symbol": "MKI67", "Ensembl_ID": "ENSG00000148773", "baseMean": 2890.1, "log2FoldChange": 3.15, "pvalue": 8.5e-17, "padj": 2.2e-14, "Regulation": "Upregulated", "Pathway": "Mitotic Spindle Assembly", "CTRL_Mean_TPM": 29.5, "TUMOR_Mean_TPM": 261.9},
        {"Gene_Symbol": "CCND1", "Ensembl_ID": "ENSG00000110092", "baseMean": 3410.7, "log2FoldChange": 2.18, "pvalue": 1.9e-11, "padj": 1.8e-9, "Regulation": "Upregulated", "Pathway": "G1/S Transition", "CTRL_Mean_TPM": 58.2, "TUMOR_Mean_TPM": 263.4},
        {"Gene_Symbol": "MMP9", "Ensembl_ID": "ENSG00000100985", "baseMean": 1980.4, "log2FoldChange": 2.51, "pvalue": 6.2e-13, "padj": 9.4e-11, "Regulation": "Upregulated", "Pathway": "Extracellular Matrix Remodeling", "CTRL_Mean_TPM": 24.8, "TUMOR_Mean_TPM": 141.2},
        {"Gene_Symbol": "TP53", "Ensembl_ID": "ENSG00000141510", "baseMean": 4120.0, "log2FoldChange": -2.76, "pvalue": 4.0e-15, "padj": 8.9e-13, "Regulation": "Downregulated", "Pathway": "Apoptosis & DNA Repair", "CTRL_Mean_TPM": 312.4, "TUMOR_Mean_TPM": 46.1},
        {"Gene_Symbol": "PTEN", "Ensembl_ID": "ENSG00000171862", "baseMean": 3680.9, "log2FoldChange": -2.44, "pvalue": 1.5e-12, "padj": 2.1e-10, "Regulation": "Downregulated", "Pathway": "PI3K/AKT Inhibition", "CTRL_Mean_TPM": 275.0, "TUMOR_Mean_TPM": 50.8},
        {"Gene_Symbol": "CDKN1A", "Ensembl_ID": "ENSG00000124762", "baseMean": 2950.3, "log2FoldChange": -2.12, "pvalue": 3.8e-10, "padj": 3.1e-8, "Regulation": "Downregulated", "Pathway": "Cell Cycle Arrest (p21)", "CTRL_Mean_TPM": 218.6, "TUMOR_Mean_TPM": 50.2},
        {"Gene_Symbol": "BAX", "Ensembl_ID": "ENSG00000087088", "baseMean": 2140.6, "log2FoldChange": -1.89, "pvalue": 2.4e-8, "padj": 1.4e-6, "Regulation": "Downregulated", "Pathway": "Mitochondrial Apoptosis", "CTRL_Mean_TPM": 184.2, "TUMOR_Mean_TPM": 49.7},
        {"Gene_Symbol": "FOXO3", "Ensembl_ID": "ENSG00000118689", "baseMean": 2530.2, "log2FoldChange": -1.74, "pvalue": 9.1e-8, "padj": 4.8e-6, "Regulation": "Downregulated", "Pathway": "Oxidative Stress Response", "CTRL_Mean_TPM": 166.9, "TUMOR_Mean_TPM": 49.9},
        {"Gene_Symbol": "GAPDH", "Ensembl_ID": "ENSG00000111640", "baseMean": 12450.0, "log2FoldChange": 0.08, "pvalue": 0.68, "padj": 0.89, "Regulation": "Non-Significant", "Pathway": "Housekeeping Glycolysis", "CTRL_Mean_TPM": 890.2, "TUMOR_Mean_TPM": 940.5},
        {"Gene_Symbol": "ACTB", "Ensembl_ID": "ENSG00000075624", "baseMean": 14120.5, "log2FoldChange": -0.05, "pvalue": 0.79, "padj": 0.94, "Regulation": "Non-Significant", "Pathway": "Cytoskeletal Housekeeping", "CTRL_Mean_TPM": 1020.4, "TUMOR_Mean_TPM": 985.1},
        {"Gene_Symbol": "RPLP0", "Ensembl_ID": "ENSG00000089157", "baseMean": 9820.1, "log2FoldChange": 0.14, "pvalue": 0.51, "padj": 0.78, "Regulation": "Non-Significant", "Pathway": "Ribosomal Subunit", "CTRL_Mean_TPM": 640.0, "TUMOR_Mean_TPM": 705.2},
    ]
    df = pd.DataFrame(genes)
    df["neg_log10_padj"] = -np.log10(df["padj"])
    return df

df_deg = get_tier2_demo_data()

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
        f'<div style="font-size:0.75rem; text-transform:uppercase; letter-spacing:0.14em; color:#c084fc; font-weight:800;">❄️ Most Popular Live Demo • Tier 2 Transcriptomics • 2–3 Working Days</div>'
        f'<div class="t2-title" style="font-size:1.95rem; font-weight:900; color:#ffffff; letter-spacing:-0.02em;">Bulk RNA-Seq <span style="color:#c084fc;">&amp; DESeq2 Suite</span></div>'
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
        key="t2_header_curr"
    )
    if curr_choice != st.session_state.currency:
        st.session_state.currency = curr_choice
        st.query_params["currency"] = curr_choice
        st.rerun()

    st.markdown(
        f'<div style="display:flex; justify-content:flex-end; align-items:center; gap:8px; padding-top:4px; flex-wrap:wrap;">'
        f'<a href="{MAIN_WEBSITE_URL}" target="_blank" rel="noopener noreferrer" class="nav-btn-back">← Website</a>'
        f'<a href="{CHECKOUT_BASE}&samples=6&currency={curr_code}" target="_blank" rel="noopener noreferrer" class="nav-btn-order">Free Spot-QC / Order Tier 2 ({p1_sale}–{p6_sale}) ➔</a>'
        f'</div>',
        unsafe_allow_html=True
    )

st.markdown("<hr style='border-color: rgba(168, 85, 247, 0.28); margin: 0.65rem 0 1rem 0;'>", unsafe_allow_html=True)

# --- WINTER LAUNCH SAMPLE-TIERED PRICING & PAYMENT STRIP ---
st.markdown(
    f'<div class="t2-card" style="background:linear-gradient(90deg, rgba(59,7,100,0.5), rgba(15,23,42,0.92)); padding:1.1rem 1.4rem;">'
    f'<div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; margin-bottom:10px;">'
    f'<span style="font-size:0.86rem; font-weight:900; color:#d8b4fe; text-transform:uppercase; letter-spacing:0.08em;">❄️ Tier 2 Winter Launch Pricing (Dec 25 – Jan 15) &bull; Extra Sample: {p_extra}</span>'
    f'<span style="font-size:0.78rem; color:#a7f3d0; font-weight:700;">✓ Free Spot-QC (&le;2 Samples) Before Payment &bull; ✓ 2–3 Working Days &bull; ✓ 1 Free Revision (7 Days)</span>'
    f'</div>'
    f'<div style="font-size:0.78rem; color:#94a3b8;">'
    f'<b style="color:#e2e8f0;">Payment Options:</b> '
    + (
        '🇮🇳 <b>0%-Fee Direct UPI QR / Institutional NEFT</b> (Proforma Invoice available) or Razorpay Card/UPI • <b>30% advance only after Free Spot-QC (&le;2 Samples)</b>, 70% upon completion.'
        if is_inr else
        '🌐 <b>International Cards (Visa / Mastercard / Amex via Razorpay)</b> with auto-currency conversion or Direct Institutional Invoice • <b>30% advance only after Free Spot-QC (&le;2 Samples)</b>, 70% upon completion.'
    )
    + f' &nbsp;|&nbsp; <b style="color:#cbd5e1;">Scope Guardrail:</b> &le;30M paired reads (&le;6 GB)/sample; full DEG math requires 6+ samples (3v3).'
    f'</div>'
    f'</div>',
    unsafe_allow_html=True
)

c1, c3, c6 = st.columns(3)
with c1:
    st.markdown(
        f'<div class="cohort-box">'
        f'<div style="font-size:0.74rem; font-weight:800; color:#d8b4fe; text-transform:uppercase;">1 Sample &bull; Pilot QC</div>'
        f'<div style="font-size:1.55rem; font-weight:900; color:#ffffff; margin:2px 0;">{p1_sale} <span style="font-size:0.85rem; color:#64748b; text-decoration:line-through; font-weight:600;">{p1_reg}</span></div>'
        f'<div style="font-size:0.78rem; color:#94a3b8;"><b style="color:#d8b4fe;">Services:</b> FastQC, adapter trimming, STAR 2-pass alignment & FeatureCounts quant<br><span style="display:block; margin-top:4px; color:#a7f3d0;"><b style="color:#34d399;">Files:</b> MultiQC .html, sorted .bam, raw count .csv, normalized TPM/FPKM .xlsx, QC .svg, Methods & QC Verdict</span></div>'
        f'<a href="{CHECKOUT_BASE}&samples=1&currency={curr_code}" target="_blank" rel="noopener noreferrer" class="cohort-cta">Start 1-Sample Pilot ➔</a>'
        f'</div>',
        unsafe_allow_html=True
    )
with c3:
    st.markdown(
        f'<div class="cohort-box">'
        f'<div style="font-size:0.74rem; font-weight:800; color:#d8b4fe; text-transform:uppercase;">3 Samples &bull; Pilot Group</div>'
        f'<div style="font-size:1.55rem; font-weight:900; color:#ffffff; margin:2px 0;">{p3_sale} <span style="font-size:0.85rem; color:#64748b; text-decoration:line-through; font-weight:600;">{p3_reg}</span></div>'
        f'<div style="font-size:0.78rem; color:#94a3b8;"><b style="color:#d8b4fe;">Services:</b> Full alignment + multi-sample expression matrix, PCA & correlation QC<br><span style="display:block; margin-top:4px; color:#a7f3d0;"><b style="color:#34d399;">Files:</b> All 1-sample files + merged count/TPM .xlsx, PCA & sample-correlation .svg plots, Pilot Interpretation & Methods</span></div>'
        f'<a href="{CHECKOUT_BASE}&samples=3&currency={curr_code}" target="_blank" rel="noopener noreferrer" class="cohort-cta">Start 3-Sample Pilot ➔</a>'
        f'</div>',
        unsafe_allow_html=True
    )
with c6:
    st.markdown(
        f'<div class="cohort-box-best">'
        f'<div style="font-size:0.74rem; font-weight:800; color:#34d399; text-transform:uppercase;">6 Samples &bull; Standard 3v3 Study</div>'
        f'<div style="font-size:1.55rem; font-weight:900; color:#ffffff; margin:2px 0;">{p6_sale} <span style="font-size:0.85rem; color:#64748b; text-decoration:line-through; font-weight:600;">{p6_reg}</span></div>'
        f'<div style="font-size:0.78rem; color:#cbd5e1;"><b style="color:#d8b4fe;">Services:</b> Full DESeq2 differential math (apeglm + BH-FDR) & GO/KEGG pathways<br><span style="display:block; margin-top:4px; color:#a7f3d0;"><b style="color:#34d399;">Files:</b> All 3-sample files + DESeq2 .rds, full DEG .xlsx, Volcano, Heatmap & Pathway 300-DPI .svg pack, Full Interpretation & Methods</span></div>'
        f'<a href="{CHECKOUT_BASE}&samples=6&currency={curr_code}" target="_blank" rel="noopener noreferrer" class="cohort-cta" style="background:#a855f7; color:#ffffff !important;">Start 6-Sample Study ➔</a>'
        f'</div>',
        unsafe_allow_html=True
    )

st.write("")

# --- INCLUDED FREE DELIVERABLES ---
st.markdown(
    '<div class="t2-card">'
    '<div style="font-size:1.05rem; font-weight:800; color:#d8b4fe; margin-bottom:8px;">🔬 Included Free With Every Tier 2 Delivery (Live Demo: Control vs. Tumor RNA-Seq, n=6)</div>'
    '<div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(210px, 1fr)); gap:10px; font-size:0.82rem;">'
    '<div style="background:rgba(2,6,23,0.7); border:1px solid rgba(168,85,247,0.3); padding:10px 12px; border-radius:10px;"><b style="color:#d8b4fe;">📝 Biological Interpretation:</b><br><span style="color:#cbd5e1;">Plain-English DEG summary, enriched pathways &amp; outlier/batch QC verdict</span></div>'
    '<div style="background:rgba(2,6,23,0.7); border:1px solid rgba(16,185,129,0.28); padding:10px 12px; border-radius:10px;"><b style="color:#6ee7b7;">📄 Manuscript Methods:</b><br><span style="color:#cbd5e1;">Ready-to-paste STAR, featureCounts &amp; DESeq2 v1.42 methods with citations</span></div>'
    '<div style="background:rgba(2,6,23,0.7); border:1px solid rgba(168,85,247,0.3); padding:10px 12px; border-radius:10px;"><b style="color:#d8b4fe;">📂 Raw Objects + .SVG:</b><br><span style="color:#cbd5e1;"><code>DESeq2.rds</code>, raw &amp; TPM matrices, Excel DEGs &amp; unbranded 300-DPI <code>.svg</code> plots</span></div>'
    '<div style="background:rgba(2,6,23,0.7); border:1px solid rgba(16,185,129,0.28); padding:10px 12px; border-radius:10px;"><b style="color:#6ee7b7;">🔒 NDA &amp; Zero Retention:</b><br><span style="color:#cbd5e1;">Default NDA, encrypted private Drive transfer, raw .fastq/.bam purged within 24h &amp; objects wiped after 7-day revision</span></div>'
    '</div>'
    '</div>',
    unsafe_allow_html=True
)

# --- OPTION B: À LA CARTE MODULE SAMPLE CAP STRIP ---
st.markdown(
    f'<div class="t2-card" style="padding:0.85rem 1.25rem; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px; background:rgba(2,6,23,0.72);">'
    f'<div style="font-size:0.82rem; color:#e2e8f0;"><b style="color:#d8b4fe;">🧩 Need Only 1 or 2 Individual Modules? (Option B À La Carte)</b> &nbsp;&bull;&nbsp; Base module prices below cover <b>Up to 6 samples</b> &nbsp;&bull;&nbsp; Extra samples: <b style="color:#34d399;">{mod_extra_rate}</b></div>'
    f'<a href="{CHECKOUT_BASE}&mode=modules&currency={curr_code}" target="_blank" rel="noopener noreferrer" class="nav-btn-back" style="padding:6px 14px; font-size:0.78rem;">Pick Individual Modules ➔</a>'
    f'</div>',
    unsafe_allow_html=True
)

# --- KPI STRIP ---
k1, k2, k3, k4 = st.columns(4)
with k1:
    st.markdown(f'<div class="t2-kpi"><div style="font-size:0.74rem; text-transform:uppercase; color:#93c5fd; font-weight:700;">Uniquely Mapped</div><div style="font-size:1.9rem; font-weight:900; color:#ffffff; margin:4px 0;">94.6%</div><div style="font-size:0.76rem; color:#d8b4fe;">Module 1 • STAR Alignment ({m1_price} • ≤6s)</div></div>', unsafe_allow_html=True)
with k2:
    st.markdown(f'<div class="t2-kpi"><div style="font-size:0.74rem; text-transform:uppercase; color:#93c5fd; font-weight:700;">Quantified Genes</div><div style="font-size:1.9rem; font-weight:900; color:#ffffff; margin:4px 0;">19,840</div><div style="font-size:0.76rem; color:#d8b4fe;">Module 2 • FeatureCounts ({m2_price} • ≤6s)</div></div>', unsafe_allow_html=True)
with k3:
    st.markdown(f'<div class="t2-kpi"><div style="font-size:0.74rem; text-transform:uppercase; color:#93c5fd; font-weight:700;">Significant DEGs</div><div style="font-size:1.9rem; font-weight:900; color:#34d399; margin:4px 0;">1,428</div><div style="font-size:0.76rem; color:#d8b4fe;">Module 3 • DESeq2 Math ({m3_price} • ≤6s)</div></div>', unsafe_allow_html=True)
with k4:
    st.markdown(f'<div class="t2-kpi"><div style="font-size:0.74rem; text-transform:uppercase; color:#93c5fd; font-weight:700;">Top Biomarkers</div><div style="font-size:1.9rem; font-weight:900; color:#ffffff; margin:4px 0;">11 Genes</div><div style="font-size:0.76rem; color:#d8b4fe;">Module 4 • Volcano &amp; .SVG ({m4_price} • ≤6s)</div></div>', unsafe_allow_html=True)

st.write("")

# --- 5-TAB INTERACTIVE DELIVERABLE SHOWCASE ---
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    f"📊 Module 3: DESeq2 Table ({m3_price})",
    f"🌋 Module 4: Volcano & Expression ({m4_price})",
    f"🎯 Module 1: STAR Alignment ({m1_price})",
    f"🧮 Module 2: FeatureCounts ({m2_price})",
    "📝 Free Biological Interpretation Preview"
])

with tab1:
    st.markdown(
        f'<div class="t2-card">'
        f'<div style="font-size:1.1rem; font-weight:800; color:#d8b4fe; margin-bottom:4px;">📊 DESeq2 Differential Expression Deliverable (Control vs. Tumor, 3v3)</div>'
        f'<div style="font-size:0.85rem; color:#cbd5e1;">Negative binomial GLM in <code>R (DESeq2)</code> with apeglm log2FC shrinkage and BH-FDR adjusted p-values (<code>padj</code>).</div>'
        f'</div>',
        unsafe_allow_html=True
    )
    f1, f2 = st.columns(2)
    with f1:
        reg_filter = st.multiselect("Filter by Regulation Direction:", ["Upregulated", "Downregulated", "Non-Significant"], default=["Upregulated", "Downregulated", "Non-Significant"], key="deg_reg_filter")
    with f2:
        min_lfc = st.slider("Minimum Absolute |log2FoldChange|:", 0.0, 3.0, 0.0, 0.25, key="deg_lfc_slider")

    filtered_deg = df_deg[(df_deg["Regulation"].isin(reg_filter)) & (df_deg["log2FoldChange"].abs() >= float(min_lfc))].drop(columns=["neg_log10_padj"])
    st.dataframe(filtered_deg, use_container_width=True, hide_index=True)

    d_col1, d_col2 = st.columns([1.2, 2.8])
    with d_col1:
        st.download_button("📥 Download Sample DESeq2 CSV", filtered_deg.to_csv(index=False).encode("utf-8"), "GenomeTech_Tier2_DESeq2_Results.csv", "text/csv", use_container_width=True)
    with d_col2:
        st.caption("💡 Delivered with full R `DESeq2.rds` object + unbranded 300-DPI `.SVG` plots + GO/KEGG pathway summary.")

with tab2:
    v_col1, v_col2 = st.columns([1.15, 1.15], gap="large")
    with v_col1:
        st.markdown('<div class="t2-card"><div style="font-size:1.05rem; font-weight:800; color:#d8b4fe; margin-bottom:4px;">🌋 Interactive Volcano Plot (log2FC vs. -log10 padj)</div><div style="font-size:0.82rem; color:#cbd5e1;">Proliferative oncogenes (right) strongly upregulated vs. tumor suppressors (left) suppressed in Tumor samples.</div></div>', unsafe_allow_html=True)
        st.scatter_chart(df_deg, x="log2FoldChange", y="neg_log10_padj", color="Regulation", size="baseMean", height=360)
    with v_col2:
        st.markdown('<div class="t2-card"><div style="font-size:1.05rem; font-weight:800; color:#d8b4fe; margin-bottom:4px;">🔥 Mean Normalized TPM: Control vs. Tumor</div><div style="font-size:0.82rem; color:#cbd5e1;">Side-by-side TPM expression across top differentially regulated biomarkers.</div></div>', unsafe_allow_html=True)
        sig_only = df_deg[df_deg["Regulation"] != "Non-Significant"].set_index("Gene_Symbol")[["CTRL_Mean_TPM", "TUMOR_Mean_TPM"]]
        st.bar_chart(sig_only, color=["#22d3ee", "#c084fc"], height=360)

with tab3:
    s_left, s_right = st.columns([1.1, 1.4], gap="large")
    with s_left:
        st.markdown(
            f'<div class="t2-card">'
            f'<div style="font-size:1.1rem; font-weight:800; color:#d8b4fe; margin-bottom:6px;">🎯 Module 1: STAR 2-Pass Splice Alignment ({m1_price} • ≤6s)</div>'
            f'<div style="font-size:0.88rem; color:#e2e8f0; line-height:1.6;">'
            f'• <b>Mean Uniquely Mapped Reads:</b> 94.6% across 6 replicates<br>'
            f'• <b>Canonical Splice Junctions:</b> 98.2% GENCODE v44<br>'
            f'• <b>Multi-Mapping Reads:</b> &lt; 3.4%<br>'
            f'• <b>Deliverables:</b> Sorted <code>.bam</code>, <code>SJ.out.tab</code> &amp; MultiQC summary'
            f'</div></div>',
            unsafe_allow_html=True
        )
    with s_right:
        st.markdown("##### 📈 STAR Alignment Breakdown Across Cohort Replicates (%)")
        star_df = pd.DataFrame({
            "Uniquely Mapped (%)": [94.8, 94.2, 95.1, 94.5, 93.9, 95.0],
            "Multi-Mapped (%)": [3.1, 3.5, 2.9, 3.4, 3.8, 3.0],
            "Unmapped (%)": [2.1, 2.3, 2.0, 2.1, 2.3, 2.0]
        }, index=["CTRL_Rep1", "CTRL_Rep2", "CTRL_Rep3", "TUMOR_Rep1", "TUMOR_Rep2", "TUMOR_Rep3"])
        st.bar_chart(star_df, color=["#a855f7", "#22d3ee", "#334155"])

with tab4:
    q_left, q_right = st.columns([1.05, 1.45], gap="large")
    with q_left:
        st.markdown(
            f'<div class="t2-card">'
            f'<div style="font-size:1.1rem; font-weight:800; color:#d8b4fe; margin-bottom:6px;">🧮 Module 2: FeatureCounts Quantification ({m2_price} • ≤6s)</div>'
            f'<div style="font-size:0.88rem; color:#e2e8f0; line-height:1.6;">'
            f'• <b>Exonic Assignment Rate:</b> 88.4% of aligned fragments<br>'
            f'• <b>Library Protocol:</b> Reverse-stranded paired-end<br>'
            f'• <b>Deliverables:</b> Raw integer count matrix + normalized TPM table (Excel-date safe)'
            f'</div></div>',
            unsafe_allow_html=True
        )
    with q_right:
        st.markdown("##### 📋 Sample Raw Fragment Count Matrix (6 Replicates)")
        counts_preview = pd.DataFrame({
            "Gene": ["MYC", "VEGFA", "EGFR", "MKI67", "TP53", "PTEN", "CDKN1A", "GAPDH"],
            "CTRL_1": [440, 390, 650, 305, 3210, 2810, 2240, 12300],
            "CTRL_2": [465, 410, 620, 290, 3080, 2740, 2190, 12540],
            "CTRL_3": [425, 380, 660, 315, 3190, 2790, 2150, 12410],
            "TUMOR_1": [4690, 2910, 4050, 2710, 470, 520, 510, 12610],
            "TUMOR_2": [4880, 2840, 3920, 2640, 455, 495, 490, 12390],
            "TUMOR_3": [4750, 2960, 4110, 2690, 485, 515, 525, 12580],
        })
        st.dataframe(counts_preview, use_container_width=True, hide_index=True)

with tab5:
    st.markdown(
        '<div class="t2-card" style="border-color:#10b981;">'
        '<div style="font-size:1.1rem; font-weight:800; color:#34d399; margin-bottom:8px;">📝 Sample Biological &amp; Statistical Interpretation Summary (Included Free)</div>'
        '<div style="font-size:0.88rem; color:#e2e8f0; line-height:1.65;">'
        '<b>1. QC &amp; Replicate Concordance (PASS):</b> All 6 samples achieved &gt;93.9% unique STAR alignment with tight housekeeping stability (<code>GAPDH</code>, <code>ACTB</code>, <code>RPLP0</code> |log2FC| &lt; 0.15, padj &gt; 0.78), ruling out technical batch drift.<br><br>'
        '<b>2. Core Transcriptional Program:</b> Tumor replicates exhibit coordinated activation of <code>MYC</code> (+3.42 log2FC), <code>MKI67</code> (+3.15), and <code>VEGFA</code> (+2.89) paired with suppression of the <code>TP53</code>/<code>CDKN1A</code>/<code>PTEN</code> tumor-suppressor axis (padj &lt; 10<sup>-8</sup>), consistent with hyper-proliferative angiogenic signaling.<br><br>'
        '<b>3. Next Wet-Lab Step:</b> Validate top 4 upregulated markers via RT-qPCR (analyze instantly in our <b>OmicsExpress qPCR 2<sup>-&Delta;&Delta;Ct</sup> Suite</b>) or design targeted CRISPR knockouts.'
        '</div></div>',
        unsafe_allow_html=True
    )

# --- ECOSYSTEM FOOTER BAR ---
st.markdown(
    f'<div class="t2-card" style="text-align:center; padding:1rem 1.2rem; border-color:rgba(148,163,184,0.25);">'
    f'<div style="font-size:0.75rem; text-transform:uppercase; letter-spacing:0.12em; color:#94a3b8; font-weight:800; margin-bottom:8px;">Explore All GenomeTech Studio Live Services</div>'
    f'<a href="https://genometech-tier1.streamlit.app/?currency={curr_code}" target="_blank" class="ecosystem-pill">🛡️ Tier 1: Variant Calling</a>'
    f'<a href="https://genometech-tier4.streamlit.app/?currency={curr_code}" target="_blank" class="ecosystem-pill">🔬 Tier 4: Single-Cell RNA-Seq</a>'
    f'<a href="https://genometech-tier5.streamlit.app/?currency={curr_code}" target="_blank" class="ecosystem-pill">🦠 Tier 5: 16S Microbiome</a>'
    f'<a href="{MAIN_WEBSITE_URL}/#crispr-engine" target="_blank" class="ecosystem-pill">✂️ Multiplex PCR &amp; CRISPR Engine</a>'
    f'<a href="https://microtool-omics.streamlit.app/?tool=free1&currency={curr_code}" target="_blank" class="ecosystem-pill">🆓 Free Matrix &amp; Figure Tools</a>'
    f'<a href="https://microtool-omics.streamlit.app/?currency={curr_code}" target="_blank" class="ecosystem-pill">⚡ OmicsExpress (8 Live Demos)</a>'
    f'<a href="{BUILDER_URL}?currency={curr_code}" target="_blank" class="ecosystem-pill">🧮 Interactive Quote Builder</a>'
    f'</div>',
    unsafe_allow_html=True
)

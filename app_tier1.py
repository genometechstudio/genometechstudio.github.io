import streamlit as st
import pandas as pd
import numpy as np

# --- PAGE CONFIGURATION (MUST BE FIRST & ONLY CALL) ---
st.set_page_config(
    page_title="Tier 1 Live Showcase | Variant Calling (WES / Microbial WGS) — GenomeTech Studio",
    page_icon="🛡️",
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
            background: radial-gradient(circle at 50% 25%, #0c2542 0%, #061326 55%, #020617 100%);
            color: #f8fafc;
            font-family: "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
        }
        @keyframes floatCenterTier1 {
            0% { transform: translate(-50%, -50%) translateY(0px) scale(1); opacity: 0.08; }
            50% { transform: translate(-50%, -50%) translateY(-18px) scale(1.05); opacity: 0.14; }
            100% { transform: translate(-50%, -50%) translateY(0px) scale(1); opacity: 0.08; }
        }
        .center-tier1-logo {
            position: fixed; top: 52%; left: 50%; font-size: 13rem;
            pointer-events: none; z-index: 0; user-select: none;
            filter: drop-shadow(0 0 40px rgba(34, 211, 238, 0.45));
            animation: floatCenterTier1 10s ease-in-out infinite;
        }
        .t1-card {
            background: rgba(15, 23, 42, 0.86);
            backdrop-filter: blur(14px);
            border: 1px solid rgba(34, 211, 238, 0.32);
            padding: 1.35rem 1.55rem;
            border-radius: 16px;
            box-shadow: 0 14px 34px rgba(0, 0, 0, 0.45);
            margin-bottom: 1.1rem;
            position: relative; z-index: 1;
        }
        .t1-kpi {
            background: linear-gradient(135deg, rgba(15, 32, 66, 0.92), rgba(8, 145, 178, 0.22));
            border: 1px solid rgba(34, 211, 238, 0.42);
            padding: 1.1rem; border-radius: 14px; text-align: center;
            position: relative; z-index: 1;
        }
        .cohort-box {
            background: rgba(2, 6, 23, 0.82);
            border: 1px solid rgba(34, 211, 238, 0.30);
            border-radius: 14px; padding: 1rem 1.15rem;
            height: 100%; position: relative; z-index: 1;
        }
        .cohort-box-best {
            background: linear-gradient(160deg, rgba(8, 51, 68, 0.65), rgba(2, 6, 23, 0.92));
            border: 1.5px solid #22d3ee;
            border-radius: 14px; padding: 1rem 1.15rem;
            box-shadow: 0 0 24px rgba(34, 211, 238, 0.16);
            height: 100%; position: relative; z-index: 1;
        }
        .nav-btn-back {
            display: inline-flex; align-items: center; justify-content: center; gap: 6px;
            background: rgba(34, 211, 238, 0.12); color: #67e8f9 !important;
            border: 1px solid rgba(34, 211, 238, 0.48); padding: 8px 16px;
            border-radius: 999px; font-size: 0.84rem; font-weight: 800;
            text-decoration: none !important; transition: all 0.2s ease;
        }
        .nav-btn-back:hover { background: #22d3ee; color: #020617 !important; }
        .nav-btn-order {
            display: inline-flex; align-items: center; justify-content: center; gap: 6px;
            background: linear-gradient(90deg, #06b6d4, #10b981); color: #020617 !important;
            padding: 8px 18px; border-radius: 999px; font-size: 0.84rem; font-weight: 900;
            text-decoration: none !important; box-shadow: 0 6px 20px rgba(34, 211, 238, 0.32);
        }
        .cohort-cta {
            display: block; text-align: center; margin-top: 10px;
            background: rgba(34, 211, 238, 0.15); color: #67e8f9 !important;
            border: 1px solid rgba(34, 211, 238, 0.45); padding: 7px 12px;
            border-radius: 8px; font-size: 0.8rem; font-weight: 800;
            text-decoration: none !important;
        }
        .cohort-cta:hover { background: #22d3ee; color: #020617 !important; }
        .ecosystem-pill {
            display: inline-block; background: rgba(15, 23, 42, 0.9);
            border: 1px solid rgba(148, 163, 184, 0.28); color: #cbd5e1 !important;
            padding: 6px 13px; border-radius: 999px; font-size: 0.78rem; font-weight: 700;
            text-decoration: none !important; margin: 3px;
        }
        .ecosystem-pill:hover { border-color: #34d399; color: #ffffff !important; }
        div.stDownloadButton > button {
            background: linear-gradient(90deg, #06b6d4, #10b981) !important;
            color: #020617 !important; font-weight: 800 !important;
            border: none !important; border-radius: 10px !important;
        }
        .gts-brand { text-decoration: none; display: flex; align-items: center; gap: 8px; }
        @media (max-width: 768px) {
            .center-tier1-logo { font-size: 7rem !important; }
            .t1-card { padding: 1rem !important; }
            .t1-title { font-size: 1.4rem !important; line-height: 1.2 !important; }
            .cohort-box, .cohort-box-best { margin-bottom: 0.75rem !important; }
            .nav-btn-back, .nav-btn-order { font-size: 0.78rem !important; padding: 7px 12px !important; }
        }
    </style>
    <div class="center-tier1-logo">🛡️</div>
    """,
    unsafe_allow_html=True
)

# --- LIVE LINKS ---
MAIN_WEBSITE_URL = "https://genometechstudio.github.io"
CHECKOUT_BASE = "https://genometech-checkout.streamlit.app/?tier=1"
BUILDER_URL = "https://genometechstudio.github.io/builder.html"

# --- DUAL CURRENCY SYNC ---
if "currency" not in st.session_state:
    url_curr = str(st.query_params.get("currency", "USD")).strip().upper()
    st.session_state.currency = "INR" if url_curr == "INR" else "USD"

is_inr = (st.session_state.get("currency", "USD") == "INR")
curr_code = "INR" if is_inr else "USD"

# Winter Launch Sample-Tiered Prices (100% synced with index.html, builder.html & app_checkout.py)
p1_sale, p1_reg = ("₹3,349", "₹3,499") if is_inr else ("$105", "$115")
p3_sale, p3_reg = ("₹8,499", "₹8,749") if is_inr else ("$275", "$290")
p6_sale, p6_reg = ("₹11,499", "₹11,899") if is_inr else ("$360", "$380")
p_extra = "+₹1,800 / sample" if is_inr else "+$55 / sample"

# À La Carte Module Prices (synced with app_checkout.py)
m1_price = "₹1,999" if is_inr else "$55"
m2_price = "₹4,499" if is_inr else "$145"
m3_price = "₹3,499" if is_inr else "$115"
m4_price = "₹2,499" if is_inr else "$85"
mod_extra_rate = "+₹450 / extra sample / module" if is_inr else "+$15 / extra sample / module"

# --- PRE-LOADED DEMO ANNOTATED VARIANT DATA ---
@st.cache_data
def get_tier1_demo_data():
    variants = [
        {"Gene": "BRCA1", "Chrom": "chr17", "Position": 43094464, "rsID": "rs80357906", "Ref>Alt": "G > A", "Variant_Type": "SNP", "Consequence": "Missense_Variant", "ClinVar_Classification": "Pathogenic", "Read_Depth_DP": 184, "Quality_QUAL": 99.8, "Allele_Freq_AF": 0.48},
        {"Gene": "TP53", "Chrom": "chr17", "Position": 7674220, "rsID": "rs28934578", "Ref>Alt": "C > T", "Variant_Type": "SNP", "Consequence": "Stop_Gained", "ClinVar_Classification": "Pathogenic", "Read_Depth_DP": 210, "Quality_QUAL": 99.9, "Allele_Freq_AF": 0.52},
        {"Gene": "EGFR", "Chrom": "chr7", "Position": 55191822, "rsID": "rs121434568", "Ref>Alt": "T > G", "Variant_Type": "SNP", "Consequence": "Missense_Variant", "ClinVar_Classification": "Pathogenic", "Read_Depth_DP": 162, "Quality_QUAL": 98.7, "Allele_Freq_AF": 0.41},
        {"Gene": "BRCA2", "Chrom": "chr13", "Position": 32340301, "rsID": "rs80359550", "Ref>Alt": "CTT > C", "Variant_Type": "Indel", "Consequence": "Frameshift_Variant", "ClinVar_Classification": "Pathogenic", "Read_Depth_DP": 145, "Quality_QUAL": 97.4, "Allele_Freq_AF": 0.49},
        {"Gene": "KRAS", "Chrom": "chr12", "Position": 25245350, "rsID": "rs121913529", "Ref>Alt": "C > A", "Variant_Type": "SNP", "Consequence": "Missense_Variant", "ClinVar_Classification": "Likely Pathogenic", "Read_Depth_DP": 195, "Quality_QUAL": 99.2, "Allele_Freq_AF": 0.36},
        {"Gene": "PIK3CA", "Chrom": "chr3", "Position": 179234297, "rsID": "rs121913279", "Ref>Alt": "A > G", "Variant_Type": "SNP", "Consequence": "Missense_Variant", "ClinVar_Classification": "Likely Pathogenic", "Read_Depth_DP": 172, "Quality_QUAL": 98.5, "Allele_Freq_AF": 0.44},
        {"Gene": "PTEN", "Chrom": "chr10", "Position": 87933147, "rsID": "rs121909224", "Ref>Alt": "G > T", "Variant_Type": "SNP", "Consequence": "Splice_Donor", "ClinVar_Classification": "Likely Pathogenic", "Read_Depth_DP": 138, "Quality_QUAL": 96.9, "Allele_Freq_AF": 0.50},
        {"Gene": "ATM", "Chrom": "chr11", "Position": 108236086, "rsID": "rs587779872", "Ref>Alt": "C > G", "Variant_Type": "SNP", "Consequence": "Missense_Variant", "ClinVar_Classification": "VUS (Uncertain)", "Read_Depth_DP": 119, "Quality_QUAL": 94.1, "Allele_Freq_AF": 0.29},
        {"Gene": "ALK", "Chrom": "chr2", "Position": 29220829, "rsID": "rs373945110", "Ref>Alt": "G > A", "Variant_Type": "SNP", "Consequence": "Missense_Variant", "ClinVar_Classification": "VUS (Uncertain)", "Read_Depth_DP": 128, "Quality_QUAL": 95.3, "Allele_Freq_AF": 0.33},
        {"Gene": "APC", "Chrom": "chr5", "Position": 112839514, "rsID": "rs137854573", "Ref>Alt": "A > AT", "Variant_Type": "Indel", "Consequence": "Frameshift_Variant", "ClinVar_Classification": "Pathogenic", "Read_Depth_DP": 156, "Quality_QUAL": 98.1, "Allele_Freq_AF": 0.47},
        {"Gene": "BRAF", "Chrom": "chr7", "Position": 140753336, "rsID": "rs113488022", "Ref>Alt": "A > T", "Variant_Type": "SNP", "Consequence": "Missense_Variant", "ClinVar_Classification": "Pathogenic", "Read_Depth_DP": 224, "Quality_QUAL": 99.9, "Allele_Freq_AF": 0.51},
        {"Gene": "ERBB2", "Chrom": "chr17", "Position": 39724728, "rsID": "rs1050189", "Ref>Alt": "C > T", "Variant_Type": "SNP", "Consequence": "Synonymous_Variant", "ClinVar_Classification": "Benign", "Read_Depth_DP": 190, "Quality_QUAL": 99.1, "Allele_Freq_AF": 0.98},
        {"Gene": "MLH1", "Chrom": "chr3", "Position": 37053568, "rsID": "rs63750217", "Ref>Alt": "G > A", "Variant_Type": "SNP", "Consequence": "Missense_Variant", "ClinVar_Classification": "Likely Pathogenic", "Read_Depth_DP": 149, "Quality_QUAL": 97.8, "Allele_Freq_AF": 0.46},
        {"Gene": "MSH2", "Chrom": "chr2", "Position": 47414421, "rsID": "rs267607911", "Ref>Alt": "T > C", "Variant_Type": "SNP", "Consequence": "Intron_Variant", "ClinVar_Classification": "Benign", "Read_Depth_DP": 167, "Quality_QUAL": 98.4, "Allele_Freq_AF": 0.95},
    ]
    return pd.DataFrame(variants)

df_variants = get_tier1_demo_data()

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
        f'<div style="font-size:0.75rem; text-transform:uppercase; letter-spacing:0.14em; color:#22d3ee; font-weight:800;">❄️ Winter Launch Live Demo • Tier 1 Genomics • 2–3 Working Days</div>'
        f'<div class="t1-title" style="font-size:1.95rem; font-weight:900; color:#ffffff; letter-spacing:-0.02em;">Variant Calling <span style="color:#22d3ee;">(WES / Microbial WGS)</span></div>'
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
        key="t1_header_curr"
    )
    if curr_choice != st.session_state.currency:
        st.session_state.currency = curr_choice
        st.query_params["currency"] = curr_choice
        st.rerun()

    checkout_url_6 = f"{CHECKOUT_BASE}&samples=6&currency={curr_code}"
    st.markdown(
        f'<div style="display:flex; justify-content:flex-end; align-items:center; gap:8px; padding-top:4px; flex-wrap:wrap;">'
        f'<a href="{MAIN_WEBSITE_URL}" target="_blank" rel="noopener noreferrer" class="nav-btn-back">← Website</a>'
        f'<a href="{checkout_url_6}" target="_blank" rel="noopener noreferrer" class="nav-btn-order">Free Spot-QC / Order Tier 1 ({p1_sale}–{p6_sale}) ➔</a>'
        f'</div>',
        unsafe_allow_html=True
    )

st.markdown("<hr style='border-color: rgba(34, 211, 238, 0.25); margin: 0.65rem 0 1rem 0;'>", unsafe_allow_html=True)

# --- WINTER LAUNCH SAMPLE-TIERED PRICING & PAYMENT OPTIONS STRIP (1 / 3 / 6 SAMPLES) ---
st.markdown(
    f'<div class="t1-card" style="background:linear-gradient(90deg, rgba(8,51,68,0.55), rgba(15,23,42,0.92)); padding:1.1rem 1.4rem;">'
    f'<div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; margin-bottom:10px;">'
    f'<span style="font-size:0.86rem; font-weight:900; color:#67e8f9; text-transform:uppercase; letter-spacing:0.08em;">❄️ Tier 1 Winter Launch Pricing (Dec 25 – Jan 15) &bull; Extra Sample: {p_extra}</span>'
    f'<span style="font-size:0.78rem; color:#a7f3d0; font-weight:700;">✓ Free Spot-QC (&le;2 Samples) Before Payment &bull; ✓ 2–3 Working Days &bull; ✓ 1 Free Revision (7 Days)</span>'
    f'</div>'
    f'<div style="font-size:0.78rem; color:#94a3b8;">'
    f'<b style="color:#e2e8f0;">Payment Options:</b> '
    + (
        '🇮🇳 <b>0%-Fee Direct UPI QR / Institutional NEFT</b> (Proforma Invoice available) or Razorpay Card/UPI • <b>30% advance only after Free Spot-QC (&le;2 Samples)</b>, 70% upon completion.'
        if is_inr else
        '🌐 <b>International Cards (Visa / Mastercard / Amex via Razorpay)</b> with auto-currency conversion or Direct Institutional Invoice • <b>30% advance only after Free Spot-QC (&le;2 Samples)</b>, 70% upon completion.'
    )
    + f' &nbsp;|&nbsp; <b style="color:#cbd5e1;">Scope Guardrail:</b> Targeted Panels, Microbial WGS, or Human WES (&le;10 GB/sample).'
    f'</div>'
    f'</div>',
    unsafe_allow_html=True
)

c1, c3, c6 = st.columns(3)
with c1:
    st.markdown(
        f'<div class="cohort-box">'
        f'<div style="font-size:0.74rem; font-weight:800; color:#67e8f9; text-transform:uppercase;">1 Sample &bull; Pilot</div>'
        f'<div style="font-size:1.55rem; font-weight:900; color:#ffffff; margin:2px 0;">{p1_sale} <span style="font-size:0.85rem; color:#64748b; text-decoration:line-through; font-weight:600;">{p1_reg}</span></div>'
        f'<div style="font-size:0.78rem; color:#94a3b8;"><b style="color:#67e8f9;">Services:</b> FastQC, trimming, BWA-MEM alignment, variant calling & ClinVar/VEP annotation<br><span style="display:block; margin-top:4px; color:#a7f3d0;"><b style="color:#34d399;">Files:</b> MultiQC .html, sorted .bam/.bai, filtered .vcf.gz, annotated variant .csv/.xlsx, QC .svg, Methods & QC Summary</span></div>'
        f'<a href="{CHECKOUT_BASE}&samples=1&currency={curr_code}" target="_blank" rel="noopener noreferrer" class="cohort-cta">Start 1-Sample Pilot ➔</a>'
        f'</div>',
        unsafe_allow_html=True
    )
with c3:
    st.markdown(
        f'<div class="cohort-box">'
        f'<div style="font-size:0.74rem; font-weight:800; color:#67e8f9; text-transform:uppercase;">3 Samples &bull; Trio / Cohort</div>'
        f'<div style="font-size:1.55rem; font-weight:900; color:#ffffff; margin:2px 0;">{p3_sale} <span style="font-size:0.85rem; color:#64748b; text-decoration:line-through; font-weight:600;">{p3_reg}</span></div>'
        f'<div style="font-size:0.78rem; color:#94a3b8;"><b style="color:#67e8f9;">Services:</b> Full Tier 1 pipeline + trio / 3-sample comparative variant matrix<br><span style="display:block; margin-top:4px; color:#a7f3d0;"><b style="color:#34d399;">Files:</b> All 1-sample files + merged comparative variant .csv/.xlsx, shared/unique mutation .svg plots, Interpretation & Methods</span></div>'
        f'<a href="{CHECKOUT_BASE}&samples=3&currency={curr_code}" target="_blank" rel="noopener noreferrer" class="cohort-cta">Start 3-Sample Cohort ➔</a>'
        f'</div>',
        unsafe_allow_html=True
    )
with c6:
    st.markdown(
        f'<div class="cohort-box-best">'
        f'<div style="font-size:0.74rem; font-weight:800; color:#34d399; text-transform:uppercase;">6 Samples &bull; Best Value Cohort</div>'
        f'<div style="font-size:1.55rem; font-weight:900; color:#ffffff; margin:2px 0;">{p6_sale} <span style="font-size:0.85rem; color:#64748b; text-decoration:line-through; font-weight:600;">{p6_reg}</span></div>'
        f'<div style="font-size:0.78rem; color:#cbd5e1;"><b style="color:#67e8f9;">Services:</b> Full cohort joint calling, pathogenicity prioritization & mutation spectrum<br><span style="display:block; margin-top:4px; color:#a7f3d0;"><b style="color:#34d399;">Files:</b> All 3-sample files + joint-called cohort .vcf.gz, 300-DPI .svg lollipop/depth pack, Full Interpretation & Methods</span></div>'
        f'<a href="{CHECKOUT_BASE}&samples=6&currency={curr_code}" target="_blank" rel="noopener noreferrer" class="cohort-cta" style="background:#22d3ee; color:#020617 !important;">Start 6-Sample Study ➔</a>'
        f'</div>',
        unsafe_allow_html=True
    )

st.write("")

# --- INCLUDED FREE DELIVERABLES & BIOLOGICAL INTERPRETATION PREVIEW ---
st.markdown(
    '<div class="t1-card">'
    '<div style="font-size:1.05rem; font-weight:800; color:#67e8f9; margin-bottom:8px;">🔬 Included Free With Every Tier 1 Delivery (Live Demo: Human Oncology Exome GRCh38)</div>'
    '<div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(210px, 1fr)); gap:10px; font-size:0.82rem; margin-bottom:10px;">'
    '<div style="background:rgba(2,6,23,0.7); border:1px solid rgba(34,211,238,0.28); padding:10px 12px; border-radius:10px;"><b style="color:#67e8f9;">📝 Biological Interpretation:</b><br><span style="color:#cbd5e1;">Plain-English summary of pathogenic hits, Ti/Tv QC verdict &amp; ACMG tiering</span></div>'
    '<div style="background:rgba(2,6,23,0.7); border:1px solid rgba(16,185,129,0.28); padding:10px 12px; border-radius:10px;"><b style="color:#6ee7b7;">📄 Manuscript Methods:</b><br><span style="color:#cbd5e1;">Ready-to-paste paragraph with exact BWA-MEM, BCFtools &amp; GRCh38 versions</span></div>'
    '<div style="background:rgba(2,6,23,0.7); border:1px solid rgba(34,211,238,0.28); padding:10px 12px; border-radius:10px;"><b style="color:#67e8f9;">📂 Raw Objects + .SVG:</b><br><span style="color:#cbd5e1;">Indexed <code>.bam</code>, filtered <code>.vcf.gz</code>, annotated variant <code>.csv</code> &amp; unbranded 300-DPI <code>.svg</code></span></div>'
    '<div style="background:rgba(2,6,23,0.7); border:1px solid rgba(16,185,129,0.28); padding:10px 12px; border-radius:10px;"><b style="color:#6ee7b7;">🔒 NDA &amp; Zero Retention:</b><br><span style="color:#cbd5e1;">Default NDA, encrypted private Drive transfer, raw .fastq/.bam purged within 24h &amp; objects wiped after 7-day revision</span></div>'
    '</div>'
    '</div>',
    unsafe_allow_html=True
)

# --- OPTION B: À LA CARTE MODULE SAMPLE CAP STRIP ---
st.markdown(
    f'<div class="t1-card" style="padding:0.85rem 1.25rem; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px; background:rgba(2,6,23,0.72);">'
    f'<div style="font-size:0.82rem; color:#e2e8f0;"><b style="color:#67e8f9;">🧩 Need Only 1 or 2 Individual Modules? (Option B À La Carte)</b> &nbsp;&bull;&nbsp; Base module prices below cover <b>Up to 6 samples</b> &nbsp;&bull;&nbsp; Extra samples: <b style="color:#34d399;">{mod_extra_rate}</b></div>'
    f'<a href="{CHECKOUT_BASE}&mode=modules&currency={curr_code}" target="_blank" rel="noopener noreferrer" class="nav-btn-back" style="padding:6px 14px; font-size:0.78rem;">Pick Individual Modules ➔</a>'
    f'</div>',
    unsafe_allow_html=True
)

# --- TOP-LEVEL DEMO COHORT KPI METRICS ---
k1, k2, k3, k4 = st.columns(4)
with k1:
    st.markdown(f'<div class="t1-kpi"><div style="font-size:0.74rem; text-transform:uppercase; color:#93c5fd; font-weight:700;">Clean Bases (Q30+)</div><div style="font-size:1.9rem; font-weight:900; color:#ffffff; margin:4px 0;">96.8%</div><div style="font-size:0.76rem; color:#67e8f9;">Module 1 • FastQC &amp; Trimming ({m1_price} • ≤6s)</div></div>', unsafe_allow_html=True)
with k2:
    st.markdown(f'<div class="t1-kpi"><div style="font-size:0.74rem; text-transform:uppercase; color:#93c5fd; font-weight:700;">GRCh38 Mapped Reads</div><div style="font-size:1.9rem; font-weight:900; color:#ffffff; margin:4px 0;">99.4%</div><div style="font-size:0.76rem; color:#67e8f9;">Module 2 • BWA-MEM Alignment ({m2_price} • ≤6s)</div></div>', unsafe_allow_html=True)
with k3:
    st.markdown(f'<div class="t1-kpi"><div style="font-size:0.74rem; text-transform:uppercase; color:#93c5fd; font-weight:700;">Mean Target Depth</div><div style="font-size:1.9rem; font-weight:900; color:#ffffff; margin:4px 0;">168x</div><div style="font-size:0.76rem; color:#67e8f9;">Module 3 • BCFtools Calling ({m3_price} • ≤6s)</div></div>', unsafe_allow_html=True)
with k4:
    st.markdown(f'<div class="t1-kpi"><div style="font-size:0.74rem; text-transform:uppercase; color:#93c5fd; font-weight:700;">Actionable Variants</div><div style="font-size:1.9rem; font-weight:900; color:#34d399; margin:4px 0;">14</div><div style="font-size:0.76rem; color:#67e8f9;">Module 4 • Variant CSV ({m4_price} • ≤6s)</div></div>', unsafe_allow_html=True)

st.write("")

# --- 5-TAB INTERACTIVE DELIVERABLE SHOWCASE (INCLUDES SAMPLE BIOLOGICAL INTERPRETATION) ---
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    f"📋 Module 4: Annotated Variant CSV ({m4_price})",
    f"🧼 Module 1: FastQC & Trimming ({m1_price})",
    f"🎯 Module 2: BWA-MEM Alignment ({m2_price})",
    f"🧬 Module 3: BCFtools Calling ({m3_price})",
    "📝 Free Biological Interpretation Preview"
])

with tab1:
    st.markdown(
        f'<div class="t1-card">'
        f'<div style="font-size:1.1rem; font-weight:800; color:#67e8f9; margin-bottom:4px;">📋 Module 4: Annotated Variant CSV &amp; Summary (À La Carte: {m4_price} | Included in Bundle)</div>'
        f'<div style="font-size:0.85rem; color:#cbd5e1;">Filter pathogenic mutations, read depth (DP), and allele frequencies (AF) live — delivered as clean Excel/CSV alongside annotated <code>.vcf.gz</code>.</div>'
        f'</div>',
        unsafe_allow_html=True
    )
    fcol1, fcol2, fcol3 = st.columns(3)
    with fcol1:
        selected_sig = st.multiselect("Filter by ClinVar Classification:", ["Pathogenic", "Likely Pathogenic", "VUS (Uncertain)", "Benign"], default=["Pathogenic", "Likely Pathogenic", "VUS (Uncertain)", "Benign"])
    with fcol2:
        selected_vtype = st.multiselect("Filter by Variant Type:", ["SNP", "Indel"], default=["SNP", "Indel"])
    with fcol3:
        min_dp = st.slider("Minimum Read Depth (DP):", 100, 220, 110, 10)

    filtered_df = df_variants[
        (df_variants["ClinVar_Classification"].isin(selected_sig)) &
        (df_variants["Variant_Type"].isin(selected_vtype)) &
        (df_variants["Read_Depth_DP"] >= min_dp)
    ]
    st.dataframe(filtered_df, use_container_width=True, hide_index=True)

    dl_col, info_col = st.columns([1.2, 2.8])
    with dl_col:
        st.download_button("📥 Download Sample Annotated CSV", filtered_df.to_csv(index=False).encode("utf-8"), "GenomeTech_Tier1_Sample_Annotated_Variants.csv", "text/csv", use_container_width=True)
    with info_col:
        st.caption("💡 Annotated against ClinVar, dbSNP rsIDs, gnomAD AF, and Ensembl VEP consequence models.")

with tab2:
    c_left, c_right = st.columns([1.1, 1.4], gap="large")
    with c_left:
        st.markdown(
            f'<div class="t1-card">'
            f'<div style="font-size:1.1rem; font-weight:800; color:#67e8f9; margin-bottom:6px;">🧼 Module 1: FastQC &amp; Adapter Trimming ({m1_price} • ≤6s)</div>'
            f'<div style="font-size:0.88rem; color:#e2e8f0; line-height:1.6;">'
            f'• <b>Raw Input Reads:</b> 48,200,000 paired reads<br>'
            f'• <b>Post-Trim Clean Reads:</b> 47,650,000 (98.8% retained)<br>'
            f'• <b>Mean Phred Score:</b> Q36.4 across 150 bp read length<br>'
            f'• <b>Deliverables:</b> MultiQC <code>.html</code> report + trimmed <code>.fastq.gz</code>'
            f'</div></div>',
            unsafe_allow_html=True
        )
    with c_right:
        st.markdown("##### 📈 Phred Base Quality Score Across Read Position (Pre vs. Post Trimming)")
        positions = [f"Pos {i}bp" for i in range(10, 151, 10)]
        qc_df = pd.DataFrame({
            "Post-Trim Clean Reads (Q-Score)": [38.2, 38.5, 38.4, 38.1, 37.9, 37.8, 37.5, 37.2, 36.9, 36.6, 36.2, 35.8, 35.4, 35.1, 34.8],
            "Raw Unfiltered Reads (Q-Score)": [36.0, 36.2, 35.8, 35.1, 34.2, 33.0, 31.8, 30.5, 29.1, 27.8, 26.2, 24.5, 22.8, 20.4, 18.9]
        }, index=positions)
        st.line_chart(qc_df, color=["#22d3ee", "#64748b"])

with tab3:
    a_left, a_right = st.columns([1.1, 1.4], gap="large")
    with a_left:
        st.markdown(
            f'<div class="t1-card">'
            f'<div style="font-size:1.1rem; font-weight:800; color:#67e8f9; margin-bottom:6px;">🎯 Module 2: BWA-MEM Reference Alignment ({m2_price} • ≤6s)</div>'
            f'<div style="font-size:0.88rem; color:#e2e8f0; line-height:1.6;">'
            f'• <b>Reference Build:</b> Human GRCh38.p14<br>'
            f'• <b>Properly Paired Reads:</b> 98.9%<br>'
            f'• <b>Target Exome Coverage (&ge;50x):</b> 97.6% of target regions<br>'
            f'• <b>Deliverables:</b> Coordinate-sorted &amp; indexed <code>.bam</code> / <code>.bai</code> + flagstat metrics'
            f'</div></div>',
            unsafe_allow_html=True
        )
    with a_right:
        st.markdown("##### 📊 Mean Sequencing Depth (x) Across Target Chromosomes")
        cov_df = pd.DataFrame({"Mean Coverage Depth (x)": [184, 167, 172, 156, 193, 138, 119, 195, 145, 202]}, index=["chr2", "chr3", "chr5", "chr7", "chr10", "chr11", "chr12", "chr13", "chr17", "chr19"])
        st.bar_chart(cov_df, color="#22d3ee")

with tab4:
    v_left, v_right = st.columns([1.1, 1.4], gap="large")
    with v_left:
        st.markdown(
            f'<div class="t1-card">'
            f'<div style="font-size:1.1rem; font-weight:800; color:#67e8f9; margin-bottom:6px;">🧬 Module 3: BCFtools / GATK Variant Calling ({m3_price} • ≤6s)</div>'
            f'<div style="font-size:0.88rem; color:#e2e8f0; line-height:1.6;">'
            f'• <b>Ti/Tv Ratio:</b> 2.84 (Expected Exome Benchmark: ~2.8)<br>'
            f'• <b>Quality Cutoffs:</b> QUAL &ge; 30, Read Depth DP &ge; 20, VAF &ge; 5%<br>'
            f'• <b>Deliverables:</b> Compressed &amp; indexed <code>.vcf.gz</code> + unbranded 300-DPI <code>.svg</code> spectrum plots'
            f'</div></div>',
            unsafe_allow_html=True
        )
    with v_right:
        st.markdown("##### 🔬 Nucleotide Substitution Spectrum in Demo Cohort")
        sub_df = pd.DataFrame({"Variant Count": [420, 395, 115, 98, 84, 76]}, index=["C>T / G>A", "T>C / A>G", "C>A / G>T", "C>G / G>C", "T>A / A>T", "T>G / A>C"])
        st.bar_chart(sub_df, color="#10b981")

with tab5:
    st.markdown(
        '<div class="t1-card" style="border-color:#10b981;">'
        '<div style="font-size:1.1rem; font-weight:800; color:#34d399; margin-bottom:8px;">📝 Sample Biological &amp; Statistical Interpretation Summary (Included Free)</div>'
        '<div style="font-size:0.88rem; color:#e2e8f0; line-height:1.65;">'
        '<b>1. Sequencing QC Verdict (PASS):</b> 96.8% Q30 bases and 99.4% alignment to GRCh38 with 168x mean target depth and an exome Ti/Tv ratio of 2.84 confirm high library integrity with negligible PCR artifact bias.<br><br>'
        '<b>2. High-Priority Actionable Findings:</b> Six ClinVar <i>Pathogenic</i> variants passed stringent depth (&ge;145x) and allele-frequency filters, including a heterozygous nonsense mutation in <code>TP53</code> (AF 0.52, DP 210x), canonical <code>BRAF</code> missense substitution (AF 0.51), and frameshift Indels in <code>BRCA2</code> and <code>APC</code>.<br><br>'
        '<b>3. Recommended Follow-Up:</b> Confirm <code>BRCA1/2</code> and <code>TP53</code> hits via targeted Sanger or our <b>Biophysical Multiplex PCR &amp; CRISPR Engine</b> before downstream functional validation.'
        '</div>'
        '</div>',
        unsafe_allow_html=True
    )

# --- ECOSYSTEM FOOTER BAR (REPRESENTS ALL GENOMETECH SERVICES) ---
st.markdown(
    f'<div class="t1-card" style="text-align:center; padding:1rem 1.2rem; border-color:rgba(148,163,184,0.25);">'
    f'<div style="font-size:0.75rem; text-transform:uppercase; letter-spacing:0.12em; color:#94a3b8; font-weight:800; margin-bottom:8px;">Explore All GenomeTech Studio Live Services</div>'
    f'<a href="https://genometech-tier2.streamlit.app/?currency={curr_code}" target="_blank" class="ecosystem-pill">🧬 Tier 2: Bulk RNA-Seq</a>'
    f'<a href="https://genometech-tier4.streamlit.app/?currency={curr_code}" target="_blank" class="ecosystem-pill">🔬 Tier 4: Single-Cell RNA-Seq</a>'
    f'<a href="https://genometech-tier5.streamlit.app/?currency={curr_code}" target="_blank" class="ecosystem-pill">🦠 Tier 5: 16S Microbiome</a>'
    f'<a href="{MAIN_WEBSITE_URL}/#crispr-engine" target="_blank" class="ecosystem-pill">✂️ Multiplex PCR &amp; CRISPR Engine</a>'
    f'<a href="https://microtool-omics.streamlit.app/?tool=free1&currency={curr_code}" target="_blank" class="ecosystem-pill">🆓 Free Matrix &amp; Figure Tools</a>'
    f'<a href="https://microtool-omics.streamlit.app/?currency={curr_code}" target="_blank" class="ecosystem-pill">⚡ OmicsExpress (8 Live Demos)</a>'
    f'<a href="{BUILDER_URL}?currency={curr_code}" target="_blank" class="ecosystem-pill">🧮 Interactive Quote Builder</a>'
    f'</div>',
    unsafe_allow_html=True
)

import streamlit as st
import requests
import json
import os
import re
import urllib.parse
import time
from datetime import datetime

# --- PAGE CONFIGURATION (MUST BE FIRST STREAMLIT COMMAND) ---
st.set_page_config(
    page_title="GenoStack Services | Checkout & Free QC Portal",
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
    </style>
    """,
    unsafe_allow_html=True
)

# ==========================================
# INDIA DIRECT PAYMENT CONFIG (STREAMLIT SECRETS ONLY — SAFE FOR PUBLIC REPO)
# ==========================================
INDIA_UPI_ID = st.secrets.get("INDIA_UPI_ID", "")
INDIA_PAYEE_NAME = st.secrets.get("INDIA_PAYEE_NAME", "GenomeTech Studio")
INDIA_BANK_HOLDER = st.secrets.get("INDIA_BANK_HOLDER", "GenomeTech Studio")
INDIA_BANK_ACC = st.secrets.get("INDIA_BANK_ACC", "Available on Proforma Invoice")
INDIA_BANK_IFSC = st.secrets.get("INDIA_BANK_IFSC", "Available on Proforma Invoice")
INDIA_BANK_NAME = st.secrets.get("INDIA_BANK_NAME", "Available on Proforma Invoice")

# --- LIVE ENDPOINTS ---
SHEET_ID = st.secrets["SHEET_ID"]
APPS_SCRIPT_URL = st.secrets["APPS_SCRIPT_URL"]
MAIN_WEBSITE_URL = "https://genometechstudio.github.io"

# Optional Razorpay API credentials for dynamic exact-amount USD payment links
RAZORPAY_KEY_ID = st.secrets.get("razorpay", {}).get("key_id", "") if "razorpay" in st.secrets else ""
RAZORPAY_KEY_SECRET = st.secrets.get("razorpay", {}).get("key_secret", "") if "razorpay" in st.secrets else ""

# --- TIER 1, 2, 4, 5 WINTER LAUNCH SAMPLE-TIERED CATALOG (100% SYNCED WITH index.html & builder.html) ---
TIER_CATALOG = {
    "Tier 1": {
        "name": "Tier 1: Variant Calling (WES / Microbial WGS / Panels)",
        "logo": "🛡️",
        "tat": "2–3 Working Days",
        "module_base_cap": 6,
        "module_cap_label": "Up to 6 samples",
        "module_extra_usd": 15,
        "module_extra_inr": 450,
        "guardrail": "Applies to Targeted Panels, Microbial WGS, or Human WES (≤10 GB/sample). Deep Human 30× WGS is quoted separately.",
        "extra_usd": 55,
        "extra_inr": 1800,
        "cohorts": {
            1: {
                "label": "1 Sample (Pilot / Single Genome)",
                "services_run": "FastQC, trimming, BWA-MEM alignment, variant calling & ClinVar/VEP annotation",
                "files_delivered": "MultiQC .html, sorted .bam/.bai, filtered .vcf.gz, annotated variant .csv/.xlsx, QC .svg, Methods & QC Summary",
                "usd": 105, "usd_reg": 115, "inr": 3349, "inr_reg": 3499
            },
            3: {
                "label": "3 Samples (Trio / Small Cohort)",
                "services_run": "Full Tier 1 pipeline + trio / 3-sample comparative variant matrix",
                "files_delivered": "All 1-sample files + merged comparative variant .csv/.xlsx, shared/unique mutation .svg plots, Interpretation & Methods",
                "usd": 275, "usd_reg": 290, "inr": 8499, "inr_reg": 8749
            },
            6: {
                "label": "6 Samples (Full Cohort Joint Calling)",
                "services_run": "Full cohort joint calling, pathogenicity prioritization & mutation spectrum",
                "files_delivered": "All 3-sample files + joint-called cohort .vcf.gz, 300-DPI .svg lollipop/depth pack, Full Interpretation & Methods",
                "usd": 360, "usd_reg": 380, "inr": 11499, "inr_reg": 11899
            },
        },
        "services": [
            {"name": "FastQC & Trimming", "files": "MultiQC .html + trimmed .fastq.gz + QC .svg", "price": 55, "price_inr": 1999},
            {"name": "BWA-MEM Alignment", "files": "Coordinate-sorted .bam / .bai + flagstat & depth .svg", "price": 145, "price_inr": 4499},
            {"name": "BCFtools / GATK Variant Calling", "files": "Filtered .vcf.gz + Ti/Tv & substitution spectrum .svg", "price": 115, "price_inr": 3499},
            {"name": "VCF-to-CSV Variant Annotation", "files": "Annotated ClinVar/VEP variant .csv/.xlsx + Interpretation", "price": 85, "price_inr": 2499},
        ]
    },
    "Tier 2": {
        "name": "Tier 2: Transcriptomics (Bulk RNA-Seq Suite)",
        "logo": "🧬",
        "tat": "2–3 Working Days",
        "module_base_cap": 6,
        "module_cap_label": "Up to 6 samples",
        "module_extra_usd": 15,
        "module_extra_inr": 450,
        "guardrail": "Covers ≤30M paired reads (≤6 GB) per sample. Statistically robust DESeq2 DEG calls require 6+ samples (3v3).",
        "extra_usd": 55,
        "extra_inr": 1800,
        "cohorts": {
            1: {
                "label": "1 Sample (FastQC + Alignment + Counts)",
                "services_run": "FastQC, adapter trimming, STAR 2-pass alignment & FeatureCounts quant",
                "files_delivered": "MultiQC .html, sorted .bam, raw count .csv, normalized TPM/FPKM .xlsx, QC .svg, Methods & QC Verdict",
                "usd": 79, "usd_reg": 85, "inr": 2349, "inr_reg": 2499
            },
            3: {
                "label": "3 Samples (Pilot Expression + PCA + QC)",
                "services_run": "Full alignment + multi-sample expression matrix, PCA & correlation QC",
                "files_delivered": "All 1-sample files + merged count/TPM .xlsx, PCA & sample-correlation .svg plots, Pilot Interpretation & Methods",
                "usd": 210, "usd_reg": 225, "inr": 6699, "inr_reg": 6949
            },
            6: {
                "label": "6 Samples (Full 3v3 DESeq2 + Pathways)",
                "services_run": "Full DESeq2 differential math (apeglm + BH-FDR) & GO/KEGG pathways",
                "files_delivered": "All 3-sample files + DESeq2 .rds, full DEG .xlsx, Volcano, Heatmap & Pathway 300-DPI .svg pack, Full Interpretation & Methods",
                "usd": 390, "usd_reg": 410, "inr": 12499, "inr_reg": 12899
            },
        },
        "services": [
            {"name": "STAR 2-Pass Splice Alignment", "files": "Sorted .bam + SJ.out.tab splice logs + MultiQC .html", "price": 150, "price_inr": 4499},
            {"name": "FeatureCounts Matrix + TPM", "files": "Raw integer count .csv + normalized TPM/FPKM .xlsx", "price": 85, "price_inr": 2699},
            {"name": "DESeq2 Differential Math + .rds", "files": "DESeq2 .rds object + BH-FDR DEG .xlsx + Methods", "price": 135, "price_inr": 4199},
            {"name": "Volcano, Heatmap & GO/KEGG .SVG", "files": "Unbranded 300-DPI Volcano, Heatmap, PCA & Pathway .svg", "price": 80, "price_inr": 2699},
        ]
    },
    "Tier 4": {
        "name": "Tier 4: Single-Cell RNA-Seq (scRNA-Seq)",
        "logo": "🔬",
        "tat": "3–5 Working Days",
        "module_base_cap": 3,
        "module_cap_label": "Up to 3 samples (≤30k cells)",
        "module_extra_usd": 35,
        "module_extra_inr": 1200,
        "guardrail": "Starts from CellRanger count matrices (.h5 / mtx, ≤10k cells/sample). Raw FASTQ → CellRanger alignment add-on: +$75 / +₹2,500 per sample.",
        "extra_usd": 115,
        "extra_inr": 3999,
        "fastq_addon_usd": 75,
        "fastq_addon_inr": 2500,
        "cohorts": {
            1: {
                "label": "1 Sample (≤10k Cells • Clustering + Markers)",
                "services_run": "Cell QC, doublet filtering, normalization, PCA, Seurat clustering & markers",
                "files_delivered": "Filtered .h5, Seurat .rds, cluster marker .xlsx, UMAP & QC Violin 300-DPI .svg plots, Interpretation & Methods",
                "usd": 225, "usd_reg": 240, "inr": 7849, "inr_reg": 7999
            },
            3: {
                "label": "3 Samples (Integrated Multi-Sample Atlas)",
                "services_run": "Multi-sample Harmony integration, cell-type annotation & cluster DEGs",
                "files_delivered": "Integrated Seurat .rds, annotated metadata .csv, marker & DEG .xlsx, UMAP/DotPlot .svg pack, Interpretation & Methods",
                "usd": 425, "usd_reg": 450, "inr": 14499, "inr_reg": 14749
            },
            6: {
                "label": "6 Samples (Full Case vs. Control Study)",
                "services_run": "Full case-vs-control integration, cell-proportion shifts & pathway/trajectory",
                "files_delivered": "Full Seurat .rds, proportion & DEG .xlsx, multi-panel 300-DPI .svg figure suite, Full Interpretation & Methods",
                "usd": 740, "usd_reg": 770, "inr": 23999, "inr_reg": 24399
            },
        },
        "services": [
            {"name": "Matrix QC & Doublet Filtering", "files": "Filtered .h5 count matrix + QC Violin 300-DPI .svg", "price": 165, "price_inr": 5499},
            {"name": "Seurat v5 / Harmony Integration", "files": "Integrated Seurat .rds + PCA/batch-corrected embeddings", "price": 150, "price_inr": 4999},
            {"name": "Cell Type Annotation & Marker Tables", "files": "Annotated cell metadata .csv + Wilcoxon marker .xlsx", "price": 125, "price_inr": 3999},
            {"name": "UMAP, DotPlot & Violin .SVG Pack", "files": "Unbranded 300-DPI UMAP, DotPlot & Proportion .svg pack", "price": 95, "price_inr": 2999},
        ]
    },
    "Tier 5": {
        "name": "Tier 5: Microbiome (16S rRNA)",
        "logo": "🦠",
        "tat": "2–3 Working Days",
        "module_base_cap": 6,
        "module_cap_label": "Up to 6 samples",
        "module_extra_usd": 8,
        "module_extra_inr": 250,
        "guardrail": "1-sample tier covers QC & taxonomic profile only; Alpha/Beta statistical group comparisons require 3+ samples.",
        "extra_usd": 30,
        "extra_inr": 850,
        "cohorts": {
            1: {
                "label": "1 Sample (QC + Taxonomic Profile Only)",
                "services_run": "QIIME2/DADA2 denoising, chimera removal & SILVA taxonomic profiling",
                "files_delivered": "DADA2 QC .qza/.html, ASV table, SILVA taxonomy .csv/.xlsx, abundance .svg, Methods & QC Verdict",
                "usd": 49, "usd_reg": 55, "inr": 1349, "inr_reg": 1499
            },
            3: {
                "label": "3 Samples (Small Group Diversity & Taxa)",
                "services_run": "Denoising, SILVA taxonomy, Alpha diversity & group abundance profiling",
                "files_delivered": "All 1-sample files + diversity .qza, Alpha diversity & stacked bar .svg plots, Interpretation & Methods",
                "usd": 135, "usd_reg": 145, "inr": 3699, "inr_reg": 3949
            },
            6: {
                "label": "6 Samples (Full 3v3 + PERMANOVA + phyloseq)",
                "services_run": "Full 3v3 diversity, Bray-Curtis/UniFrac PCoA, PERMANOVA & differential taxa",
                "files_delivered": "All 3-sample files + phyloseq .rds/.biom, PERMANOVA & FDR .xlsx, 300-DPI .svg suite, Full Interpretation & Methods",
                "usd": 229, "usd_reg": 249, "inr": 6499, "inr_reg": 6899
            },
        },
        "services": [
            {"name": "QIIME2 / DADA2 Denoising", "files": "DADA2 QC .qza/.html + ASV feature table & rep-seqs", "price": 85, "price_inr": 2499},
            {"name": "SILVA Taxonomic Classification", "files": "SILVA v138.1 Phylum-to-Genus taxonomy .csv/.xlsx", "price": 75, "price_inr": 2199},
            {"name": "Alpha/Beta Diversity & PERMANOVA", "files": "phyloseq .rds/.biom + Shannon/Chao1 & PERMANOVA .xlsx", "price": 75, "price_inr": 2199},
            {"name": "Publication Abundance .SVG Charts", "files": "Unbranded 300-DPI stacked bar, PCoA & boxplot .svg pack", "price": 60, "price_inr": 1699},
        ]
    }
}


# --- FREE PRE-ANALYSIS SPOT-QC POLICY (VS. PAID MODULE 1) ---
SPOT_QC_MAX_SAMPLES = 2
SPOT_QC_MAX_TOTAL_GB = 15.0

def is_valid_utr_format(utr: str) -> bool:
    s = utr.strip()
    if s.isdigit() and len(s) == 12:
        if s[0] == "0" or len(set(s)) <= 2:
            return False
        if s in ("123456789012", "987654321098", "123456123456", "112233445566"):
            return False
        return True
    if 11 <= len(s) <= 22 and s.isalnum() and s[:4].isalpha() and sum(ch.isdigit() for ch in s[4:]) >= 6:
        return len(set(s[4:])) > 2
    return False


def create_dynamic_razorpay_usd_link(amount_usd: float, email_val: str, description: str):
    """
    If Razorpay API keys are configured in Streamlit Secrets, creates an exact-amount
    USD Razorpay Payment Link on the fly so every 1/3/6 + extra sample tier matches 100%.
    Falls back cleanly to None (email invoice after Free QC) if API keys aren't set.
    """
    if not (RAZORPAY_KEY_ID and RAZORPAY_KEY_SECRET and amount_usd > 0):
        return None
    try:
        import razorpay
        client = razorpay.Client(auth=(RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET))
        resp = client.payment_link.create({
            "amount": int(round(amount_usd * 100)),
            "currency": "USD",
            "description": description[:200],
            "customer": {"email": email_val.strip()},
            "notify": {"email": True, "sms": False},
            "reminder_enable": False,
            "notes": {"email": email_val.strip(), "package": description[:200]},
        })
        return resp.get("short_url")
    except Exception:
        return None


# --- THEME STYLING ---
st.markdown(
    '<style>'
    '.stApp {'
    '  background: radial-gradient(circle at 80% 15%, #163a70 0%, #0a1931 52%, #040b18 100%);'
    '  color: #f8fafc;'
    '  font-family: "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;'
    '}'
    '.geno-card {'
    '  background: rgba(11, 27, 54, 0.86);'
    '  backdrop-filter: blur(14px);'
    '  border: 1px solid rgba(52, 211, 153, 0.35);'
    '  padding: 1.4rem;'
    '  border-radius: 16px;'
    '  box-shadow: 0 14px 34px rgba(0, 0, 0, 0.45);'
    '  margin-bottom: 1.1rem;'
    '  position: relative;'
    '  z-index: 1;'
    '}'
    '.back-web-btn {'
    '  display: inline-flex;'
    '  align-items: center;'
    '  justify-content: center;'
    '  gap: 8px;'
    '  background: rgba(16, 185, 129, 0.15);'
    '  color: #6ee7b7 !important;'
    '  border: 1px solid rgba(16, 185, 129, 0.55);'
    '  padding: 9px 18px;'
    '  border-radius: 999px;'
    '  font-size: 0.86rem;'
    '  font-weight: 800;'
    '  text-decoration: none !important;'
    '  transition: all 0.2s ease;'
    '}'
    '.back-web-btn:hover { background: #10b981; color: #040b18 !important; }'
    '.direct-pay-btn {'
    '  display: block;'
    '  width: 100%;'
    '  text-align: center;'
    '  background: linear-gradient(90deg, #10b981, #22d3ee);'
    '  color: #040b18 !important;'
    '  font-weight: 900;'
    '  font-size: 1rem;'
    '  padding: 14px 22px;'
    '  border-radius: 12px;'
    '  text-decoration: none !important;'
    '  margin-top: 12px;'
    '  box-shadow: 0 8px 25px rgba(16, 185, 129, 0.35);'
    '  box-sizing: border-box;'
    '}'
    'div.stButton > button {'
    '  background: linear-gradient(90deg, #10b981, #22d3ee) !important;'
    '  color: #040b18 !important;'
    '  font-weight: 800 !important;'
    '  border: none !important;'
    '  border-radius: 10px !important;'
    '  padding: 0.7rem 1.2rem !important;'
    '}'
    '.gts-brand {'
    '  text-decoration: none;'
    '  display: flex;'
    '  align-items: center;'
    '  gap: 8px;'
    '}'
    '@media (max-width: 768px) {'
    '  .geno-card { padding: 1rem !important; }'
    '  .chk-title { font-size: 1.42rem !important; line-height: 1.2 !important; }'
    '  .back-web-btn { font-size: 0.78rem !important; padding: 7px 13px !important; }'
    '  .direct-pay-btn { font-size: 0.9rem !important; padding: 12px 14px !important; }'
    '}'
    '</style>',
    unsafe_allow_html=True
)


def save_checkout_to_sheet(email_val, tier_val, modules_val, total_price_val, option_label, curr_code="USD", utr_ref="", notes_val=""):
    """Logs Free QC / Order Intake to Google Sheet with explicit currency symbol so app_client.py locks currency securely."""
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    symbol = "₹" if curr_code == "INR" else "$"

    if utr_ref:
        advance_status_str = f"UTR Pending Verification ({curr_code} Ref: {utr_ref})"
    elif "Free QC" in option_label:
        advance_status_str = f"Free Pre-Analysis QC Requested ({curr_code})"
    else:
        advance_status_str = f"Pending 30% Verification ({curr_code})"

    full_modules = f"{modules_val} | Lab: {notes_val.strip()}" if notes_val.strip() else modules_val

    payload = {
        "action": "new_custom_intake",
        "timestamp": now_str,
        "clientEmail": email_val.strip(),
        "clientID": "",
        "projectID": "",
        "tierSelected": tier_val,
        "modulesChosen": full_modules,
        "totalPrice": f"{symbol}{total_price_val}",
        "currency": curr_code,
        "advancePaid": advance_status_str,
        "status": "New Order — Free QC",
        "progressPercent": "0"
    }
    try:
        r = requests.post(
            APPS_SCRIPT_URL,
            data=json.dumps(payload),
            headers={"Content-Type": "text/plain;charset=utf-8"},
            allow_redirects=True,
            timeout=12
        )
        return ("success" in r.text.lower()), now_str
    except Exception:
        return False, now_str


# --- DETECT TIER, SAMPLES & CURRENCY FROM URL (?tier=2&samples=6&currency=INR) ---
query_params = st.query_params if hasattr(st, "query_params") else {}
url_tier = str(query_params.get("tier", "2")).strip()
url_samples = str(query_params.get("samples", "6")).strip()
url_curr = str(query_params.get("currency", "")).strip().upper()
url_mode = str(query_params.get("mode", "")).strip().lower()

tier_keys = ["Tier 5", "Tier 2", "Tier 1", "Tier 4"]
default_tier_idx = 1  # Default to Tier 2 (Most Popular)
for i, k in enumerate(tier_keys):
    if url_tier == k.replace("Tier ", "") or url_tier.lower() == k.lower():
        default_tier_idx = i
        break

cohort_options = [1, 3, 6]
default_cohort_idx = 2  # Default to 6 samples
if url_samples.isdigit() and int(url_samples) in cohort_options:
    default_cohort_idx = cohort_options.index(int(url_samples))

if "currency" not in st.session_state:
    st.session_state.currency = "INR" if url_curr == "INR" else "USD"
elif url_curr in ["USD", "INR"] and "currency_initialized_from_url" not in st.session_state:
    st.session_state.currency = url_curr
    st.session_state.currency_initialized_from_url = True

# --- TOP HEADER ---
head_col1, head_col2 = st.columns([3.6, 1.4])
with head_col1:
    st.markdown(
        f'<div style="display:flex; flex-wrap:wrap; align-items:center; gap:12px; margin-bottom: 1rem;">'
        f'<a href="{MAIN_WEBSITE_URL}" class="gts-brand">'
        f'<svg style="width: 50px; height: 50px; color: #34d399;" fill="none" stroke="currentColor" viewBox="0 0 24 24">'
        f'<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19.428 15.428a2 2 0 00-1.022-.547l-2.387-.477a6 6 0 00-3.86.517l-.318.158a6 6 0 01-3.86.517L6.05 15.21a2 2 0 00-1.806.547M8 4h8l-1 1v5.172a2 2 0 00.586 1.414l5 5c1.26 1.26.367 3.414-1.415 3.414H4.828c-1.782 0-2.674-2.154-1.414-3.414l5-5A2 2 0 009 10.172V5L8 4z"></path>'
        f'</svg>'
        f'</a>'
        f'<div>'
        f'<div style="font-size:0.75rem; text-transform:uppercase; letter-spacing:0.15em; color:#34d399; font-weight:800;">❄️ Winter Launch Sale (Dec 25 – Jan 15) • Free Spot-QC (≤2 Samples)</div>'
        f'<div class="chk-title" style="font-size:2rem; font-weight:900; color:#ffffff; letter-spacing:-0.02em;">Geno<span style="color:#34d399;">Stack</span> Checkout &amp; Intake</div>'
        f'</div>'
        f'</div>',
        unsafe_allow_html=True
    )
with head_col2:
    st.markdown(
        f'<div style="text-align:right; padding-top:10px;">'
        f'<a href="{MAIN_WEBSITE_URL}" target="_blank" rel="noopener noreferrer" class="back-web-btn">← Back to Website</a>'
        f'</div>',
        unsafe_allow_html=True
    )

# --- TIER & CURRENCY BAR ---
sel_col1, sel_col2 = st.columns([2.5, 1.5])
with sel_col1:
    st.markdown("##### 🎯 Select Your GenoStack Pipeline")
    selected_tier_key = st.radio(
        "Select Tier:",
        tier_keys,
        index=default_tier_idx,
        horizontal=True,
        label_visibility="collapsed"
    )
with sel_col2:
    st.markdown("##### 🌍 Billing Currency")
    top_curr = st.radio(
        "Billing Currency:",
        options=["USD", "INR"],
        index=1 if st.session_state.get("currency", "USD") == "INR" else 0,
        format_func=lambda x: "🌐 Global ($ USD)" if x == "USD" else "🇮🇳 India (₹ INR • 0%-Fee UPI)",
        horizontal=True,
        label_visibility="collapsed",
        key="main_curr_radio"
    )
    if top_curr != st.session_state.get("currency", "USD"):
        st.session_state.currency = top_curr
        try:
            st.query_params["currency"] = top_curr
        except Exception:
            pass
        st.rerun()

is_inr = (st.session_state.get("currency", "USD") == "INR")
curr_code_str = "INR" if is_inr else "USD"
active_tier = TIER_CATALOG[selected_tier_key]

# --- INCLUDED FREE DELIVERABLES BANNER ---
st.markdown(
    f'<div class="geno-card" style="padding:1rem 1.4rem; background:linear-gradient(90deg, rgba(6,78,59,0.45), rgba(11,27,54,0.92));">'
    f'<div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px;">'
    f'<div style="display:flex; flex-wrap:wrap; align-items:center; gap:12px;">'
    f'<div style="width:44px; height:44px; border-radius:12px; background:rgba(16,185,129,0.2); border:1px solid #34d399; display:flex; align-items:center; justify-content:center; font-size:1.5rem;">{active_tier["logo"]}</div>'
    f'<div>'
    f'<div style="font-size:1.15rem; font-weight:900; color:#ffffff;">{active_tier["name"]}</div>'
    f'<div style="font-size:0.82rem; color:#a7f3d0;">✓ {active_tier["tat"]} &nbsp;•&nbsp; ✓ Free Spot-QC (&le;2 Samples) &nbsp;•&nbsp; ✓ Biological Interpretation &amp; Methods &nbsp;•&nbsp; ✓ Unbranded 300-DPI .SVG &nbsp;•&nbsp; ✓ 1 Free Revision (7 Days)</div>'
    f'</div>'
    f'</div>'
    f'</div>'
    f'</div>',
    unsafe_allow_html=True
)

left_col, right_col = st.columns([1, 1.35], gap="large")

with left_col:
    st.markdown(
        f'<div class="geno-card">'
        f'<div style="font-size:1.12rem; font-weight:800; color:#34d399; margin-bottom:6px;">✉️ Client Details &amp; Free Spot-QC (&le;{SPOT_QC_MAX_SAMPLES} Samples)</div>'
        f'<div style="font-size:0.86rem; color:#cbd5e1; line-height:1.55;">'
        f'Enter your email to lock in Winter Launch pricing. Request a <b>Free Pre-Analysis Spot-QC</b> (up to <b>{SPOT_QC_MAX_SAMPLES} representative samples, &le;{SPOT_QC_MAX_TOTAL_GB:.0f} GB</b>) to verify quality &amp; size guardrails before paying anything, or reserve your slot now with the 30% advance.'
        f'</div>'
        f'</div>',
        unsafe_allow_html=True
    )

    client_email = st.text_input("Your Email Address *", placeholder="researcher@university.edu", key="checkout_client_email")
    client_notes = st.text_input("Lab / Institution Name (Optional)", placeholder="e.g., Dr. Sharma — Molecular Genetics Lab", key="checkout_client_notes")

    st.caption(f"⚡ **Scope Guardrail:** {active_tier['guardrail']}")

    with st.expander("ℹ️ Free Spot-QC vs. Paid Module 1 — What’s the Difference?", expanded=False):
        st.markdown(
            f"| Feature | Free Pre-Analysis Spot-QC | Paid Module 1 ({selected_tier_key}) |\n"
            f"| :--- | :--- | :--- |\n"
            f"| **Samples Covered** | Up to **{SPOT_QC_MAX_SAMPLES} representative samples** (≤{SPOT_QC_MAX_TOTAL_GB:.0f} GB) + cohort size list | **Entire cohort** (every sample processed) |\n"
            f"| **What Runs** | Gzip/format integrity, sampled Q30 & Phred quality, adapter sniff, GB/sample guardrail check | Full-cohort MultiQC, adapter trimming (`fastp`), alignment/denoising or Matrix doublet QC |\n"
            f"| **Files Delivered** | Pre-billing PASS/WARN Scope Verdict HTML only | Clean processed files (`.fastq.gz` / `.bam` / `.h5` / `.qza`), MultiQC `.html` & 300-DPI `.svg` |\n"
            f"| **Cost** | **100% Free** (before 30% advance) | Included in Option A Bundle or Option B Module 1 |"
        )

    # --- COVERAGE & UPLOAD SIZE ESTIMATOR ---
    st.markdown("<div style='margin-top: 1rem;'></div>", unsafe_allow_html=True)
    with st.expander("🧮 Pre-Upload Coverage & FASTQ Size Estimator", expanded=False):
        est_assay = st.selectbox(
            "Target Assay:",
            [
                "Bulk RNA-Seq (~50 Mb coding)",
                "Human Whole Exome (WES • ~60 Mb)",
                "16S rRNA Amplicon (~0.5 Mb)",
                "Targeted Gene Panel (~2 Mb)",
                "Human Whole Genome (WGS • ~3,000 Mb)"
            ],
            key="chk_est_assay"
        )
        target_mb_map = {
            "Bulk RNA-Seq (~50 Mb coding)": 50.0,
            "Human Whole Exome (WES • ~60 Mb)": 60.0,
            "16S rRNA Amplicon (~0.5 Mb)": 0.5,
            "Targeted Gene Panel (~2 Mb)": 2.0,
            "Human Whole Genome (WGS • ~3,000 Mb)": 3000.0
        }
        target_mb = target_mb_map[est_assay]
        ec1, ec2 = st.columns(2)
        with ec1:
            reads_m = st.number_input("Paired Reads/Sample (M):", min_value=0.05, max_value=1000.0, value=25.0 if target_mb >= 50 else 0.5, step=5.0, key="chk_reads_m")
            read_len = st.selectbox("Read Length:", ["150 bp (PE150)", "100 bp (PE100)", "250 bp (PE250)"], index=0, key="chk_rlen")
        with ec2:
            num_samples_est = st.number_input("Samples:", min_value=1, max_value=500, value=6, step=1, key="chk_nsamp")
            bp_len = 150 if "150" in read_len else (100 if "100" in read_len else 250)

        est_depth_x = (reads_m * 2.0 * bp_len) / target_mb
        est_gb_per_sample = reads_m * (bp_len / 150.0) * 0.075
        total_cohort_gb = est_gb_per_sample * num_samples_est
        st.markdown(f"**Est. Mean Depth:** `~{est_depth_x:,.0f}x` | **Per Sample:** `~{est_gb_per_sample:.2f} GB` | **Total Cohort:** `~{total_cohort_gb:.1f} GB`")

with right_col:
    option_choice = st.radio(
        "Package Mode:",
        (
            f"Option A: Sample-Tiered {selected_tier_key} Bundle (1 / 3 / 6 Samples)",
            f"Option B: Individual {selected_tier_key} Modules (À La Carte • {active_tier['module_cap_label']})"
        ),
        index=1 if url_mode in ("modules", "module", "b") else 0,
        key=f"opt_radio_{selected_tier_key}_{curr_code_str}",
        horizontal=True,
        label_visibility="collapsed"
    )

    if option_choice.startswith("Option A"):
        st.markdown("##### 📦 Choose Base Sample Cohort (❄️ Winter Launch Prices)")
        selected_cohort = st.radio(
            "Sample Cohort:",
            cohort_options,
            index=default_cohort_idx,
            format_func=lambda n: (
                f"{n} Sample{'s' if n > 1 else ''} — "
                + (f"₹{active_tier['cohorts'][n]['inr']:,} (reg. ₹{active_tier['cohorts'][n]['inr_reg']:,})"
                   if is_inr else
                   f"${active_tier['cohorts'][n]['usd']} (reg. ${active_tier['cohorts'][n]['usd_reg']})")
            ),
            key=f"cohort_radio_{selected_tier_key}_{curr_code_str}"
        )

        extra_col, addon_col = st.columns([1, 1.3])
        with extra_col:
            extra_samples = st.number_input(
                f"Extra samples (+{'₹' + format(active_tier['extra_inr'], ',') if is_inr else '$' + str(active_tier['extra_usd'])} each):",
                min_value=0, max_value=50, value=0, step=1,
                key=f"extra_samp_{selected_tier_key}"
            )
        sc_fastq_checked = False
        with addon_col:
            if selected_tier_key == "Tier 4":
                sc_fastq_checked = st.checkbox(
                    f"Add raw FASTQ → CellRanger alignment (+{'₹2,500' if is_inr else '$75'}/sample)",
                    key="chk_sc_fastq_addon"
                )

        cohort_cfg = active_tier["cohorts"][selected_cohort]
        total_samples = selected_cohort + extra_samples
        base_price = cohort_cfg["inr"] if is_inr else cohort_cfg["usd"]
        base_reg = cohort_cfg["inr_reg"] if is_inr else cohort_cfg["usd_reg"]
        extra_unit = active_tier["extra_inr"] if is_inr else active_tier["extra_usd"]
        fastq_cost = (total_samples * (active_tier["fastq_addon_inr"] if is_inr else active_tier["fastq_addon_usd"])) if sc_fastq_checked else 0

        current_total_price = base_price + (extra_samples * extra_unit) + fastq_cost
        current_savings = max(0, base_reg - base_price)
        current_advance_30 = int(round(current_total_price * 0.30)) if is_inr else round(current_total_price * 0.30, 2)

        fastq_note = " + Raw FASTQ CellRanger" if sc_fastq_checked else ""
        current_modules_str = f"Full {selected_tier_key} ({total_samples} samples: {cohort_cfg['label']}{fastq_note})"
        selected_services_text = cohort_cfg["services_run"] + (" + Raw FASTQ → CellRanger alignment" if sc_fastq_checked else "")
        selected_files_text = cohort_cfg["files_delivered"] + (" + CellRanger web_summary.html & raw .h5" if sc_fastq_checked else "")

    else:
        mod_base_cap = active_tier["module_base_cap"]
        mod_cap_label = active_tier["module_cap_label"]
        mod_extra_unit = active_tier["module_extra_inr"] if is_inr else active_tier["module_extra_usd"]
        mod_extra_disp = f"+₹{mod_extra_unit:,}" if is_inr else f"+${mod_extra_unit}"

        st.markdown(f"##### 🧩 Pick Individual {selected_tier_key} Modules (À La Carte)")
        st.markdown(
            f'<div style="background:rgba(15,23,42,0.85); border:1px solid rgba(56,189,248,0.35); border-radius:10px; padding:10px 14px; margin-bottom:10px; font-size:0.82rem; color:#e2e8f0;">'
            f'<b style="color:#38bdf8;">⚡ Option B Sample Cap:</b> Base module prices cover <b>{mod_cap_label}</b>. '
            f'Samples above {mod_base_cap} add <b style="color:#34d399;">{mod_extra_disp} / extra sample / selected module</b>.'
            f'</div>',
            unsafe_allow_html=True
        )

        mod_samples = st.number_input(
            f"Total Samples in Your Cohort (Base cap covers up to {mod_base_cap}):",
            min_value=1, max_value=50, value=mod_base_cap, step=1,
            key=f"mod_samples_{selected_tier_key}"
        )
        extra_mod_samples = max(0, mod_samples - mod_base_cap)

        picked = []
        picked_files = []
        base_modules_total = 0
        for idx, srv in enumerate(active_tier["services"]):
            p_val = srv["price_inr"] if is_inr else srv["price"]
            lbl = f"Module {idx+1}: {srv['name']} ({srv['files']}) — {'₹' + format(p_val, ',') + ' INR' if is_inr else '$' + str(p_val) + ' USD'} (≤{mod_base_cap}s)"
            if st.checkbox(lbl, key=f"custom_srv_{selected_tier_key}_{curr_code_str}_{idx}"):
                picked.append(f"M{idx+1}: {srv['name']}")
                picked_files.append(srv["files"])
                base_modules_total += p_val

        extra_modules_cost = extra_mod_samples * len(picked) * mod_extra_unit
        current_total_price = base_modules_total + extra_modules_cost
        current_savings = 0
        current_advance_30 = int(round(current_total_price * 0.30)) if is_inr else round(current_total_price * 0.30, 2)

        if picked and extra_mod_samples > 0:
            extra_cost_str = f"₹{extra_modules_cost:,}" if is_inr else f"${extra_modules_cost:,}"
            st.caption(f"➕ Extra-sample adjustment: {extra_mod_samples} extra sample(s) × {len(picked)} module(s) × {mod_extra_disp} = **{extra_cost_str}**")

        # Helpful tip if full bundle in Option A is cheaper for their sample count
        if len(picked) >= 3:
            ref_cohort = 1 if mod_samples == 1 else (3 if mod_samples <= 3 else 6)
            ref_base = active_tier["cohorts"][ref_cohort]["inr" if is_inr else "usd"]
            ref_extra_u = active_tier["extra_inr" if is_inr else "extra_usd"]
            bundle_equiv = ref_base + max(0, mod_samples - ref_cohort) * ref_extra_u
            if current_total_price > bundle_equiv:
                diff = current_total_price - bundle_equiv
                diff_disp = f"₹{diff:,}" if is_inr else f"${diff:,}"
                st.info(f"💡 **Bundle Savings Tip:** Switching to **Option A (Full {selected_tier_key} Bundle)** gives you all 4 modules for {mod_samples} sample(s) and saves you **{diff_disp}**!")

        if picked:
            current_modules_str = f"À La Carte ({mod_samples} samples, cap {mod_base_cap}s): " + ", ".join(picked)
            selected_services_text = f"[{mod_samples} sample(s)] " + ", ".join(picked)
            selected_files_text = " + ".join(picked_files)
        else:
            current_modules_str = "None selected yet"
            selected_services_text = "Select at least 1 module above"
            selected_files_text = "Resulting files will list here once modules are checked"

    # --- LIVE PRICE SUMMARY CARD ---
    price_disp = f"₹{current_total_price:,} INR" if is_inr else f"${current_total_price:,} USD"
    adv_disp = f"₹{current_advance_30:,} INR" if is_inr else f"${current_advance_30:.2f} USD"
    save_html = (
        f'<div style="font-size:0.78rem; color:#34d399; font-weight:700;">❄️ Winter Launch Savings: {"₹" + format(current_savings, ",") if is_inr else "$" + str(current_savings)}</div>'
        if current_savings > 0 else ""
    )

    st.markdown(
        f'<div class="geno-card" style="background:rgba(4,11,24,0.92); border:1px solid #34d399;">'
        f'<div style="display:flex; justify-content:space-between; align-items:flex-start; flex-wrap:wrap; gap:12px;">'
        f'<div style="flex:1; min-width:240px;">'
        f'<div style="font-size:0.74rem; text-transform:uppercase; color:#94a3b8; font-weight:700;">Selected Scope</div>'
        f'<div style="font-size:0.92rem; color:#ffffff; font-weight:800; margin-bottom:6px;">{current_modules_str}</div>'
        f'<div style="font-size:0.79rem; color:#cbd5e1; line-height:1.45; margin-bottom:4px;"><b style="color:#38bdf8;">Services Run:</b> {selected_services_text}</div>'
        f'<div style="font-size:0.79rem; color:#a7f3d0; line-height:1.45;"><b style="color:#34d399;">Resulting Files Delivered:</b> {selected_files_text}</div>'
        f'{save_html}'
        f'</div>'
        f'<div style="text-align:right;">'
        f'<div style="font-size:0.75rem; color:#94a3b8;">Winter Launch Total</div>'
        f'<div style="font-size:1.9rem; font-weight:900; color:#34d399;">{price_disp}</div>'
        f'<div style="font-size:0.78rem; color:#fde047;">30% Advance (after Free Spot-QC): <b>{adv_disp}</b></div>'
        f'</div>'
        f'</div>'
        f'</div>',
        unsafe_allow_html=True
    )

    # --- TWO ACTION BUTTONS: (1) FREE QC FIRST OR (2) RESERVE NOW WITH 30% ADVANCE ---
    bcol1, bcol2 = st.columns(2)
    state_key = f"order_reserved_{selected_tier_key}_{curr_code_str}"

    with bcol1:
        if st.button(f"🔬 Request Free Spot-QC First (≤{SPOT_QC_MAX_SAMPLES} Samples)", key=f"btn_free_qc_{selected_tier_key}", use_container_width=True):
            if not client_email.strip() or "@" not in client_email:
                st.warning("⚠️ Please enter a valid Email Address on the left first.")
            elif current_total_price <= 0:
                st.warning("⚠️ Please select a cohort or at least 1 module.")
            else:
                _, ts_saved = save_checkout_to_sheet(
                    email_val=client_email,
                    tier_val=selected_tier_key,
                    modules_val=current_modules_str,
                    total_price_val=current_total_price,
                    option_label="Free QC Request (Spot-QC <=2s)",
                    curr_code=curr_code_str,
                    notes_val=client_notes
                )
                st.success(
                    f"✅ Free Pre-Analysis Spot-QC requested for **{client_email.strip()}**! "
                    f"We will email your private, invite-only encrypted Google Drive folder link within 6–12 hours for up to **{SPOT_QC_MAX_SAMPLES} representative samples (≤{SPOT_QC_MAX_TOTAL_GB:.0f} GB)** "
                    "plus your cohort file-size list to verify quality and confirm exact scope before any 30% advance is due."
                )

    with bcol2:
        if st.button(f"⚡ Lock Slot & Pay 30% Advance ({adv_disp}) ➔", key=f"btn_pay30_{selected_tier_key}_{curr_code_str}", use_container_width=True):
            if not client_email.strip() or "@" not in client_email:
                st.warning("⚠️ Please enter a valid Email Address on the left first.")
            elif current_total_price <= 0:
                st.warning("⚠️ Please select a cohort or at least 1 module.")
            else:
                _, ts_saved = save_checkout_to_sheet(
                    email_val=client_email,
                    tier_val=selected_tier_key,
                    modules_val=current_modules_str,
                    total_price_val=current_total_price,
                    option_label="30% Advance Initiated",
                    curr_code=curr_code_str,
                    notes_val=client_notes
                )
                dyn_link = None if is_inr else create_dynamic_razorpay_usd_link(
                    current_advance_30, client_email, f"GenomeTech {current_modules_str} (30% Advance)"
                )
                st.session_state[state_key] = {
                    "email": client_email.strip(),
                    "modules": current_modules_str,
                    "total": current_total_price,
                    "advance": current_advance_30,
                    "curr": curr_code_str,
                    "dyn_link": dyn_link,
                    "ts": ts_saved
                }

    # --- PAYMENT PANEL AFTER CLICKING RESERVE ---
    if st.session_state.get(state_key):
        info = st.session_state[state_key]
        if is_inr:
            if INDIA_UPI_ID:
                upi_note = f"GTS {selected_tier_key} 30Pct Advance"
                upi_uri = (
                    f"upi://pay?pa={urllib.parse.quote(INDIA_UPI_ID)}"
                    f"&pn={urllib.parse.quote(INDIA_PAYEE_NAME)}"
                    f"&am={info['advance']}"
                    f"&cu=INR"
                    f"&tn={urllib.parse.quote(upi_note)}"
                )
                qr_img_url = f"https://api.qrserver.com/v1/create-qr-code/?size=220x220&margin=10&data={urllib.parse.quote(upi_uri)}"
                st.markdown(
                    f'<div class="geno-card" style="border:2px solid #10b981; text-align:center;">'
                    f'<div style="font-size:1.1rem; font-weight:900; color:#34d399; margin-bottom:6px;">✅ Order Logged — Pay 30% Advance (₹{info["advance"]:,} INR)</div>'
                    f'<div style="font-size:0.86rem; color:#e2e8f0; margin-bottom:12px;">Scan the 0%-Fee UPI QR below, then submit your 12-digit UTR for verification. Your Client ID &amp; private encrypted Google Drive folder link will be emailed to <b>{info["email"]}</b>.</div>'
                    f'<img src="{qr_img_url}" alt="UPI QR Code" style="width:190px; height:190px; border-radius:12px; border:3px solid #10b981; padding:6px; background:#ffffff; margin:0 auto 10px auto; display:block;">'
                    f'<div style="color:#e2e8f0; font-size:0.84rem; font-family:monospace; background:rgba(255,255,255,0.06); display:inline-block; padding:5px 12px; border-radius:6px; margin-bottom:6px;">Merchant UPI ID: <b>{INDIA_UPI_ID}</b></div>'
                    f'<div style="color:#94a3b8; font-size:0.76rem;">Google Pay, PhonePe, Paytm &amp; BHIM • 0% Gateway Fee</div>'
                    f'</div>',
                    unsafe_allow_html=True
                )
            else:
                st.info("Direct UPI ID is configured in Streamlit Secrets (`INDIA_UPI_ID`). Email genometechstudio@gmail.com for instant UPI/NEFT details.")

            with st.expander("🏛️ University Grant / Institutional NEFT? Request Proforma Invoice"):
                st.markdown(
                    f"* **Beneficiary:** `{INDIA_BANK_HOLDER}` | **Bank:** `{INDIA_BANK_NAME}`\n"
                    f"* **Account:** `{INDIA_BANK_ACC}` | **IFSC:** `{INDIA_BANK_IFSC}`\n"
                    f"* **30% Advance Due:** `₹{info['advance']:,} INR`\n"
                    "Email your Institute Name & PI Name to `genometechstudio@gmail.com` for an official Proforma Invoice within 15 minutes."
                )

            utr_in = st.text_input("Paste your 12-digit UPI UTR / NEFT Reference No. after paying:", placeholder="e.g., 430189234512", key=f"utr_chk_{selected_tier_key}")
            if st.button("✅ Submit UTR for Bank Verification", key=f"btn_utr_chk_{selected_tier_key}", use_container_width=True):
                if is_valid_utr_format(utr_in):
                    save_checkout_to_sheet(
                        email_val=info["email"],
                        tier_val=selected_tier_key,
                        modules_val=info["modules"],
                        total_price_val=info["total"],
                        option_label="30% Advance UTR Submitted",
                        curr_code="INR",
                        utr_ref=utr_in.strip(),
                        notes_val=client_notes
                    )
                    st.success(f"🎉 UTR `{utr_in.strip()}` recorded for verification! Once confirmed against our bank statement, your Client ID & private encrypted Google Drive folder link will arrive at **{info['email']}**.")
                else:
                    st.warning("⚠️ Please enter a valid 12-digit UPI UTR or NEFT reference number.")
        else:
            if info.get("dyn_link"):
                st.markdown(
                    f'<div class="geno-card" style="border:2px solid #22d3ee;">'
                    f'<div style="font-size:1.1rem; font-weight:900; color:#38bdf8; margin-bottom:6px;">✅ {selected_tier_key} Slot Reserved!</div>'
                    f'<div style="font-size:0.88rem; color:#e2e8f0; margin-bottom:10px;">Your exact 30% advance link (<b>${info["advance"]:.2f} USD</b>) is ready. Once paid, your Client ID &amp; private encrypted Google Drive folder link will be emailed to <b>{info["email"]}</b>.</div>'
                    f'<a href="{info["dyn_link"]}" target="_blank" rel="noopener noreferrer" class="direct-pay-btn">💳 Pay Exact 30% Advance (${info["advance"]:.2f} USD) via Razorpay ↗</a>'
                    f'</div>',
                    unsafe_allow_html=True
                )
            else:
                st.markdown(
                    f'<div class="geno-card" style="border:2px solid #22d3ee;">'
                    f'<div style="font-size:1.1rem; font-weight:900; color:#38bdf8; margin-bottom:6px;">✅ Order &amp; Free QC Request Recorded!</div>'
                    f'<div style="font-size:0.88rem; color:#e2e8f0; line-height:1.55;">'
                    f'We have logged your <b>{info["modules"]}</b> order (<b>${info["total"]:,} USD</b>; 30% advance: <b>${info["advance"]:.2f} USD</b>) for <b>{info["email"]}</b>.<br><br>'
                    f'Our team will email your private, invite-only encrypted Google Drive folder link for your <b>Free Pre-Analysis Spot-QC (&le;2 samples, &le;15 GB)</b> along with your exact Razorpay card/invoice link within 6–12 hours.'
                    f'</div>'
                    f'</div>',
                    unsafe_allow_html=True
                )

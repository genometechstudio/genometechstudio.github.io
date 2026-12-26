import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import requests
import json
import urllib.parse
import time
import io
import re
import os
from datetime import datetime
import razorpay

# --- PAGE CONFIGURATION (MUST BE FIRST STREAMLIT COMMAND) ---
st.set_page_config(
    page_title="Client Portal | GenomeTech Studio",
    page_icon="🧬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- SECURITY: ANTI-REUSE DATABASE & AUTHORIZED DEMO KEYS ---
DB_FILE = "used_keys.json"
AUTHORIZED_DEMO_KEYS = st.secrets.get("AUTHORIZED_DEMO_KEYS", [])

# --- LIVE GOOGLE SHEET, APPS SCRIPT & WEBSITE ENDPOINTS ---
SHEET_ID = st.secrets["SHEET_ID"]
SHEET_CSV_URL = st.secrets["SHEET_CSV_URL"]
APPS_SCRIPT_URL = st.secrets["APPS_SCRIPT_URL"]
MASTER_BYPASS_CODE = st.secrets["MASTER_BYPASS_CODE"]
PORTAL_MASTER_KEY = st.secrets["PORTAL_MASTER_KEY"]
MAIN_WEBSITE_URL = "https://genometechstudio.github.io"

# --- INDIA DIRECT PAYMENT CONFIG (STORED ONLY IN STREAMLIT SECRETS — NEVER HARDCODED) ---
INDIA_UPI_ID = st.secrets.get("INDIA_UPI_ID", "")
INDIA_PAYEE_NAME = st.secrets.get("INDIA_PAYEE_NAME", "GenomeTech Studio")
INDIA_BANK_HOLDER = st.secrets.get("INDIA_BANK_HOLDER", "GenomeTech Studio")
INDIA_BANK_ACC = st.secrets.get("INDIA_BANK_ACC", "Available on Proforma Invoice")
INDIA_BANK_IFSC = st.secrets.get("INDIA_BANK_IFSC", "Available on Proforma Invoice")
INDIA_BANK_NAME = st.secrets.get("INDIA_BANK_NAME", "Available on Proforma Invoice")


def _load_local_burned_keys() -> dict:
    if not os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, "w", encoding="utf-8") as f:
                json.dump({"used_keys": {}}, f)
        except Exception:
            return {}
    try:
        with open(DB_FILE, "r", encoding="utf-8") as f:
            return json.load(f).get("used_keys", {})
    except Exception:
        return {}


def is_key_burned(key_to_check: str, df_sheet: pd.DataFrame = None):
    """
    Persistent anti-reuse check:
      1) Checks local used_keys.json
      2) Scans the live Google Sheet (survives Streamlit Cloud reboots/redeploys!)
    """
    clean_k = str(key_to_check).strip()
    if not clean_k:
        return False, ""

    local_map = _load_local_burned_keys()
    if clean_k in local_map:
        return True, local_map[clean_k]

    if df_sheet is not None and not df_sheet.empty:
        search_cols = [
            c for c in df_sheet.columns
            if c.strip().lower() in {
                "advance paid (30%)",
                "70% payment status",
                "client feedback",
                "redo request text",
                "payment receipt id",
            }
        ]
        k_low = clean_k.lower()
        for col in search_cols:
            col_vals = df_sheet[col].astype(str).str.lower()
            if col_vals.str.contains(re.escape(k_low), regex=True, na=False).any():
                return True, "Recorded in Live Order Ledger"

    return False, ""


def burn_key(key_to_burn: str):
    clean_k = str(key_to_burn).strip()
    local_map = _load_local_burned_keys()
    local_map[clean_k] = time.strftime("%Y-%m-%d %H:%M:%S")
    try:
        with open(DB_FILE, "w", encoding="utf-8") as f:
            json.dump({"used_keys": local_map}, f)
    except Exception:
        pass


def is_valid_utr_format(utr: str) -> bool:
    """
    Strict syntactic check for Indian UPI 12-digit RRN or NEFT/IMPS UTR.
    Blocks obvious dummy strings like 111111111111, 123456789012, 987654321098.
    NOTE: Syntactic validity NEVER auto-unlocks deliverables — admin verification in Sheet is required.
    """
    s = utr.strip()
    # 12-digit UPI RRN
    if s.isdigit() and len(s) == 12:
        if s[0] == "0":
            return False
        if len(set(s)) <= 2:  # e.g., 111111111111, 121212121212
            return False
        if s in ("123456789012", "987654321098", "123456123456", "112233445566"):
            return False
        return True
    # NEFT / RTGS / IMPS alphanumeric UTR (11–22 chars: 4-letter bank IFSC prefix + digits/alnum)
    if 11 <= len(s) <= 22 and s.isalnum() and s[:4].isalpha() and sum(ch.isdigit() for ch in s[4:]) >= 6:
        if len(set(s[4:])) <= 2:
            return False
        return True
    return False


def parse_sheet_timestamp_epoch(ts_str: str):
    """Best-effort parse of Sheet Timestamp column into Unix epoch seconds (or None)."""
    s = str(ts_str).strip()
    if not s:
        return None
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d", "%d/%m/%Y %H:%M:%S", "%m/%d/%Y %H:%M:%S", "%d-%m-%Y"):
        try:
            return datetime.strptime(s[:19], fmt).timestamp()
        except Exception:
            continue
    return None


# --- PROFESSIONAL DARK SLATE & EMERALD GREEN THEME + FLOATING STICKERS ---
st.markdown("""
    <style>
    [data-testid="stSidebarNav"] { display: none !important; }
    .stApp {
        background: radial-gradient(circle at 15% 20%, #06281e 0%, #041524 45%, #020617 100%);
        color: #f8fafc;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    }
    section[data-testid="stSidebar"] {
        background-color: rgba(2, 6, 23, 0.92) !important;
        border-right: 1px solid rgba(16, 185, 129, 0.25);
    }
    @keyframes floatSlow {
        0% { transform: translateY(0px) translateX(0px) rotate(0deg); opacity: 0.14; }
        50% { transform: translateY(-22px) translateX(10px) rotate(8deg); opacity: 0.28; }
        100% { transform: translateY(0px) translateX(0px) rotate(0deg); opacity: 0.14; }
    }
    .bg-sticker {
        position: fixed;
        pointer-events: none;
        z-index: 0;
        user-select: none;
        filter: drop-shadow(0 0 12px rgba(16, 185, 129, 0.35));
    }
    .st-1 { top: 12%; left: 4%; font-size: 3.8rem; animation: floatSlow 9s ease-in-out infinite; }
    .st-2 { bottom: 14%; right: 6%; font-size: 4.5rem; animation: floatSlow 12s ease-in-out infinite reverse; }
    .st-3 { top: 45%; left: 48%; font-size: 3.2rem; animation: floatSlow 11s ease-in-out infinite 2s; }
    .st-4 { top: 18%; right: 18%; font-size: 3rem; animation: floatSlow 10s ease-in-out infinite 1s; }
    .st-5 { bottom: 22%; left: 12%; font-size: 3.4rem; animation: floatSlow 13s ease-in-out infinite 3s; }
    .portal-card {
        background: rgba(15, 23, 42, 0.82);
        backdrop-filter: blur(12px);
        border: 1px solid rgba(16, 185, 129, 0.28);
        padding: 1.6rem;
        border-radius: 16px;
        box-shadow: 0 12px 32px rgba(0, 0, 0, 0.45);
        margin-bottom: 1.25rem;
        position: relative;
        z-index: 1;
    }
    .back-btn {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        gap: 8px;
        background: rgba(16, 185, 129, 0.14);
        color: #34d399 !important;
        border: 1px solid rgba(16, 185, 129, 0.45);
        padding: 8px 18px;
        border-radius: 999px;
        font-size: 0.88rem;
        font-weight: 700;
        text-decoration: none !important;
        transition: all 0.2s ease;
        cursor: pointer;
    }
    .back-btn:hover {
        background: rgba(16, 185, 129, 0.28);
        color: #ffffff !important;
        box-shadow: 0 0 15px rgba(16, 185, 129, 0.35);
    }
    .gts-brand {
        text-decoration: none;
        transition: opacity 0.2s ease;
        cursor: pointer;
        display: flex;
        align-items: center;
        gap: 8px;
    }
    .gts-brand:hover { opacity: 0.85; }
    @keyframes liquidFlow {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }
    @keyframes dnaSwim {
        0% { transform: translateX(-15px) translateY(0px) rotate(0deg); }
        50% { transform: translateX(15px) translateY(-2px) rotate(12deg); }
        100% { transform: translateX(-15px) translateY(0px) rotate(0deg); }
    }
    .liquid-track {
        width: 100%;
        height: 36px;
        background: #091326;
        border: 1px solid rgba(16, 185, 129, 0.4);
        border-radius: 999px;
        overflow: hidden;
        position: relative;
        box-shadow: inset 0 3px 8px rgba(0,0,0,0.7);
    }
    .liquid-fill {
        height: 100%;
        background: linear-gradient(270deg, #047857, #10b981, #34d399, #059669);
        background-size: 300% 300%;
        animation: liquidFlow 4s ease infinite;
        border-radius: 999px;
        position: relative;
        display: flex;
        align-items: center;
        justify-content: space-around;
        overflow: hidden;
        transition: width 0.6s ease;
        box-shadow: 0 0 18px rgba(16, 185, 129, 0.55);
    }
    .dna-inside {
        display: flex;
        align-items: center;
        justify-content: space-around;
        width: 100%;
        font-size: 1.05rem;
        animation: dnaSwim 3.5s ease-in-out infinite;
        opacity: 0.9;
        pointer-events: none;
        white-space: nowrap;
    }
    .liquid-percent-label {
        position: absolute;
        right: 14px;
        top: 50%;
        transform: translateY(-50%);
        font-weight: 800;
        font-size: 0.9rem;
        color: #ffffff;
        text-shadow: 0 1px 4px rgba(0,0,0,0.9);
        z-index: 3;
    }
    .locked-preview-box {
        position: relative;
        border-radius: 14px;
        overflow: hidden;
        border: 1px solid rgba(16, 185, 129, 0.4);
        margin: 1rem 0;
        background: #091326;
    }
    .locked-preview-img {
        width: 100%;
        height: 230px;
        object-fit: cover;
        filter: blur(7px) brightness(0.65);
        transform: scale(1.04);
    }
    .locked-preview-overlay {
        position: absolute;
        inset: 0;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        background: linear-gradient(180deg, rgba(2,6,23,0.2) 0%, rgba(2,6,23,0.88) 85%);
        padding: 1.2rem;
        text-align: center;
    }
    .pay-btn {
        display: inline-block;
        width: 100%;
        text-align: center;
        background: linear-gradient(90deg, #059669, #10b981);
        color: #020617 !important;
        font-weight: 800;
        padding: 12px 20px;
        border-radius: 12px;
        text-decoration: none !important;
        margin: 10px 0;
        box-shadow: 0 6px 20px rgba(16, 185, 129, 0.35);
        transition: all 0.2s ease;
        box-sizing: border-box;
    }
    .pay-btn:hover {
        background: linear-gradient(90deg, #10b981, #34d399);
        transform: translateY(-1px);
    }
    .download-btn {
        display: inline-block;
        width: 100%;
        text-align: center;
        background: linear-gradient(90deg, #0ea5e9, #10b981);
        color: #020617 !important;
        font-weight: 800;
        padding: 14px 22px;
        border-radius: 12px;
        text-decoration: none !important;
        margin: 12px 0;
        box-shadow: 0 6px 25px rgba(14, 165, 233, 0.4);
        box-sizing: border-box;
    }
    @media (max-width: 768px) {
        .bg-sticker { display: none !important; }
        .portal-card { padding: 1rem !important; }
        .client-header-wrap { gap: 8px !important; margin-bottom: 0.75rem !important; }
        .client-brand-txt { font-size: 1.2rem !important; }
        .client-sub-txt { font-size: 0.85rem !important; margin-left: 0 !important; display: block !important; }
        .back-btn { font-size: 0.78rem !important; padding: 6px 12px !important; }
        .locked-preview-img { height: 260px !important; }
        .locked-preview-overlay { padding: 0.9rem !important; }
    }
    </style>
    <div class="bg-sticker st-1">🧬</div>
    <div class="bg-sticker st-2">🔬</div>
    <div class="bg-sticker st-3">🧪</div>
    <div class="bg-sticker st-4">🦠</div>
    <div class="bg-sticker st-5">📊</div>
""", unsafe_allow_html=True)


# --- HELPER FUNCTIONS ---
def get_tier_logo(tier_text):
    t = str(tier_text).lower()
    if "tier 1" in t or "variant" in t or "wes" in t or "wgs" in t:
        return "🛡️", "#38bdf8"
    elif "tier 2" in t or "rna" in t or "transcript" in t:
        return "🧬", "#c084fc"
    elif "tier 4" in t or "single-cell" in t or "seurat" in t:
        return "🔬", "#34d399"
    elif "tier 5" in t or "microbiome" in t or "16s" in t:
        return "🦠", "#fbbf24"
    elif "crispr" in t or "multiplex" in t:
        return "✂️", "#10b981"
    elif "express" in t:
        return "⚡", "#f472b6"
    return "🧬", "#10b981"


def has_master_code(val):
    if not MASTER_BYPASS_CODE:
        return False
    return MASTER_BYPASS_CODE.lower() in str(val).strip().lower()


def format_direct_download_link(raw_url):
    url = str(raw_url).strip()
    if not url or has_master_code(url) or url.lower() == "nan":
        return "data:text/csv;charset=utf-8,Gene_ID,Log2FC,P_Value,Cluster%0AGENE_001,2.45,0.0001,Cluster_1%0AGENE_002,-1.89,0.0004,Cluster_2%0AGENE_003,3.12,0.00001,Cluster_1"
    drive_match = re.search(r"/file/d/([a-zA-Z0-9_-]+)", url)
    if drive_match:
        file_id = drive_match.group(1)
        return f"https://drive.google.com/uc?export=download&id={file_id}"
    if "dropbox.com" in url:
        if "dl=0" in url:
            return url.replace("dl=0", "dl=1")
        elif "dl=1" not in url:
            sep = "&" if "?" in url else "?"
            return f"{url}{sep}dl=1"
    return url


LOCAL_CACHE_FILE = "_sheet_backup.csv"


def load_live_sheet_df():
    ts = int(time.time() * 1000)
    headers = {
        "Cache-Control": "no-cache, no-store, must-revalidate",
        "Pragma": "no-cache",
        "Expires": "0"
    }
    urls_to_try = [
        f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?format=csv&_cb={ts}",
        f"{SHEET_CSV_URL}&_cb={ts}"
    ]

    for url in urls_to_try:
        for _ in range(2):
            try:
                r = requests.get(url, headers=headers, timeout=8)
                if r.status_code == 200 and "Client Email" in r.text:
                    df = pd.read_csv(io.StringIO(r.text), dtype=str, keep_default_na=False)
                    df.columns = [str(c).strip() for c in df.columns]
                    try:
                        df.to_csv(LOCAL_CACHE_FILE, index=False)
                    except Exception:
                        pass
                    return df
            except Exception:
                time.sleep(0.5)

    if os.path.exists(LOCAL_CACHE_FILE):
        st.toast("⚠️ Temporary network hiccup — showing last synced Sheet snapshot.", icon="📡")
        df = pd.read_csv(LOCAL_CACHE_FILE, dtype=str, keep_default_na=False)
        df.columns = [str(c).strip() for c in df.columns]
        return df

    st.error("❌ Could not reach the live order database. Please click Refresh in a moment.")
    return pd.DataFrame()


def get_col_val(row, possible_names, default=""):
    for name in possible_names:
        for col in row.index:
            if col.strip().lower() == name.lower():
                val = str(row[col]).strip()
                if val and val.lower() != "nan":
                    return val
    return default


def push_sheet_action(active_row, client_email_fallback, client_id_val, project_id_val, action_name, text_val):
    """Pushes client actions (verified payment receipt, pending UTR, redo, feedback) to Google Apps Script."""
    raw_email = str(active_row.iloc[1]).strip() if len(active_row) > 1 else client_email_fallback
    raw_cid = str(active_row.iloc[2]).strip() if len(active_row) > 2 else client_id_val
    raw_pid = str(active_row.iloc[3]).strip() if len(active_row) > 3 else project_id_val

    pid_list = []
    for cand in [raw_pid, raw_cid]:
        if cand and cand not in pid_list:
            pid_list.append(cand)
            if cand.isdigit():
                pid_list.append(int(cand))

    for pid_candidate in pid_list or [""]:
        payload = {
            "clientEmail": raw_email,
            "projectID": pid_candidate,
            "action": action_name,
            "redoText": text_val,
            "feedbackText": text_val,
            "paymentRef": text_val,
        }
        try:
            resp = requests.post(
                APPS_SCRIPT_URL,
                data=json.dumps(payload),
                headers={"Content-Type": "text/plain;charset=utf-8"},
                allow_redirects=True,
                timeout=10
            )
            if "success" in resp.text.lower():
                return True, "✅ Synced to Google Sheet!"
        except Exception:
            pass
    return False, "⚠️ Saved in session (Verify Column B 'Client Email' & Column D 'Project ID' in Sheet1)."


# --- SESSION STATE INITIALIZATION ---
for k, default in [
    ("logged_in", False),
    ("client_email", ""),
    ("client_id", ""),
    ("unlocked_projects", set()),
    ("pending_utr_projects", {}),
    ("redo_submitted", {}),
    ("feedback_submitted", {}),
    ("last_sheet_sync_msg", ""),
    ("checkout_unlocked", False),
]:
    if k not in st.session_state:
        st.session_state[k] = default


# --- PUBLICATION-READY "MATERIALS & METHODS" CITATION COMPONENT ---
def render_methods_generator(client_key="default"):
    st.markdown(
        '<div style="background:rgba(15,23,42,0.88); border:1px solid rgba(16,185,129,0.35); border-radius:16px; padding:16px 18px; margin-bottom:12px; box-shadow:0 10px 30px rgba(0,0,0,0.4);">'
        '<div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; margin-bottom:6px;">'
        '<span style="font-size:0.98rem; font-weight:800; color:#34d399;">📝 Manuscript "Materials &amp; Methods" Generator</span>'
        '<span style="background:rgba(16,185,129,0.2); border:1px solid rgba(16,185,129,0.4); color:#6ee7b7; font-size:0.72rem; font-weight:700; padding:3px 10px; border-radius:999px;">Included Free</span>'
        '</div>'
        '<div style="font-size:0.8rem; color:#cbd5e1; line-height:1.45;">'
        'Select your active pipeline tier and reference assembly below to generate a journal-compliant <b>Bioinformatics &amp; Statistical Analysis</b> paragraph with exact software versions for your manuscript.'
        '</div>'
        '</div>',
        unsafe_allow_html=True
    )

    cite_tier = st.selectbox(
        "Active Pipeline Tier:",
        [
            "Tier 1: Variant Calling & Functional Annotation (WES / Microbial WGS)",
            "Tier 2: Bulk RNA-Seq Transcriptomics & Differential Expression",
            "Tier 4: Single-Cell RNA-Seq (scRNA-Seq) Profiling & UMAP",
            "Tier 5: 16S rRNA Microbiome & Metagenomic Profiling"
        ],
        key=f"cite_tier_{client_key}"
    )

    cite_ref = st.selectbox(
        "Reference Genome / Database Assembly:",
        [
            "Human GRCh38 / hg38 (GENCODE v44 / ClinVar)",
            "Human GRCh37 / hg19 (Ensembl / dbSNP)",
            "Mouse GRCm39 / mm39 (Ensembl)",
            "SILVA v138.1 / Greengenes2 (16S rRNA)"
        ],
        index=3 if "Tier 5" in cite_tier else 0,
        key=f"cite_ref_{client_key}"
    )

    ref_short = cite_ref.split(" (")[0]

    if "Tier 1" in cite_tier:
        methods_text = (
            f"Bioinformatics Processing and Functional Variant Annotation:\n"
            f"Raw paired-end sequencing reads (.fastq.gz) were evaluated for base-call quality, GC distribution, and adapter contamination using FastQC (v0.12.1) and MultiQC (v1.19). "
            f"Adapter trimming and low-quality base filtering (Phred quality score Q < 20, minimum read length 36 bp) were executed via fastp (v0.23.4). "
            f"High-quality clean reads were aligned to the {ref_short} reference assembly using the Burrows-Wheeler Aligner (BWA-MEM, v0.7.17-r1188), followed by coordinate sorting, duplicate marking, and BAM indexing via SAMtools (v1.19.2). "
            f"Single nucleotide variants (SNVs) and small insertions/deletions (Indels) were called using BCFtools mpileup and call (v1.19) under stringent quality cutoffs (QUAL >= 30, read depth DP >= 20, variant allele frequency VAF >= 5%). "
            f"High-confidence variants were annotated against ClinVar, gnomAD population allele frequencies, and Ensembl VEP / SnpEff transcript models in accordance with ACMG/AMP guidelines."
        )
    elif "Tier 2" in cite_tier:
        methods_text = (
            f"RNA-Seq Alignment, Quantification, and Differential Expression Analysis:\n"
            f"Raw paired-end RNA sequencing reads were quality-screened using FastQC (v0.12.1) and trimmed for Illumina adapter sequences and low-quality 3' bases using fastp (v0.23.4). "
            f"Clean reads were splice-aligned to the {ref_short} reference genome using the STAR 2-pass ultrafast aligner (v2.7.11a) retaining uniquely mapped reads. "
            f"Gene-level read quantification was performed against reference gene models using Subread featureCounts (v2.0.6). "
            f"Differential gene expression analysis was conducted in R (v4.3.2) using DESeq2 (v1.42.0) employing negative binomial generalized linear modeling and apeglm log2 fold-change shrinkage. "
            f"P-values were adjusted via the Benjamini-Hochberg false discovery rate (FDR) procedure, with significance defined at |log2 Fold Change| >= 1.0 and adjusted p-value (padj) < 0.05."
        )
    elif "Tier 4" in cite_tier:
        methods_text = (
            f"Single-Cell RNA-Seq Processing, Clustering, and Manifold Projection:\n"
            f"Single-cell gene-barcode count matrices aligned to {ref_short} were processed using Seurat (v5.0.1) in R (v4.3.2). "
            f"Stringent cell-level quality control was applied to exclude low-quality droplets and multiplets, retaining cells with >200 and <6,000 detected genes and <10% mitochondrial transcript fraction. "
            f"UMI counts were normalized via LogNormalize (scale factor = 10,000) and the top 2,000 highly variable features were identified via variance-stabilizing transformation (vst). "
            f"Principal Component Analysis (PCA) was performed on scaled variable features, and the top 30 principal components were utilized for shared nearest-neighbor (SNN) graph construction, Louvain modularity clustering (resolution = 0.5), and UMAP projection. "
            f"Cluster-specific marker genes were identified using the Wilcoxon rank-sum test (min.pct = 0.25, logfc.threshold = 0.25, Bonferroni-adjusted p < 0.05)."
        )
    else:
        methods_text = (
            f"16S rRNA Amplicon Processing and Microbial Community Diversity Profiling:\n"
            f"Demultiplexed paired-end 16S rRNA amplicon reads were imported into the QIIME 2 microbiome bioinformatics platform (v2024.2). "
            f"Primer sequences were stripped and chimeric reads, sequencing noise, and phiX contaminants were removed using the DADA2 denoising pipeline to resolve exact Amplicon Sequence Variants (ASVs) at single-nucleotide resolution. "
            f"Taxonomic assignment of representative ASV sequences was executed using a Naive Bayes feature classifier trained against the {ref_short} reference database. "
            f"Alpha diversity metrics (Shannon entropy, Simpson index, Chao1 richness, and Faith's PD) were evaluated via Kruskal-Wallis and Wilcoxon rank-sum tests. "
            f"Beta diversity ordinations (Bray-Curtis dissimilarity, Weighted/Unweighted UniFrac) were projected via PCoA and tested for group separation using PERMANOVA (999 permutations)."
        )

    st.caption("📋 **Click the copy icon in the top-right corner of the box below to copy directly into your manuscript:**")
    st.code(methods_text, language="text")

    st.markdown(
        '<div style="background:rgba(2,6,23,0.65); border:1px solid #1e293b; border-radius:10px; padding:10px 12px; margin-top:8px; font-size:0.76rem; color:#94a3b8; line-height:1.4;">'
        '🔒 <b style="color:#38bdf8;">100% IP Ownership &amp; Zero Co-Authorship Policy:</b> Every deliverable ships with unbranded 300-DPI <code>.SVG</code> figures, raw computational objects, plain-English biological interpretation, and 1 free revision round within 7 days (raw .fastq/.bam &amp; intermediates purged within 24 hours of final delivery; compact processed objects auto-wiped right after your 7-day revision window).'
        '</div>',
        unsafe_allow_html=True
    )


# --- TOP HEADER BAR ---
head_col1, head_col2 = st.columns([3.6, 1.4])
with head_col1:
    st.markdown(
        f'<div class="client-header-wrap" style="display:flex; flex-wrap:wrap; align-items:center; gap:12px; margin-bottom: 1.2rem;">'
        f'<a href="{MAIN_WEBSITE_URL}" class="gts-brand">'
        f'<svg style="width: 32px; height: 32px; color: #34d399; flex-shrink:0;" fill="none" stroke="currentColor" viewBox="0 0 24 24">'
        f'<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19.428 15.428a2 2 0 00-1.022-.547l-2.387-.477a6 6 0 00-3.86.517l-.318.158a6 6 0 01-3.86.517L6.05 15.21a2 2 0 00-1.806.547M8 4h8l-1 1v5.172a2 2 0 00.586 1.414l5 5c1.26 1.26.367 3.414-1.415 3.414H4.828c-1.782 0-2.674-2.154-1.414-3.414l5-5A2 2 0 009 10.172V5L8 4z"></path>'
        f'</svg>'
        f'</a>'
        f'<div style="display:flex; flex-wrap:wrap; align-items:baseline; gap:4px 8px;">'
        f'<a href="{MAIN_WEBSITE_URL}" class="gts-brand client-brand-txt" style="font-size:1.55rem; font-weight:800; color:#f8fafc; letter-spacing:-0.02em;">GenomeTech <span style="color:#ffffff;">Studio</span></a>'
        f'<span class="client-sub-txt" style="font-size:1rem; color:#34d399; font-weight:600;">| Client Login Portal</span>'
        f'</div>'
        f'</div>',
        unsafe_allow_html=True
    )
with head_col2:
    st.markdown(
        f'<div style="text-align:right; padding-top:4px;">'
        f'<a href="{MAIN_WEBSITE_URL}" target="_blank" rel="noopener noreferrer" class="back-btn">← Back to Our Website</a>'
        f'</div>',
        unsafe_allow_html=True
    )

st.markdown("<hr style='border-color: rgba(16, 185, 129, 0.2); margin: 0.75rem 0 1.5rem 0;'>", unsafe_allow_html=True)

# --- LOGIN SCREEN ---
if not st.session_state.logged_in:
    with st.sidebar:
        st.markdown("### 🔑 Staff / Demo Access")
        master_key = st.text_input("Enter Key:", type="password", key="master_key_input")
        if st.button("Unlock Portal"):
            if master_key == PORTAL_MASTER_KEY:
                st.session_state.checkout_unlocked = True
                st.success("Master Key Accepted.")
                st.rerun()
            elif master_key in AUTHORIZED_DEMO_KEYS:
                df_check = load_live_sheet_df()
                burned, burn_date = is_key_burned(master_key, df_check)
                if burned:
                    st.error(f"❌ Security Lock: This Demo Key was already claimed ({burn_date}).")
                else:
                    burn_key(master_key)
                    st.session_state.checkout_unlocked = True
                    st.success("Demo Key Accepted.")
                    st.rerun()
            else:
                st.error("Invalid Key or Unauthorized Demo Code.")

    _, login_col, _ = st.columns([1, 1.4, 1])
    with login_col:
        st.markdown(
            '<div class="portal-card" style="text-align:center;">'
            '<div style="font-size:2.6rem; margin-bottom:0.3rem;">🧬</div>'
            '<h2 style="color:#34d399; margin:0 0 0.5rem 0; font-weight:800;">Client Greenroom Portal</h2>'
            '<p style="color:#94a3b8; font-size:0.92rem; margin-bottom:0.5rem;">'
            'Enter your registered Email and Client ID (or Project ID) to track your 2–3 day bioinformatics pipeline and download deliverables.'
            '</p>'
            '</div>',
            unsafe_allow_html=True
        )

        with st.form("client_login_form"):
            email_in = st.text_input("Registered Client Email", placeholder="researcher@university.edu")
            id_in = st.text_input("Client ID / Project ID", placeholder="e.g., GT-101 or Project ID")
            login_btn = st.form_submit_button("Enter Greenroom ➔", use_container_width=True)

            if login_btn:
                if not email_in.strip() or not id_in.strip():
                    st.warning("Please enter both your Email and Client ID.")
                else:
                    try:
                        df = load_live_sheet_df()
                        if df.empty:
                            st.stop()
                        email_clean = email_in.strip().lower()
                        id_clean = id_in.strip().lower()

                        email_series = df["Client Email"].astype(str).str.strip().str.lower() if "Client Email" in df.columns else pd.Series([], dtype=str)
                        cid_series = df["Client ID"].astype(str).str.strip().str.lower() if "Client ID" in df.columns else pd.Series([], dtype=str)
                        pid_series = df["Project ID"].astype(str).str.strip().str.lower() if "Project ID" in df.columns else pd.Series([], dtype=str)

                        matches = df[(email_series == email_clean) & ((cid_series == id_clean) | (pid_series == id_clean))]

                        if not matches.empty:
                            st.session_state.logged_in = True
                            st.session_state.client_email = email_clean
                            st.session_state.client_id = id_clean
                            st.session_state.sheet_df = df
                            st.rerun()
                        else:
                            st.error("No matching record found. Please check your registered Email and Client/Project ID.")
                    except Exception as e:
                        st.error(f"Could not read live order ledger: {e}")

# --- GREENROOM DASHBOARD ---
else:
    if "sheet_df" not in st.session_state or st.session_state.sheet_df is None or st.session_state.sheet_df.empty:
        st.session_state.sheet_df = load_live_sheet_df()
    df_live = st.session_state.sheet_df
    if df_live.empty:
        st.stop()

    email_clean = st.session_state.client_email
    id_clean = st.session_state.client_id

    email_series = df_live["Client Email"].astype(str).str.strip().str.lower()
    cid_series = df_live["Client ID"].astype(str).str.strip().str.lower() if "Client ID" in df_live.columns else pd.Series([""] * len(df_live))
    pid_series = df_live["Project ID"].astype(str).str.strip().str.lower() if "Project ID" in df_live.columns else pd.Series([""] * len(df_live))

    client_all_rows = df_live[(email_series == email_clean) | (cid_series == id_clean)]
    exact_rows = df_live[(email_series == email_clean) & ((cid_series == id_clean) | (pid_series == id_clean))]
    if exact_rows.empty and client_all_rows.empty:
        st.error("Your project record could not be located. Please log out and sign in again.")
        st.stop()
    active_row = exact_rows.iloc[-1] if not exact_rows.empty else client_all_rows.iloc[-1]

    # Extract live columns from Sheet
    row_ts_str = get_col_val(active_row, ["Timestamp"], "")
    project_created_epoch = parse_sheet_timestamp_epoch(row_ts_str)
    client_id_val = get_col_val(active_row, ["Client ID"], st.session_state.client_id.upper())
    project_id_val = get_col_val(active_row, ["Project ID"], client_id_val)
    tier_val = get_col_val(active_row, ["Tier Selected", "Tier"], "Custom Bioinformatics Pipeline")
    modules_val = get_col_val(active_row, ["Modules Chosen", "Module"], "Standard Omics Execution")
    status_val = get_col_val(active_row, ["Status"], "In Progress")
    advance_status = get_col_val(active_row, ["Advance Paid (30%)"], "Paid")

    # --- ANTI-FRAUD CURRENCY LOCK: READ EXCLUSIVELY FROM GOOGLE SHEET (NEVER FROM URL!) ---
    raw_total_str = str(get_col_val(active_row, ["Total Price ($)", "Total Price", "Price"], "0"))
    sheet_currency_col = str(get_col_val(active_row, ["Currency"], "")).upper()

    is_inr_project = (
        ("₹" in raw_total_str)
        or ("INR" in raw_total_str.upper())
        or ("RS" in raw_total_str.upper())
        or ("INR" in str(advance_status).upper())
        or ("₹" in str(advance_status))
        or (sheet_currency_col == "INR")
    )

    try:
        total_amount = float(re.sub(r"[^\d.]", "", raw_total_str))
    except ValueError:
        total_amount = 0.0

    expected_70_inr = int(round(total_amount * 0.70))
    expected_70_cents = int(round((total_amount * 0.70) * 100))

    raw_progress = get_col_val(active_row, ["Progress Percent", "Progress"], "0")
    try:
        progress_val = int(float(str(raw_progress).replace("%", "").strip()))
    except Exception:
        progress_val = 0

    initial_link = get_col_val(active_row, ["Initial Deliverables Link", "Deliverable Link"], "")
    payment_70_link = get_col_val(active_row, ["Remaining Payment (70%) Link"], "")
    payment_70_status = get_col_val(active_row, ["70% Payment Status"], "")
    final_link = get_col_val(active_row, ["Final Deliverables Link"], "")
    redo_req_existing = get_col_val(active_row, ["Redo Request Text"], "")
    feedback_existing = get_col_val(active_row, ["Client Feedback"], "")
    redo_file_link = get_col_val(active_row, ["Redo File Link", "Redo Deliverable Link", "Redo Deliverables Link"], "")

    master_in_initial = has_master_code(initial_link)
    master_in_final = has_master_code(final_link) or has_master_code(payment_70_status)
    master_in_redo = has_master_code(redo_file_link)

    if master_in_initial or master_in_final or master_in_redo or bool(initial_link or final_link or redo_file_link):
        progress_val = 100
    progress_val = max(0, min(100, progress_val))

    # --- SIDEBAR: PREVIOUS PROJECT HISTORY & REFRESH ---
    with st.sidebar:
        st.markdown(
            f'<a href="{MAIN_WEBSITE_URL}" target="_blank" rel="noopener noreferrer" class="back-btn" style="width:100%; box-sizing:border-box; margin-bottom:1rem;">← Back to Our Website</a>',
            unsafe_allow_html=True
        )
        st.markdown("### 👤 Client Greenroom")
        st.caption(f"**Email:** {st.session_state.client_email}\n\n**Client ID:** `{client_id_val}`\n\n**Project ID:** `{project_id_val}`")

        if st.button("🔄 Refresh Live Sheet Data", use_container_width=True):
            st.cache_data.clear()
            st.session_state.sheet_df = load_live_sheet_df()
            st.rerun()

        if st.button("🚪 Log Out", use_container_width=True):
            st.session_state.logged_in = False
            st.session_state.sheet_df = None
            st.rerun()

        st.markdown("---")
        st.markdown("### 📜 Previous Project History")
        if not client_all_rows.empty:
            for _, h_row in client_all_rows.iloc[::-1].iterrows():
                h_pid = get_col_val(h_row, ["Project ID"], get_col_val(h_row, ["Client ID"], "GT-PROJ"))
                h_tier = get_col_val(h_row, ["Tier Selected"], "Bioinformatics")
                h_stat = get_col_val(h_row, ["Status"], "Active")
                h_prog = get_col_val(h_row, ["Progress Percent"], "0")
                h_time = get_col_val(h_row, ["Timestamp"], "")
                st.markdown(
                    f'<div style="background:rgba(15,23,42,0.85); border:1px solid rgba(16,185,129,0.25); padding:10px 12px; border-radius:10px; margin-bottom:8px; font-size:0.83rem;">'
                    f'<div style="display:flex; justify-content:space-between; font-weight:700; color:#34d399;"><span>{h_pid}</span><span>{h_prog}%</span></div>'
                    f'<div style="color:#e2e8f0; margin-top:2px;">{h_tier}</div>'
                    f'<div style="color:#94a3b8; font-size:0.75rem; margin-top:4px;">Status: <b style="color:#6ee7b7;">{h_stat}</b> {("• " + h_time) if h_time else ""}</div>'
                    f'</div>',
                    unsafe_allow_html=True
                )

    # --- MAIN 2-COLUMN WORKSPACE ---
    mid_col, right_col = st.columns([1.35, 1], gap="large")

    with mid_col:
        tier_icon, tier_color = get_tier_logo(tier_val)

        # 1. PROGRESS BAR CARD
        progress_bar_html = (
            f'<div class="portal-card">'
            f'<div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px; margin-bottom:14px;">'
            f'<div style="display:flex; align-items:center; gap:12px;">'
            f'<div style="width:46px; height:46px; border-radius:12px; background:rgba(16,185,129,0.15); border:1px solid {tier_color}; display:flex; align-items:center; justify-content:center; font-size:1.5rem;">{tier_icon}</div>'
            f'<div>'
            f'<div style="font-size:0.78rem; color:#94a3b8; text-transform:uppercase; letter-spacing:0.06em;">Project ID: <b style="color:#34d399; font-size:0.92rem;">{project_id_val}</b></div>'
            f'<div style="font-size:1.08rem; font-weight:800; color:#f8fafc;">{tier_val}</div>'
            f'<div style="font-size:0.84rem; color:#6ee7b7;">Scope: <b>{modules_val}</b></div>'
            f'</div>'
            f'</div>'
            f'<div style="text-align:right;">'
            f'<span style="background:rgba(16,185,129,0.15); border:1px solid rgba(16,185,129,0.4); color:#34d399; padding:4px 12px; border-radius:999px; font-size:0.78rem; font-weight:700;">30% Advance: {advance_status}</span>'
            f'</div>'
            f'</div>'
            f'<div class="liquid-track">'
            f'<div class="liquid-fill" style="width: {max(progress_val, 8)}%;">'
            f'<div class="dna-inside"><span>🧬</span><span>🧬</span><span>🧬</span><span>🧬</span><span>🧬</span><span>🧬</span></div>'
            f'</div>'
            f'<div class="liquid-percent-label">{progress_val}%</div>'
            f'</div>'
            f'<div style="display:flex; justify-content:space-between; flex-wrap:wrap; gap:6px; margin-top:8px; font-size:0.8rem; color:#94a3b8;">'
            f'<span>Pipeline Status: <b style="color:#e2e8f0;">{status_val}</b></span>'
            f'<span>2–3 Working Day Delivery • Real-Time Sync</span>'
            f'</div>'
            f'</div>'
        )
        st.markdown(progress_bar_html, unsafe_allow_html=True)

        if st.session_state.last_sheet_sync_msg:
            st.caption(st.session_state.last_sheet_sync_msg)

        if st.session_state.checkout_unlocked:
            st.info("🔓 Staff / Demo Bypass Enabled.")

        # 2. ANTI-FRAUD PAYMENT GATE
        # CRITICAL FIX: Simply pasting a Final Deliverables Link in the Sheet NO LONGER auto-unlocks!
        # Deliverables unlock ONLY when:
        #   (a) Admin sets `70% Payment Status` to Paid/Verified/Unlocked in Google Sheet, OR
        #   (b) Razorpay API confirms a CAPTURED, unburned, exact-amount receipt in this session, OR
        #   (c) Admin Master Key / Authorized Demo Key is used.
        is_ready_for_preview = (progress_val >= 100) or bool(initial_link or final_link or redo_file_link)

        if not is_ready_for_preview:
            st.markdown(
                '<div class="portal-card" style="text-align:center; padding:1.4rem;">'
                '<div style="color:#34d399; font-weight:700; font-size:0.98rem; margin-bottom:4px;">⚙️ Bioinformatics Pipeline Running (2–3 Working Days)</div>'
                '<div style="color:#94a3b8; font-size:0.86rem;">Once your analysis reaches <b>100%</b>, your blurred preview, biological interpretation pack, and unlock controls will appear right here. Click <b>🔄 Refresh Live Sheet Data</b> in the sidebar anytime.</div>'
                '</div>',
                unsafe_allow_html=True
            )
        else:
            p70_low = str(payment_70_status).strip().lower()
            # Explicit allowlist — ignores "pending" or "utr pending: ..." so fake UTRs never unlock!
            sheet_marks_paid = (
                p70_low in {"paid", "unlocked", "complete", "completed", "verified", "yes", "true"}
                or p70_low.startswith("paid ")
                or p70_low.startswith("verified ")
            )

            is_unlocked = (
                (project_id_val in st.session_state.unlocked_projects)
                or sheet_marks_paid
                or bool(redo_file_link)
                or master_in_final
                or master_in_redo
                or st.session_state.checkout_unlocked
            )

            preview_img_url = (
                initial_link
                if (initial_link.startswith("http") and any(ext in initial_link.lower() for ext in [".png", ".jpg", ".jpeg", ".webp"]))
                else "https://images.unsplash.com/photo-1551288049-bebda4e38f71?w=800&auto=format&fit=crop&q=80"
            )

            if not is_unlocked:
                # Check if client already submitted an INR UTR waiting for manual bank confirmation
                utr_pending_in_sheet = p70_low.startswith("utr pending")
                utr_pending_local = st.session_state.pending_utr_projects.get(project_id_val, "")

                if is_inr_project:
                    if INDIA_UPI_ID and expected_70_inr > 0:
                        upi_note = f"GTS 70Pct {project_id_val}"
                        upi_uri = (
                            f"upi://pay?pa={urllib.parse.quote(INDIA_UPI_ID)}"
                            f"&pn={urllib.parse.quote(INDIA_PAYEE_NAME)}"
                            f"&am={expected_70_inr}"
                            f"&cu=INR"
                            f"&tn={urllib.parse.quote(upi_note)}"
                        )
                        qr_img_url = f"https://api.qrserver.com/v1/create-qr-code/?size=220x220&margin=10&data={urllib.parse.quote(upi_uri)}"
                        qr_block_html = (
                            f'<img src="{qr_img_url}" alt="UPI QR Code" style="width:190px; height:190px; border-radius:12px; border:3px solid #10b981; padding:6px; background:#ffffff; margin:0 auto 10px auto; display:block;">'
                            f'<div style="color:#e2e8f0; font-size:0.84rem; font-family:monospace; background:rgba(255,255,255,0.05); display:inline-block; padding:5px 12px; border-radius:6px; border:1px solid rgba(255,255,255,0.1); margin-bottom:6px;">'
                            f'UPI ID: <b>{INDIA_UPI_ID}</b>'
                            f'</div>'
                            f'<div style="color:#94a3b8; font-size:0.76rem;">Scan with GPay, PhonePe, Paytm, or BHIM. Exact 70% balance (<b>₹{expected_70_inr:,}</b>) is pre-filled.</div>'
                        )
                    else:
                        qr_block_html = '<div style="color:#fde68a; font-size:0.86rem;">Direct UPI details are provided on your Proforma Invoice / email.</div>'

                    extra_link_html = (
                        f'<div style="margin-top:10px;"><a href="{payment_70_link}" target="_blank" rel="noopener noreferrer" class="pay-btn" style="display:inline-block; padding:10px 18px; font-size:0.86rem;">⚡ Instant Unlock via Razorpay Card / UPI (₹{expected_70_inr:,}) ↗</a></div>'
                        if payment_70_link.startswith("http")
                        else ""
                    )

                    pay_button_html = (
                        f'<div style="background:rgba(15,23,42,0.9); border:1px solid rgba(16,185,129,0.4); border-radius:14px; padding:18px; margin:14px 0; text-align:center;">'
                        f'<div style="color:#34d399; font-weight:800; font-size:1.05rem; margin-bottom:4px;">🇮🇳 Pay Remaining 70% Balance: ₹{expected_70_inr:,} INR</div>'
                        f'<div style="color:#94a3b8; font-size:0.78rem; margin-bottom:12px;">✓ 0% Gateway Fee via Direct UPI / NEFT • ✓ Instant API Unlock via Razorpay Link</div>'
                        f'{qr_block_html}'
                        f'{extra_link_html}'
                        f'</div>'
                    )
                    unlock_instruction_text = (
                        "<b>Razorpay Payment ID (`pay_...`):</b> Verifies via live bank API and unlocks instantly.<br>"
                        "<b>Direct UPI / NEFT UTR (12-digit):</b> Logged for fast bank-statement verification (15–30 mins); once confirmed, click <b>Refresh</b> to download."
                    )
                    input_label_text = f"Paste Razorpay Payment ID (Instant) OR 12-Digit UPI/NEFT UTR (₹{expected_70_inr:,} INR)"
                    input_placeholder_text = "e.g., pay_Pxyz123456789 (instant) or 430189234512 (UPI UTR)"
                else:
                    if payment_70_link.startswith("http"):
                        pay_button_html = f'<a href="{payment_70_link}" target="_blank" rel="noopener noreferrer" class="pay-btn">💳 Pay Remaining 70% Balance Now (${(expected_70_cents/100):.2f} USD) ↗</a>'
                    else:
                        pay_button_html = '<div style="background:rgba(251,191,36,0.15); border:1px solid #fbbf24; color:#fde68a; padding:12px; border-radius:10px; text-align:center; font-weight:700; margin:10px 0;">⚠️ Your 70% balance Razorpay payment link is being finalized. Please check back shortly or check your email!</div>'
                    unlock_instruction_text = "After completing payment, copy your <b>Razorpay Payment ID (<code>pay_...</code>)</b> from your receipt and paste it below for instant live API verification."
                    input_label_text = "Paste Razorpay Payment ID to Verify & Unlock Deliverable Files"
                    input_placeholder_text = "e.g., pay_Pxyz123456789"

                locked_card_html = (
                    f'<div class="portal-card">'
                    f'<div class="locked-preview-box">'
                    f'<img src="{preview_img_url}" class="locked-preview-img" alt="Encrypted Preview">'
                    f'<div class="locked-preview-overlay">'
                    f'<span style="background:rgba(16,185,129,0.25); border:1px solid #10b981; color:#6ee7b7; padding:4px 12px; border-radius:999px; font-size:0.78rem; font-weight:700; margin-bottom:8px;">🔒 100% COMPLETE — FULL PACK READY</span>'
                    f'<div style="color:#ffffff; font-weight:800; font-size:1.05rem; max-width:500px;">Your unbranded 300-DPI .SVG figures, raw objects, and biological interpretation summary are ready! Complete the 70% balance below to unlock.</div>'
                    f'</div>'
                    f'</div>'
                    f'{pay_button_html}'
                    f'<div style="font-size:0.8rem; color:#94a3b8; text-align:center; margin-bottom:8px;">{unlock_instruction_text}</div>'
                    f'</div>'
                )
                st.markdown(locked_card_html, unsafe_allow_html=True)

                if utr_pending_in_sheet or utr_pending_local:
                    shown_utr = utr_pending_local or payment_70_status
                    st.info(
                        f"⏳ **Direct UPI / NEFT Reference Submitted (`{shown_utr}`).** "
                        "We verify direct bank transfers manually against our BharatPe / bank statement (usually within 15–30 minutes during business hours) to protect against spoofed UTRs. "
                        "Once verified, click **🔄 Refresh Live Sheet Data** in the sidebar to download your files."
                    )

                if is_inr_project:
                    with st.expander("🏦 Paying via University Grant / Direct NEFT / IMPS? View Bank Details"):
                        st.markdown(f"""
                        * **Beneficiary Name:** `{INDIA_BANK_HOLDER}`
                        * **Bank Name:** `{INDIA_BANK_NAME}`
                        * **Account Number:** `{INDIA_BANK_ACC}`
                        * **IFSC Code:** `{INDIA_BANK_IFSC}`
                        * **Exact 70% Balance Due:** `₹{expected_70_inr:,} INR` *(0% GST — Grant Friendly)*
                        """)

                with st.form("unlock_deliverable_form"):
                    unlock_code_in = st.text_input(
                        input_label_text,
                        placeholder=input_placeholder_text
                    )
                    unlock_submit = st.form_submit_button("🔓 Verify Payment & Unlock Files", use_container_width=True)

                    if unlock_submit:
                        entered_key = unlock_code_in.strip()
                        if not entered_key:
                            st.warning("Please enter a valid Razorpay Payment ID (`pay_...`) or 12-digit UPI UTR.")

                        # 1. STAFF MASTER KEY
                        elif entered_key == PORTAL_MASTER_KEY or has_master_code(entered_key):
                            st.session_state.unlocked_projects.add(project_id_val)
                            st.rerun()

                        # 2. AUTHORIZED DEMO KEY (One-Time Use — Checked Against Live Sheet + Local Cache)
                        elif entered_key in AUTHORIZED_DEMO_KEYS:
                            burned, burn_date = is_key_burned(entered_key, df_live)
                            if burned:
                                st.error(f"❌ Security Lock: This Demo Key was already claimed ({burn_date}).")
                            else:
                                burn_key(entered_key)
                                push_sheet_action(active_row, email_clean, client_id_val, project_id_val, "payment_verified", f"Verified DemoKey {entered_key}")
                                st.session_state.unlocked_projects.add(project_id_val)
                                st.rerun()

                        # 3. RAZORPAY LIVE API VERIFICATION (Strict Captured + Amount + Currency + Age + Anti-Replay)
                        elif entered_key.startswith("pay_") and len(entered_key) >= 14:
                            burned, burn_date = is_key_burned(entered_key, df_live)
                            if burned:
                                st.error(f"❌ Security Lock: Receipt ID `{entered_key}` has already been claimed ({burn_date}). Receipts cannot be reused across projects.")
                            elif total_amount <= 0:
                                st.error("❌ Project total amount is not finalized in our ledger yet. Please contact genometechstudio@gmail.com.")
                            else:
                                try:
                                    rzp_client = razorpay.Client(auth=(st.secrets["razorpay"]["key_id"], st.secrets["razorpay"]["key_secret"]))
                                    payment = rzp_client.payment.fetch(entered_key)

                                    pay_status = str(payment.get("status", "")).lower()
                                    paid_curr = str(payment.get("currency", "")).upper()
                                    paid_amount = int(payment.get("amount", 0))
                                    paid_created = payment.get("created_at")

                                    if pay_status == "authorized":
                                        st.warning("⏳ Your payment is currently being captured by Razorpay. Please wait 15 seconds and click **Verify** again.")
                                    elif pay_status != "captured":
                                        st.error(f"❌ Payment Status is `{pay_status.upper()}`. Only completed/captured payments can unlock deliverables.")
                                    elif project_created_epoch and paid_created and (paid_created < project_created_epoch - 7 * 86400):
                                        st.error("❌ Security Lock: This payment receipt predates your project order and cannot be applied here.")
                                    elif (not is_inr_project) and (paid_curr != "USD" or paid_amount < max(100, expected_70_cents - 50)):
                                        st.error(f"❌ Amount/Currency Mismatch: Expected at least ${(expected_70_cents/100):.2f} USD, found {paid_amount/100:.2f} {paid_curr}.")
                                    elif is_inr_project and (paid_curr != "INR" or paid_amount < max(100, (expected_70_inr * 100) - 100)):
                                        st.error(f"❌ Amount/Currency Mismatch: Expected at least ₹{expected_70_inr:,} INR, found {paid_amount/100:.2f} {paid_curr}.")
                                    else:
                                        # Verified! Permanently burn locally AND log to Google Sheet
                                        burn_key(entered_key)
                                        payer_em = str(payment.get("email", "")).strip()
                                        audit_tag = f"Paid (Razorpay {entered_key} | {paid_amount/100:.2f} {paid_curr} | {payer_em})"
                                        push_sheet_action(active_row, email_clean, client_id_val, project_id_val, "payment_verified", audit_tag)
                                        st.session_state.unlocked_projects.add(project_id_val)
                                        st.rerun()
                                except Exception:
                                    st.error("❌ Invalid Payment ID. Razorpay's live API could not verify this transaction.")

                        # 4. INDIAN DIRECT UPI / NEFT UTR — NEVER AUTO-UNLOCKS (LOGGED FOR BANK VERIFICATION!)
                        elif is_inr_project and is_valid_utr_format(entered_key):
                            burned, burn_date = is_key_burned(entered_key, df_live)
                            if burned:
                                st.error(f"❌ Security Lock: UTR `{entered_key}` was already submitted earlier ({burn_date}).")
                            else:
                                burn_key(entered_key)
                                utr_note = f"UTR Pending Verification: {entered_key} (Expected ₹{expected_70_inr:,} INR)"
                                push_sheet_action(active_row, email_clean, client_id_val, project_id_val, "utr_submitted", utr_note)
                                st.session_state.pending_utr_projects[project_id_val] = entered_key
                                st.success(
                                    f"✅ UTR `{entered_key}` logged securely! Our team verifies direct UPI/NEFT credits against our bank statement "
                                    "(typically 15–30 minutes). Once verified, click **🔄 Refresh Live Sheet Data** in the sidebar to unlock your full files."
                                )
                                st.rerun()

                        else:
                            if is_inr_project:
                                st.error("❌ Invalid Format. Enter a verified Razorpay Payment ID (`pay_...`) for instant unlock, or a real 12-digit UPI / NEFT UTR number for bank verification.")
                            else:
                                st.error("❌ Invalid Payment ID. Please paste your Razorpay receipt ID starting with `pay_`.")

            else:
                raw_deliverable = final_link if final_link else initial_link
                direct_dl_url = format_direct_download_link(raw_deliverable)

                unlocked_card_html = (
                    f'<div class="portal-card">'
                    f'<div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:6px; margin-bottom:10px;">'
                    f'<span style="color:#34d399; font-weight:800; font-size:1.05rem;">✅ Full Deliverable Package Unlocked</span>'
                    f'<span style="font-size:0.75rem; color:#94a3b8;">Unbranded 300-DPI .SVG + Raw Objects + Interpretation</span>'
                    f'</div>'
                    f'<img src="{preview_img_url}" style="width:100%; height:200px; object-fit:cover; border-radius:10px; border:1px solid #10b981; margin-bottom:12px;" alt="Unlocked Preview">'
                    f'<a href="{direct_dl_url}" target="_blank" rel="noopener noreferrer" download="GenomeTech_{project_id_val}_Deliverables.zip" class="download-btn">📥 Download Full Project Deliverables ({project_id_val})</a>'
                    f'</div>'
                )
                st.markdown(unlocked_card_html, unsafe_allow_html=True)

                # --- STEP C: 1 FREE REVIEWER / PLOT REVISION & FEEDBACK ---
                redo_state_key = f"redo_done_{project_id_val}"
                feedback_state_key = f"feedback_done_{project_id_val}"
                sync_msg_key = f"sync_msg_{project_id_val}"

                has_redo_file_ready = (
                    bool(redo_file_link)
                    or master_in_redo
                    or (status_val.strip().lower() in ["redo complete", "redo completed", "revised"])
                )
                redo_saved_text = st.session_state.get(redo_state_key, "") or redo_req_existing
                feedback_saved_text = st.session_state.get(feedback_state_key, "") or feedback_existing

                if st.session_state.get(sync_msg_key):
                    st.caption(st.session_state[sync_msg_key])

                if has_redo_file_ready:
                    redo_dl_url = format_direct_download_link(redo_file_link if redo_file_link else final_link)
                    st.markdown(
                        f'<div class="portal-card">'
                        f'<div style="color:#34d399; font-weight:800; font-size:1.02rem; margin-bottom:6px;">🎉 Your Revised Deliverable Pack is Ready!</div>'
                        f'<a href="{redo_dl_url}" target="_blank" rel="noopener noreferrer" download="GenomeTech_{project_id_val}_Revised.zip" class="download-btn">📥 Download Revised Deliverables ({project_id_val})</a>'
                        f'</div>',
                        unsafe_allow_html=True
                    )

                    if st.session_state.get(feedback_state_key) or bool(feedback_existing):
                        st.markdown(
                            '<div class="portal-card" style="background:rgba(16,185,129,0.15); border:1px solid #10b981; text-align:center;">'
                            '<h4 style="color:#34d399; margin:0;">✨ Thanks for choosing GenomeTech Studio! ✨</h4>'
                            '</div>',
                            unsafe_allow_html=True
                        )
                    else:
                        st.markdown('<div class="portal-card">', unsafe_allow_html=True)
                        st.markdown("#### 💬 Final Remarks, Reviews & Ideas")
                        final_remarks = st.text_area(
                            "Share your remarks, reviews, and ideas to make us better:",
                            key=f"final_rem_input_{project_id_val}"
                        )
                        if st.button("Submit Final Remarks ➔", key=f"btn_final_rem_{project_id_val}", use_container_width=True):
                            if final_remarks.strip():
                                _, msg = push_sheet_action(active_row, email_clean, client_id_val, project_id_val, "client_feedback", final_remarks.strip())
                                st.session_state[sync_msg_key] = msg
                                st.session_state[feedback_state_key] = final_remarks.strip()
                                st.rerun()
                            else:
                                st.warning("Please enter your remarks before submitting.")
                        st.markdown('</div>', unsafe_allow_html=True)

                elif bool(redo_saved_text) and not has_redo_file_ready:
                    st.markdown(
                        f'<div class="portal-card" style="border-color:#fbbf24;">'
                        f'<div style="color:#fbbf24; font-weight:800; font-size:1.05rem; margin-bottom:6px;">⏳ Free Revision In Progress...</div>'
                        f'<div style="color:#cbd5e1; font-size:0.88rem; margin-bottom:8px;">Your 1 free reviewer/plot revision request has been received:</div>'
                        f'<div style="background:rgba(2,6,23,0.6); border:1px solid rgba(251,191,36,0.3); padding:10px; border-radius:8px; font-size:0.84rem; color:#fde68a; margin-bottom:8px;">{redo_saved_text}</div>'
                        f'<div style="color:#94a3b8; font-size:0.82rem;">Once we upload your revised figures, click <b>🔄 Refresh Live Sheet Data</b> in the sidebar to download them.</div>'
                        f'</div>',
                        unsafe_allow_html=True
                    )

                elif bool(feedback_saved_text):
                    st.markdown(
                        '<div class="portal-card" style="background:rgba(16,185,129,0.15); border:1px solid #10b981; text-align:center;">'
                        '<h4 style="color:#34d399; margin:0;">✨ Thanks for choosing GenomeTech Studio! ✨</h4>'
                        '</div>',
                        unsafe_allow_html=True
                    )

                else:
                    st.markdown('<div class="portal-card">', unsafe_allow_html=True)
                    st.markdown("#### 🔄 Need Your 1 Free Reviewer / Plot Revision? (Within 7 Days)")
                    redo_choice = st.radio(
                        "Select an option:",
                        ("No", "Yes"),
                        key=f"redo_radio_choice_{project_id_val}",
                        horizontal=True,
                        label_visibility="collapsed"
                    )

                    if redo_choice == "No":
                        st.markdown("**Remarks, Reviews & Future Pipeline Requests**")
                        remarks_txt = st.text_area(
                            "Share your experience with our turnaround, interpretation, and figures:",
                            placeholder="Share your feedback...",
                            key=f"no_redo_remarks_{project_id_val}"
                        )
                        service_req_txt = st.text_input(
                            "Any upcoming cohort or assay design needs?",
                            placeholder="e.g., Multiplex PCR/CRISPR panel or scRNA-Seq integration...",
                            key=f"no_redo_service_{project_id_val}"
                        )
                        if st.button("Submit Review & Service Request ➔", key=f"submit_no_btn_{project_id_val}", use_container_width=True):
                            if remarks_txt.strip() or service_req_txt.strip():
                                combined_feedback = f"Redo: No | Remarks: {remarks_txt.strip()} | Next Request: {service_req_txt.strip()}"
                                _, msg = push_sheet_action(active_row, email_clean, client_id_val, project_id_val, "client_feedback", combined_feedback)
                                st.session_state[sync_msg_key] = msg
                                st.session_state[feedback_state_key] = combined_feedback
                                st.rerun()
                            else:
                                st.warning("Please fill in your remarks or service request before submitting.")
                    else:
                        st.info("✓ **Included Free (7 Days • 24–48h Turnaround):** Covers threshold cutoffs (padj / log2FC), axis labels, font sizes, or colorblind-safe palette adjustments.")
                        redo_details = st.text_area(
                            "Mention the exact threshold, label, or plot tweaks you need:",
                            placeholder="e.g., Change padj cutoff from 0.05 to 0.01 and label top 10 upregulated genes on the Volcano .SVG...",
                            key=f"yes_redo_details_{project_id_val}"
                        )
                        if st.button("Submit Free Revision Request ➔", key=f"submit_yes_btn_{project_id_val}", use_container_width=True):
                            if redo_details.strip():
                                redo_payload_text = f"Redo: Yes | Adjustments: {redo_details.strip()}"
                                _, msg = push_sheet_action(active_row, email_clean, client_id_val, project_id_val, "redo_request", redo_payload_text)
                                st.session_state[sync_msg_key] = msg
                                st.session_state[redo_state_key] = redo_payload_text
                                st.rerun()
                            else:
                                st.warning("Please describe the adjustments you need.")
                    st.markdown('</div>', unsafe_allow_html=True)

    # --- RIGHT COLUMN: MANUSCRIPT MATERIALS & METHODS GENERATOR ---
    with right_col:
        render_methods_generator(client_id_val)

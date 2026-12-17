import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent / "assets"))
import hashlib
import json
import tempfile
from datetime import datetime
from io import BytesIO
from pathlib import Path

import cv2
import pandas as pd
import streamlit as st
from src.classic_cipher import get_crypto_trace
from PIL import Image

from src.database import clear_history, get_history, initialize_database, save_history
from src.dct_steganography import decode_dct_data, encode_dct_data
from src.text_steganography import decode_text_stego, encode_text_stego
from src.digital_signature import (
    generate_ed25519_keypair,
    sign_payload,
    verify_payload_signature,
)
from src.encryption import decrypt_message, encrypt_message
from src.image_analysis import analyze_image
from src.steganography import decode_data, encode_data
from src.video_steganography import decode_video_data, encode_video_data


# ==========================================
# KONFIGURASI HALAMAN
# ==========================================

st.set_page_config(
    page_title="StegoSecure — Enterprise Multimedia Security",
    page_icon="🔐",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================
# COMMERCIAL SAAS DESIGN SYSTEM (CSS)
# ==========================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600;700&display=swap');

:root {
    --bg-primary: #050a14;
    --border-hairline: rgba(148, 163, 184, 0.14);
    --text-main: #f8fafc;
    --text-muted: #94a3b8;
}

html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
}

.stApp {
    background-color: var(--bg-primary);
    background-image:
        radial-gradient(at 0% 0%, rgba(14, 116, 144, 0.18) 0px, transparent 50%),
        radial-gradient(at 100% 0%, rgba(37, 99, 235, 0.15) 0px, transparent 50%),
        radial-gradient(at 50% 100%, rgba(6, 182, 212, 0.08) 0px, transparent 55%);
    color: var(--text-main);
}

[data-testid="stHeader"] {
    background: rgba(5, 10, 20, 0.72);
    backdrop-filter: blur(16px);
    border-bottom: 1px solid var(--border-hairline);
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 4rem;
    max-width: 1360px;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #070e1c 0%, #091326 100%);
    border-right: 1px solid var(--border-hairline);
}

h1, h2, h3, h4 {
    color: var(--text-main) !important;
    font-weight: 700 !important;
    letter-spacing: -0.025em;
}

p, label, span {
    color: #cbd5e1;
}

/* TABS */
.stTabs [data-baseweb="tab-list"] {
    gap: 6px;
    background: rgba(9, 17, 32, 0.9);
    padding: 6px;
    border-radius: 14px;
    border: 1px solid var(--border-hairline);
    margin-bottom: 1.4rem;
    flex-wrap: wrap;
}

.stTabs [data-baseweb="tab"] {
    background: transparent;
    border-radius: 10px;
    padding: 10px 16px;
    color: var(--text-muted);
    font-weight: 600;
    font-size: 13.5px;
    border: 1px solid transparent;
    transition: all 0.2s ease;
}

.stTabs [data-baseweb="tab"]:hover {
    color: #ffffff;
    background: rgba(255, 255, 255, 0.05);
}

.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, rgba(6, 182, 212, 0.22), rgba(37, 99, 235, 0.25)) !important;
    color: #38bdf8 !important;
    border: 1px solid rgba(56, 189, 248, 0.4) !important;
    box-shadow: 0 4px 16px rgba(6, 182, 212, 0.18);
}

.stTabs [data-baseweb="tab-highlight"] {
    display: none;
}

/* BUTTONS */
.stButton > button,
.stDownloadButton > button {
    background: linear-gradient(135deg, #0891b2 0%, #2563eb 100%) !important;
    color: #ffffff !important;
    border: 1px solid rgba(125, 211, 252, 0.35) !important;
    border-radius: 12px !important;
    padding: 0.72rem 1.4rem !important;
    font-weight: 700 !important;
    font-size: 14px !important;
    box-shadow: 0 4px 18px rgba(8, 145, 178, 0.28), inset 0 1px 0 rgba(255, 255, 255, 0.2);
    transition: all 0.25s ease !important;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    background: linear-gradient(135deg, #06b6d4 0%, #3b82f6 100%) !important;
    border-color: #bae6fd !important;
    transform: translateY(-2px);
    box-shadow: 0 10px 28px rgba(6, 182, 212, 0.42);
}

/* INPUTS */
.stTextInput input,
.stTextArea textarea,
.stSelectbox div[data-baseweb="select"] > div {
    background: rgba(8, 16, 30, 0.9) !important;
    color: #f8fafc !important;
    border: 1px solid rgba(148, 163, 184, 0.22) !important;
    border-radius: 11px !important;
    font-size: 14px !important;
}

.stTextInput input:focus,
.stTextArea textarea:focus {
    border-color: #22d3ee !important;
    box-shadow: 0 0 0 3px rgba(34, 211, 238, 0.16) !important;
}

/* FILE UPLOADER */
[data-testid="stFileUploader"] {
    background: rgba(10, 20, 38, 0.65);
    border: 1.5px dashed rgba(56, 189, 248, 0.35);
    border-radius: 16px;
    padding: 16px;
}

/* METRICS */
[data-testid="stMetric"] {
    background: linear-gradient(155deg, rgba(17, 31, 56, 0.82), rgba(10, 19, 36, 0.92));
    border: 1px solid var(--border-hairline);
    border-top: 1px solid rgba(56, 189, 248, 0.25);
    border-radius: 16px;
    padding: 16px 20px;
    box-shadow: 0 10px 25px rgba(0, 0, 0, 0.25);
}

[data-testid="stMetricValue"] {
    font-family: 'JetBrains Mono', monospace !important;
    color: #38bdf8 !important;
    font-weight: 700 !important;
    font-size: 1.55rem !important;
}

[data-testid="stMetricLabel"] {
    color: #94a3b8 !important;
    font-weight: 600 !important;
    font-size: 0.78rem !important;
    text-transform: uppercase;
    letter-spacing: 0.05em;
}

[data-testid="stImage"] img, video {
    border-radius: 14px;
    border: 1px solid rgba(56, 189, 248, 0.25);
}

hr {
    border-color: rgba(148, 163, 184, 0.12);
    margin: 1.5rem 0;
}

/* CUSTOM CARDS */
.hero-wrapper {
    background: linear-gradient(125deg, rgba(13, 31, 56, 0.94) 0%, rgba(10, 44, 68, 0.9) 55%, rgba(20, 33, 74, 0.94) 100%);
    border: 1px solid rgba(56, 189, 248, 0.28);
    border-radius: 22px;
    padding: 30px 36px;
    box-shadow: 0 24px 50px rgba(0, 0, 0, 0.4);
    margin-bottom: 1.4rem;
}

.hero-eyebrow {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    background: rgba(6, 182, 212, 0.14);
    border: 1px solid rgba(34, 211, 238, 0.35);
    color: #38bdf8;
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1.5px;
    padding: 6px 14px;
    border-radius: 999px;
    margin-bottom: 12px;
}

.hero-heading {
    font-size: 2.25rem;
    font-weight: 800;
    color: #ffffff;
    margin: 0 0 8px 0;
}

.hero-desc {
    color: #cbd5e1;
    font-size: 0.96rem;
    line-height: 1.65;
    max-width: 840px;
    margin: 0 0 18px 0;
}

.badge-chip {
    display: inline-block;
    background: rgba(15, 23, 42, 0.72);
    border: 1px solid rgba(148, 163, 184, 0.24);
    color: #e2e8f0;
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
    padding: 5px 12px;
    border-radius: 8px;
    margin-right: 7px;
    margin-bottom: 6px;
}

.workspace-banner {
    background: linear-gradient(90deg, rgba(14, 33, 58, 0.9), rgba(12, 42, 66, 0.85));
    border: 1px solid rgba(56, 189, 248, 0.22);
    border-left: 4px solid #22d3ee;
    padding: 16px 22px;
    border-radius: 14px;
    margin-bottom: 20px;
}

.step-badge {
    display: inline-block;
    background: rgba(34, 211, 238, 0.14);
    color: #38bdf8;
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
    font-weight: 700;
    padding: 3px 10px;
    border-radius: 6px;
    border: 1px solid rgba(34, 211, 238, 0.28);
    margin-bottom: 6px;
}

.certificate-box {
    background: linear-gradient(140deg, rgba(10, 32, 52, 0.96), rgba(9, 44, 62, 0.94));
    border: 1.5px solid rgba(16, 185, 129, 0.55);
    border-radius: 18px;
    padding: 24px 28px;
    box-shadow: 0 16px 36px rgba(0, 0, 0, 0.38);
    margin: 14px 0;
}

.arch-card {
    background: rgba(13, 25, 46, 0.72);
    border: 1px solid rgba(56, 189, 248, 0.18);
    border-radius: 16px;
    padding: 20px;
    height: 100%;
}

footer {
    visibility: hidden;
}
</style>
""", unsafe_allow_html=True)


# ==========================================
# INISIALISASI DIREKTORI, SESSION & DATABASE
# ==========================================

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "assets" / "outputs"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

initialize_database()

if "ed_priv_key" not in st.session_state or "ed_pub_key" not in st.session_state:
    priv_pem, pub_pem = generate_ed25519_keypair()
    st.session_state["ed_priv_key"] = priv_pem
    st.session_state["ed_pub_key"] = pub_pem


def render_password_strength(pwd: str):
    if not pwd:
        return
    score = 0
    if len(pwd) >= 8:
        score += 1
    if len(pwd) >= 12:
        score += 1
    if any(c.isupper() for c in pwd) and any(c.islower() for c in pwd):
        score += 1
    if any(c.isdigit() for c in pwd) and any(not c.isalnum() for c in pwd):
        score += 1

    if score <= 1:
        label, color, pct = "Lemah (Minimal 8 karakter)", "#ef4444", "28%"
    elif score <= 3:
        label, color, pct = "Sedang (Cukup Aman)", "#f59e0b", "66%"
    else:
        label, color, pct = "Kuat (Standar Kriptografi Tinggi)", "#10b981", "100%"

    st.markdown(f"""
    <div style="margin-top:6px; margin-bottom:10px;">
        <div style="display:flex; justify-content:space-between; font-size:11.5px; margin-bottom:4px;">
            <span style="color:#94a3b8;">Kekuatan Kunci:</span>
            <span style="color:{color}; font-weight:700;">{label}</span>
        </div>
        <div style="width:100%; height:5px; background:rgba(255,255,255,0.08); border-radius:99px; overflow:hidden;">
            <div style="width:{pct}; height:100%; background:{color}; border-radius:99px;"></div>
        </div>
    </div>
    """, unsafe_allow_html=True)


# ==========================================
# SIDEBAR & MANAJEMEN KUNCI ED25519
# ==========================================

with st.sidebar:
    st.markdown("""
    <div style="text-align:center; padding:8px 6px 4px 6px;">
        <div style="
            display:inline-flex; align-items:center; justify-content:center;
            width:56px; height:56px;
            background:linear-gradient(135deg, rgba(6,182,212,0.2), rgba(37,99,235,0.22));
            border:1px solid rgba(56,189,248,0.4);
            border-radius:16px; font-size:26px; margin-bottom:8px;
        ">🔐</div>
        <div style="color:#ffffff; font-size:20px; font-weight:800;">
            STEGO<span style="color:#22d3ee;">SECURE</span>
        </div>
        <div style="color:#64748b; font-family:'JetBrains Mono', monospace; font-size:10px; letter-spacing:1.5px;">
            ENTERPRISE SECURITY SUITE
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    st.markdown("##### 🛡️ STATUS MESIN")
    st.markdown("""
    <div style="
        background:rgba(16, 185, 129, 0.1);
        border:1px solid rgba(16, 185, 129, 0.32);
        border-radius:12px; padding:11px 13px;
    ">
        <div style="display:flex; align-items:center; gap:8px;">
            <span style="height:9px; width:9px; background:#10b981; border-radius:50%; display:inline-block;"></span>
            <span style="color:#6ee7b7; font-weight:700; font-size:12.5px;">Semua Modul Operasional</span>
        </div>
        <div style="color:#94a3b8; font-size:11px; margin-top:4px;">
            AES-256-GCM • Ed25519 • LSB & 2D-DCT
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    st.markdown("##### ✒️ KUNCI ASIMETRIS ED25519")
    st.caption("Pasangan kunci otomatis untuk menandatangani sertifikat bukti digital.")

    if st.button("🔄 Generate Kunci Ed25519 Baru", use_container_width=True, key="btn_gen_ed25519"):
        new_priv, new_pub = generate_ed25519_keypair()
        st.session_state["ed_priv_key"] = new_priv
        st.session_state["ed_pub_key"] = new_pub
        st.success("Pasangan kunci Ed25519 baru dibuat!")

    st.download_button(
        label="⬇️ Unduh Public Key (.PEM)",
        data=st.session_state["ed_pub_key"],
        file_name="stegosecure_public_key.pem",
        mime="application/x-pem-file",
        use_container_width=True
    )

    st.divider()

    st.markdown("##### ⚙️ MODUL AKTIF")
    st.markdown("""
    <div style="display:flex; flex-direction:column; gap:8px;">
        <div style="background:rgba(13,25,46,0.7); border:1px solid rgba(255,255,255,0.06); padding:9px 11px; border-radius:10px;">
            <div style="color:#f8fafc; font-size:12px; font-weight:600;">🔒 AES-256-GCM + Scrypt</div>
            <div style="color:#64748b; font-size:10.5px;">Authenticated Encryption & KDF</div>
        </div>
        <div style="background:rgba(13,25,46,0.7); border:1px solid rgba(255,255,255,0.06); padding:9px 11px; border-radius:10px;">
            <div style="color:#f8fafc; font-size:12px; font-weight:600;">✒️ Ed25519 Digital Signature</div>
            <div style="color:#64748b; font-size:10.5px;">Verifikasi Identitas Penerbit</div>
        </div>
        <div style="background:rgba(13,25,46,0.7); border:1px solid rgba(255,255,255,0.06); padding:9px 11px; border-radius:10px;">
            <div style="color:#f8fafc; font-size:12px; font-weight:600;">🌊 Spatial LSB & 2D-DCT</div>
            <div style="color:#64748b; font-size:10.5px;">Domain Spasial & Frekuensi</div>
        </div>
    </div>
    """, unsafe_allow_html=True)


# ==========================================
# HERO BANNER & KPI METRICS
# ==========================================

st.markdown("""
<div class="hero-wrapper">
    <div class="hero-eyebrow">🛡️ HYBRID SYMMETRIC-ASYMMETRIC MULTIMEDIA SECURITY</div>
    <div class="hero-heading">🔐 StegoSecure</div>
    <div class="hero-desc">
        Platform perlindungan informasi digital berlapis yang memadukan <b>AES-256-GCM</b>,
        tanda tangan digital asimetris <b>Ed25519</b>, steganografi domain spasial <b>LSB</b>,
        domain frekuensi <b>2D-DCT</b>, serta <b>Key-Seeded Multi-Frame Video Seal</b>.
    </div>
    <div>
        <span class="badge-chip">🔒 AES-256-GCM</span>
        <span class="badge-chip">✒️ ED25519 SIGNATURE</span>
        <span class="badge-chip">🎲 SHA-256 FRAME SEEDING</span>
        <span class="badge-chip">🌊 2D-DCT FREQUENCY</span>
        <span class="badge-chip">🖼️ SPATIAL LSB</span>
    </div>
</div>
""", unsafe_allow_html=True)

dashboard_history = get_history(limit=1000)
total_encode = sum(1 for item in dashboard_history if "ENCODE" in item["operation"])
total_decode = sum(1 for item in dashboard_history if "DECODE" in item["operation"])

kpi1, kpi2, kpi3 = st.columns(3, gap="medium")
kpi1.metric("🔒 Total Enkripsi & Penyisipan", f"{total_encode:,}")
kpi2.metric("🔓 Total Ekstraksi & Verifikasi", f"{total_decode:,}")
kpi3.metric("📁 Total Riwayat Tercatat", f"{len(dashboard_history):,}")

st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)


# ==========================================
# NAVIGASI UTAMA (6 TAB)
# ==========================================

(
    tab_vid_encode,
    tab_vid_decode,
    tab_img_encode,
    tab_img_decode,
    tab_text_stego,
    tab_history,
    tab_about
) = st.tabs([
    "🎬 Segel Video (Encode)",
    "🎞️ Verifikasi Video (Decode)",
    "🖼️ Sembunyikan di Gambar",
    "🔓 Ekstrak dari Gambar",
    "💬 Pesan Kalimat (ZWC)",
    "📊 Riwayat & Analisis",
    "ℹ️ Arsitektur Sistem"
])


# ==========================================
# TAB 1: ENCODE VIDEO (DIGITAL SEAL + ED25519)
# ==========================================

with tab_vid_encode:
    st.markdown("""
    <div class="workspace-banner">
        <h3 style="color:#38bdf8; margin:0; font-size:1.26rem;">
            🎬 Video Evidence & Ed25519 Signed Seal
        </h3>
        <p style="color:#cbd5e1; margin:5px 0 0 0; font-size:0.91rem;">
            Sematkan sertifikat bukti digital yang ditandatangani secara asimetris (Ed25519) dan dienkripsi AES-256-GCM ke dalam frame video acak.
        </p>
    </div>
    """, unsafe_allow_html=True)

    v_left, v_right = st.columns([1, 1.15], gap="large")
    uploaded_video = None

    with v_left:
        st.markdown('<span class="step-badge">LANGKAH 01</span>', unsafe_allow_html=True)
        st.markdown("#### 📹 Unggah Video Pembawa")

        uploaded_video = st.file_uploader(
            "Pilih file video (MP4 / AVI / MOV / MKV)",
            type=["mp4", "avi", "mov", "mkv"],
            key="vid_encode_uploader"
        )

        if uploaded_video is not None:
            st.video(uploaded_video)
            file_mb = uploaded_video.size / (1024 * 1024)
            st.success(f"📄 **{uploaded_video.name}** siap diproses ({file_mb:.2f} MB)")
        else:
            st.info("📁 Unggah video rekaman bukti, karya kreator, atau video publik.")

    with v_right:
        st.markdown('<span class="step-badge">LANGKAH 02</span>', unsafe_allow_html=True)
        st.markdown("#### 🛡️ Sertifikat Bukti, Tanda Tangan Ed25519 & Kunci")

        use_case = st.selectbox(
            "Kategori Penggunaan (Use Case)",
            [
                "Forensik & Bukti Digital (CCTV / Dashcam / Sengketa)",
                "Hak Cipta & Kepemilikan Karya (Invisible Copyright)",
                "Komunikasi Rahasia & Pelaporan Aman (Covert Message)"
            ],
            key="vid_use_case"
        )

        c_id, c_owner = st.columns(2, gap="medium")
        with c_id:
            doc_id = st.text_input("ID Referensi / Kasus", placeholder="Contoh: EVID-2026-001", key="vid_doc_id")
        with c_owner:
            owner_name = st.text_input("Nama Penerbit / Pemilik", placeholder="Contoh: Siska Muthoharoh", key="vid_owner")

        secret_note = st.text_area(
            "Catatan Bukti / Pesan Rahasia",
            placeholder="Tuliskan detail kejadian, klaim kepemilikan, atau pesan rahasia...",
            height=115,
            key="vid_secret_note"
        )

        enable_ed25519 = st.checkbox(
            "✒️ Tandatangani Sertifikat dengan Private Key Ed25519 (Verifikasi Identitas Publik)",
            value=True,
            key="chk_ed25519"
        )

        vid_password = st.text_input(
            "Password Enkripsi & Frame Seed",
            type="password",
            placeholder="Minimal 8 karakter",
            key="vid_encode_pass"
        )
        render_password_strength(vid_password)

    st.divider()

    if st.button("🔐 Segel & Tandatangani Video Sekarang", type="primary", use_container_width=True, key="btn_vid_encode"):
        if uploaded_video is None:
            st.warning("⚠️ Silakan unggah video pembawa terlebih dahulu.")
        elif not doc_id.strip() or not owner_name.strip() or not secret_note.strip():
            st.warning("⚠️ Lengkapi ID Referensi, Nama Penerbit, dan Catatan Rahasia.")
        elif len(vid_password) < 8:
            st.warning("⚠️ Password minimal 8 karakter.")
        else:
            try:
                with st.spinner("🔄 Menandatangani sertifikat Ed25519, mengenkripsi AES-256-GCM & menyisipkan ke frame..."):
                    sealed_timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S WIB")
                    core_evidence = {
                        "category": use_case,
                        "reference_id": doc_id.strip(),
                        "owner": owner_name.strip(),
                        "message": secret_note.strip(),
                        "sealed_at": sealed_timestamp
                    }

                    signature_b64 = ""
                    pub_key_used = ""
                    if enable_ed25519:
                        signature_b64 = sign_payload(core_evidence, st.session_state["ed_priv_key"])
                        pub_key_used = st.session_state["ed_pub_key"]

                    full_package = {
                        "evidence": core_evidence,
                        "ed25519_signed": enable_ed25519,
                        "signature": signature_b64,
                        "issuer_public_key": pub_key_used
                    }

                    json_string = json.dumps(full_package, ensure_ascii=False)
                    encrypted_bytes = encrypt_message(json_string, vid_password)

                    suffix = Path(uploaded_video.name).suffix or ".mp4"
                    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp_in:
                        tmp_in.write(uploaded_video.read())
                        tmp_in_path = tmp_in.name

                    timestamp_file = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
                    output_vid_name = f"stegosecure_video_{timestamp_file}.mp4"
                    output_vid_path = OUTPUT_DIR / output_vid_name

                    vid_stats = encode_video_data(
                        input_video_path=tmp_in_path,
                        output_video_path=str(output_vid_path),
                        encrypted_data=encrypted_bytes,
                        password=vid_password
                    )

                    Path(tmp_in_path).unlink(missing_ok=True)

                    save_history(
                        operation="ENCODE",
                        image_name=output_vid_name,
                        message_length=len(json_string.encode("utf-8")),
                        image_width=vid_stats["width"],
                        image_height=vid_stats["height"],
                        mse=vid_stats["MSE"],
                        psnr=vid_stats["PSNR"],
                        ssim=vid_stats["SSIM"]
                    )

                st.success(
                    f"✅ Video berhasil disegel & ditandatangani! Bit disebarkan ke **{len(vid_stats['used_frames'])} frame acak** "
                    f"(Indeks frame: `{vid_stats['used_frames']}`)."
                )

                m1, m2, m3, m4 = st.columns(4, gap="medium")
                m1.metric("Resolusi Video", f"{vid_stats['width']}×{vid_stats['height']}")
                m2.metric("Total Frame", f"{vid_stats['total_frames']:,}")
                m3.metric("MSE (Rata-rata)", f"{vid_stats['MSE']:.8f}")
                m4.metric("PSNR (Kualitas)", f"{vid_stats['PSNR']:.2f} dB")

                if enable_ed25519:
                    with st.expander("✒️ Lihat Tanda Tangan Digital Ed25519 & Public Key Penerbit"):
                        st.code(f"Ed25519 Signature (Base64):\n{signature_b64}\n\n{pub_key_used}", language="text")
# --- TAMBAHKAN BLOK INI ---
                trace_vid = get_crypto_trace(json_string, vid_password, encrypted_bytes)
                with st.expander("🔍 Lihat Langkah Perhitungan Kriptografi (Vigenère Mod-256 + AES-256-GCM)"):
                    st.markdown(f"**1. Payload JSON Awal:** `{trace_vid['plain_preview']}`")
                    st.markdown(f"**2. Kunci Byte Vigenère (SHA-256):** `{trace_vid['vig_key_hex']}`")
                    st.markdown(f"**3. Hasil Lapis 1 — Ciphertext Vigenère (Hex):** `{trace_vid['vig_cipher_hex']}`")
                    st.markdown(f"**4. Hasil Lapis 2 — Ciphertext Final AES-256-GCM (Hex):** `{trace_vid['aes_cipher_hex']}`")
                    st.caption("Rincian Perhitungan Byte per Karakter (Rumus: C_i = (P_i + K_i) mod 256):")
                    st.dataframe(trace_vid["step_table"], use_container_width=True, hide_index=True)
                # --------------------------
                st.divider()

                with open(output_vid_path, "rb") as f_out:
                    st.download_button(
                        label="⬇️ Download Video StegoSecure (.MP4)",
                        data=f_out.read(),
                        file_name=output_vid_name,
                        mime="video/mp4",
                        use_container_width=True
                    )
            except Exception as err:
                st.error(f"❌ Gagal memproses video: {err}")


# ==========================================
# TAB 2: DECODE VIDEO (VERIFIKASI & UNDUH SERTIFIKAT)
# ==========================================

with tab_vid_decode:
    st.markdown("""
    <div class="workspace-banner">
        <h3 style="color:#38bdf8; margin:0; font-size:1.26rem;">
            🎞️ Video Evidence Extractor & Ed25519 Verifier
        </h3>
        <p style="color:#cbd5e1; margin:5px 0 0 0; font-size:0.91rem;">
            Verifikasi keaslian piksel, dekripsi payload AES-256-GCM, validasi tanda tangan digital Ed25519, dan unduh sertifikat resmi.
        </p>
    </div>
    """, unsafe_allow_html=True)

    vd_left, vd_right = st.columns([1, 1.15], gap="large")
    stego_video_upload = None

    with vd_left:
        st.markdown('<span class="step-badge">LANGKAH 01</span>', unsafe_allow_html=True)
        st.markdown("#### 📹 Unggah Video StegoSecure")
        stego_video_upload = st.file_uploader(
            "Pilih file video hasil penyegelan StegoSecure",
            type=["mp4", "avi", "mov", "mkv"],
            key="vid_decode_uploader"
        )

        if stego_video_upload is not None:
            st.video(stego_video_upload)
            st.success(f"🎞️ **{stego_video_upload.name}** siap diverifikasi ({stego_video_upload.size / (1024 * 1024):.2f} MB)")
        else:
            st.info("📁 Unggah file video hasil penyegelan StegoSecure.")

    with vd_right:
        st.markdown('<span class="step-badge">LANGKAH 02</span>', unsafe_allow_html=True)
        st.markdown("#### 🔑 Kunci Dekripsi & Public Key Verifikator")
        vid_decode_password = st.text_input(
            "Password Dekripsi & Frame Seed",
            type="password",
            placeholder="Masukkan password dekripsi...",
            key="vid_decode_pass"
        )

        custom_pub_key = st.text_area(
            "Public Key Penerbit Ed25519 (Opsional — kosongkan untuk memakai Public Key tertanam)",
            placeholder="-----BEGIN PUBLIC KEY-----\n...\n-----END PUBLIC KEY-----",
            height=115,
            key="vid_custom_pub"
        )

    st.divider()

    if st.button("🔍 Ekstrak & Verifikasi Keaslian Video", type="primary", use_container_width=True, key="btn_vid_decode"):
        if stego_video_upload is None:
            st.warning("⚠️ Unggah file video StegoSecure terlebih dahulu.")
        elif not vid_decode_password:
            st.warning("⚠️ Masukkan password verifikasi.")
        else:
            try:
                with st.spinner("🔄 Melacak frame acak, mendekripsi AES-256-GCM & memverifikasi Ed25519..."):
                    raw_video_bytes = stego_video_upload.getvalue()
                    video_sha256 = hashlib.sha256(raw_video_bytes).hexdigest()

                    suffix_dec = Path(stego_video_upload.name).suffix or ".mp4"
                    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix_dec) as tmp_stego:
                        tmp_stego.write(raw_video_bytes)
                        tmp_stego_path = tmp_stego.name

                    cap_info = cv2.VideoCapture(tmp_stego_path)
                    v_w = int(cap_info.get(cv2.CAP_PROP_FRAME_WIDTH))
                    v_h = int(cap_info.get(cv2.CAP_PROP_FRAME_HEIGHT))
                    cap_info.release()

                    extracted_cipher = decode_video_data(tmp_stego_path, vid_decode_password)
                    Path(tmp_stego_path).unlink(missing_ok=True)

                    decrypted_json_str = decrypt_message(extracted_cipher, vid_decode_password)
                    parsed_pkg = json.loads(decrypted_json_str)

                    # Mendukung format paket Ed25519 baru maupun format lama
                    
                    # Memeriksa format paket dan tanda tangan Ed25519
                    if "evidence" in parsed_pkg:
                        evidence_data = parsed_pkg["evidence"]
                        is_signed = parsed_pkg.get("ed25519_signed", False)
                        sig_b64 = parsed_pkg.get("signature", "")

                        pub_to_check = (
                            custom_pub_key.strip()
                            if custom_pub_key.strip()
                            else parsed_pkg.get("issuer_public_key", "")
                        )

                        if not is_signed:
                            sig_valid = False
                            signature_status = "UNSIGNED"

                        elif not pub_to_check:
                            sig_valid = False
                            signature_status = "NO_PUBLIC_KEY"

                        else:
                            try:
                                sig_valid = verify_payload_signature(
                                    evidence_data,
                                    sig_b64,
                                    pub_to_check
                                )
                                signature_status = (
                                    "VALID" if sig_valid else "INVALID"
                                )
                            except Exception:
                                sig_valid = False
                                signature_status = "INVALID"

                    else:
                        evidence_data = parsed_pkg
                        is_signed = False
                        sig_b64 = ""
                        sig_valid = False
                        signature_status = "UNSIGNED"

                    save_history(
                        operation="DECODE",
                        image_name=stego_video_upload.name,
                        message_length=len(decrypted_json_str.encode("utf-8")),
                        image_width=v_w,
                        image_height=v_h
                    )

                
                st.success(
                    "✅ Payload berhasil diekstrak dan autentikasi AES-256-GCM valid!"
                )

                if signature_status == "VALID":
                    sig_badge_html = (
                        '<span style="background:rgba(16,185,129,0.18); '
                        'border:1px solid rgba(16,185,129,0.5); color:#6ee7b7; '
                        'padding:5px 12px; border-radius:999px; '
                        'font-size:11.5px; font-weight:700;">'
                        '✓ ED25519 SIGNATURE VALID</span>'
                    )

                elif signature_status == "INVALID":
                    sig_badge_html = (
                        '<span style="background:rgba(239,68,68,0.18); '
                        'border:1px solid rgba(239,68,68,0.5); color:#fca5a5; '
                        'padding:5px 12px; border-radius:999px; '
                        'font-size:11.5px; font-weight:700;">'
                        '✕ ED25519 SIGNATURE INVALID</span>'
                    )

                elif signature_status == "NO_PUBLIC_KEY":
                    sig_badge_html = (
                        '<span style="background:rgba(245,158,11,0.18); '
                        'border:1px solid rgba(245,158,11,0.5); color:#fcd34d; '
                        'padding:5px 12px; border-radius:999px; '
                        'font-size:11.5px; font-weight:700;">'
                        '⚠ PUBLIC KEY NOT AVAILABLE</span>'
                    )

                else:
                    sig_badge_html = (
                        '<span style="background:rgba(148,163,184,0.16); '
                        'border:1px solid rgba(148,163,184,0.4); color:#cbd5e1; '
                        'padding:5px 12px; border-radius:999px; '
                        'font-size:11.5px; font-weight:700;">'
                        '— NOT SIGNED</span>'
                    )


                st.markdown(f"""
                <div class="certificate-box">
                    <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px; border-bottom:1px solid rgba(255,255,255,0.12); padding-bottom:14px; margin-bottom:16px;">
                        <div>
                            <div style="color:#6ee7b7; font-family:'JetBrains Mono', monospace; font-size:11px; letter-spacing:2px; font-weight:700;">
                                ✓ AES-GCM PAYLOAD VERIFICATION CERTIFICATE
                            </div>
                            <h3 style="margin:4px 0 0 0; color:#ffffff !important; font-size:1.38rem;">
                                {evidence_data.get("reference_id", "-")}
                            </h3>
                        </div>
                        <div style="display:flex; gap:8px; flex-wrap:wrap;">
                            <span style="background:rgba(16,185,129,0.18); border:1px solid rgba(16,185,129,0.5); color:#6ee7b7; padding:5px 12px; border-radius:999px; font-size:11.5px; font-weight:700;">
                                ✓ AES-GCM PAYLOAD VALID
                            </span>
                            {sig_badge_html}
                        </div>
                    </div>
                    <div style="display:grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap:14px; margin-bottom:12px;">
                        <div>
                            <div style="color:#94a3b8; font-size:11px; text-transform:uppercase;">Kategori Kasus</div>
                            <div style="color:#f8fafc; font-weight:600; font-size:0.93rem; margin-top:2px;">{evidence_data.get("category", "-")}</div>
                        </div>
                        <div>
                            <div style="color:#94a3b8; font-size:11px; text-transform:uppercase;">Penerbit / Pemilik Sah</div>
                            <div style="color:#38bdf8; font-weight:700; font-size:0.93rem; margin-top:2px;">{evidence_data.get("owner", "-")}</div>
                        </div>
                        <div>
                            <div style="color:#94a3b8; font-size:11px; text-transform:uppercase;">Waktu Penyegelan</div>
                            <div style="color:#f8fafc; font-family:'JetBrains Mono', monospace; font-size:0.88rem; margin-top:2px;">{evidence_data.get("sealed_at", "-")}</div>
                        </div>
                    </div>
                    <div style="background:rgba(5,10,20,0.55); padding:10px 14px; border-radius:10px; font-family:'JetBrains Mono', monospace; font-size:11px; color:#94a3b8; word-break:break-all;">
                        <b>SHA-256 File Checksum:</b> {video_sha256}
                    </div>
                </div>
                """, unsafe_allow_html=True)

                st.text_area(
                    "Isi Catatan Bukti / Pesan Rahasia Terdekripsi",
                    value=evidence_data.get("message", ""),
                    height=140,
                    disabled=True
                )

                # Fitur #3: Unduh Sertifikat Verifikasi Resmi (.JSON & .TXT)
                
                # Laporan hasil verifikasi
                verified_time = datetime.now().strftime(
                    "%Y-%m-%d %H:%M:%S WIB"
                )

                if signature_status == "VALID":
                    overall_status = "PAYLOAD_VALID_SIGNATURE_VALID"
                elif signature_status == "INVALID":
                    overall_status = "PAYLOAD_VALID_SIGNATURE_INVALID"
                elif signature_status == "NO_PUBLIC_KEY":
                    overall_status = "PAYLOAD_VALID_SIGNATURE_UNVERIFIABLE"
                else:
                    overall_status = "PAYLOAD_VALID_UNSIGNED"

                cert_report_dict = {
                    "verification_status": overall_status,
                    "aes_gcm_payload_verified": True,
                    "ed25519_signature_status": signature_status,
                    "ed25519_signature_verified": sig_valid,
                    "verified_at": verified_time,
                    "file_name": stego_video_upload.name,
                    "file_sha256": video_sha256,
                    "certificate_details": evidence_data,
                    "ed25519_signature_base64": sig_b64
                }

                cert_txt = (
                    "============================================================\n"
                    "       STEGOSECURE — DIGITAL EVIDENCE VERIFICATION REPORT   \n"
                    "============================================================\n"
                    f"Status Verifikasi   : {overall_status}\n"
                    "AES-GCM Payload     : VALID\n"
                    f"Tanda Tangan Ed25519: {signature_status}\n"
                    f"Waktu Verifikasi    : {verified_time}\n"
                    f"Nama Berkas Video   : {stego_video_upload.name}\n"
                    f"SHA-256 Checksum    : {video_sha256}\n"
                    "------------------------------------------------------------\n"
                    f"ID Referensi        : {evidence_data.get('reference_id', '-')}\n"
                    f"Kategori Kasus      : {evidence_data.get('category', '-')}\n"
                    f"Penerbit / Pemilik  : {evidence_data.get('owner', '-')}\n"
                    f"Waktu Penyegelan    : {evidence_data.get('sealed_at', '-')}\n"
                    "------------------------------------------------------------\n"
                    "Catatan / Pesan Bukti:\n"
                    f"{evidence_data.get('message', '')}\n"
                    "============================================================\n"
                )

                dl1, dl2 = st.columns(2, gap="medium")
                with dl1:
                    st.download_button(
                        label="⬇️ Unduh Sertifikat Verifikasi (.JSON)",
                        data=json.dumps(cert_report_dict, indent=2, ensure_ascii=False),
                        file_name=f"certificate_{evidence_data.get('reference_id', 'verified')}.json",
                        mime="application/json",
                        use_container_width=True
                    )
                with dl2:
                    st.download_button(
                        label="⬇️ Unduh Laporan Audit Bukti (.TXT)",
                        data=cert_txt,
                        file_name=f"audit_report_{evidence_data.get('reference_id', 'verified')}.txt",
                        mime="text/plain",
                        use_container_width=True
                    )

            except Exception as err:
                st.error(
                    "❌ VERIFIKASI GAGAL: Password salah, video bukan hasil StegoSecure, "
                    "atau data terenkripsi telah dimodifikasi."
                )
                st.caption(f"Detail teknis: {err}")


# ==========================================
# TAB 3: ENCODE GAMBAR (SPATIAL LSB & 2D-DCT)
# ==========================================

with tab_img_encode:
    st.markdown("""
    <div class="workspace-banner">
        <h3 style="color:#38bdf8; margin:0; font-size:1.26rem;">
            🖼️ Secure Image Encoder (Spatial LSB & 2D-DCT Frequency Domain)
        </h3>
        <p style="color:#cbd5e1; margin:5px 0 0 0; font-size:0.91rem;">
            Pilih penyisipan domain spasial (<b>Spatial LSB</b>) untuk kapasitas maksimal atau domain frekuensi (<b>2D-DCT</b>) untuk ketahanan kompresi.
        </p>
    </div>
    """, unsafe_allow_html=True)

    left_col, right_col = st.columns([1, 1.15], gap="large")
    original_image = None

    with left_col:
        st.markdown('<span class="step-badge">LANGKAH 01</span>', unsafe_allow_html=True)
        st.markdown("#### 🖼️ Upload Gambar Pembawa")
        uploaded_image = st.file_uploader(
            "Pilih gambar (PNG / JPG / JPEG)",
            type=["png", "jpg", "jpeg"],
            key="encode_image"
        )

        if uploaded_image is not None:
            try:
                original_image = Image.open(uploaded_image).convert("RGB")
                lsb_cap = (original_image.width * original_image.height * 3) // 8
                dct_cap = max(0, ((original_image.width // 8) * (original_image.height // 8)) // 8 - 4)
                st.image(original_image, caption="Preview Cover Image", use_container_width=True)

                i1, i2, i3 = st.columns(3)
                i1.metric("Dimensi", f"{original_image.width}×{original_image.height}")
                i2.metric("Kapasitas LSB", f"{lsb_cap:,} B")
                i3.metric("Kapasitas DCT", f"{dct_cap:,} B")
            except Exception as error:
                st.error(f"Gambar tidak dapat dibuka: {error}")
                original_image = None
        else:
            st.info("📁 Upload gambar PNG atau JPG sebagai media penyimpanan pesan.")

    with right_col:
        st.markdown('<span class="step-badge">LANGKAH 02</span>', unsafe_allow_html=True)
        st.markdown("#### ⚙️ Metode Penyisipan & Pesan Rahasia")

        embed_method = st.selectbox(
            "Domain Steganografi Gambar",
            [
                "Spatial LSB (Kapasitas Besar & PSNR Sangat Tinggi)",
                "Frequency Domain 2D-DCT (Tahan Kompresi Ringan Blok 8x8)"
            ],
            key="img_embed_method"
        )

        message = st.text_area(
            "Pesan yang akan disembunyikan",
            placeholder="Tuliskan pesan rahasia Anda di sini...",
            height=150,
            key="encode_message"
        )
        if message:
            st.caption(f"Ukuran pesan: **{len(message.encode('utf-8')):,} bytes** ({len(message):,} karakter)")

        password = st.text_input(
            "Password enkripsi",
            type="password",
            placeholder="Minimal 8 karakter",
            key="encode_password"
        )
        render_password_strength(password)

    st.divider()

    if st.button("🔐 Enkripsi dan Sembunyikan Pesan di Gambar", type="primary", use_container_width=True, key="encode_button"):
        if original_image is None:
            st.warning("⚠️ Silakan upload gambar terlebih dahulu.")
        elif not message.strip():
            st.warning("⚠️ Pesan rahasia tidak boleh kosong.")
        elif len(password) < 8:
            st.warning("⚠️ Password minimal 8 karakter.")
        else:
            try:
                is_dct = "2D-DCT" in embed_method
                with st.spinner(f"🔄 Mengenkripsi AES-256-GCM & menyisipkan dengan {'2D-DCT' if is_dct else 'Spatial LSB'}..."):
                    encrypted_data = encrypt_message(message, password)

                    if is_dct:
                        stego_image = encode_dct_data(original_image, encrypted_data)
                        prefix_name = "stegosecure_dct"
                    else:
                        stego_image = encode_data(original_image, encrypted_data)
                        prefix_name = "stegosecure_lsb"

                    metrics = analyze_image(original_image, stego_image)

                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
                    output_name = f"{prefix_name}_{timestamp}.png"
                    output_path = OUTPUT_DIR / output_name
                    stego_image.save(output_path, format="PNG")

                    save_history(
                        operation="ENCODE",
                        image_name=output_name,
                        message_length=len(message.encode("utf-8")),
                        image_width=stego_image.width,
                        image_height=stego_image.height,
                        mse=metrics["MSE"],
                        psnr=metrics["PSNR"],
                        ssim=metrics["SSIM"]
                    )

                st.success(f"✅ Pesan berhasil dienkripsi dan disisipkan menggunakan metode **{'2D-DCT' if is_dct else 'Spatial LSB'}**!")

                c1, c2 = st.columns(2, gap="large")
                with c1:
                    st.markdown("**Gambar Asli (Cover Image)**")
                    st.image(original_image, use_container_width=True)
                with c2:
                    st.markdown("**Gambar Hasil (Stego Image)**")
                    st.image(stego_image, use_container_width=True)

                m1, m2, m3 = st.columns(3)
                m1.metric("MSE", f"{metrics['MSE']:.8f}")
                m2.metric("PSNR", f"{metrics['PSNR']:.4f} dB")
                m3.metric("SSIM", f"{metrics['SSIM']:.8f}")

                # --- TAMBAHKAN BLOK INI ---
                trace_img = get_crypto_trace(message, password, encrypted_data)
                with st.expander("🔍 Lihat Langkah Perhitungan Kriptografi (Vigenère Mod-256 + AES-256-GCM)"):
                    st.markdown(f"**1. Plaintext Awal:** `{trace_img['plain_preview']}`")
                    st.markdown(f"**2. Kunci Byte Vigenère (SHA-256):** `{trace_img['vig_key_hex']}`")
                    st.markdown(f"**3. Hasil Lapis 1 — Ciphertext Vigenère (Hex):** `{trace_img['vig_cipher_hex']}`")
                    st.markdown(f"**4. Hasil Lapis 2 — Ciphertext Final AES-256-GCM (Hex):** `{trace_img['aes_cipher_hex']}`")
                    st.caption("Rincian Perhitungan Byte per Karakter (Rumus: C_i = (P_i + K_i) mod 256):")
                    st.dataframe(trace_img["step_table"], use_container_width=True, hide_index=True)
                # --------------------------

                image_buffer = BytesIO()
                stego_image.save(image_buffer, format="PNG")
                st.download_button(
                    label="⬇️ Download Gambar StegoSecure (.PNG)",
                    data=image_buffer.getvalue(),
                    file_name=output_name,
                    mime="image/png",
                    use_container_width=True
                )
            except Exception as error:
                st.error(f"❌ Proses gagal: {error}")


# ==========================================
# TAB 4: DECODE GAMBAR (AUTO-DETECT LSB / 2D-DCT)
# ==========================================

with tab_img_decode:
    st.markdown("""
    <div class="workspace-banner">
        <h3 style="color:#38bdf8; margin:0; font-size:1.26rem;">
            🔓 Secure Image Decoder (Spatial LSB & 2D-DCT)
        </h3>
        <p style="color:#cbd5e1; margin:5px 0 0 0; font-size:0.91rem;">
            Ekstrak bit ciphertext dari gambar StegoSecure (mendukung mode Spatial LSB maupun Frequency Domain 2D-DCT).
        </p>
    </div>
    """, unsafe_allow_html=True)

    left_col, right_col = st.columns([1, 1.15], gap="large")
    stego_image = None

    with left_col:
        st.markdown('<span class="step-badge">LANGKAH 01</span>', unsafe_allow_html=True)
        st.markdown("#### 🖼️ Upload Gambar StegoSecure")
        stego_upload = st.file_uploader("Pilih gambar StegoSecure (.PNG / .JPG)", type=["png", "jpg", "jpeg"], key="decode_image")

        if stego_upload is not None:
            try:
                stego_image = Image.open(stego_upload).convert("RGB")
                st.image(stego_image, caption="Preview Gambar StegoSecure", use_container_width=True)
            except Exception as error:
                st.error(f"Gambar tidak dapat dibuka: {error}")
                stego_image = None
        else:
            st.info("📁 Upload gambar hasil Encode.")

    with right_col:
        st.markdown('<span class="step-badge">LANGKAH 02</span>', unsafe_allow_html=True)
        st.markdown("#### ⚙️ Metode Ekstraksi & Password")

        decode_method = st.selectbox(
            "Metode Ekstraksi Gambar",
            [
                "Auto-Detect (Coba Spatial LSB lalu 2D-DCT)",
                "Spatial LSB",
                "Frequency Domain 2D-DCT"
            ],
            key="img_decode_method"
        )
        decode_password = st.text_input("Masukkan password dekripsi", type="password", key="decode_password")

    st.divider()

    if st.button("🔓 Ekstrak dan Dekripsi Pesan Gambar", type="primary", use_container_width=True, key="decode_button"):
        if stego_image is None:
            st.warning("⚠️ Upload gambar StegoSecure terlebih dahulu.")
        elif not decode_password:
            st.warning("⚠️ Masukkan password dekripsi.")
        else:
            try:
                with st.spinner("🔄 Mengekstrak dan mendekripsi pesan..."):
                    decrypted_message = None

                    if decode_method == "Spatial LSB":
                        encrypted_data = decode_data(stego_image)
                        decrypted_message = decrypt_message(encrypted_data, decode_password)
                    elif decode_method == "Frequency Domain 2D-DCT":
                        encrypted_data = decode_dct_data(stego_image)
                        decrypted_message = decrypt_message(encrypted_data, decode_password)
                    else:
                        try:
                            encrypted_data = decode_data(stego_image)
                            decrypted_message = decrypt_message(encrypted_data, decode_password)
                        except Exception:
                            encrypted_data = decode_dct_data(stego_image)
                            decrypted_message = decrypt_message(encrypted_data, decode_password)

                    save_history(
                        operation="DECODE",
                        image_name=stego_upload.name,
                        message_length=len(decrypted_message.encode("utf-8")),
                        image_width=stego_image.width,
                        image_height=stego_image.height
                    )

                st.success("✅ Pesan berhasil diekstrak dan didekripsi!")
                st.text_area("Pesan Rahasia Terpulihkan", value=decrypted_message, height=180, disabled=True)
            except Exception as error:
                st.error("❌ Gagal mengekstrak pesan. Pastikan gambar benar, metode sesuai, dan password tepat.")
                st.caption(f"Detail teknis: {error}")

# ==========================================
# TAB BARU: TEXT STEGANOGRAPHY (ZERO-WIDTH CHARS)
# ==========================================

with tab_text_stego:
    st.markdown("""
    <div class="workspace-banner">
        <h3 style="color:#38bdf8; margin:0; font-size:1.26rem;">
            💬 Text-in-Text Steganography (Zero-Width Unicode)
        </h3>
        <p style="color:#cbd5e1; margin:5px 0 0 0; font-size:0.91rem;">
            Sisipkan pesan rahasia ke dalam kalimat percakapan biasa — bisa langsung <b>tanpa password</b> (aman di-copy ke WhatsApp) atau dikunci dengan <b>Vigenère Mod-256 + AES-256-GCM</b>.
        </p>
    </div>
    """, unsafe_allow_html=True)

    txt_mode1, txt_mode2 = st.tabs(["🔒 Sembunyikan ke Kalimat", "🔓 Ekstrak dari Kalimat"])

    with txt_mode1:
        cover_sentence = st.text_input(
            "Kalimat Biasa (Kalimat Penyamar yang Terlihat di Chat)",
            placeholder="Contoh: Besok jangan lupa bawa modul praktikum Kriptografi di Lab H.3.2 ya.",
            key="zwc_cover"
        )
        hidden_secret = st.text_area(
            "Pesan Rahasia yang Disembunyikan",
            placeholder="Contoh: Kunci_Vigenere: UDINUS2026 | AES_256_Key: 9F8E7D6C5B4A3210",
            height=115,
            key="zwc_secret"
        )

        use_zwc_pass = st.checkbox(
            "🔐 Kunci juga dengan Password (Super-Encryption Vigenère + AES-256-GCM)",
            value=False,
            key="chk_zwc_pass"
        )

        zwc_pass_enc = ""
        if use_zwc_pass:
            zwc_pass_enc = st.text_input(
                "Password Enkripsi (Minimal 8 karakter)",
                type="password",
                key="zwc_pass_enc"
            )
            render_password_strength(zwc_pass_enc)

        if st.button("💬 Sisipkan Pesan ke Kalimat", type="primary", use_container_width=True, key="btn_zwc_enc"):
            if len(cover_sentence.strip()) < 2:
                st.warning("⚠️ Kalimat penyamar minimal 2 karakter.")
            elif not hidden_secret.strip():
                st.warning("⚠️ Pesan rahasia tidak boleh kosong.")
            elif use_zwc_pass and len(zwc_pass_enc) < 8:
                st.warning("⚠️ Password minimal 8 karakter jika mode enkripsi dicentang.")
            else:
                try:
                    # Header b"\x00" = Tanpa Password | b"\x01" = Terenkripsi Password
                    if use_zwc_pass:
                        payload_bytes = b"\x01" + encrypt_message(hidden_secret, zwc_pass_enc)
                    else:
                        payload_bytes = b"\x00" + hidden_secret.encode("utf-8")

                    stego_sentence = encode_text_stego(cover_sentence, payload_bytes)

                    save_history(
                        operation="ENCODE",
                        image_name="text_zwc_stego.txt",
                        message_length=len(hidden_secret.encode("utf-8")),
                        image_width=len(stego_sentence),
                        image_height=1
                    )

                    status_label = "Terenkripsi Password" if use_zwc_pass else "Tanpa Password (Siap Kirim WA)"
                    st.success(
                        f"✅ Berhasil ({status_label})! Kalimat terlihat memiliki **{len(cover_sentence)} karakter**, "
                        f"namun sebenarnya menyimpan **{len(stego_sentence)} karakter Unicode**."
                    )
                    st.text_area(
                        "Salin (Copy) Kalimat Hasil di Bawah Ini lalu Kirim ke WhatsApp:",
                        value=stego_sentence,
                        height=105
                    )
                except Exception as err:
                    st.error(f"❌ Gagal menyisipkan pesan: {err}")

    with txt_mode2:
        stego_input_text = st.text_area(
            "Tempel (Paste) Kalimat dari WhatsApp / Chat",
            placeholder="Tempelkan kalimat biasa yang diterima...",
            height=115,
            key="zwc_stego_in"
        )
        zwc_pass_dec = st.text_input(
            "Password Dekripsi (Kosongkan jika dibuat tanpa password)",
            type="password",
            key="zwc_pass_dec"
        )

        if st.button("🔓 Baca Pesan Rahasia dari Kalimat", type="primary", use_container_width=True, key="btn_zwc_dec"):
            if not stego_input_text:
                st.warning("⚠️ Tempelkan kalimat terlebih dahulu.")
            else:
                try:
                    extracted_blob = decode_text_stego(stego_input_text)
                    flag = extracted_blob[:1]
                    content_bytes = extracted_blob[1:]

                    if flag == b"\x01":
                        if not zwc_pass_dec:
                            st.warning("🔐 Pesan ini dikunci password. Masukkan password dekripsinya dulu.")
                            st.stop()
                        recovered_secret = decrypt_message(content_bytes, zwc_pass_dec)
                    elif flag == b"\x00":
                        recovered_secret = content_bytes.decode("utf-8")
                    else:
                        recovered_secret = decrypt_message(extracted_blob, zwc_pass_dec)

                    save_history(
                        operation="DECODE",
                        image_name="text_zwc_stego.txt",
                        message_length=len(recovered_secret.encode("utf-8")),
                        image_width=len(stego_input_text),
                        image_height=1
                    )

                    st.success("✅ Pesan rahasia berhasil diekstrak!")
                    st.text_area("Isi Pesan Rahasia:", value=recovered_secret, height=120, disabled=True)
                except Exception as err:
                    st.error(f"❌ Gagal mengekstrak pesan: {err}")
# ==========================================
# TAB 5: RIWAYAT & ANALISIS (FITUR #4)
# ==========================================

with tab_history:
    st.markdown("""
    <div class="workspace-banner">
        <h3 style="color:#38bdf8; margin:0; font-size:1.26rem;">
            📊 Security Analytics & Audit Dashboard
        </h3>
        <p style="color:#cbd5e1; margin:5px 0 0 0; font-size:0.91rem;">
            Pantau seluruh riwayat pengujian Gambar & Video, filter berdasarkan jenis media, ekspor CSV, atau bersihkan log sebelum demo.
        </p>
    </div>
    """, unsafe_allow_html=True)

    history = get_history(limit=200)

    if history:
        df = pd.DataFrame(history)

        # Deteksi otomatis jenis media berdasarkan ekstensi nama file
       # Deteksi otomatis jenis media berdasarkan ekstensi nama file
        def detect_media_type(filename: str) -> str:
            ext = Path(str(filename)).suffix.lower()
            if ext in [".mp4", ".avi", ".mov", ".mkv"]:
                return "🎬 Video"
            if ext == ".txt":
                return "💬 Teks (ZWC)"
            return "🖼️ Gambar"

        df.insert(1, "Jenis Media", df["image_name"].apply(detect_media_type))

        avg_psnr = pd.to_numeric(df["psnr"], errors="coerce").dropna()
        avg_ssim = pd.to_numeric(df["ssim"], errors="coerce").dropna()

        s1, s2, s3, s4 = st.columns(4, gap="medium")
        s1.metric("Total Log", f"{len(df):,}")
        s2.metric("Media Video", f"{(df['Jenis Media'] == '🎬 Video').sum():,}")
        s3.metric("Rata-rata PSNR", f"{avg_psnr.mean():.2f} dB" if not avg_psnr.empty else "N/A")
        s4.metric("Rata-rata SSIM", f"{avg_ssim.mean():.6f}" if not avg_ssim.empty else "N/A")

        st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)
        st.bar_chart(df["operation"].value_counts(), color="#22d3ee", use_container_width=True)
        st.divider()

        f_col1, f_col2 = st.columns(2, gap="medium")
        with f_col1:
            selected_media = st.selectbox(
                "Filter Jenis Media",
                ["Semua Media", "🎬 Video", "🖼️ Gambar", "💬 Teks (ZWC)"]
            )
        with f_col2:
            selected_op = st.selectbox(
                "Filter Jenis Operasi",
                ["Semua Aktivitas"] + sorted(df["operation"].unique().tolist())
            )

        filtered_df = df.copy()
        if selected_media != "Semua Media":
            filtered_df = filtered_df[filtered_df["Jenis Media"] == selected_media]
        if selected_op != "Semua Aktivitas":
            filtered_df = filtered_df[filtered_df["operation"] == selected_op]

        st.dataframe(filtered_df, use_container_width=True, hide_index=True)

        st.divider()
        act1, act2 = st.columns([2, 1], gap="medium")

        with act1:
            csv_data = filtered_df.to_csv(index=False).encode("utf-8-sig")
            st.download_button(
                label="⬇️ Export Log Pengujian ke CSV (Untuk Laporan UAS)",
                data=csv_data,
                file_name=f"stegosecure_report_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv",
                use_container_width=True
            )

        with act2:
            if st.button("🗑️ Bersihkan Semua Log Riwayat", use_container_width=True, key="btn_clear_history"):
                clear_history()
                st.toast("Riwayat aktivitas berhasil dibersihkan!", icon="🗑️")
                st.rerun()
    else:
        st.info("📭 Belum ada riwayat aktivitas. Lakukan proses Encode atau Decode terlebih dahulu.")


# ==========================================
# TAB 6: ARSITEKTUR & TENTANG
# ==========================================

with tab_about:
    st.markdown("""
    <div class="hero-wrapper" style="text-align:center;">
        <div class="hero-eyebrow">SYSTEM ARCHITECTURE & CRYPTOGRAPHIC DESIGN</div>
        <h2 style="color:#38bdf8; margin:0; font-size:1.9rem;">🔐 StegoSecure Multimedia Architecture</h2>
        <p style="color:#cbd5e1; max-width:760px; margin:12px auto 0 auto; line-height:1.65;">
            Arsitektur keamanan hibrida yang memadukan <b>Scrypt + AES-256-GCM</b>, tanda tangan digital asimetris
            <b>Ed25519</b>, steganografi domain spasial <b>LSB</b>, serta domain frekuensi <b>2D-DCT</b>.
        </p>
    </div>
    """, unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns(4, gap="medium")
    with c1:
        st.markdown("""
        <div class="arch-card">
            <div style="font-size:24px; margin-bottom:8px;">🔒</div>
            <h4 style="color:#38bdf8 !important; font-size:1rem;">Scrypt + AES-256-GCM</h4>
            <p style="font-size:0.84rem; line-height:1.55; margin:0;">
                Menjamin kerahasiaan pesan dan mendeteksi perubahan bit melalui <i>Authentication Tag</i> GCM.
            </p>
        </div>
        """, unsafe_allow_html=True)

    with c2:
        st.markdown("""
        <div class="arch-card">
            <div style="font-size:24px; margin-bottom:8px;">✒️</div>
            <h4 style="color:#38bdf8 !important; font-size:1rem;">Ed25519 Signature</h4>
            <p style="font-size:0.84rem; line-height:1.55; margin:0;">
                Tanda tangan digital kurva eliptik untuk memvalidasi keaslian penerbit sertifikat bukti digital.
            </p>
        </div>
        """, unsafe_allow_html=True)

    with c3:
        st.markdown("""
        <div class="arch-card">
            <div style="font-size:24px; margin-bottom:8px;">🌊</div>
            <h4 style="color:#38bdf8 !important; font-size:1rem;">Spatial LSB & 2D-DCT</h4>
            <p style="font-size:0.84rem; line-height:1.55; margin:0;">
                Mendukung penyisipan spasial berkapasitas besar serta domain frekuensi 2D-DCT blok 8×8.
            </p>
        </div>
        """, unsafe_allow_html=True)

    with c4:
        st.markdown("""
        <div class="arch-card">
            <div style="font-size:24px; margin-bottom:8px;">🎲</div>
            <h4 style="color:#38bdf8 !important; font-size:1rem;">SHA-256 Frame Seed</h4>
            <p style="font-size:0.84rem; line-height:1.55; margin:0;">
                Mengacak urutan frame penyisipan pada video berdasarkan <i>hash</i> password pengguna.
            </p>
        </div>
        """, unsafe_allow_html=True)

st.divider()
st.markdown(
    "<div style='text-align:center; color:#64748b; font-size:12px;'>"
    "🔐 <b>StegoSecure v2.0</b> — Hybrid Cryptography & Frequency/Spatial Steganography System"
    "</div>",
    unsafe_allow_html=True
)

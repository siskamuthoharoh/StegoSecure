# 🛡️ StegoSecure — Hybrid Cryptography & Multi-Domain Steganography

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://stegosecure-app.streamlit.app/)
![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![License](https://img.shields.io/badge/Course-UAS%20Kriptografi-success)

**StegoSecure** adalah aplikasi web keamanan pesan digital berbasis **Super-Encryption** (*defense-in-depth*), **Tanda Tangan Digital (Ed25519)**, dan **Steganografi Multi-Domain** pada tiga jenis media sekaligus: **Video, Gambar, dan Teks**.

Proyek ini dikembangkan untuk memenuhi Tugas Akhir (UAS) Mata Kuliah **Kriptografi**, Program Studi **Teknik Informatika**, **Universitas Dian Nuswantoro (UDINUS)** Semarang.

---

## 🌐 Live Demo & Akses Cepat

Dosen dan penguji dapat langsung mencoba aplikasi tanpa instalasi lokal melalui tautan berikut:

* **Web Aplikasi (Streamlit Cloud):** [https://stegosecure-app.streamlit.app/](https://stegosecure-app.streamlit.app/)
* **Source Code (GitHub):** [https://github.com/siskamuthoharoh/StegoSecure](https://github.com/siskamuthoharoh/StegoSecure)

---

## 🎯 Latar Belakang & Masalah yang Diselesaikan

1. **Keaslian Bukti Digital & Hak Cipta:** Rekaman video (seperti CCTV/dashcam) maupun karya digital mudah dimodifikasi atau diklaim ulang. Tanda tangan digital **Ed25519** menjamin otentisitas pembuat dan integritas bukti.
2. **Kelemahan Enkripsi Konvensional:** Pesan acak (*ciphertext*) memang aman secara matematis, namun tampilannya yang mencurigakan dapat memancing perhatian pihak ketiga.
3. **Praktikalitas Komunikasi Multi-Media:** Sistem menyatukan pengamanan untuk **Video**, **Gambar**, dan **Teks chat** (kompatibel *copy-paste* WhatsApp) dalam satu antarmuka web.

---

## ✨ Fitur Utama & Arsitektur Keamanan

### 1. Lapisan Kriptografi (Super-Encryption & Autentikasi)
* **Vigenère Cipher Modulo 256 (`src/classic_cipher.py`):** Enkripsi lapis pertama berbasis *byte* (`0–255`) sehingga mendukung huruf, angka, simbol, hingga format JSON. Dilengkapi fitur `get_crypto_trace()` untuk menampilkan rincian perhitungan byte secara transparan di web.
* **Scrypt KDF + AES-256-GCM (`src/encryption.py`):** Password diturunkan menjadi kunci 256-bit yang tahan serangan *brute-force* menggunakan Scrypt, lalu dikunci dengan **AES-256-GCM** untuk menjamin kerahasiaan sekaligus keutuhan data (*Authentication Tag*).
* **Ed25519 Digital Signature (`src/digital_signature.py`):** Tanda tangan digital asimetris untuk memverifikasi identitas penerbit dan integritas sertifikat bukti digital pada video.

### 2. Steganografi Multi-Domain
* **Video — Key-Seeded Multi-Frame LSB (`src/video_steganography.py`):** Menyebarkan bit pesan secara acak ke beberapa *frame* video berdasarkan *seed* hash **SHA-256** dari password.
* **Gambar — Spatial LSB (`src/steganography.py`):** Menyisipkan bit terenkripsi pada *Least Significant Bit* piksel RGB untuk kapasitas besar dan kualitas visual sangat tinggi.
* **Gambar — 2D-DCT Blok 8×8 (`src/dct_steganography.py`):** Menyisipkan data pada domain frekuensi menengah blok `8×8`.
* **Teks — Zero-Width Unicode (`src/text_steganography.py`):** Menyembunyikan pesan dalam karakter spasi tak terlihat (*Zero-Width Characters*) di antara kalimat chat biasa (mendukung mode tanpa password & dengan password).

### 3. Evaluasi & Logging
* **Analisis Kualitas Visual (`src/image_analysis.py`):** Menghitung metrik **MSE**, **PSNR (dB)**, dan **SSIM** secara otomatis.
* **Riwayat & Ekspor Data (`src/database.py`):** Mencatat log aktivitas pengujian ke **SQLite** tanpa pernah menyimpan password maupun isi pesan rahasia, lengkap dengan fitur filter dan ekspor **CSV**.

---

## 📊 Hasil Pengujian Imperseptibilitas (Kualitas Visual)

| No | Berkas Media Uji | Metode / Skenario | Resolusi | MSE | PSNR (dB) | SSIM |
| :-: | :--- | :--- | :-: | :-: | :-: | :-: |
| 1 | `sample_img1.png` | Gambar — Spatial LSB | 500×500 | 0,00041333 | 81,9678 | 0,99999903 |
| 2 | `sample_img1.png` | Gambar — 2D-DCT (8×8) | 500×500 | 3,40600000 | 42,8000 | — |
| 3 | `stegosecure_video_20261203_113516_319049.mp4` | Video — Multi-Frame + Ed25519 | 1920×1080 | 0,00034288 | 82,7794 | 0,99999744 |
| 4 | `text_zwc_stego.txt` | Teks — Zero-Width Unicode | Teks (UTF-8) | N/A | N/A | 100% Identik Visual |

> *Catatan:* Seluruh pengujian media gambar dan video menghasilkan **PSNR > 40 dB** serta **SSIM ≈ 1,0**, yang membuktikan perubahan visual tidak dapat dibedakan oleh mata manusia.

---

## 📁 Struktur Proyek

```text
StegoSecure/
├── app.py                        # Antarmuka web utama (Streamlit)
├── requirements.txt              # Daftar dependensi Python
├── README.md                     # Dokumentasi proyek
└── assets/
    └── src/
        ├── classic_cipher.py     # Vigenère Cipher Mod-256 & crypto trace
        ├── encryption.py         # Scrypt KDF + AES-256-GCM
        ├── digital_signature.py  # Tanda tangan digital Ed25519
        ├── steganography.py      # Gambar — Spatial LSB
        ├── dct_steganography.py  # Gambar — 2D-DCT (8×8)
        ├── video_steganography.py# Video — Multi-Frame LSB
        ├── text_steganography.py # Teks — Zero-Width Unicode (ZWC)
        ├── image_analysis.py     # Perhitungan MSE, PSNR, SSIM
        └── database.py           # Logging SQLite & ekspor CSV


from pathlib import Path
import sqlite3

from src.database import (
    initialize_database,
    save_history,
    get_history,
    clear_history,
    DATABASE_PATH
)

print("=" * 55)
print("PENGUJIAN DATABASE STEGOSECURE")
print("=" * 55)

# ==========================================
# 1. INISIALISASI DATABASE
# ==========================================

print("\n[1] Menguji inisialisasi database...")

initialize_database()

assert DATABASE_PATH.exists()

print("Database berhasil diinisialisasi.")
print(f"Lokasi: {DATABASE_PATH}")

# ==========================================
# 2. MEMERIKSA STRUKTUR TABEL
# ==========================================

print("\n[2] Memeriksa struktur tabel...")

connection = sqlite3.connect(DATABASE_PATH)

try:
    cursor = connection.execute(
        "PRAGMA table_info(history)"
    )

    columns = [row[1] for row in cursor.fetchall()]

    required_columns = [
        "id",
        "operation",
        "image_name",
        "message_length",
        "image_width",
        "image_height",
        "mse",
        "psnr",
        "ssim",
        "created_at"
    ]

    for column in required_columns:
        assert column in columns

    print("Seluruh kolom wajib tersedia.")

finally:
    connection.close()

# ==========================================
# 3. MEMBERSIHKAN DATA UJI
# ==========================================

print("\n[3] Membersihkan data pengujian sebelumnya...")

clear_history()

print("Riwayat berhasil dibersihkan.")

# ==========================================
# 4. MENYIMPAN RIWAYAT ENCODE
# ==========================================

print("\n[4] Menguji penyimpanan riwayat ENCODE...")

save_history(
    operation="ENCODE",
    image_name="gambar_uji.png",
    message_length=120,
    image_width=512,
    image_height=512,
    mse=0.001,
    psnr=78.0,
    ssim=0.999
)

print("Riwayat ENCODE berhasil disimpan.")

# ==========================================
# 5. MENYIMPAN RIWAYAT VIDEO
# ==========================================

print("\n[5] Menguji penyimpanan riwayat ENCODE_VIDEO...")

save_history(
    operation="ENCODE_VIDEO",
    image_name="video_uji.mp4",
    message_length=256,
    image_width=1920,
    image_height=1080,
    mse=0.0001,
    psnr=90.0,
    ssim=0.9999
)

print("Riwayat ENCODE_VIDEO berhasil disimpan.")

# ==========================================
# 6. MENGAMBIL RIWAYAT
# ==========================================

print("\n[6] Menguji pengambilan riwayat...")

history = get_history()

assert len(history) == 2

print(f"Jumlah riwayat: {len(history)}")

for item in history:
    print(
        item["operation"],
        "-",
        item["image_name"]
    )

# ==========================================
# 7. MEMERIKSA URUTAN TERBARU
# ==========================================

print("\n[7] Menguji urutan riwayat terbaru...")

assert history[0]["operation"] == "ENCODE_VIDEO"
assert history[1]["operation"] == "ENCODE"

print("Urutan riwayat terbaru sudah benar.")

# ==========================================
# 8. MENGUJI VALIDASI OPERASI
# ==========================================

print("\n[8] Menguji penolakan operasi tidak valid...")

try:
    save_history(
        operation="HACK",
        image_name="test.png"
    )

    raise AssertionError(
        "Operasi tidak valid seharusnya ditolak."
    )

except ValueError:
    print("Operasi tidak valid berhasil ditolak.")

# ==========================================
# 9. MENGUJI PEMBATASAN JUMLAH RIWAYAT
# ==========================================

print("\n[9] Menguji parameter limit...")

limited_history = get_history(limit=1)

assert len(limited_history) == 1

print("Pembatasan jumlah riwayat berhasil.")

# ==========================================
# 10. MENGUJI PENGHAPUSAN RIWAYAT
# ==========================================

print("\n[10] Menguji penghapusan riwayat...")

clear_history()

remaining_history = get_history()

assert len(remaining_history) == 0

print("Seluruh riwayat berhasil dihapus.")

# ==========================================
# HASIL AKHIR
# ==========================================

print("\n" + "=" * 55)
print("SELURUH PENGUJIAN DATABASE BERHASIL")
print("=" * 55)

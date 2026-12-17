
from pathlib import Path
import numpy as np
from PIL import Image

from src.steganography import encode_data, decode_data
from src.encryption import encrypt_message, decrypt_message

# ==========================================
# KONFIGURASI
# ==========================================

PROJECT_DIR = Path(r"D:\StegoSecure")
OUTPUT_DIR = PROJECT_DIR / "assets" / "outputs"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

IMAGE_PATH = OUTPUT_DIR / "lsb_original.png"
STEGO_PATH = OUTPUT_DIR / "lsb_stego.png"

PASSWORD = "StegoSecure2026!"

ORIGINAL_MESSAGE = (
    "StegoSecure menggabungkan AES-256-GCM "
    "dengan metode Spatial Domain LSB."
)

print("=" * 55)
print("PENGUJIAN SPATIAL LSB STEGOSECURE")
print("=" * 55)

# ==========================================
# 1. MEMBUAT GAMBAR UJI
# ==========================================

print("\n[1] Membuat gambar uji...")

rng = np.random.default_rng(42)

image_array = rng.integers(
    0, 256,
    size=(512, 512, 3),
    dtype=np.uint8
)

original_image = Image.fromarray(image_array)
original_image.save(IMAGE_PATH)

print("Gambar berhasil dibuat.")
print(f"Resolusi: {original_image.width} x {original_image.height}")

# ==========================================
# 2. ENKRIPSI PESAN
# ==========================================

print("\n[2] Mengenkripsi pesan dengan AES-256-GCM...")

encrypted_data = encrypt_message(
    ORIGINAL_MESSAGE,
    PASSWORD
)

print("Enkripsi berhasil.")
print(f"Ukuran data terenkripsi: {len(encrypted_data)} bytes")

# ==========================================
# 3. ENCODE SPATIAL LSB
# ==========================================

print("\n[3] Menguji penyisipan data LSB...")

stego_image = encode_data(
    original_image,
    encrypted_data
)

stego_image.save(STEGO_PATH)

print("Penyisipan berhasil.")
print(f"File stego: {STEGO_PATH}")

# ==========================================
# 4. DECODE SPATIAL LSB
# ==========================================

print("\n[4] Menguji ekstraksi data LSB...")

extracted_data = decode_data(stego_image)

assert extracted_data == encrypted_data

print("Ekstraksi berhasil.")
print("Data terenkripsi hasil ekstraksi sama dengan data asli.")

# ==========================================
# 5. DEKRIPSI PESAN
# ==========================================

print("\n[5] Menguji dekripsi hasil ekstraksi...")

decrypted_message = decrypt_message(
    extracted_data,
    PASSWORD
)

assert decrypted_message == ORIGINAL_MESSAGE

print("Dekripsi berhasil.")
print("Pesan asli berhasil dipulihkan.")

# ==========================================
# 6. MENGUKUR KUALITAS GAMBAR
# ==========================================

print("\n[6] Mengukur kualitas gambar...")

original_array = np.array(original_image).astype(np.float64)
stego_array = np.array(stego_image).astype(np.float64)

assert original_array.shape == stego_array.shape

mse = np.mean((original_array - stego_array) ** 2)

if mse == 0:
    psnr = float("inf")
else:
    psnr = 10 * np.log10((255 ** 2) / mse)

print(f"MSE : {mse:.8f}")
print(f"PSNR: {psnr:.4f} dB")

print("Dimensi gambar tetap sama.")

# ==========================================
# 7. MENGUJI KAPASITAS GAMBAR
# ==========================================

print("\n[7] Menguji penolakan data terlalu besar...")

small_image = Image.new("RGB", (8, 8), color="white")

try:
    encode_data(
        small_image,
        b"A" * 100
    )

    raise AssertionError(
        "Seharusnya data terlalu besar ditolak."
    )

except ValueError:
    print("Data melebihi kapasitas berhasil ditolak.")

# ==========================================
# 8. MENGUJI FUNGSI TEKS
# ==========================================

print("\n[8] Menguji kompatibilitas fungsi teks...")

from src.steganography import encode_message, decode_message

text_image = Image.new("RGB", (128, 128), color="white")

text_stego = encode_message(
    text_image,
    "Pengujian fungsi teks StegoSecure."
)

text_result = decode_message(text_stego)

assert text_result == "Pengujian fungsi teks StegoSecure."

print("Encode dan decode teks berhasil.")

# ==========================================
# HASIL AKHIR
# ==========================================

print("\n" + "=" * 55)
print("SELURUH PENGUJIAN SPATIAL LSB BERHASIL")
print("=" * 55)

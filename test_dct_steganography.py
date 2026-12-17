
from pathlib import Path
import numpy as np
from PIL import Image

from src.dct_steganography import (
    encode_dct_data,
    decode_dct_data
)

# ==========================================
# KONFIGURASI
# ==========================================

PROJECT_DIR = Path(r"D:\StegoSecure")
OUTPUT_DIR = PROJECT_DIR / "assets" / "outputs"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

IMAGE_PATH = OUTPUT_DIR / "dct_original.png"
STEGO_PATH = OUTPUT_DIR / "dct_stego.png"

ORIGINAL_MESSAGE = (
    b"StegoSecure DCT Test - "
    b"Pengujian Frequency Domain 2D-DCT."
)

# ==========================================
# MEMBUAT GAMBAR UJI
# ==========================================

print("=" * 55)
print("PENGUJIAN MODUL DCT STEGOSECURE")
print("=" * 55)

print("\n[1] Membuat gambar uji...")

rng = np.random.default_rng(42)

# Gambar RGB 512 x 512 dengan variasi piksel
image_array = rng.integers(
    0, 256,
    size=(512, 512, 3),
    dtype=np.uint8
)

original_image = Image.fromarray(image_array)
original_image.save(IMAGE_PATH)

print("Gambar uji berhasil dibuat.")
print(f"Resolusi: {original_image.width} x {original_image.height}")

# ==========================================
# ENCODE
# ==========================================

print("\n[2] Menguji Encode DCT...")

try:
    stego_image = encode_dct_data(
        original_image,
        ORIGINAL_MESSAGE
    )

    stego_image.save(STEGO_PATH)

    print("Encode berhasil.")
    print(f"File stego: {STEGO_PATH}")

except Exception as e:
    print(f"Encode gagal: {e}")
    raise

# ==========================================
# DECODE
# ==========================================

print("\n[3] Menguji Decode DCT...")

try:
    extracted_message = decode_dct_data(stego_image)

    if extracted_message == ORIGINAL_MESSAGE:
        print("Decode berhasil.")
        print("Data hasil ekstraksi sama dengan data asli.")
    else:
        print("Decode gagal: data tidak sama.")
        print("Data asli     :", ORIGINAL_MESSAGE)
        print("Data ekstraksi:", extracted_message)
        raise AssertionError("Hasil ekstraksi tidak cocok.")

except Exception as e:
    print(f"Decode gagal: {e}")
    raise

# ==========================================
# PENGUJIAN KAPASITAS DAN KUALITAS
# ==========================================

print("\n[4] Mengukur kualitas gambar...")

original_array = np.array(original_image).astype(np.float64)
stego_array = np.array(stego_image).astype(np.float64)

mse = np.mean((original_array - stego_array) ** 2)

if mse == 0:
    psnr = float("inf")
else:
    psnr = 10 * np.log10((255 ** 2) / mse)

print(f"MSE : {mse:.8f}")
print(f"PSNR: {psnr:.4f} dB")

print("\n" + "=" * 55)
print("SELURUH PENGUJIAN DCT BERHASIL")
print("=" * 55)

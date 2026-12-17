
from pathlib import Path

import numpy as np
from PIL import Image

from src.image_analysis import (
    calculate_mse,
    calculate_psnr,
    calculate_ssim,
    analyze_image
)

print("=" * 55)
print("PENGUJIAN IMAGE ANALYSIS STEGOSECURE")
print("=" * 55)

OUTPUT_DIR = Path(r"D:\StegoSecure\assets\outputs")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# ==========================================
# 1. MEMBUAT GAMBAR UJI
# ==========================================

print("\n[1] Membuat gambar uji...")

rng = np.random.default_rng(42)

original_array = rng.integers(
    0, 256,
    size=(128, 128, 3),
    dtype=np.uint8
)

original = Image.fromarray(original_array)

print("Gambar asli berhasil dibuat.")

# ==========================================
# 2. MENGUJI GAMBAR IDENTIK
# ==========================================

print("\n[2] Menguji dua gambar identik...")

identical = original.copy()

mse_identical = calculate_mse(original, identical)
psnr_identical = calculate_psnr(original, identical)
ssim_identical = calculate_ssim(original, identical)

assert mse_identical == 0
assert psnr_identical == float("inf")
assert np.isclose(ssim_identical, 1.0)

print(f"MSE : {mse_identical}")
print(f"PSNR: {psnr_identical}")
print(f"SSIM: {ssim_identical}")

# ==========================================
# 3. MENGUJI GAMBAR YANG DIMODIFIKASI
# ==========================================

print("\n[3] Menguji gambar yang dimodifikasi...")

modified_array = original_array.copy()

# Mengubah sebagian kecil nilai piksel
modified_array[0:20, 0:20, :] = np.clip(
    modified_array[0:20, 0:20, :].astype(np.int16) + 5,
    0,
    255
).astype(np.uint8)

modified = Image.fromarray(modified_array)

mse = calculate_mse(original, modified)
psnr = calculate_psnr(original, modified)
ssim = calculate_ssim(original, modified)

assert mse > 0
assert np.isfinite(psnr)
assert -1 <= ssim <= 1

print(f"MSE : {mse:.8f}")
print(f"PSNR: {psnr:.4f} dB")
print(f"SSIM: {ssim:.8f}")

# ==========================================
# 4. MENGUJI ANALISIS GABUNGAN
# ==========================================

print("\n[4] Menguji analyze_image()...")

results = analyze_image(original, modified)

assert set(results.keys()) == {"MSE", "PSNR", "SSIM"}

print("Hasil analisis gabungan:")
for metric, value in results.items():
    print(f"{metric}: {value}")

# ==========================================
# 5. MENGUJI PERBEDAAN UKURAN
# ==========================================

print("\n[5] Menguji validasi ukuran gambar...")

different_size = Image.new("RGB", (64, 64), color="white")

try:
    calculate_mse(original, different_size)
    raise AssertionError("Ukuran gambar berbeda seharusnya ditolak.")

except ValueError:
    print("MSE menolak ukuran gambar yang berbeda.")

try:
    calculate_ssim(original, different_size)
    raise AssertionError("Ukuran gambar berbeda seharusnya ditolak.")

except ValueError:
    print("SSIM menolak ukuran gambar yang berbeda.")

# ==========================================
# 6. MENYIMPAN HASIL GAMBAR
# ==========================================

original.save(OUTPUT_DIR / "analysis_original.png")
modified.save(OUTPUT_DIR / "analysis_modified.png")

print("\nGambar pengujian berhasil disimpan.")

# ==========================================
# HASIL AKHIR
# ==========================================

print("\n" + "=" * 55)
print("SELURUH PENGUJIAN IMAGE ANALYSIS BERHASIL")
print("=" * 55)

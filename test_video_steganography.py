
from pathlib import Path

from src.video_steganography import (
    encode_video_data,
    decode_video_data
)

# GANTI dengan lokasi video MP4 milikmu.
INPUT_VIDEO = r"D:\StegoSecure\assets\uploads\video_uji.mp4"

OUTPUT_VIDEO = r"D:\StegoSecure\assets\outputs\video_stego_test.mp4"

PASSWORD = "StegoSecure2026!"

# Data simulasi untuk pengujian.
original_data = (
    b"STEGOSECURE VIDEO TEST - "
    b"Pengujian AES-256-GCM dan LSB."
)

print("=" * 50)
print("PENGUJIAN MODUL VIDEO STEGOSECURE")
print("=" * 50)

# 1. Pengujian Encode
print("\n[1] Menguji Encode Video...")

result = encode_video_data(
    INPUT_VIDEO,
    OUTPUT_VIDEO,
    original_data,
    PASSWORD
)

print("Encode berhasil.")
print("Resolusi:", result["width"], "x", result["height"])
print("Frame terpilih:", result["used_frames"])
print("MSE:", result["MSE"])
print("PSNR:", result["PSNR"])
print("SSIM:", result["SSIM"])
print("Ukuran output:", result["output_size"], "bytes")

# 2. Pengujian Decode
print("\n[2] Menguji Decode Video...")

extracted_data = decode_video_data(
    OUTPUT_VIDEO,
    PASSWORD
)

assert extracted_data == original_data

print("Decode berhasil.")
print("Data hasil ekstraksi sama dengan data asli.")

# 3. Pengujian Password Salah
print("\n[3] Menguji Password Salah...")

try:
    decode_video_data(
        OUTPUT_VIDEO,
        "PasswordYangSalah!"
    )

    raise AssertionError(
        "Pengujian gagal: password salah diterima."
    )

except ValueError:
    print("Password salah berhasil ditolak.")

print("\n" + "=" * 50)
print("SELURUH PENGUJIAN BERHASIL")
print("=" * 50)

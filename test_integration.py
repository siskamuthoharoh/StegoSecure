
from PIL import Image

from src.encryption import encrypt_message, decrypt_message
from src.steganography import encode_data, decode_data


print("=" * 55)
print("PENGUJIAN INTEGRASI AES-256 + LSB")
print("=" * 55)

# 1. Siapkan gambar
original_image = Image.new(
    "RGB",
    (500, 500),
    color=(120, 150, 200)
)

# 2. Pesan dan password
message = "STEGOSECURE: PESAN RAHASIA BERHASIL DISIMPAN!"
password = "StegoSecure2026!"

print("\n[1] Pesan asli:", message)

# 3. Enkripsi AES
encrypted_data = encrypt_message(
    message,
    password
)

print("[2] Enkripsi AES berhasil.")

# 4. Sisipkan ciphertext ke gambar
stego_image = encode_data(
    original_image,
    encrypted_data
)

stego_image.save(
    "stegosecure_output.png",
    format="PNG"
)

print("[3] Penyisipan LSB berhasil.")

# 5. Ekstrak ciphertext
extracted_data = decode_data(stego_image)

print("[4] Ekstraksi LSB berhasil.")

# 6. Dekripsi
decrypted_message = decrypt_message(
    extracted_data,
    password
)

print("[5] Dekripsi AES berhasil.")

# 7. Verifikasi
print("\nPesan asli     :", message)
print("Pesan hasil    :", decrypted_message)

print("-" * 55)

if message == decrypted_message:
    print("STATUS: INTEGRASI BERHASIL!")
else:
    print("STATUS: INTEGRASI GAGAL!")

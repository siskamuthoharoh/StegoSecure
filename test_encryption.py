
from src.encryption import (
    encrypt_message,
    decrypt_message,
    SALT_SIZE,
    NONCE_SIZE
)

print("=" * 55)
print("PENGUJIAN ENKRIPSI STEGOSECURE")
print("=" * 55)

password = "StegoSecure2026!"
original_message = (
    "StegoSecure menggunakan AES-256-GCM "
    "dan Scrypt untuk melindungi pesan rahasia."
)

# ==========================================
# 1. ENKRIPSI
# ==========================================

print("\n[1] Menguji enkripsi pesan...")

encrypted_data = encrypt_message(
    original_message,
    password
)

print("Enkripsi berhasil.")
print(f"Ukuran data terenkripsi: {len(encrypted_data)} bytes")

# ==========================================
# 2. DEKRIPSI
# ==========================================

print("\n[2] Menguji dekripsi pesan...")

decrypted_message = decrypt_message(
    encrypted_data,
    password
)

assert decrypted_message == original_message

print("Dekripsi berhasil.")
print("Pesan hasil dekripsi sama dengan pesan asli.")

# ==========================================
# 3. PEMERIKSAAN FORMAT DATA
# ==========================================

print("\n[3] Memeriksa format data terenkripsi...")

salt = encrypted_data[:SALT_SIZE]

nonce = encrypted_data[
    SALT_SIZE:SALT_SIZE + NONCE_SIZE
]

ciphertext = encrypted_data[
    SALT_SIZE + NONCE_SIZE:
]

print(f"Panjang salt      : {len(salt)} bytes")
print(f"Panjang nonce     : {len(nonce)} bytes")
print(f"Panjang ciphertext: {len(ciphertext)} bytes")

assert len(salt) == 16
assert len(nonce) == 12
assert len(ciphertext) >= 16

print("Format data sesuai.")

# ==========================================
# 4. PASSWORD SALAH
# ==========================================

print("\n[4] Menguji password salah...")

try:
    decrypt_message(
        encrypted_data,
        "PasswordSalah123!"
    )
    raise AssertionError("Password salah seharusnya ditolak.")

except ValueError as error:
    print("Password salah berhasil ditolak.")
    print(f"Pesan: {error}")

# ==========================================
# 5. MANIPULASI DATA
# ==========================================

print("\n[5] Menguji deteksi manipulasi ciphertext...")

tampered_data = bytearray(encrypted_data)

# Mengubah satu bit pada byte terakhir
tampered_data[-1] ^= 1

try:
    decrypt_message(
        bytes(tampered_data),
        password
    )
    raise AssertionError("Data yang dimanipulasi seharusnya ditolak.")

except ValueError as error:
    print("Manipulasi ciphertext berhasil dideteksi.")
    print(f"Pesan: {error}")

# ==========================================
# 6. PASSWORD KOSONG
# ==========================================

print("\n[6] Menguji password kosong...")

try:
    encrypt_message(
        original_message,
        ""
    )
    raise AssertionError("Password kosong seharusnya ditolak.")

except ValueError:
    print("Password kosong berhasil ditolak.")

# ==========================================
# 7. SALT DAN NONCE ACAK
# ==========================================

print("\n[7] Menguji keacakan salt dan nonce...")

encrypted_data_2 = encrypt_message(
    original_message,
    password
)

salt_2 = encrypted_data_2[:SALT_SIZE]

nonce_2 = encrypted_data_2[
    SALT_SIZE:SALT_SIZE + NONCE_SIZE
]

assert salt != salt_2
assert nonce != nonce_2
assert encrypted_data != encrypted_data_2

print("Salt berbeda pada setiap enkripsi.")
print("Nonce berbeda pada setiap enkripsi.")

# ==========================================
# HASIL AKHIR
# ==========================================

print("\n" + "=" * 55)
print("SELURUH PENGUJIAN ENKRIPSI BERHASIL")
print("=" * 55)

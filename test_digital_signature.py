
from src.digital_signature import (
    generate_ed25519_keypair,
    sign_payload,
    verify_payload_signature
)

print("=" * 55)
print("PENGUJIAN DIGITAL SIGNATURE STEGOSECURE")
print("=" * 55)

# 1. Generate key pair
print("\n[1] Menguji pembuatan kunci Ed25519...")

private_pem, public_pem = generate_ed25519_keypair()

print("Pembuatan pasangan kunci berhasil.")

# 2. Sign payload
print("\n[2] Menguji pembuatan tanda tangan digital...")

payload = {
    "filename": "video_bukti.mp4",
    "sha256": "abc123def456",
    "timestamp": "2026-12-03T09:00:00"
}

signature = sign_payload(payload, private_pem)

print("Tanda tangan digital berhasil dibuat.")

# 3. Verify valid payload
print("\n[3] Menguji verifikasi tanda tangan valid...")

is_valid = verify_payload_signature(
    payload,
    signature,
    public_pem
)

assert is_valid is True

print("Tanda tangan valid berhasil diverifikasi.")

# 4. Tampered payload
print("\n[4] Menguji deteksi manipulasi data...")

tampered_payload = payload.copy()
tampered_payload["filename"] = "video_diubah.mp4"

is_tampered_valid = verify_payload_signature(
    tampered_payload,
    signature,
    public_pem
)

assert is_tampered_valid is False

print("Manipulasi data berhasil dideteksi.")

print("\n" + "=" * 55)
print("SELURUH PENGUJIAN DIGITAL SIGNATURE BERHASIL")
print("=" * 55)

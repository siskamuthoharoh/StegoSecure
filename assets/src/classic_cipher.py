import hashlib


def derive_vigenere_key(password: str, length: int = 32) -> bytes:
    """Menurunkan byte kunci Vigenere 256-bit dari password menggunakan SHA-256."""
    return hashlib.sha256(password.encode("utf-8")).digest()[:length]


def vigenere_byte_encrypt(plaintext_bytes: bytes, password: str) -> bytes:
    """
    Enkripsi Vigenere Cipher pada ruang byte (Modulo 256):
    Rumus: C_i = (P_i + K_(i mod m)) mod 256
    """
    key = derive_vigenere_key(password)
    key_len = len(key)
    cipher = bytearray(len(plaintext_bytes))

    for i, p_byte in enumerate(plaintext_bytes):
        k_byte = key[i % key_len]
        cipher[i] = (p_byte + k_byte) % 256

    return bytes(cipher)


def vigenere_byte_decrypt(cipher_bytes: bytes, password: str) -> bytes:
    """
    Dekripsi Vigenere Cipher pada ruang byte (Modulo 256):
    Rumus: P_i = (C_i - K_(i mod m)) mod 256
    """
    key = derive_vigenere_key(password)
    key_len = len(key)
    plain = bytearray(len(cipher_bytes))

    for i, c_byte in enumerate(cipher_bytes):
        k_byte = key[i % key_len]
        plain[i] = (c_byte - k_byte) % 256

    return bytes(plain)


def get_crypto_trace(plaintext: str, password: str, aes_cipher_bytes: bytes) -> dict:
    """Menyusun rincian tahap perhitungan untuk ditampilkan di antarmuka web."""
    plain_bytes = plaintext.encode("utf-8")
    vig_key = derive_vigenere_key(password)
    vig_cipher = vigenere_byte_encrypt(plain_bytes, password)

    sample_len = min(8, len(plain_bytes))
    step_table = []
    for i in range(sample_len):
        p_val = plain_bytes[i]
        k_val = vig_key[i % len(vig_key)]
        c_val = vig_cipher[i]
        char_disp = chr(p_val) if 32 <= p_val <= 126 else f"0x{p_val:02X}"
        step_table.append({
            "Index (i)": i,
            "Karakter / Byte (P_i)": f"{char_disp} ({p_val})",
            "Kunci (K_i)": f"{k_val} (0x{k_val:02X})",
            "Rumus (P_i + K_i) mod 256": f"({p_val} + {k_val}) mod 256 = {c_val}",
            "Cipher Vigenere (Hex)": f"0x{c_val:02X}",
        })

    return {
        "plain_preview": plaintext[:60] + ("..." if len(plaintext) > 60 else ""),
        "vig_key_hex": vig_key[:16].hex().upper() + "...",
        "vig_cipher_hex": vig_cipher[:24].hex().upper() + ("..." if len(vig_cipher) > 24 else ""),
        "aes_cipher_hex": aes_cipher_bytes[:24].hex().upper() + ("..." if len(aes_cipher_bytes) > 24 else ""),
        "step_table": step_table,
    }
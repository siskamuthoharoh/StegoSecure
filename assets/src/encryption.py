import os

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt
from src.classic_cipher import vigenere_byte_encrypt, vigenere_byte_decrypt


# Konfigurasi enkripsi
SALT_SIZE = 16
NONCE_SIZE = 12
KEY_SIZE = 32

SCRYPT_N = 2**14
SCRYPT_R = 8
SCRYPT_P = 1


def derive_key(password: str, salt: bytes) -> bytes:
    """
    Menghasilkan kunci AES-256 dari password
    menggunakan algoritma Scrypt.
    """

    if not password:
        raise ValueError("Password tidak boleh kosong.")

    if len(password) < 8:
        raise ValueError("Password minimal 8 karakter.")

    kdf = Scrypt(
        salt=salt,
        length=KEY_SIZE,
        n=SCRYPT_N,
        r=SCRYPT_R,
        p=SCRYPT_P
    )

    return kdf.derive(password.encode("utf-8"))


def encrypt_message(message: str, password: str) -> bytes:
    """
    Super-Encryption:
    1. Lapis 1 (Klasik): Vigenere Cipher Modulo 256
    2. Lapis 2 (Modern): AES-256-GCM dengan kunci turunan Scrypt

    Format output:
    SALT (16 byte) + NONCE (12 byte) + CIPHERTEXT
    """

    if not message:
        raise ValueError("Pesan tidak boleh kosong.")

    # Membuat salt dan nonce acak
    salt = os.urandom(SALT_SIZE)
    nonce = os.urandom(NONCE_SIZE)

    # Menghasilkan kunci AES (sekaligus memvalidasi password minimal 8 karakter)
    key = derive_key(password, salt)

    # Lapis 1: Enkripsi klasik Vigenere Modulo 256
    vigenere_ciphertext = vigenere_byte_encrypt(
        message.encode("utf-8"),
        password
    )

    # Membuat objek AES-GCM
    aes = AESGCM(key)

    # Lapis 2: Enkripsi modern AES-256-GCM
    ciphertext = aes.encrypt(
        nonce,
        vigenere_ciphertext,
        None
    )

    # Menggabungkan seluruh komponen
    encrypted_data = salt + nonce + ciphertext

    return encrypted_data


def decrypt_message(encrypted_data: bytes, password: str) -> str:
    """
    Super-Decryption:
    1. Validasi Tag & Dekripsi Lapis 2 (AES-256-GCM)
    2. Dekripsi Lapis 1 (Vigenere Cipher Modulo 256)
    """

    minimum_size = SALT_SIZE + NONCE_SIZE + 16

    if len(encrypted_data) < minimum_size:
        raise ValueError("Data terenkripsi tidak valid.")

    # Memisahkan salt, nonce, dan ciphertext
    salt = encrypted_data[:SALT_SIZE]

    nonce = encrypted_data[
        SALT_SIZE:SALT_SIZE + NONCE_SIZE
    ]

    ciphertext = encrypted_data[
        SALT_SIZE + NONCE_SIZE:
    ]

    # Menghasilkan kembali kunci
    key = derive_key(password, salt)

    # Dekripsi Lapis 2: AES-GCM
    aes = AESGCM(key)

    try:
        vigenere_ciphertext = aes.decrypt(
            nonce,
            ciphertext,
            None
        )

        # Dekripsi Lapis 1: Vigenere Modulo 256
        plaintext_bytes = vigenere_byte_decrypt(
            vigenere_ciphertext,
            password
        )

        return plaintext_bytes.decode("utf-8")

    except Exception as error:
        raise ValueError(
            "Dekripsi gagal! Password salah atau data telah diubah."
        ) from error
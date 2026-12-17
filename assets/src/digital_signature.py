import base64
import json
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ed25519


def generate_ed25519_keypair() -> tuple[str, str]:
    """
    Menghasilkan pasangan kunci asimetris Ed25519 (Private Key & Public Key dalam format PEM).
    """
    private_key = ed25519.Ed25519PrivateKey.generate()
    public_key = private_key.public_key()

    private_pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption()
    ).decode("utf-8")

    public_pem = public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    ).decode("utf-8")

    return private_pem, public_pem


def sign_payload(payload_dict: dict, private_pem: str) -> str:
    """
    Menandatangani dictionary bukti secara deterministik menggunakan Private Key Ed25519.
    Mengembalikan signature dalam format Base64.
    """
    private_key = serialization.load_pem_private_key(
        private_pem.strip().encode("utf-8"),
        password=None
    )
    if not isinstance(private_key, ed25519.Ed25519PrivateKey):
        raise ValueError("Kunci yang diberikan bukan Ed25519 Private Key yang valid.")

    canonical_bytes = json.dumps(payload_dict, sort_keys=True, ensure_ascii=False).encode("utf-8")
    signature_bytes = private_key.sign(canonical_bytes)
    return base64.b64encode(signature_bytes).decode("utf-8")


def verify_payload_signature(payload_dict: dict, signature_b64: str, public_pem: str) -> bool:
    """
    Memverifikasi tanda tangan Ed25519 menggunakan Public Key penerbit.
    """
    try:
        public_key = serialization.load_pem_public_key(
            public_pem.strip().encode("utf-8")
        )
        if not isinstance(public_key, ed25519.Ed25519PublicKey):
            return False

        canonical_bytes = json.dumps(payload_dict, sort_keys=True, ensure_ascii=False).encode("utf-8")
        signature_bytes = base64.b64decode(signature_b64.encode("utf-8"))
        public_key.verify(signature_bytes, canonical_bytes)
        return True
    except Exception:
        return False
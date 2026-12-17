# Karakter Unicode tak terlihat (Zero-Width Characters)
ZWC_ZERO = "\u200B"   # Zero-Width Space -> bit '0'
ZWC_ONE = "\u200C"    # Zero-Width Non-Joiner -> bit '1'
ZWC_START = "\u200D"  # Zero-Width Joiner -> penanda awal
ZWC_END = "\uFEFF"    # Zero-Width No-Break Space -> penanda akhir


def encode_text_stego(cover_text: str, payload_bytes: bytes) -> str:
    """
    Menyisipkan payload_bytes ke dalam kalimat biasa (cover_text)
    menggunakan karakter Unicode tak terlihat.
    """
    if len(cover_text.strip()) < 2:
        raise ValueError("Kalimat penyamar minimal terdiri dari 2 karakter.")

    binary_str = "".join(f"{byte:08b}" for byte in payload_bytes)
    zwc_payload = ZWC_START + "".join(
        ZWC_ONE if bit == "1" else ZWC_ZERO for bit in binary_str
    ) + ZWC_END

    # Disisipkan setelah huruf pertama agar tetap terbawa saat copy-paste di WhatsApp
    return cover_text[0] + zwc_payload + cover_text[1:]


def decode_text_stego(stego_text: str) -> bytes:
    """
    Mengekstrak kembali payload_bytes dari kalimat yang menyimpan karakter ZWC.
    """
    start_idx = stego_text.find(ZWC_START)
    end_idx = stego_text.find(ZWC_END)

    if start_idx == -1 or end_idx == -1 or end_idx <= start_idx:
        raise ValueError("Tidak ditemukan pesan rahasia di dalam kalimat ini.")

    hidden_stream = stego_text[start_idx + 1:end_idx]
    bits = []
    for ch in hidden_stream:
        if ch == ZWC_ONE:
            bits.append("1")
        elif ch == ZWC_ZERO:
            bits.append("0")

    bit_string = "".join(bits)
    if not bit_string or len(bit_string) % 8 != 0:
        raise ValueError("Data tersembunyi di dalam teks tidak lengkap atau terpotong.")

    extracted = bytearray()
    for i in range(0, len(bit_string), 8):
        extracted.append(int(bit_string[i:i + 8], 2))

    return bytes(extracted)
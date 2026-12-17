import cv2
import numpy as np
from PIL import Image


QUANT_STEP = 28.0  # Kekuatan kuantisasi DCT agar tahan kompresi ringan namun tetap jernih


def _bytes_to_bits(data: bytes) -> str:
    return "".join(f"{b:08b}" for b in data)


def _bits_to_bytes(bits: str) -> bytes:
    return bytes(int(bits[i:i + 8], 2) for i in range(0, len(bits), 8))


def encode_dct_data(cover_image: Image.Image, encrypted_data: bytes) -> Image.Image:
    """
    Menyisipkan payload terenkripsi ke dalam koefisien frekuensi menengah 2D-DCT blok 8x8.
    """
    img_rgb = np.array(cover_image.convert("RGB"), dtype=np.float32)
    h, w, _ = img_rgb.shape

    blocks_h = h // 8
    blocks_w = w // 8
    max_bits = blocks_h * blocks_w

    length_header = len(encrypted_data).to_bytes(4, byteorder="big")
    full_payload = length_header + encrypted_data
    bits = _bytes_to_bits(full_payload)

    if len(bits) > max_bits:
        raise ValueError(
            f"Pesan terlalu panjang untuk mode 2D-DCT pada resolusi ini "
            f"(Maksimal {(max_bits // 8) - 4} bytes, saat ini {len(encrypted_data)} bytes)."
        )

    # Gunakan kanal biru (index 2) pada ruang warna RGB untuk transformasi DCT per blok 8x8
    channel = img_rgb[:, :, 2].copy()
    bit_idx = 0

    for by in range(blocks_h):
        for bx in range(blocks_w):
            if bit_idx >= len(bits):
                break

            y0, y1 = by * 8, (by + 1) * 8
            x0, x1 = bx * 8, (bx + 1) * 8
            block = channel[y0:y1, x0:x1]

            dct_block = cv2.dct(block)
            bit_val = int(bits[bit_idx])

            # Modulasi pasangan koefisien frekuensi menengah (4,3) dan (3,4)
            c1, c2 = dct_block[4, 3], dct_block[3, 4]
            avg = (c1 + c2) / 2.0

            if bit_val == 1:
                dct_block[4, 3] = avg + (QUANT_STEP / 2.0)
                dct_block[3, 4] = avg - (QUANT_STEP / 2.0)
            else:
                dct_block[4, 3] = avg - (QUANT_STEP / 2.0)
                dct_block[3, 4] = avg + (QUANT_STEP / 2.0)

            channel[y0:y1, x0:x1] = cv2.idct(dct_block)
            bit_idx += 1

        if bit_idx >= len(bits):
            break

    img_rgb[:, :, 2] = np.clip(np.round(channel), 0, 255)
    return Image.fromarray(img_rgb.astype(np.uint8), mode="RGB")


def decode_dct_data(stego_image: Image.Image) -> bytes:
    """
    Mengekstrak payload terenkripsi dari koefisien frekuensi menengah 2D-DCT blok 8x8.
    """
    img_rgb = np.array(stego_image.convert("RGB"), dtype=np.float32)
    h, w, _ = img_rgb.shape

    blocks_h = h // 8
    blocks_w = w // 8
    max_bits = blocks_h * blocks_w

    if max_bits < 32:
        raise ValueError("Dimensi gambar terlalu kecil untuk dekode 2D-DCT.")

    channel = img_rgb[:, :, 2]
    extracted_bits = []

    for by in range(blocks_h):
        for bx in range(blocks_w):
            y0, y1 = by * 8, (by + 1) * 8
            x0, x1 = bx * 8, (bx + 1) * 8
            dct_block = cv2.dct(channel[y0:y1, x0:x1])

            bit = "1" if dct_block[4, 3] >= dct_block[3, 4] else "0"
            extracted_bits.append(bit)

            if len(extracted_bits) == 32:
                payload_len = int.from_bytes(_bits_to_bytes("".join(extracted_bits)), byteorder="big")
                total_needed = 32 + (payload_len * 8)
                if payload_len <= 0 or total_needed > max_bits:
                    raise ValueError("Header 2D-DCT tidak ditemukan atau gambar rusak.")

            if len(extracted_bits) >= 32:
                payload_len = int.from_bytes(_bits_to_bytes("".join(extracted_bits[:32])), byteorder="big")
                if len(extracted_bits) == 32 + (payload_len * 8):
                    return _bits_to_bytes("".join(extracted_bits[32:]))

    raise ValueError("Gagal mengekstrak payload 2D-DCT dari gambar.")
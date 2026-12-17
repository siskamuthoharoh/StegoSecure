
from PIL import Image
import numpy as np


def encode_data(image, data: bytes):
    """
    Menyisipkan data bytes ke gambar menggunakan LSB.
    """

    image = image.convert("RGB")
    img_array = np.array(image, dtype=np.uint8)

    # Header 4 byte menyimpan panjang data
    header = len(data).to_bytes(4, byteorder="big")
    payload = header + data

    binary_data = ''.join(
        format(byte, "08b") for byte in payload
    )

    flat_array = img_array.flatten()

    if len(binary_data) > flat_array.size:
        raise ValueError(
            "Kapasitas gambar tidak mencukupi untuk menyimpan data."
        )

    for i, bit in enumerate(binary_data):
        flat_array[i] = (
            (int(flat_array[i]) & 254) | int(bit)
        )

    result = flat_array.reshape(img_array.shape)

    return Image.fromarray(result)


def decode_data(image) -> bytes:
    """
    Mengekstrak data bytes dari gambar LSB.
    """

    image = image.convert("RGB")
    img_array = np.array(image, dtype=np.uint8)

    flat_array = img_array.flatten()

    header_bits = ''.join(
        str(int(pixel) & 1)
        for pixel in flat_array[:32]
    )

    if len(header_bits) < 32:
        raise ValueError("Header tidak lengkap.")

    data_length = int(header_bits, 2)

    required_bits = 32 + (data_length * 8)

    if required_bits > flat_array.size:
        raise ValueError(
            "Data tidak valid atau gambar rusak."
        )

    message_bits = ''.join(
        str(int(pixel) & 1)
        for pixel in flat_array[32:required_bits]
    )

    return bytes(
        int(message_bits[i:i + 8], 2)
        for i in range(0, len(message_bits), 8)
    )


# Kompatibilitas dengan pengujian teks sebelumnya
def encode_message(image, message: str):
    return encode_data(image, message.encode("utf-8"))


def decode_message(image) -> str:
    return decode_data(image).decode("utf-8")


import numpy as np
from PIL import Image
from skimage.metrics import structural_similarity


def calculate_mse(original, stego):
    """
    Menghitung Mean Squared Error (MSE).
    Semakin kecil nilai MSE, semakin baik.
    """

    original_array = np.asarray(
        original.convert("RGB"),
        dtype=np.float64
    )

    stego_array = np.asarray(
        stego.convert("RGB"),
        dtype=np.float64
    )

    if original_array.shape != stego_array.shape:
        raise ValueError("Ukuran kedua gambar harus sama.")

    mse = np.mean((original_array - stego_array) ** 2)

    return float(mse)


def calculate_psnr(original, stego):
    """
    Menghitung Peak Signal-to-Noise Ratio (PSNR).
    Semakin tinggi nilai PSNR, semakin baik.
    """

    mse = calculate_mse(original, stego)

    if mse == 0:
        return float("inf")

    psnr = 10 * np.log10((255 ** 2) / mse)

    return float(psnr)


def calculate_ssim(original, stego):
    """
    Menghitung Structural Similarity Index (SSIM).
    Nilai mendekati 1 menunjukkan kemiripan tinggi.
    """

    original_array = np.asarray(
        original.convert("RGB"),
        dtype=np.uint8
    )

    stego_array = np.asarray(
        stego.convert("RGB"),
        dtype=np.uint8
    )

    if original_array.shape != stego_array.shape:
        raise ValueError("Ukuran kedua gambar harus sama.")

    score = structural_similarity(
        original_array,
        stego_array,
        channel_axis=2,
        data_range=255
    )

    return float(score)


def analyze_image(original, stego):
    """
    Menghasilkan seluruh metrik kualitas gambar.
    """

    return {
        "MSE": calculate_mse(original, stego),
        "PSNR": calculate_psnr(original, stego),
        "SSIM": calculate_ssim(original, stego)
    }

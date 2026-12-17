
import cv2
import zlib
import json
import shutil
import hashlib
import hmac
import random
import numpy as np

from pathlib import Path
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt


# =========================================================
# KONFIGURASI
# =========================================================

MAX_SEARCH_WINDOW = 150
MAX_SELECTED_FRAMES = 10

MAGIC_SIGNATURE = b"STGSEC_VID_V2"

FRAME_SEED_SALT = b"StegoSecure-Video-Frame-Seed-v2"

SCRYPT_N = 2**14
SCRYPT_R = 8
SCRYPT_P = 1


# =========================================================
# KONVERSI DATA
# =========================================================

def _bytes_to_bits_array(data: bytes) -> np.ndarray:
    return np.unpackbits(
        np.frombuffer(data, dtype=np.uint8)
    )


def _bits_array_to_bytes(bits: np.ndarray) -> bytes:
    return np.packbits(bits).tobytes()


# =========================================================
# SEED DAN PEMILIHAN FRAME
# =========================================================

def _get_seeded_frame_order(
    password: str,
    window_size: int
) -> list:
    """
    Membuat urutan frame deterministik berdasarkan password.

    Scrypt digunakan untuk derivasi seed.
    HMAC-SHA256 digunakan untuk pemisahan domain seed.
    """

    if not password:
        raise ValueError("Password tidak boleh kosong.")

    if window_size <= 0:
        raise ValueError("Ukuran jendela frame tidak valid.")

    kdf = Scrypt(
        salt=FRAME_SEED_SALT,
        length=32,
        n=SCRYPT_N,
        r=SCRYPT_R,
        p=SCRYPT_P
    )

    derived_key = kdf.derive(password.encode("utf-8"))

    seed_digest = hmac.new(
        derived_key,
        b"StegoSecure-Frame-Selection-v2",
        hashlib.sha256
    ).digest()

    seed_int = int.from_bytes(seed_digest, byteorder="big")

    rng = random.Random(seed_int)

    frame_indices = list(range(window_size))
    rng.shuffle(frame_indices)

    return frame_indices


# =========================================================
# PERHITUNGAN KUALITAS FRAME
# =========================================================

def _calculate_mse(
    original: np.ndarray,
    stego: np.ndarray
) -> float:

    original = original.astype(np.float64)
    stego = stego.astype(np.float64)

    return float(np.mean((original - stego) ** 2))


def _calculate_psnr(mse: float) -> float:

    if mse == 0:
        return 100.0

    return float(
        10 * np.log10((255.0 ** 2) / mse)
    )


def _calculate_ssim(
    original: np.ndarray,
    stego: np.ndarray
) -> float:
    """
    Menghitung SSIM menggunakan Gaussian window.
    Perhitungan dilakukan pada masing-masing kanal RGB
    kemudian dirata-ratakan.
    """

    original = original.astype(np.float64)
    stego = stego.astype(np.float64)

    if original.shape != stego.shape:
        raise ValueError("Dimensi gambar tidak sama.")

    c1 = (0.01 * 255) ** 2
    c2 = (0.03 * 255) ** 2

    channel_scores = []

    for channel in range(original.shape[2]):

        x = original[:, :, channel]
        y = stego[:, :, channel]

        mu_x = cv2.GaussianBlur(
            x, (11, 11), 1.5
        )

        mu_y = cv2.GaussianBlur(
            y, (11, 11), 1.5
        )

        mu_x_sq = mu_x ** 2
        mu_y_sq = mu_y ** 2
        mu_xy = mu_x * mu_y

        sigma_x_sq = (
            cv2.GaussianBlur(x * x, (11, 11), 1.5)
            - mu_x_sq
        )

        sigma_y_sq = (
            cv2.GaussianBlur(y * y, (11, 11), 1.5)
            - mu_y_sq
        )

        sigma_xy = (
            cv2.GaussianBlur(x * y, (11, 11), 1.5)
            - mu_xy
        )

        numerator = (
            (2 * mu_xy + c1)
            * (2 * sigma_xy + c2)
        )

        denominator = (
            (mu_x_sq + mu_y_sq + c1)
            * (sigma_x_sq + sigma_y_sq + c2)
        )

        ssim_map = numerator / denominator

        channel_scores.append(float(np.mean(ssim_map)))

    return float(np.mean(channel_scores))


# =========================================================
# ENCODE VIDEO
# =========================================================

def encode_video_data(
    input_video_path: str,
    output_video_path: str,
    encrypted_data: bytes,
    password: str
) -> dict:
    """
    Menyisipkan payload terenkripsi menggunakan LSB
    pada potongan frame yang dipilih secara acak.

    Stream video asli dipertahankan.
    Data hasil penyisipan disimpan dalam paket tambahan
    pada bagian akhir file video.
    """

    input_path = Path(input_video_path)
    output_path = Path(output_video_path)

    if not input_path.is_file():
        raise FileNotFoundError("Video input tidak ditemukan.")

    if input_path.resolve() == output_path.resolve():
        raise ValueError(
            "Lokasi video output harus berbeda dari video input."
        )

    if not encrypted_data:
        raise ValueError("Payload terenkripsi tidak boleh kosong.")

    if not password:
        raise ValueError("Password tidak boleh kosong.")

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    cap = cv2.VideoCapture(str(input_path))

    if not cap.isOpened():
        raise ValueError("File video tidak dapat dibuka.")

    try:
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

        if width <= 0 or height <= 0 or total_frames <= 0:
            raise ValueError("Informasi video tidak valid.")

        window_size = min(
            total_frames,
            MAX_SEARCH_WINDOW
        )

        # Header 4 byte menyimpan panjang payload.
        length_header = len(encrypted_data).to_bytes(
            4,
            byteorder="big"
        )

        full_payload = length_header + encrypted_data

        payload_bits = _bytes_to_bits_array(full_payload)

        total_bits = len(payload_bits)

        bits_per_frame = width * height * 3

        available_frames = min(
            window_size,
            MAX_SELECTED_FRAMES
        )

        total_capacity = available_frames * bits_per_frame

        if total_bits > total_capacity:
            raise ValueError(
                "Payload terlalu besar. Kapasitas maksimum "
                "10 frame terpilih tidak mencukupi."
            )

        # Jumlah frame ditentukan berdasarkan kapasitas nyata.
        target_frame_count = max(
            1,
            (total_bits + bits_per_frame - 1)
            // bits_per_frame
        )

        frame_order = _get_seeded_frame_order(
            password,
            window_size
        )

        selected_frames = frame_order[:target_frame_count]

        # Membagi bit payload ke frame terpilih.
        frame_chunks = {}

        bit_cursor = 0

        for frame_idx in selected_frames:

            if bit_cursor >= total_bits:
                break

            chunk_size = min(
                bits_per_frame,
                total_bits - bit_cursor
            )

            frame_chunks[frame_idx] = payload_bits[
                bit_cursor:bit_cursor + chunk_size
            ]

            bit_cursor += chunk_size

        if bit_cursor != total_bits:
            raise ValueError(
                "Tidak seluruh payload berhasil dialokasikan."
            )

        # Menyimpan byte yang benar-benar dimodifikasi.
        stored_frames = {}

        mse_list = []
        psnr_list = []
        ssim_list = []

        for idx in range(window_size):

            ret, frame = cap.read()

            if not ret:
                break

            if idx not in frame_chunks:
                continue

            chunk = frame_chunks[idx]

            original_frame = frame.copy()

            flat = frame.reshape(-1).copy()

            n = len(chunk)

            # Penyisipan satu bit pada LSB setiap byte.
            flat[:n] = (
                (flat[:n] & 0xFE) | chunk
            )

            stego_frame = flat.reshape(frame.shape)

            # Simpan seluruh byte yang digunakan.
            modified_bytes = flat[:n].tobytes()

            compressed_bytes = zlib.compress(
                modified_bytes,
                level=9
            )

            stored_frames[str(idx)] = {
                "bit_length": n,
                "data": compressed_bytes.hex()
            }

            # Evaluasi kualitas frame.
            mse = _calculate_mse(
                original_frame,
                stego_frame
            )

            psnr = _calculate_psnr(mse)

            ssim = _calculate_ssim(
                original_frame,
                stego_frame
            )

            mse_list.append(mse)
            psnr_list.append(psnr)
            ssim_list.append(ssim)

        if len(stored_frames) != target_frame_count:
            raise ValueError(
                "Sebagian frame target tidak berhasil dibaca."
            )

        cap.release()

        # Metadata paket.
        package = {
            "version": 2,
            "window_size": window_size,
            "selected_frames": selected_frames,
            "frames": stored_frames
        }

        package_json = json.dumps(
            package,
            separators=(",", ":")
        ).encode("utf-8")

        compressed_package = zlib.compress(
            package_json,
            level=9
        )

        # Salin video asli.
        shutil.copyfile(
            str(input_path),
            str(output_path)
        )

        # Tambahkan paket steganografi dan footer.
        footer = (
            MAGIC_SIGNATURE
            + len(compressed_package).to_bytes(
                8,
                byteorder="big"
            )
        )

        with open(output_path, "ab") as f_out:
            f_out.write(compressed_package)
            f_out.write(footer)

        return {
            "width": width,
            "height": height,
            "fps": float(fps),
            "total_frames": total_frames,
            "used_frames": selected_frames,
            "MSE": float(np.mean(mse_list)),
            "PSNR": float(np.mean(psnr_list)),
            "SSIM": float(np.mean(ssim_list)),
            "payload_bytes": len(encrypted_data),
            "selected_frame_count": target_frame_count,
            "output_size": output_path.stat().st_size
        }

    finally:
        cap.release()


# =========================================================
# DECODE VIDEO
# =========================================================

def decode_video_data(
    stego_video_path: str,
    password: str
) -> bytes:
    """
    Mengekstrak payload dari paket LSB yang disimpan
    pada bagian akhir file video.
    """

    file_path = Path(stego_video_path)

    if not file_path.is_file():
        raise FileNotFoundError("File video stego tidak ditemukan.")

    if not password:
        raise ValueError("Password tidak boleh kosong.")

    file_size = file_path.stat().st_size

    footer_len = len(MAGIC_SIGNATURE) + 8

    if file_size <= footer_len:
        raise ValueError("File video tidak valid atau korup.")

    try:
        with open(file_path, "rb") as f_in:

            # Membaca footer.
            f_in.seek(file_size - footer_len)

            footer = f_in.read(footer_len)

            if not footer.startswith(MAGIC_SIGNATURE):
                raise ValueError(
                    "File bukan hasil penyegelan StegoSecure."
                )

            package_length = int.from_bytes(
                footer[len(MAGIC_SIGNATURE):],
                byteorder="big"
            )

            package_start = (
                file_size - footer_len - package_length
            )

            if package_length <= 0 or package_start < 0:
                raise ValueError("Ukuran paket tidak valid.")

            f_in.seek(package_start)

            compressed_package = f_in.read(package_length)

        if len(compressed_package) != package_length:
            raise ValueError("Paket steganografi tidak lengkap.")

        package_json = zlib.decompress(
            compressed_package
        )

        package = json.loads(
            package_json.decode("utf-8")
        )

    except ValueError:
        raise

    except Exception as exc:
        raise ValueError(
            "Paket video rusak atau tidak dapat dibaca."
        ) from exc

    if package.get("version") != 2:
        raise ValueError("Versi paket video tidak didukung.")

    window_size = package.get("window_size")
    stored_frames = package.get("frames")
    selected_frames = package.get("selected_frames")

    if (
        not isinstance(window_size, int)
        or not isinstance(stored_frames, dict)
        or not isinstance(selected_frames, list)
        or window_size <= 0
        or window_size > MAX_SEARCH_WINDOW
    ):
        raise ValueError("Metadata paket video tidak valid.")

    if not selected_frames or len(selected_frames) > MAX_SELECTED_FRAMES:
        raise ValueError("Daftar frame terpilih tidak valid.")

    # Urutan frame harus cocok dengan password.
    frame_order = _get_seeded_frame_order(
        password,
        window_size
    )

    expected_frames = frame_order[:len(selected_frames)]

    if selected_frames != expected_frames:
        raise ValueError(
            "Password salah atau urutan frame tidak cocok."
        )

    if set(stored_frames.keys()) != {
        str(index) for index in selected_frames
    }:
        raise ValueError("Data frame tidak lengkap.")

    extracted_chunks = []

    try:
        for frame_idx in selected_frames:

            frame_data = stored_frames[str(frame_idx)]

            bit_length = frame_data["bit_length"]

            if (
                not isinstance(bit_length, int)
                or bit_length <= 0
            ):
                raise ValueError("Panjang bit frame tidak valid.")

            compressed_bytes = bytes.fromhex(
                frame_data["data"]
            )

            raw_bytes = zlib.decompress(
                compressed_bytes
            )

            if len(raw_bytes) != bit_length:
                raise ValueError(
                    "Panjang data frame tidak sesuai."
                )

            # Ambil kembali LSB setiap byte.
            byte_array = np.frombuffer(
                raw_bytes,
                dtype=np.uint8
            )

            extracted_bits = byte_array & 1

            extracted_chunks.append(extracted_bits)

    except Exception as exc:
        raise ValueError(
            "Data frame rusak atau gagal diekstrak."
        ) from exc

    full_bits = np.concatenate(extracted_chunks)

    # Minimal 32 bit untuk header panjang payload.
    if len(full_bits) < 32:
        raise ValueError("Header payload tidak lengkap.")

    payload_length = int.from_bytes(
        _bits_array_to_bytes(full_bits[:32]),
        byteorder="big"
    )

    total_bits_needed = 32 + payload_length * 8

    if payload_length <= 0:
        raise ValueError("Panjang payload tidak valid.")

    if total_bits_needed != len(full_bits):
        raise ValueError(
            "Panjang payload tidak sesuai dengan data tersimpan."
        )

    encrypted_payload = _bits_array_to_bytes(
        full_bits[32:total_bits_needed]
    )

    if len(encrypted_payload) != payload_length:
        raise ValueError("Ekstraksi payload tidak lengkap.")

    return encrypted_payload

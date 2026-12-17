
import sqlite3
from pathlib import Path


# Lokasi database
BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_DIR = BASE_DIR / "database"
DATABASE_PATH = DATABASE_DIR / "stegosecure.db"


def get_connection():
    """
    Membuat koneksi ke database SQLite.
    """
    DATABASE_DIR.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row

    return connection


def initialize_database():
    """
    Membuat tabel history jika belum tersedia.
    """
    connection = get_connection()

    try:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                operation TEXT NOT NULL,
                image_name TEXT NOT NULL,
                message_length INTEGER,
                image_width INTEGER,
                image_height INTEGER,
                mse REAL,
                psnr REAL,
                ssim REAL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.commit()

    finally:
        connection.close()


def save_history(
    operation,
    image_name,
    message_length=None,
    image_width=None,
    image_height=None,
    mse=None,
    psnr=None,
    ssim=None
):
    """
    Menyimpan riwayat aktivitas.
    Tidak menyimpan pesan rahasia atau password.
    """

    allowed_operations = ["ENCODE", "DECODE", "ENCODE_VIDEO", "DECODE_VIDEO"]

    if operation not in allowed_operations:
        raise ValueError("Jenis operasi tidak valid.")

    connection = get_connection()

    try:
        connection.execute("""
            INSERT INTO history (
                operation,
                image_name,
                message_length,
                image_width,
                image_height,
                mse,
                psnr,
                ssim
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            operation,
            image_name,
            message_length,
            image_width,
            image_height,
            mse,
            psnr,
            ssim
        ))

        connection.commit()

    finally:
        connection.close()


def get_history(limit=100):
    """
    Mengambil riwayat aktivitas terbaru.
    """
    connection = get_connection()

    try:
        cursor = connection.execute("""
            SELECT *
            FROM history
            ORDER BY id DESC
            LIMIT ?
        """, (limit,))

        return [dict(row) for row in cursor.fetchall()]

    finally:
        connection.close()


def clear_history():
    """
    Menghapus seluruh riwayat aktivitas.
    """
    connection = get_connection()

    try:
        connection.execute("DELETE FROM history")
        connection.commit()

    finally:
        connection.close()


import sqlite3

DATABASE_NAME = "hilangmulu.db"


# Fungsi untuk menghubungkan program dengan database
def get_connection():
    conn = sqlite3.connect(DATABASE_NAME)
    conn.row_factory = sqlite3.Row
    return conn


# Fungsi untuk membuat tabel database
def initialize_database():
    conn = get_connection()
    cursor = conn.cursor()

    # Tabel users untuk menyimpan data pengguna
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            nama TEXT NOT NULL,
            username TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            kontak TEXT
        )
    """)

    # Tabel reports untuk menyimpan laporan barang
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS reports (
            report_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            report_type TEXT NOT NULL,
            nama_barang TEXT NOT NULL,
            kategori TEXT NOT NULL,
            lokasi TEXT NOT NULL,
            waktu TEXT NOT NULL,
            deskripsi TEXT,
            foto TEXT,
            status TEXT DEFAULT 'Aktif',
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        )
    """)

    conn.commit()
    conn.close()

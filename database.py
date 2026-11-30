

import sqlite3

DATABASE_NAME = "hilangmulu.db"


def get_connection():
    connection = sqlite3.connect(DATABASE_NAME)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    connection = get_connection()
    cursor = connection.cursor()

    # ==============================
    # TABEL USERS
    # ==============================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            nama TEXT NOT NULL,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            kontak TEXT NOT NULL DEFAULT ''
        )
    """)

    # ==============================
    # TABEL REPORTS
    # ==============================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS reports (
            report_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            report_type TEXT NOT NULL,
            nama_barang TEXT NOT NULL,
            kategori TEXT NOT NULL,
            lokasi TEXT NOT NULL,
            waktu TEXT NOT NULL,
            hubungi TEXT,
            deskripsi TEXT,
            foto TEXT,
            status TEXT DEFAULT 'Aktif',
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        )
    """)

    # Tambahkan kolom hubungi jika database lama belum memilikinya
    cursor.execute("PRAGMA table_info(reports)")
    kolom_reports = [
        kolom["name"] for kolom in cursor.fetchall()
    ]

    if "hubungi" not in kolom_reports:
        cursor.execute("""
            ALTER TABLE reports ADD COLUMN hubungi TEXT
        """)

    # ==============================
    # TABEL CLAIMS
    # ==============================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS claims (
            claim_id INTEGER PRIMARY KEY AUTOINCREMENT,
            lost_id INTEGER NOT NULL,
            found_id INTEGER NOT NULL,
            owner_approved INTEGER DEFAULT 0,
            finder_approved INTEGER DEFAULT 0,
            status TEXT DEFAULT 'Menunggu',
            FOREIGN KEY (lost_id) REFERENCES reports(report_id),
            FOREIGN KEY (found_id) REFERENCES reports(report_id)
        )
    """)

    connection.commit()
    connection.close()


if __name__ == "__main__":
    initialize_database()
    print("Database HilangMulu berhasil dibuat!")

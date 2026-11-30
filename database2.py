

import database
import hashlib



# ENKRIPSI PASSWORD SEDERHANA

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


# REGISTER DAN LOGIN

def register_user(nama, username, password):
    connection = database.get_connection()
    cursor = connection.cursor()

    try:
        password_hash = hash_password(password)

        cursor.execute("""
            INSERT INTO users (nama, username, password)
            VALUES (?, ?, ?)
        """, (nama, username, password_hash))

        connection.commit()
        return True, "Registrasi berhasil!"

    except Exception:
        return False, "Username sudah digunakan atau data tidak valid."

    finally:
        connection.close()



def login_user(username, password):
    import sqlite3

    connection = sqlite3.connect("hilangmulu.db")
    cursor = connection.cursor()

    password_hash = hash_password(password)

    cursor.execute("""
        SELECT user_id, nama, username, kontak
        FROM users
        WHERE username = ? AND password = ?
    """, (username, password_hash))

    data = cursor.fetchone()
    connection.close()

    if data is None:
        return None

    return {
        "user_id": data[0],
        "nama": data[1],
        "username": data[2],
        "kontak": data[3]
    }



# ==============================
# MENAMBAHKAN LAPORAN
# ==============================

def add_report(user_id, report_type, nama_barang,
               kategori, lokasi, waktu, deskripsi, foto):

    connection = database.get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO reports (
            user_id, report_type, nama_barang,
            kategori, lokasi, waktu, deskripsi, foto
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        user_id, report_type, nama_barang,
        kategori, lokasi, waktu, deskripsi, foto
    ))

    connection.commit()
    connection.close()

    return True


# ==============================
# MENGAMBIL DATA LAPORAN
# ==============================

def get_reports(report_type=None, keyword=""):
    connection = database.get_connection()
    cursor = connection.cursor()

    query = """
        SELECT reports.*, users.nama AS nama_pelapor
        FROM reports
        JOIN users ON reports.user_id = users.user_id
        WHERE reports.status = 'Aktif'
    """

    parameters = []

    if report_type:
        query += " AND reports.report_type = ?"
        parameters.append(report_type)

    if keyword:
        query += """
            AND (
                reports.nama_barang LIKE ?
                OR reports.kategori LIKE ?
                OR reports.lokasi LIKE ?
                OR reports.deskripsi LIKE ?
            )
        """
        search = f"%{keyword}%"
        parameters.extend([search, search, search, search])

    query += " ORDER BY reports.report_id DESC"

    cursor.execute(query, parameters)
    results = [dict(row) for row in cursor.fetchall()]

    connection.close()
    return results


def get_report_by_id(report_id):
    connection = database.get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT * FROM reports
        WHERE report_id = ?
    """, (report_id,))

    result = cursor.fetchone()
    connection.close()

    return dict(result) if result else None


# ==============================
# LAPORAN MILIK PENGGUNA
# ==============================

def get_my_reports(user_id):
    connection = database.get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT * FROM reports
        WHERE user_id = ?
        ORDER BY report_id DESC
    """, (user_id,))

    results = [dict(row) for row in cursor.fetchall()]
    connection.close()

    return results


# ==============================
# MEMBUAT KLAIM BARANG
# ==============================

def create_claim(lost_id, found_id, user_id):
    connection = database.get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT * FROM reports
        WHERE report_id IN (?, ?)
    """, (lost_id, found_id))

    reports = cursor.fetchall()

    if len(reports) != 2:
        connection.close()
        return False, "Laporan tidak ditemukan."

    lost = next(
        (dict(r) for r in reports if r["report_id"] == lost_id),
        None
    )
    found = next(
        (dict(r) for r in reports if r["report_id"] == found_id),
        None
    )

    if not lost or not found:
        connection.close()
        return False, "Pasangan laporan tidak valid."

    if lost["report_type"] != "LOST" or found["report_type"] != "FOUND":
        connection.close()
        return False, "Jenis laporan tidak sesuai."

    if lost["user_id"] == found["user_id"]:
        connection.close()
        return False, "Kedua laporan harus berasal dari pengguna berbeda."

    if user_id not in (lost["user_id"], found["user_id"]):
        connection.close()
        return False, "Kamu tidak memiliki salah satu laporan tersebut."

    if lost["status"] != "Aktif" or found["status"] != "Aktif":
        connection.close()
        return False, "Salah satu laporan sudah tidak aktif."

    cursor.execute("""
        SELECT claim_id FROM claims
        WHERE lost_id = ? AND found_id = ?
        AND status != 'Selesai'
    """, (lost_id, found_id))

    if cursor.fetchone():
        connection.close()
        return False, "Klaim untuk pasangan laporan ini sudah ada."

    cursor.execute("""
        INSERT INTO claims (lost_id, found_id)
        VALUES (?, ?)
    """, (lost_id, found_id))

    connection.commit()
    connection.close()

    return True, "Klaim berhasil dibuat. Menunggu konfirmasi kedua pihak."


# ==============================
# MELIHAT KLAIM PENGGUNA
# ==============================

def get_claims_for_user(user_id):
    connection = database.get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            claims.*,
            lost.nama_barang AS nama_barang_lost,
            found.nama_barang AS nama_barang_found,
            lost.user_id AS owner_id,
            found.user_id AS finder_id
        FROM claims
        JOIN reports AS lost
            ON claims.lost_id = lost.report_id
        JOIN reports AS found
            ON claims.found_id = found.report_id
        WHERE lost.user_id = ? OR found.user_id = ?
        ORDER BY claims.claim_id DESC
    """, (user_id, user_id))

    results = [dict(row) for row in cursor.fetchall()]
    connection.close()

    return results


# ==============================
# KONFIRMASI KLAIM
# ==============================

def approve_claim(claim_id, user_id):
    connection = database.get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            claims.*,
            lost.user_id AS owner_id,
            found.user_id AS finder_id
        FROM claims
        JOIN reports AS lost
            ON claims.lost_id = lost.report_id
        JOIN reports AS found
            ON claims.found_id = found.report_id
        WHERE claims.claim_id = ?
    """, (claim_id,))

    claim = cursor.fetchone()

    if not claim:
        connection.close()
        return False, "Klaim tidak ditemukan."

    claim = dict(claim)

    if claim["status"] == "Selesai":
        connection.close()
        return False, "Klaim sudah selesai."

    if user_id == claim["owner_id"]:
        cursor.execute("""
            UPDATE claims
            SET owner_approved = 1
            WHERE claim_id = ?
        """, (claim_id,))

    elif user_id == claim["finder_id"]:
        cursor.execute("""
            UPDATE claims
            SET finder_approved = 1
            WHERE claim_id = ?
        """, (claim_id,))

    else:
        connection.close()
        return False, "Kamu tidak berhak mengonfirmasi klaim ini."

    cursor.execute("""
        SELECT owner_approved, finder_approved
        FROM claims
        WHERE claim_id = ?
    """, (claim_id,))

    approval = cursor.fetchone()

    if approval["owner_approved"] and approval["finder_approved"]:
        cursor.execute("""
            UPDATE claims
            SET status = 'Selesai'
            WHERE claim_id = ?
        """, (claim_id,))

        cursor.execute("""
            UPDATE reports
            SET status = 'Selesai'
            WHERE report_id IN (?, ?)
        """, (claim["lost_id"], claim["found_id"]))

        message = "Kedua pihak telah mengonfirmasi. Klaim selesai!"

    else:
        message = "Konfirmasi berhasil. Menunggu persetujuan pihak lainnya."

    connection.commit()
    connection.close()

    return True, message

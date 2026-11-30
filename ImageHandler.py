
import os
import shutil
import uuid
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk


# Membuat folder images jika belum tersedia
FOLDER_GAMBAR = "images"
os.makedirs(FOLDER_GAMBAR, exist_ok=True)


def pilih_foto(parent=None):
    """
    Membuka file explorer agar pengguna
    dapat memilih foto barang.
    """

    file_path = filedialog.askopenfilename(
        parent=parent,
        title="Pilih Foto Barang",
        filetypes=[
            ("File Gambar", "*.png *.jpg *.jpeg *.webp"),
            ("Semua File", "*.*")
        ]
    )

    if not file_path:
        return None

    try:
        ekstensi = os.path.splitext(file_path)[1].lower()

        nama_baru = f"{uuid.uuid4().hex}{ekstensi}"
        lokasi_simpan = os.path.join(FOLDER_GAMBAR, nama_baru)

        shutil.copy2(file_path, lokasi_simpan)

        return lokasi_simpan

    except Exception as error:
        messagebox.showerror(
            "Gagal Mengunggah Foto",
            f"Terjadi kesalahan: {error}",
            parent=parent
        )
        return None


def buat_preview(path, ukuran=(180, 180)):
    """
    Membuat tampilan preview foto
    sebelum laporan disimpan.
    """

    if not path or not os.path.exists(path):
        return None

    try:
        gambar = Image.open(path)
        gambar.thumbnail(ukuran)

        return ImageTk.PhotoImage(gambar)

    except Exception as error:
        print("Gagal menampilkan foto:", error)
        return None

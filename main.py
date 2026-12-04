import customtkinter as ctk
from tkinter import messagebox
from PIL import Image, ImageTk
import os
import database
import database2
from ImageHandler import pilih_foto, buat_preview


# TEMA
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("green")

BG = "#F7F3E9"
HIJAU = "#82977B"
HIJAU_TUA = "#536B50"
COKELAT = "#806B55"
KARTU = "#FFFDF7"
TEKS = "#4C5143"


class HilangMuluApk(ctk.CTk):

    def __init__(self):
        super().__init__() #M4 Inheritance
        self.title("HilangMulu - Lost & Found")
        self.geometry("1100x700") #addjust size di awal
        self.minsize(900, 600)
        self.configure(fg_color=BG)

        self.current_user = None
        self.foto_terpilih = None
        self.preview_image = None
        self.referensi_foto = []

        database.initialize_database()
        self.tampilkan_login()

    # KOMPONEN TAMPILAN

    def bersihkan(self):
        for widget in self.winfo_children():
            widget.destroy()

    def label(self, parent, teks, ukuran=14, warna=TEKS,
              font="Arial", bold=False, **kwargs):
        return ctk.CTkLabel(
            parent, text=teks,
            font=(font, ukuran, "bold" if bold else "normal"),
            text_color=warna, **kwargs
        )

    def tombol(self, parent, teks, fungsi, **kwargs):
        return ctk.CTkButton(
            parent, text=teks, command=fungsi,
            fg_color=kwargs.pop("fg_color", HIJAU),
            hover_color=kwargs.pop("hover_color", HIJAU_TUA),
            **kwargs
        )

    def entry(self, parent, placeholder, **kwargs):
        return ctk.CTkEntry(
            parent, placeholder_text=placeholder,
            height=42, **kwargs
        )

    def header(self, judul, tombol, fungsi):
        frame = ctk.CTkFrame(
            self, fg_color=HIJAU_TUA,
            height=75, corner_radius=0
        )
        frame.pack(fill="x")
        frame.pack_propagate(False)

        self.label(
            frame, judul, 25, "white", "Georgia", True
        ).pack(side="left", padx=30)

        self.tombol(
            frame, tombol, fungsi,
            fg_color=COKELAT, width=110
        ).pack(side="right", padx=25)

    def field(self, parent, judul, placeholder):
        self.label(parent, judul, 14, TEKS, bold=True).pack(
            anchor="w", padx=25, pady=(15, 5)
        )
        widget = self.entry(parent, placeholder)
        widget.pack(fill="x", padx=25)
        return widget

    # LOGIN

    def tampilkan_login(self):
        self.bersihkan()
        frame = ctk.CTkFrame(
            self, fg_color=KARTU,
            corner_radius=25, width=430, height=500
        )
        frame.place(relx=.5, rely=.5, anchor="center")
        frame.pack_propagate(False)

        self.label(
            frame, "🌿 HilangMulu", 34,
            HIJAU_TUA, "Georgia", True
        ).pack(pady=(45, 8))

        self.label(
            frame, "Temukan kembali barang berhargamu",
            13, COKELAT
        ).pack(pady=(0, 30))

        self.username_entry = self.entry(
            frame, "Username", width=300
        )
        self.username_entry.pack(pady=10)

        self.password_entry = self.entry(
            frame, "Password", width=300, show="*"
        )
        self.password_entry.pack(pady=10)

        self.tombol(
            frame, "Masuk", self.proses_login,
            width=300, height=42
        ).pack(pady=(25, 12))

        self.tombol(
            frame, "Belum punya akun? Daftar",
            self.tampilkan_register,
            fg_color="transparent",
            hover_color="#EEE9DC",
            text_color=COKELAT,
            width=300
        ).pack()

    def proses_login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get()

        if not username or not password:
            messagebox.showwarning(
                "Perhatian", "Username dan password harus diisi."
            )
            return

        user = database2.login_user(username, password)

        if user:
            self.current_user = user
            self.tampilkan_pencarian()
        else:
            messagebox.showerror( #nanti ada pop up untuk login gagal
                "Login Gagal", "Username atau password salah."
            )

    # REGISTER

    def tampilkan_register(self):
        self.bersihkan()
        frame = ctk.CTkFrame(
            self, fg_color=KARTU,
            corner_radius=25, width=450, height=590
        )
        frame.place(relx=.5, rely=.5, anchor="center")
        frame.pack_propagate(False)

        self.label(
            frame, "Buat Akun Baru 🌷", 28,
            HIJAU_TUA, "Georgia", True
        ).pack(pady=(35, 25))

        self.reg_nama = self.entry(
            frame, "Nama lengkap", width=310
        )
        self.reg_username = self.entry(
            frame, "Username", width=310
        )
        self.reg_password = self.entry(
            frame, "Password", width=310, show="*"
        )

        for widget in (
            self.reg_nama, self.reg_username, self.reg_password
        ):
            widget.pack(pady=9)

        self.tombol(
            frame, "Daftar Sekarang", self.proses_register,
            width=310, height=42
        ).pack(pady=(25, 10))

        self.tombol(
            frame, "Kembali ke Login", self.tampilkan_login,
            fg_color="transparent", text_color=COKELAT
        ).pack()

    def proses_register(self):
        nama = self.reg_nama.get().strip()
        username = self.reg_username.get().strip()
        password = self.reg_password.get()

        if not all([nama, username, password]):
            messagebox.showwarning(
                "Perhatian", "Semua data harus diisi."
            )
            return

        if len(password) < 8:
            messagebox.showwarning(
                "Password", "Password minimal 8 karakter."
            )
            return

        if database2.register_user(nama, username, password,):
            messagebox.showinfo(
                "Berhasil", "Akun berhasil dibuat! Silakan login."
            )
            self.tampilkan_login()
        else:
            messagebox.showerror(
                "Gagal", "Username sudah digunakan atau terjadi kesalahan."
            )

    # DASHBOARD

    def tampilkan_dashboard(self):
        self.bersihkan()

        header = ctk.CTkFrame(
            self, fg_color=HIJAU_TUA,
            height=85, corner_radius=0
        )
        header.pack(fill="x")
        header.pack_propagate(False)

        self.label(
            header, "🌿 HilangMulu", 28,
            "white", "Georgia", True
        ).pack(side="left", padx=35)

        self.tombol(
            header, "Keluar", self.logout,
            fg_color="#A47C68", hover_color="#815E4D",
            width=90
        ).pack(side="right", padx=30)

        self.label(
            self, f"Halo, {self.current_user['nama']}! 🌼",
            30, HIJAU_TUA, "Georgia", True
        ).pack(anchor="w", padx=45, pady=(40, 5))

        self.label(
            self, "Apa yang ingin kamu lakukan hari ini?",
            15, COKELAT
        ).pack(anchor="w", padx=45, pady=(0, 30))

        container = ctk.CTkFrame(self, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=35, pady=10)

        menu = [
            ("🔎 LOST", "Laporkan barang yang hilang.",
             lambda: self.tampilkan_laporan("LOST")),
            ("🌷 FOUND", "Laporkan barang yang ditemukan.",
             lambda: self.tampilkan_laporan("FOUND")),
            ("📋 Cari Barang", "Telusuri laporan barang.",
             self.tampilkan_pencarian),
            ("🌼 Barang Ditemukan", "Lihat laporan yang sudah selesai.",
             self.tampilkan_barang_ditemukan)
        ]

        for i, (judul, deskripsi, fungsi) in enumerate(menu):
            kartu = ctk.CTkFrame(
                container, fg_color=KARTU,
                corner_radius=22,
                border_width=1, border_color="#E4DFD0"
            )
            kartu.grid(
                row=i // 2, column=i % 2,
                padx=12, pady=12, sticky="nsew"
            )

            self.label(
                kartu, judul, 24, HIJAU_TUA,
                "Georgia", True
            ).pack(pady=(35, 15))

            self.label(
                kartu, deskripsi, 14, COKELAT
            ).pack(pady=10)

            self.tombol(
                kartu, "Buka", fungsi, width=170
            ).pack(pady=25)

        for i in range(2):
            container.grid_columnconfigure(i, weight=1)
            container.grid_rowconfigure(i, weight=1)

    # FORM LAPORAN

    def tampilkan_laporan(self, jenis):
        self.bersihkan()
        self.foto_terpilih = None
        self.preview_image = None

        self.header(
            f"🌷 LAPORAN {jenis}",
            "← Kembali", self.tampilkan_dashboard
        )

        container = ctk.CTkScrollableFrame(self, fg_color=BG)
        container.pack(fill="both", expand=True, padx=35, pady=20)

        self.label(
            container, "Ceritakan barangmu 🌼",
            27, HIJAU_TUA, "Georgia", True
        ).pack(pady=(10, 5))

        self.label(
            container,
            "Lengkapi informasi agar barang lebih mudah ditemukan.",
            13, COKELAT
        ).pack(pady=(0, 25))

        form = ctk.CTkFrame(
            container, fg_color=KARTU, corner_radius=20
        )
        form.pack(fill="x", padx=15, pady=5)

        self.input_nama_barang = self.field(
            form, "Nama Barang", "Contoh: Dompet warna cokelat"
        )

        self.label(
            form, "Kategori Barang", 14, TEKS, bold=True
        ).pack(anchor="w", padx=25, pady=(15, 5))

        self.input_kategori = ctk.CTkOptionMenu(
            form,
            values=["Makanan dan Minuman", "Uang", "Barang"],
            fg_color=HIJAU, button_color=HIJAU_TUA,
            height=40
        )
        self.input_kategori.pack(fill="x", padx=25)

        self.input_lokasi = self.field(
            form, "Lokasi", "Contoh: Gedung Teknik Komputer UNDIP"
        )
        self.input_waktu = self.field(
            form, "Tanggal dan Waktu",
            "Contoh: 25-11-2026, pukul 10.00"
        )
        self.input_hubungi = self.field(
            form, "Hubungi", "Masukkan informasi kontak"
        )

        self.label(
            form, "Deskripsi Barang", 14, TEKS, bold=True
        ).pack(anchor="w", padx=25, pady=(15, 5))

        self.input_deskripsi = ctk.CTkTextbox(
            form, height=110, corner_radius=10
        )
        self.input_deskripsi.pack(fill="x", padx=25)

        self.label(
            form, "Foto Barang", 14, TEKS, bold=True
        ).pack(anchor="w", padx=25, pady=(20, 5))

        self.label_foto = self.label(
            form, "Belum ada foto yang dipilih 🌿",
            13, COKELAT
        )
        self.label_foto.pack(pady=10)

        self.tombol(
            form, "📷 Pilih Foto dari Laptop",
            self.unggah_foto
        ).pack(pady=10)

        self.tombol(
            form, "Simpan Laporan 🌷",
            lambda: self.simpan_laporan(jenis),
            height=45, fg_color=HIJAU_TUA
        ).pack(fill="x", padx=25, pady=(20, 30))

    # FOTO DAN SIMPAN LAPORAN

    def unggah_foto(self):
        path = pilih_foto(self) #function untuk memilih foto dari laptop, dan akan mengembalikan path foto yang dipilih M3
        if not path:
            return

        self.foto_terpilih = path
        self.preview_image = buat_preview(path, ukuran=(200, 200))

        self.label_foto.configure(
            text="" if self.preview_image else "Foto berhasil dipilih.",
            image=self.preview_image
        )

    def simpan_laporan(self, jenis): #Database Processing 
        data = [
            self.input_nama_barang.get().strip(),
            self.input_kategori.get(),
            self.input_lokasi.get().strip(),
            self.input_waktu.get().strip(),
            self.input_hubungi.get().strip(),
            self.input_deskripsi.get("1.0", "end").strip()
        ]

        if not all(data):
            messagebox.showwarning(
                "Data Belum Lengkap", "Lengkapi semua informasi barang."
            )
            return

        if not self.foto_terpilih:
            messagebox.showwarning(
                "Foto Belum Dipilih", "Unggah foto barang terlebih dahulu."
            )
            return

        connection = None
        try:
            connection = database.get_connection()
            cursor = connection.cursor()

            cursor.execute("""
                INSERT INTO reports (
                    user_id, report_type, nama_barang, kategori,
                    lokasi, waktu, hubungi, deskripsi, foto, status
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                self.current_user["user_id"], jenis,
                *data, self.foto_terpilih, "Aktif"
            ))

            connection.commit() #Transaksi Database M5
            messagebox.showinfo(
                "Berhasil 🌷", f"Laporan {jenis} berhasil disimpan!"
            )
            self.tampilkan_pencarian()

        except Exception as error:
            if connection:
                connection.rollback()
            messagebox.showerror("Gagal Menyimpan", str(error))

        finally:
            if connection:
                connection.close()

    # PENCARIAN DAN FILTER

    def tampilkan_pencarian(self):
        self.bersihkan()
        self.header(
            "🌿 Daftar Barang HilangMulu",
            "← Dashboard", self.tampilkan_dashboard
        )

        pencarian = ctk.CTkFrame(self, fg_color="transparent")
        pencarian.pack(fill="x", padx=30, pady=20)

        self.kata_kunci = self.entry(
            pencarian, "Cari nama barang, lokasi, atau deskripsi..."
        )
        self.kata_kunci.pack(
            side="left", fill="x", expand=True, padx=(0, 10)
        )
        self.kata_kunci.bind(
            "<Return>", lambda event: self.muat_daftar_barang()
        )

        self.tombol(
            pencarian, "Cari", self.muat_daftar_barang
        ).pack(side="left")

        self.filter_jenis = ctk.CTkOptionMenu(
            self, values=["Semua", "LOST", "FOUND"],
            fg_color=HIJAU, button_color=HIJAU_TUA,
            command=lambda pilihan: self.muat_daftar_barang()
        )
        self.filter_jenis.pack(anchor="w", padx=30, pady=(0, 10))

        self.area_barang = ctk.CTkScrollableFrame(
            self, fg_color=BG
        )
        self.area_barang.pack(
            fill="both", expand=True, padx=25, pady=10
        )

        self.muat_daftar_barang()

    def tampilkan_barang_ditemukan(self):
        """Menampilkan semua laporan yang statusnya sudah Ditemukan."""
        self.bersihkan()
        self.header(
            "🌼 Dashboard Barang Ditemukan",
            "← Dashboard", self.tampilkan_dashboard
        )

        self.label(
            self, "Riwayat barang yang sudah berhasil ditemukan 🌷",
            16, COKELAT
        ).pack(anchor="w", padx=30, pady=(15, 0))

        self.area_barang = ctk.CTkScrollableFrame(
            self, fg_color=BG
        )
        self.area_barang.pack(
            fill="both", expand=True, padx=25, pady=15
        )

        connection = None
        try:
            connection = database.get_connection()
            cursor = connection.cursor()
            cursor.execute("""
                SELECT report_id, user_id, report_type, nama_barang,
                       kategori, lokasi, waktu, hubungi, deskripsi,
                       foto, status
                FROM reports
                WHERE status = ?
                ORDER BY report_id DESC
            """, ("Ditemukan",))
            data = cursor.fetchall()

            self.referensi_foto = []

            if not data:
                self.label(
                    self.area_barang,
                    "🌷 Belum ada barang yang berstatus Ditemukan.",
                    18, COKELAT, "Georgia"
                ).pack(pady=60)
                return

            for barang in data:
                self.buat_kartu_barang(barang)

        except Exception as error:
            messagebox.showerror("Database", str(error))

        finally:
            if connection:
                connection.close()

    def muat_daftar_barang(self):
        for widget in self.area_barang.winfo_children():
            widget.destroy()

        connection = database.get_connection()

        try:
            cursor = connection.cursor()
            cursor.execute("PRAGMA table_info(reports)")
            kolom = [row["name"] for row in cursor.fetchall()]

            if "hubungi" not in kolom:
                messagebox.showerror(
                    "Database", "Kolom Hubungi belum tersedia di database."
                )
                return

            query = """
                SELECT report_id, user_id, report_type, nama_barang,
                       kategori, lokasi, waktu, hubungi, deskripsi,
                       foto, status
                FROM reports WHERE status = 'Aktif'
            """
            parameter = []

            if self.filter_jenis.get() != "Semua":
                query += " AND report_type = ?"
                parameter.append(self.filter_jenis.get())

            kata = self.kata_kunci.get().strip()
            if kata:
                query += """
                    AND (nama_barang LIKE ? OR lokasi LIKE ?
                    OR deskripsi LIKE ?)
                """
                parameter.extend([f"%{kata}%"] * 3)

            cursor.execute(query + " ORDER BY report_id DESC", parameter)
            data = cursor.fetchall()

        except Exception as error:
            messagebox.showerror("Database", str(error))
            return

        finally:
            connection.close()

        self.referensi_foto = []

        if not data:
            self.label(
                self.area_barang,
                "🌼 Belum ada barang yang ditemukan.",
                19, COKELAT, "Georgia"
            ).pack(pady=60)
            return

        for barang in data:
            self.buat_kartu_barang(barang)

    # KARTU BARANG

    def buat_kartu_barang(self, barang):
        kartu = ctk.CTkFrame(
            self.area_barang, fg_color=KARTU,
            corner_radius=18, border_width=1,
            border_color="#E4DFD0"
        )
        kartu.pack(fill="x", padx=8, pady=10)

        isi = ctk.CTkFrame(kartu, fg_color="transparent")
        isi.pack(fill="x", padx=15, pady=15)

        path = barang["foto"]

        if path and os.path.exists(path):
            try:
                gambar = Image.open(path)
                gambar.thumbnail((160, 160))
                foto = ImageTk.PhotoImage(gambar)
                self.referensi_foto.append(foto)

                ctk.CTkLabel(
                    isi, text="", image=foto
                ).pack(side="left", padx=(0, 20))

            except Exception:
                self.label(
                    isi, "Foto tidak dapat dibuka"
                ).pack(side="left", padx=(0, 20))
        else:
            ctk.CTkLabel(
                isi, text="🌷 Tidak ada foto",
                width=150, height=120,
                fg_color="#EEE9DC", corner_radius=12
            ).pack(side="left", padx=(0, 20))

        info = ctk.CTkFrame(isi, fg_color="transparent")
        info.pack(side="left", fill="both", expand=True)

        warna = HIJAU_TUA if barang["report_type"] == "FOUND" else COKELAT

        self.label(
            info,
            f'{barang["report_type"]} • {barang["kategori"]}',
            12, warna, bold=True
        ).pack(anchor="w")

        self.label(
            info, barang["nama_barang"],
            22, HIJAU_TUA, "Georgia", True
        ).pack(anchor="w", pady=5)

        detail = [
            f'📍 Lokasi: {barang["lokasi"]}',
            f'🕒 Waktu: {barang["waktu"]}',
            f'📞 Hubungi: {barang["hubungi"] or "-"}',
            barang["deskripsi"] or "-",
            f'Status: {barang["status"]}'
        ]

        for teks in detail:
            self.label(
                info, teks, 13,
                HIJAU_TUA if teks.startswith("📞") else COKELAT,
                wraplength=500, justify="left"
            ).pack(anchor="w", pady=3)

        if (barang["user_id"] == self.current_user["user_id"]
                and barang["status"] == "Aktif"):
            self.tombol(
                info, "✓ Barang Sudah Ditemukan",
                lambda rid=barang["report_id"]:
                    self.ubah_status_laporan(rid)
            ).pack(anchor="w", pady=8)

    # UBAH STATUS

    def ubah_status_laporan(self, report_id):
        """Mengubah status laporan Aktif menjadi Ditemukan."""
        if not messagebox.askyesno(
            "Konfirmasi",
            "Apakah barang ini sudah berhasil ditemukan atau dikembalikan?"
        ):
            return

        connection = None
        try:
            connection = database.get_connection()
            cursor = connection.cursor()

            cursor.execute("""
                UPDATE reports
                SET status = ?
                WHERE report_id = ?
                  AND user_id = ?
                  AND status = ?
            """, (
                "Ditemukan", report_id,
                self.current_user["user_id"], "Aktif"
            ))

            berhasil = cursor.rowcount > 0
            connection.commit()

            if berhasil:
                messagebox.showinfo(
                    "Berhasil 🌷",
                    "Laporan dipindahkan ke Dashboard Barang Ditemukan."
                )
                # Langsung pindah ke section Barang Ditemukan.
                self.tampilkan_barang_ditemukan()
            else:
                messagebox.showwarning(
                    "Tidak dapat diperbarui",
                    "Laporan tidak ditemukan, bukan milik akun ini, "
                    "atau statusnya sudah berubah."
                )

        except Exception as error:
            if connection:
                connection.rollback()
            messagebox.showerror("Kesalahan", str(error))

        finally:
            if connection:
                connection.close()

    # LOGOUT

    def logout(self):
        self.current_user = None
        self.tampilkan_login()


if __name__ == "__main__":
    app = HilangMuluApk()
    app.mainloop()

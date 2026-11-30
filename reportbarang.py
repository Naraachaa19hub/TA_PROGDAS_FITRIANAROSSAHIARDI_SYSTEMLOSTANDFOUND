

from abc import ABC, abstractmethod


# CLASS INDUK REPORT ######
class Report(ABC):

    def __init__(
        self, user_id, nama, kategori,
        lokasi, waktu, deskripsi, hubungi, foto
    ):
        self.user_id = user_id
        self.nama = nama
        self.kategori = kategori
        self.lokasi = lokasi
        self.waktu = waktu
        self.deskripsi = deskripsi
        self.hubungi = hubungi 
        self.foto = foto
        self.status = "Aktif"

    @abstractmethod
    def jenis_laporan(self):
        pass

    def tampilkan_informasi(self):
        return {
            "user_id": self.user_id,
            "nama_barang": self.nama,
            "kategori": self.kategori,
            "lokasi": self.lokasi,
            "waktu": self.waktu,
            "deskripsi": self.deskripsi,
            "hubungi": self.hubungi,
            "foto": self.foto,
            "status": self.status,
            "report_type": self.jenis_laporan()
        }


# CLASS LAPORAN LOST #####


class LostReport(Report):

    def jenis_laporan(self):
        return "LOST"

    def deskripsi_laporan(self):
        return f"Saya kehilangan {self.nama} di {self.lokasi}."


# CLASS LAPORAN FOUND #####


class FoundReport(Report):

    def jenis_laporan(self):
        return "FOUND"

    def deskripsi_laporan(self):
        return f"Saya menemukan {self.nama} di {self.lokasi}."



class Claim:

    def __init__(self, claim_id, lost_id, found_id):
        self.claim_id = claim_id
        self.lost_id = lost_id
        self.found_id = found_id

        self.owner_approved = False
        self.finder_approved = False
        self.status = "Menunggu"

    def konfirmasi_pemilik(self):
        if self.status == "Selesai":
            return "Klaim sudah selesai."

        self.owner_approved = True
        return self.periksa_status()

    def konfirmasi_penemu(self):
        if self.status == "Selesai":
            return "Klaim sudah selesai."

        self.finder_approved = True
        return self.periksa_status()

    def periksa_status(self):
        if self.owner_approved and self.finder_approved:
            self.status = "Selesai"
            return "Barang berhasil dikembalikan!"

        return "Menunggu konfirmasi pihak lainnya."

    def tampilkan_status(self):
        return {
            "claim_id": self.claim_id,
            "lost_id": self.lost_id,
            "found_id": self.found_id,
            "owner_approved": self.owner_approved,
            "finder_approved": self.finder_approved,
            "status": self.status
        }



class User:
    def __init__(self, user_id, nama, username):
        self.user_id = user_id
        self.nama = nama
        self.username = username


    def get_id(self):
        return self.user_id

    def get_nama(self):
        return self.nama

    def get_username(self):
        return self.username


    def tampilkan_profil(self):
        return {
            "user_id": self.user_id,
            "nama": self.nama,
            "username": self.username,
            
        }

    @classmethod
    def dari_database(cls, data):
        return cls(
            data["user_id"],
            data["nama"],
            data["username"],
         
        )


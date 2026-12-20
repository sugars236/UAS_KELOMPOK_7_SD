def _teks_wajib(nilai, nama_field):
    if not isinstance(nilai, str) or nilai.strip() == "":
        raise ValueError(f"{nama_field} tidak boleh kosong")
    return nilai.strip()


def _bilangan_bulat(nilai, nama_field, minimum):
    if isinstance(nilai, bool) or not isinstance(nilai, int):
        raise ValueError(f"{nama_field} harus berupa bilangan bulat")
    if nilai < minimum:
        raise ValueError(f"{nama_field} tidak boleh kurang dari {minimum}")
    return nilai


class Penerima:
    def __init__(self, id_penerima, nama, jml_keluarga, lokasi):
        self.id_penerima = _teks_wajib(id_penerima, "ID penerima")         
        self.nama = _teks_wajib(nama, "Nama penerima")
        self.jml_keluarga = _bilangan_bulat(jml_keluarga, "Jumlah keluarga", 1)
        self.lokasi = _teks_wajib(lokasi, "Lokasi")

    def __str__(self):
        return f"[{self.id_penerima}] {self.nama} | Keluarga: {self.jml_keluarga} Jiwa | Lokasi: {self.lokasi}"


class Bantuan:
    def __init__(self, id_bantuan, jenis, jumlah, satuan):
        self.id_bantuan = _teks_wajib(id_bantuan, "ID bantuan")             
        self.jenis = _teks_wajib(jenis, "Jenis bantuan")
        self.jumlah = _bilangan_bulat(jumlah, "Stok bantuan", 0)
        self.satuan = _teks_wajib(satuan, "Satuan")

    def kurangi_stok(self, jml_diambil):
        if isinstance(jml_diambil, bool) or not isinstance(jml_diambil, int) or jml_diambil <= 0:
            return False
        if self.jumlah >= jml_diambil:
            self.jumlah -= jml_diambil
            return True
        return False

    def tambah_stok(self, jml_dikembalikan):
        if isinstance(jml_dikembalikan, bool) or not isinstance(jml_dikembalikan, int) or jml_dikembalikan <= 0:
            return False
        self.jumlah += jml_dikembalikan
        return True

    def __str__(self):
        return f"[{self.id_bantuan}] {self.jenis} | Stok: {self.jumlah} {self.satuan}"


class Distribusi:
    def __init__(self, id_distribusi, id_penerima, id_bantuan, tanggal, status="Selesai", jumlah=1):
        self.id_distribusi = _teks_wajib(id_distribusi, "ID distribusi")     
        self.id_penerima = _teks_wajib(id_penerima, "ID penerima")
        self.id_bantuan = _teks_wajib(id_bantuan, "ID bantuan")
        self.tanggal = _teks_wajib(tanggal, "Tanggal")
        self.status = status
        self.jumlah = _bilangan_bulat(jumlah, "Jumlah distribusi", 1)

    def batalkan(self):
        if self.status == "Dibatalkan":
            return False
        self.status = "Dibatalkan"
        return True

    def __str__(self):
        return (f"Distribusi {self.id_distribusi} | Tgl: {self.tanggal} | "
                f"Penerima: {self.id_penerima} | Bantuan: {self.id_bantuan} x{self.jumlah} | "
                f"Status: {self.status}")


class Posko:
    def __init__(self, id_posko, nama_posko, lokasi):
        self.id_posko = _teks_wajib(id_posko, "ID posko")                   
        self.nama_posko = _teks_wajib(nama_posko, "Nama posko")
        self.lokasi = _teks_wajib(lokasi, "Lokasi posko")

    def __str__(self):
        return f"[{self.id_posko}] {self.nama_posko} - {self.lokasi}"

class Relawan:
    def __init__(self, id_relawan, nama, id_posko):
        self.id_relawan = _teks_wajib(id_relawan, "ID relawan")             
        self.nama = _teks_wajib(nama, "Nama relawan")
        self.id_posko = _teks_wajib(id_posko, "ID posko")

    def __str__(self):
        return f"[{self.id_relawan}] {self.nama} | Posko: {self.id_posko}"

import random
from models import Penerima, Bantuan, Posko, Relawan

SEED_DEFAULT = 2026


def generate_dummy_penerima(jumlah=100, seed=SEED_DEFAULT):
    if jumlah < 0:
        raise ValueError("Jumlah data tidak boleh negatif")
    rng = random.Random(seed)  
    daftar_penerima = []

    nama_depan = ["Budi", "Siti", "Andi", "Eko", "Hadi", "Sri", "Joko", "Ayu", "Putra", "Dewi", "Agus", "Rina", "Iwan", "Sari", "Nina"]
    nama_belakang = ["Saputra", "Wulandari", "Setiawan", "Lestari", "Hidayat", "Rahmawati", "Kurniawan", "Ningsih", "Pratama", "Wijaya"]
    desa = ["Desa Sukamaju", "Desa Harapan", "Desa Makmur", "Desa Sejahtera", "Desa Sukaasih", "Desa Karanganyar", "Desa Pringgodani"]

    lebar = max(3, len(str(jumlah)))

    for i in range(1, jumlah + 1):
        id_p = f"P{str(i).zfill(lebar)}"
        nama = f"{rng.choice(nama_depan)} {rng.choice(nama_belakang)}"
        jml_keluarga = rng.randint(1, 8)
        lokasi = rng.choice(desa)

        penerima = Penerima(id_p, nama, jml_keluarga, lokasi)
        daftar_penerima.append(penerima)

    return daftar_penerima


_DAFTAR_BANTUAN = [
    ("B01", "Sembako Lengkap", 500, "Paket"),
    ("B02", "Obat-obatan P3K", 200, "Kotak"),
    ("B03", "Air Mineral", 1000, "Kardus"),
    ("B04", "Tenda Darurat", 50, "Unit"),
    ("B05", "Pakaian Layak Pakai", 300, "Karung"),
    ("B06", "Selimut", 400, "Lembar"),
    ("B07", "Susu Bayi", 150, "Kaleng"),
    ("B08", "Beras 25 Kg", 300, "Karung"),
    ("B09", "Lampu Darurat", 120, "Unit"),
    ("B10", "Masker", 800, "Kotak"),
]


def generate_dummy_bantuan(jumlah_jenis=5):
    if jumlah_jenis < 1 or jumlah_jenis > len(_DAFTAR_BANTUAN):
        raise ValueError(f"Jumlah jenis bantuan harus 1 sampai {len(_DAFTAR_BANTUAN)}")
    hasil = []
    for id_b, jenis, jumlah, satuan in _DAFTAR_BANTUAN[:jumlah_jenis]:
        hasil.append(Bantuan(id_b, jenis, jumlah, satuan))
    return hasil


def generate_dummy_posko():
    return [
        Posko("PSK-01", "Posko Utama Terpadu", "Kecamatan Pusat"),
        Posko("PSK-02", "Posko Darurat Utara", "Kecamatan Utara"),
        Posko("PSK-03", "Posko Darurat Selatan", "Kecamatan Selatan"),
        Posko("PSK-04", "Posko Medis Timur", "Kecamatan Timur"),
        Posko("PSK-05", "Posko Logistik Barat", "Kecamatan Barat"),
        Posko("PSK-06", "Posko Pengungsian Tengah", "Kecamatan Tengah"),
        Posko("PSK-07", "Posko Dapur Umum", "Kecamatan Timur Laut")
    ]

def generate_dummy_relawan(daftar_posko, jumlah=15, seed=SEED_DEFAULT):
    if not daftar_posko or jumlah <= 0:
        return []                
    rng = random.Random(seed)   

    nama_depan = ["Rudi", "Maya", "Doni", "Lina", "Fajar", "Tia", "Bayu", "Citra", "Reza", "Nadia"]
    nama_belakang = ["Santoso", "Permata", "Utama", "Anggraini", "Firmansyah", "Puspita", "Gunawan", "Maharani"]

    daftar_relawan = []
    for i in range(1, jumlah + 1):
        id_r = f"R{str(i).zfill(3)}"
        nama = f"{rng.choice(nama_depan)} {rng.choice(nama_belakang)}"
        id_posko = daftar_posko[(i - 1) % len(daftar_posko)].id_posko
        daftar_relawan.append(Relawan(id_r, nama, id_posko))

    return daftar_relawan

import argparse
import csv
import gc
import math
import os
import platform
import random
import statistics
import sys
import time
import tracemalloc

from structures import ArrayList, LinkedList, Stack, Queue, BST, HashTable
from dummy_data import generate_dummy_penerima
import visualisasi

UKURAN_DEFAULT = (100, 1000, 10000)
JUMLAH_OPERASI_DEFAULT = 50
ULANG_DEFAULT = 5
SEED = 2026
BATAS_DETIK = 4.0
MINIMAL_ULANG = 3
FILE_CSV = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hasil_benchmark.csv")

STRUKTUR = ("ArrayList", "LinkedList", "BST (urut)", "BST (acak)", "BST (seimbang)", "HashTable")
OPERASI = (
    ("insert", "INSERT: waktu total memasukkan n data"),
    ("search_ada", "SEARCH (ditemukan): waktu total {k} pencarian"),
    ("search_tidak_ada", "SEARCH (tidak ditemukan): waktu total {k} pencarian"),
    ("delete", "DELETE: waktu total {k} penghapusan"),
)

_SEARCH_DELETE = {
    "ArrayList": ("O(n)", "B"),
    "LinkedList": ("O(n)", "B"),
    "BST (urut)": ("O(n)", "B"),
    "BST (acak)": ("O(log n)", "A"),
    "BST (seimbang)": ("O(log n)", "A"),
    "HashTable": ("O(1)", "A"),
}
TEORI = {
    "insert": {
        "ArrayList": ("O(n)", "B"),
        "LinkedList": ("O(n)", "B"),
        "BST (urut)": ("O(n^2)", "C"),
        "BST (acak)": ("O(n log n)", "B"),
        "BST (seimbang)": ("O(n log n)", "B"),
        "HashTable": ("O(n)", "B"),
    },
    "search_ada": _SEARCH_DELETE,
    "search_tidak_ada": _SEARCH_DELETE,
    "delete": _SEARCH_DELETE,
}
NAMA_KELAS = {"A": "konstan/logaritmik", "B": "linear/n log n", "C": "kuadratik"}

TABEL_BIG_O = (
    ("Array/List", "Insert", "O(1)", "O(1)", "O(n)", "di akhir; amortized O(1), O(n) saat kapasitas digandakan"),
    ("Array/List", "Search", "O(1)", "O(n)", "O(n)", "linear search; best = elemen pertama"),
    ("Array/List", "Delete", "O(n)", "O(n)", "O(n)", "cari indeks + geser elemen (total selalu n); delete_at(akhir) O(1)"),
    ("Linked List", "Insert", "O(1)", "O(1)", "O(1)", "insert_last/insert_first (ada pointer tail)"),
    ("Linked List", "Search", "O(1)", "O(n)", "O(n)", "telusuri dari head"),
    ("Linked List", "Delete", "O(1)", "O(n)", "O(n)", "best = node pertama; delete_last O(n) (single linked)"),
    ("BST", "Insert", "O(1)", "O(log n)", "O(n)", "worst = pohon miring (ID dimasukkan berurutan)"),
    ("BST", "Search", "O(1)", "O(log n)", "O(n)", "best = kunci di akar"),
    ("BST", "Delete", "O(1)", "O(log n)", "O(n)", "dua anak: ganti dengan penerus inorder"),
    ("Hash Table", "Insert", "O(1)", "O(1)", "O(n)", "chaining; worst = semua kunci satu bucket / saat resize"),
    ("Hash Table", "Search", "O(1)", "O(1)", "O(n)", "load factor dijaga <= 0,75"),
    ("Hash Table", "Delete", "O(1)", "O(1)", "O(n)", "hapus node dari rantai"),
    ("Stack/Queue", "Push/Pop, Enqueue/Dequeue", "O(1)", "O(1)", "O(1)", "berbasis node dengan pointer top / front-rear"),
    ("Graph", "BFS / DFS", "O(V+E)", "O(V+E)", "O(V+E)", "adjacency list, tiap simpul dan sisi dikunjungi sekali"),
)


def urutan_sisip_seimbang(daftar):
    hasil = []
    if not daftar:
        return hasil
    antrean = Queue()
    antrean.enqueue((0, len(daftar) - 1))
    while not antrean.is_empty():
        kiri, kanan = antrean.dequeue()
        if kiri > kanan:
            continue
        tengah = (kiri + kanan) // 2
        hasil.append(daftar[tengah])
        antrean.enqueue((kiri, tengah - 1))
        antrean.enqueue((tengah + 1, kanan))
    return hasil


class DataUji:

    def __init__(self, n, jumlah_operasi, seed=SEED):
        self.n = n
        self.k = min(jumlah_operasi, max(1, n // 2))
        self.records = generate_dummy_penerima(n, seed)
        ids = [p.id_penerima for p in self.records]
        self.kunci_ada = random.Random(seed).sample(ids, self.k)
        self.kunci_tidak_ada = [x + "x" for x in self.kunci_ada]
        self.kunci_hapus = random.Random(seed + 1).sample(ids, self.k)
        self.urutan_acak = list(self.records)
        random.Random(seed + 2).shuffle(self.urutan_acak)
        self.urutan_seimbang = urutan_sisip_seimbang(self.records)


def _kosong(nama):
    if nama == "ArrayList":
        return ArrayList()
    if nama == "LinkedList":
        return LinkedList()
    if nama == "HashTable":
        return HashTable()
    return BST()


def _isi_array(s, records):
    masuk = s.insert
    for p in records:
        masuk(p)


def _isi_linked(s, records):
    masuk = s.insert_last
    for p in records:
        masuk(p)


def _isi_bst(s, records):
    masuk = s.insert
    for p in records:
        masuk(p.id_penerima, p)


def _isi_hash(s, records):
    masuk = s.insert
    for p in records:
        masuk(p.id_penerima, p)


def _pencari_atribut(s, kunci):
    cari, ketemu = s.search, 0
    for k in kunci:
        if cari(k, "id_penerima") is not None:
            ketemu += 1
    return ketemu


def _pencari_biasa(s, kunci):
    cari, ketemu = s.search, 0
    for k in kunci:
        if cari(k) is not None:
            ketemu += 1
    return ketemu


def _penghapus_atribut(s, kunci):
    hapus, berhasil = s.delete, 0
    for k in kunci:
        if hapus(k, "id_penerima"):
            berhasil += 1
    return berhasil


def _penghapus_biasa(s, kunci):
    hapus, berhasil = s.delete, 0
    for k in kunci:
        if hapus(k):
            berhasil += 1
    return berhasil


ISI = {"ArrayList": _isi_array, "LinkedList": _isi_linked, "BST (urut)": _isi_bst, "BST (acak)": _isi_bst,
       "BST (seimbang)": _isi_bst, "HashTable": _isi_hash}
PENCARI = {"ArrayList": _pencari_atribut, "LinkedList": _pencari_atribut, "BST (urut)": _pencari_biasa,
           "BST (acak)": _pencari_biasa, "BST (seimbang)": _pencari_biasa, "HashTable": _pencari_biasa}
PENGHAPUS = {"ArrayList": _penghapus_atribut, "LinkedList": _penghapus_atribut, "BST (urut)": _penghapus_biasa,
             "BST (acak)": _penghapus_biasa, "BST (seimbang)": _penghapus_biasa, "HashTable": _penghapus_biasa}


def _urutan_insert(nama, d):
    if nama == "BST (acak)":
        return d.urutan_acak
    if nama == "BST (seimbang)":
        return d.urutan_seimbang
    return d.records


def bangun(nama, d):
    s = _kosong(nama)
    ISI[nama](s, _urutan_insert(nama, d))
    return s


def jumlah_isi(nama, s):
    return s.count if nama == "HashTable" else len(s)


def ukur(siapkan, jalankan, ulang):
    waktu = []
    mulai = time.perf_counter()
    gc_aktif = gc.isenabled()
    gc.disable()
    obj = hasil = None
    try:
        for i in range(ulang):
            obj = siapkan()
            t0 = time.perf_counter()
            hasil = jalankan(obj)
            waktu.append(time.perf_counter() - t0)
            if i + 1 >= min(MINIMAL_ULANG, ulang) and time.perf_counter() - mulai > BATAS_DETIK:
                break
    finally:
        if gc_aktif:
            gc.enable()
    return statistics.median(waktu), obj, hasil


def ukur_waktu(data_uji, ulang, log):
    waktu = {kode: {st: {} for st in STRUKTUR} for kode, _ in OPERASI}
    bentuk = {}
    for d in data_uji:
        bentuk[d.n] = {}
        for st in STRUKTUR:
            log(f"    n={d.n:>6}  {st}")
            t, s, _ = ukur(lambda: _kosong(st),
                           lambda x: ISI[st](x, _urutan_insert(st, d)), ulang)
            assert jumlah_isi(st, s) == d.n, f"insert {st} n={d.n}: jumlah data tidak sesuai"
            waktu["insert"][st][d.n] = t

            s = bangun(st, d)
            t, _, ketemu = ukur(lambda: s, lambda x: PENCARI[st](x, d.kunci_ada), ulang)
            assert ketemu == d.k, f"search ada {st} n={d.n}: hanya {ketemu} dari {d.k} ditemukan"
            waktu["search_ada"][st][d.n] = t
            t, _, ketemu = ukur(lambda: s, lambda x: PENCARI[st](x, d.kunci_tidak_ada), ulang)
            assert ketemu == 0, f"search tidak ada {st} n={d.n}: {ketemu} kunci seharusnya tidak ditemukan"
            waktu["search_tidak_ada"][st][d.n] = t
            if st.startswith("BST"):
                bentuk[d.n][st] = s.analisis_bentuk()

            t, _, berhasil = ukur(lambda: bangun(st, d), lambda x: PENGHAPUS[st](x, d.kunci_hapus), ulang)
            assert berhasil == d.k, f"delete {st} n={d.n}: hanya {berhasil} dari {d.k} terhapus"
            waktu["delete"][st][d.n] = t
    return waktu, bentuk


def _isi_queue(records):
    q = Queue()
    for p in records:
        q.enqueue(p)
    return q


def _isi_stack(records):
    st = Stack()
    for p in records:
        st.push(p)
    return st


def _isi_array_semua(records):
    a = ArrayList()
    for p in records:
        a.insert(p)
    return a


def _isi_linked_semua(records):
    ll = LinkedList()
    for p in records:
        ll.insert_last(p)
    return ll


def _layani_queue(q, k):
    for _ in range(k):
        q.dequeue()
    return len(q)


def _layani_array_depan(a, k):
    for _ in range(k):
        a.delete_at(0)
    return len(a)


def _batalkan_stack(st, k):
    for _ in range(k):
        st.pop()
    return len(st)


def _batalkan_linked(ll, k):
    for _ in range(k):
        ll.delete_last()
    return len(ll)


def _batalkan_array_akhir(a, k):
    for _ in range(k):
        a.delete_at(len(a) - 1)
    return len(a)


def ukur_fitur(data_uji, ulang, log):
    antrean = {"Queue (berbasis node)": {}, "ArrayList (delete_at(0))": {}}
    undo = {"Stack (pop)": {}, "LinkedList (delete_last)": {}, "ArrayList (delete_at(terakhir))": {}}
    skenario = (
        (antrean, "Queue (berbasis node)", _isi_queue, _layani_queue),
        (antrean, "ArrayList (delete_at(0))", _isi_array_semua, _layani_array_depan),
        (undo, "Stack (pop)", _isi_stack, _batalkan_stack),
        (undo, "LinkedList (delete_last)", _isi_linked_semua, _batalkan_linked),
        (undo, "ArrayList (delete_at(terakhir))", _isi_array_semua, _batalkan_array_akhir),
    )
    for d in data_uji:
        log(f"    n={d.n:>6}  antrean dan pembatalan")
        for tujuan, nama, pembangun, kerja in skenario:
            t, _, sisa = ukur(lambda: pembangun(d.records), lambda x: kerja(x, d.k), ulang)
            assert sisa == d.n - d.k, f"{nama} n={d.n}: sisa data {sisa} (seharusnya {d.n - d.k})"
            tujuan[nama][d.n] = t
    return {"antrean": antrean, "undo": undo}


def _ukur_memori(pembangun):
    gc.collect()
    tracemalloc.start()
    awal = tracemalloc.get_traced_memory()[0]
    obj = pembangun()
    akhir = tracemalloc.get_traced_memory()[0]
    tracemalloc.stop()
    del obj
    return max(akhir - awal, 0)


def ukur_memori(data_uji, log):
    pembangun = {
        "ArrayList": lambda d: _isi_array_semua(d.records),
        "LinkedList": lambda d: _isi_linked_semua(d.records),
        "Stack": lambda d: _isi_stack(d.records),
        "Queue": lambda d: _isi_queue(d.records),
        "BST": lambda d: bangun("BST (acak)", d),
        "HashTable": lambda d: bangun("HashTable", d),
    }
    memori = {nama: {} for nama in pembangun}
    for d in data_uji:
        log(f"    n={d.n:>6}  memori")
        for nama, fungsi in pembangun.items():
            memori[nama][d.n] = _ukur_memori(lambda: fungsi(d))
    return memori


def info_lingkungan():
    return {
        "python": f"{platform.python_implementation()} {platform.python_version()}",
        "sistem": platform.platform(),
        "prosesor": platform.processor() or platform.machine(),
        "jumlah_cpu": os.cpu_count(),
        "tanggal": time.strftime("%Y-%m-%d %H:%M"),
    }


def jalankan_benchmark(ukuran=UKURAN_DEFAULT, ulang=ULANG_DEFAULT, jumlah_operasi=JUMLAH_OPERASI_DEFAULT,
                       seed=SEED, log=print):
    ukuran = tuple(sorted(set(int(n) for n in ukuran)))
    if not ukuran or ukuran[0] < 2:
        raise ValueError("Ukuran data minimal 2")
    if ulang < 1:
        raise ValueError("Jumlah pengulangan minimal 1")
    if jumlah_operasi < 1:
        raise ValueError("Jumlah operasi minimal 1")

    log("[1/4] Menyiapkan data simulasi ...")
    data_uji = [DataUji(n, jumlah_operasi, seed) for n in ukuran]
    log("[2/4] Mengukur waktu insert, search, delete ...")
    waktu, bentuk = ukur_waktu(data_uji, ulang, log)
    log("[3/4] Mengukur antrean dan pembatalan (perbandingan fitur) ...")
    fitur = ukur_fitur(data_uji, ulang, log)
    log("[4/4] Mengukur penggunaan memori ...")
    memori = ukur_memori(data_uji, log)
    return {
        "lingkungan": info_lingkungan(),
        "ukuran": ukuran,
        "ulang": ulang,
        "jumlah_operasi": data_uji[0].k,
        "seed": seed,
        "waktu": waktu,
        "bentuk": bentuk,
        "fitur": fitur,
        "memori": memori,
    }


def eksponen(hasil_waktu, ukuran):
    n1, n2 = ukuran[0], ukuran[-1]
    if n2 / n1 < 10:
        return None
    t1 = max(hasil_waktu[n1], 1e-9)
    t2 = max(hasil_waktu[n2], 1e-9)
    return math.log(t2 / t1) / math.log(n2 / n1)


def kelas_eksponen(k):
    if k < 0.6:
        return "A"
    if k < 1.5:
        return "B"
    return "C"


def nilai_kesesuaian(hasil):
    baris = []
    ukuran = hasil["ukuran"]
    for kode, _ in OPERASI:
        for st in STRUKTUR:
            teori, kelas_teori = TEORI[kode][st]
            data = hasil["waktu"][kode][st]
            k = eksponen(data, ukuran)
            if k is None:
                status, kelas_ukur = "n/a (rentang ukuran < 10x)", None
            else:
                kelas_ukur = kelas_eksponen(k)
                status = "SEJALAN" if kelas_ukur == kelas_teori else "BEDA"
                if data[ukuran[0]] < 20e-6:
                    status += " (waktu sangat kecil, rentan derau)"
            baris.append({"operasi": kode, "struktur": st, "teori": teori, "kelas_teori": kelas_teori,
                          "eksponen": k, "kelas_ukur": kelas_ukur, "status": status})
    return baris


def _fmt_n(n):
    return f"{n:,}".replace(",", ".")


def _fmt_detik(t):
    return f"{t:.6f}"


def _fmt_byte(b):
    if b >= 1024 * 1024:
        return f"{b / (1024 * 1024):.2f} MB"
    return f"{b / 1024:.1f} KB"


def _banding(waktu, waktu_awal):
    if waktu <= 0 and waktu_awal <= 0:
        return "setara"
    rasio = waktu / max(waktu_awal, 1e-12)
    if rasio >= 1.05:
        return f"{rasio:.1f}x lebih lambat"
    if rasio <= 0.95:
        return f"{1 / max(rasio, 1e-12):.1f}x lebih cepat"
    return "setara"


def _tabel(kolom, baris, kanan=()):
    lebar = [max(len(str(x)) for x in [kolom[i]] + [b[i] for b in baris]) for i in range(len(kolom))]

    def rapikan(isi):
        bagian = []
        for i, x in enumerate(isi):
            bagian.append(str(x).rjust(lebar[i]) if i in kanan else str(x).ljust(lebar[i]))
        return " | ".join(bagian)

    print(rapikan(kolom))
    print("-+-".join("-" * w for w in lebar))
    for b in baris:
        print(rapikan(b))


def _judul(teks):
    print("\n" + "=" * 78)
    print(" " + teks)
    print("=" * 78)


def cetak_laporan(hasil):
    ukuran = hasil["ukuran"]
    k = hasil["jumlah_operasi"]
    env = hasil["lingkungan"]

    _judul("HASIL BENCHMARK - BAB V: ANALISIS KOMPLEKSITAS DAN KINERJA")
    print(f"Tanggal    : {env['tanggal']}")
    print(f"Python     : {env['python']}")
    print(f"Sistem     : {env['sistem']}")
    print(f"Prosesor   : {env['prosesor']} ({env['jumlah_cpu']} CPU logis)")
    print(f"Data uji   : data simulasi dummy_data.py (seed {hasil['seed']}), ukuran "
          + ", ".join(_fmt_n(n) for n in ukuran) + " record")
    print(f"Metode     : time.perf_counter(), median dari maksimal {hasil['ulang']} pengulangan, "
          f"garbage collector dimatikan")
    print(f"Operasi    : INSERT = total n data; SEARCH dan DELETE = total {k} operasi per pengukuran")
    print("Satuan     : detik")

    _judul("5.1 ANALISIS BIG-O (teori, sesuai implementasi di structures.py)")
    _tabel(("Struktur Data", "Operasi", "Best Case", "Average Case", "Worst Case", "Keterangan/asumsi"),
           TABEL_BIG_O)

    _judul("5.3 PENGUKURAN WAKTU EKSEKUSI")
    for kode, judul in OPERASI:
        print(f"\n[{judul.format(k=k)}]")
        kolom = ["Struktur Data"] + [f"{_fmt_n(n)} data" for n in ukuran] + ["Eksponen"]
        baris = []
        for st in STRUKTUR:
            data = hasil["waktu"][kode][st]
            e = eksponen(data, ukuran)
            baris.append([st] + [_fmt_detik(data[n]) for n in ukuran] + ["-" if e is None else f"{e:.2f}"])
        _tabel(kolom, baris, kanan=range(1, len(kolom)))

    print("\nCara membaca: Eksponen = kemiringan log-log waktu terhadap n (ukuran terkecil ke terbesar).")
    print("  ~0 = konstan/logaritmik, ~1 = linear (n log n sekitar 1,15), ~2 = kuadratik.")

    _judul("KESESUAIAN HASIL UKUR DENGAN ANALISIS BIG-O")
    penilaian = nilai_kesesuaian(hasil)
    nama_operasi = {kode: judul.split(":")[0] for kode, judul in OPERASI}
    baris = []
    for p in penilaian:
        e = "-" if p["eksponen"] is None else f"{p['eksponen']:.2f}"
        ukur_kelas = "-" if p["kelas_ukur"] is None else NAMA_KELAS[p["kelas_ukur"]]
        baris.append([nama_operasi[p["operasi"]], p["struktur"], p["teori"], e, ukur_kelas, p["status"]])
    _tabel(("Operasi", "Struktur Data", "Teori", "Eksponen", "Terukur", "Status"), baris, kanan=(3,))
    beda = [p for p in penilaian if p["status"].startswith("BEDA")]
    if beda:
        print(f"\n{len(beda)} baris BEDA dari teori. Kemungkinan penyebab: waktu terlalu kecil sehingga dominan")
        print("derau pengukuran, efek cache CPU saat data membesar, overhead interpreter Python, atau")
        print("resize (array/hash) yang menambah biaya pada ukuran tertentu. Ulangi dengan --ulang lebih besar.")
    else:
        print("\nSemua hasil pengukuran sejalan dengan analisis Big-O.")

    print("\n[BENTUK BST: dampak urutan insert pada tinggi pohon]")
    baris = []
    for n in ukuran:
        for st in ("BST (urut)", "BST (acak)", "BST (seimbang)"):
            info = hasil["bentuk"][n][st]
            if info["miring"]:
                label = "miring (skewed)"
            elif info["seimbang"]:
                label = "seimbang"
            else:
                label = ("tidak sempurna, tinggi tetap rendah" if info["tinggi"] <= 3 * info["tinggi_minimum"]
                         else "tidak seimbang")
            baris.append([_fmt_n(n), st, info["tinggi"], info["tinggi_minimum"], label])
    _tabel(("n", "Variasi BST", "Tinggi", "Tinggi minimum", "Bentuk"), baris, kanan=(0, 2, 3))

    _judul("5.2 PERBANDINGAN STRUKTUR DATA PADA FITUR TERPILIH")
    _cetak_perbandingan_pencarian(hasil)
    _cetak_perbandingan_fitur(hasil, "antrean",
                              f"FITUR 3 - Antrean penerima: melayani {k} penerima terdepan (waktu total, detik)",
                              "Queue (berbasis node)",
                              "Queue mengambil dari depan tanpa menggeser data (O(1)); ArrayList harus menggeser\n"
                              "seluruh elemen setiap delete_at(0) (O(n)).")
    _cetak_perbandingan_fitur(hasil, "undo",
                              f"FITUR 4 - Pembatalan distribusi terakhir: {k} kali undo (waktu total, detik)",
                              "Stack (pop)",
                              "Stack pop O(1). LinkedList single-linked harus menelusuri sampai node sebelum tail\n"
                              "(O(n)). ArrayList delete_at(terakhir) juga O(1), tetapi tidak membawa aturan LIFO.")

    _judul("5.4 PENGGUNAAN MEMORI (hanya struktur; objek Penerima tidak dihitung)")
    kolom = ["Struktur Data"] + [f"{_fmt_n(n)} data" for n in ukuran] + [f"byte/elemen @{_fmt_n(ukuran[-1])}"]
    baris = []
    for nama, data in hasil["memori"].items():
        baris.append([nama] + [_fmt_byte(data[n]) for n in ukuran] + [f"{data[ukuran[-1]] / ukuran[-1]:.0f}"])
    _tabel(kolom, baris, kanan=range(1, len(kolom)))
    print("\nTrade-off: ArrayList paling hemat per elemen (hanya satu referensi, tetapi kapasitas digandakan)")
    print("sehingga ada slot kosong. LinkedList/Stack/Queue/BST membayar satu objek node per data (lebih boros).")
    print("HashTable membayar node rantai ditambah tabel bucket (kapasitas selalu > jumlah data / 0,75).")


def _cetak_perbandingan_pencarian(hasil):
    ukuran = hasil["ukuran"]
    k = hasil["jumlah_operasi"]
    data = hasil["waktu"]["search_ada"]
    terbesar = ukuran[-1]
    kolom = ["Struktur Data"] + [f"{_fmt_n(n)} data" for n in ukuran] + [f"Dibanding pilihan awal @{_fmt_n(terbesar)}"]

    def blok(judul, awal, pilihan):
        print(f"\n[{judul}]")
        baris = []
        for st in pilihan:
            tanda = " (pilihan awal)" if st == awal else ""
            banding = "-" if st == awal else _banding(data[st][terbesar], data[awal][terbesar])
            baris.append([st + tanda] + [_fmt_detik(data[st][n]) for n in ukuran] + [banding])
        _tabel(kolom, baris, kanan=range(1, len(kolom) - 1))

    blok(f"FITUR 1 - Cari penerima berdasarkan ID: waktu total {k} pencarian (detik)", "BST (urut)",
         ("BST (urut)", "BST (seimbang)", "HashTable", "ArrayList", "LinkedList"))
    print("Catatan: ID penerima dimasukkan berurutan (P001, P002, ...) sehingga BST pilihan awal miring dan")
    print("pencariannya O(n). Hash Table atau BST yang seimbang jauh lebih cepat untuk kebutuhan yang sama.")
    blok(f"FITUR 2 - Cari bantuan berdasarkan ID: waktu total {k} pencarian (detik)", "HashTable",
         ("HashTable", "BST (acak)", "ArrayList", "LinkedList"))
    print("Catatan: aplikasi hanya menyimpan sedikit jenis bantuan, jadi selisihnya kecil pada data nyata;")
    print("angka di atas menunjukkan perilaku jika jenis bantuannya ribuan. Hash Table tetap konstan.")


def _cetak_perbandingan_fitur(hasil, kunci, judul, awal, catatan):
    ukuran = hasil["ukuran"]
    terbesar = ukuran[-1]
    data = hasil["fitur"][kunci]
    kolom = ["Struktur Data"] + [f"{_fmt_n(n)} data" for n in ukuran] + [f"Dibanding pilihan awal @{_fmt_n(terbesar)}"]
    print(f"\n[{judul}]")
    baris = []
    for nama, hasil_n in data.items():
        tanda = " (pilihan awal)" if nama == awal else ""
        banding = "-" if nama == awal else _banding(hasil_n[terbesar], data[awal][terbesar])
        baris.append([nama + tanda] + [_fmt_detik(hasil_n[n]) for n in ukuran] + [banding])
    _tabel(kolom, baris, kanan=range(1, len(kolom) - 1))
    print("Catatan: " + catatan)


def simpan_csv(hasil, path=FILE_CSV):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["bagian", "operasi", "struktur", "ukuran_data", "nilai", "satuan"])
        for kode, _ in OPERASI:
            for st in STRUKTUR:
                for n in hasil["ukuran"]:
                    w.writerow(["waktu", kode, st, n, f"{hasil['waktu'][kode][st][n]:.9f}", "detik"])
        for kunci in ("antrean", "undo"):
            for nama, data in hasil["fitur"][kunci].items():
                for n in hasil["ukuran"]:
                    w.writerow(["fitur", kunci, nama, n, f"{data[n]:.9f}", "detik"])
        for nama, data in hasil["memori"].items():
            for n in hasil["ukuran"]:
                w.writerow(["memori", "ukuran_struktur", nama, n, data[n], "byte"])
        for n in hasil["ukuran"]:
            for st, info in hasil["bentuk"][n].items():
                w.writerow(["bentuk_bst", "tinggi", st, n, info["tinggi"], "tingkat"])
    return path


WARNA = {"ArrayList": "#4A6FA5", "LinkedList": "#C2571A", "BST (urut)": "#B3261E", "BST (acak)": "#0F6E56",
         "BST (seimbang)": "#6B8E23", "HashTable": "#7B4EA3",
         "Queue (berbasis node)": "#0F6E56", "ArrayList (delete_at(0))": "#4A6FA5",
         "Stack (pop)": "#0F6E56", "LinkedList (delete_last)": "#C2571A",
         "ArrayList (delete_at(terakhir))": "#4A6FA5"}
PENANDA = {"ArrayList": "o", "LinkedList": "s", "BST (urut)": "^", "BST (acak)": "D", "BST (seimbang)": "v",
           "HashTable": "P"}


def _gaya_sumbu(sumbu, ukuran, judul):
    from matplotlib.ticker import NullFormatter
    sumbu.set_xscale("log")
    sumbu.set_yscale("log")
    sumbu.set_xticks(list(ukuran))
    sumbu.set_xticklabels([_fmt_n(n) for n in ukuran])
    sumbu.xaxis.set_minor_formatter(NullFormatter())
    sumbu.set_title(judul, fontsize=10)
    sumbu.set_xlabel("Jumlah data (n)")
    sumbu.set_ylabel("Waktu (detik)")
    sumbu.grid(True, which="both", alpha=0.3)


def buat_grafik(hasil):
    try:
        from matplotlib.figure import Figure
    except ImportError:
        return None

    ukuran = hasil["ukuran"]
    k = hasil["jumlah_operasi"]
    hasil_path = []

    fig = Figure(figsize=(12, 9))
    sumbu = fig.subplots(2, 2)
    for ax, (kode, judul) in zip(sumbu.flat, OPERASI):
        for st in STRUKTUR:
            y = [max(hasil["waktu"][kode][st][n], 1e-9) for n in ukuran]
            ax.plot(ukuran, y, marker=PENANDA[st], color=WARNA[st], label=st, linewidth=1.8, markersize=6)
        _gaya_sumbu(ax, ukuran, judul.format(k=k))
    pegangan, label = sumbu.flat[0].get_legend_handles_labels()
    fig.legend(pegangan, label, loc="lower center", ncol=6, frameon=False)
    fig.suptitle("Perbandingan waktu eksekusi struktur data (skala log-log)", fontsize=13)
    fig.tight_layout(rect=[0, 0.05, 1, 0.96])
    hasil_path.append(visualisasi.simpan_gambar(fig, "grafik_waktu_eksekusi.png"))

    fig = Figure(figsize=(12, 4.8))
    sumbu = fig.subplots(1, 2)
    paket = (("antrean", f"Antrean: melayani {k} penerima terdepan"),
             ("undo", f"Pembatalan terakhir: {k} kali undo"))
    for ax, (kunci, judul) in zip(sumbu, paket):
        for nama, data in hasil["fitur"][kunci].items():
            ax.plot(ukuran, [max(data[n], 1e-9) for n in ukuran], marker="o", color=WARNA[nama], label=nama,
                    linewidth=1.8)
        _gaya_sumbu(ax, ukuran, judul)
        ax.legend(fontsize=8, frameon=False)
    fig.suptitle("Perbandingan struktur data pada fitur aplikasi (skala log-log)", fontsize=13)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    hasil_path.append(visualisasi.simpan_gambar(fig, "grafik_perbandingan_fitur.png"))

    fig = Figure(figsize=(10, 4.8))
    ax = fig.subplots(1, 1)
    nama_struktur = list(hasil["memori"].keys())
    lebar = 0.8 / len(ukuran)
    warna_n = ("#9FB8D8", "#4A6FA5", "#1E3A66", "#0B1D3A")
    for j, n in enumerate(ukuran):
        posisi = [i + (j - (len(ukuran) - 1) / 2) * lebar for i in range(len(nama_struktur))]
        nilai = [hasil["memori"][nama][n] / n for nama in nama_struktur]
        ax.bar(posisi, nilai, width=lebar, label=f"{_fmt_n(n)} data", color=warna_n[j % len(warna_n)])
    ax.set_xticks(range(len(nama_struktur)))
    ax.set_xticklabels(nama_struktur)
    ax.set_ylabel("Memori struktur per elemen (byte)")
    ax.set_title("Penggunaan memori per elemen (objek Penerima tidak dihitung)", fontsize=11)
    ax.legend(frameon=False)
    ax.grid(True, axis="y", alpha=0.3)
    fig.tight_layout()
    hasil_path.append(visualisasi.simpan_gambar(fig, "grafik_memori.png"))
    return hasil_path


def _baca_ukuran(teks):
    try:
        return tuple(int(x) for x in teks.replace(" ", "").split(",") if x)
    except ValueError:
        raise argparse.ArgumentTypeError("Format --ukuran harus angka dipisah koma, contoh: 100,1000,10000")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Benchmark struktur data (BAB V laporan UAS Struktur Data).")
    parser.add_argument("--ukuran", type=_baca_ukuran, default=None,
                        help="ukuran data dipisah koma (default 100,1000,10000)")
    parser.add_argument("--ulang", type=int, default=None, help=f"jumlah pengulangan (default {ULANG_DEFAULT})")
    parser.add_argument("--operasi", type=int, default=JUMLAH_OPERASI_DEFAULT,
                        help=f"jumlah operasi search/delete per pengukuran (default {JUMLAH_OPERASI_DEFAULT})")
    parser.add_argument("--cepat", action="store_true", help="uji singkat: ukuran 100 dan 1.000, 3 pengulangan")
    parser.add_argument("--tanpa-grafik", action="store_true", help="jangan membuat gambar PNG")
    parser.add_argument("--csv", default=FILE_CSV, help="lokasi berkas CSV hasil")
    args = parser.parse_args(argv)

    ukuran = args.ukuran or ((100, 1000) if args.cepat else UKURAN_DEFAULT)
    ulang = args.ulang or (3 if args.cepat else ULANG_DEFAULT)
    if max(ukuran) > 20000:
        print("Peringatan: BST (urut) bersifat O(n^2) pada data berurutan, ukuran > 20.000 akan sangat lama.")

    print("Benchmark struktur data - harap tunggu, jangan menjalankan program berat lain agar hasil akurat.\n")
    mulai = time.perf_counter()
    try:
        hasil = jalankan_benchmark(ukuran, ulang, args.operasi)
    except ValueError as e:
        print(f"Pengaturan tidak valid: {e}")
        return 2
    print(f"\nPengukuran selesai dalam {time.perf_counter() - mulai:.1f} detik.")

    cetak_laporan(hasil)

    print("\n" + "=" * 78)
    print(" BERKAS HASIL")
    print("=" * 78)
    print(f"CSV    : {simpan_csv(hasil, args.csv)}")
    if args.tanpa_grafik:
        print("Grafik : dilewati (--tanpa-grafik)")
    else:
        path = buat_grafik(hasil)
        if path is None:
            print("Grafik : matplotlib belum terpasang. Pasang dengan:  pip install matplotlib")
        else:
            for p in path:
                print(f"Grafik : {p}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

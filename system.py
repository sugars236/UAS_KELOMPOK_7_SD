"""
File: system.py
Deskripsi: Otak utama aplikasi. Menyatukan entitas, struktur data, dan interaksi pengguna.

RINGKASAN PERUBAHAN (versi perbaikan) - tanda [BARU] / [DIUBAH] ada di tiap bagian
  1. Distribusi : [DIUBAH] penerima baru keluar dari antrean SETELAH distribusi berhasil.
                  Sebelumnya input salah (ID bantuan salah, stok kurang, jumlah huruf)
                  membuat penerima hilang dari antrean. Jumlah <= 0 kini ditolak.
  2. Undo       : [DIUBAH] Stack hanya berisi objek Distribusi (jumlah ada di dalamnya).
                  Riwayat dihapus lewat LinkedList.delete() berdasarkan ID.
  3. Hash Table : [DIUBAH] tabel bantuan memakai kapasitas awal 5 dengan resize otomatis.
  4. Kelola Bantuan (menu 11): [BARU] tambah jenis, restock, ubah, hapus. Memakai Array dan
                  Hash Table (insert, search, delete) pada fitur nyata.
  5. Demonstrasi (menu 12): [BARU] struktur linear, BST + 3 traversal + bentuk pohon,
                  Hash Table (fungsi hash, collision, load factor, resizing),
                  Graph (adjacency list, BFS/DFS, 4 variasi graph).
  6. Dihapus    : cari_penerima() lama (tidak dipakai, sudah digantikan cari_penerima_bst).
  7. Benchmark (menu 13): [BARU] menjalankan benchmark.py dari aplikasi (BAB V laporan).
                  Mode Cepat hanya menampilkan tabel; mode Lengkap menyimpan CSV dan grafik.
"""

from structures import ArrayList, LinkedList, Stack, Queue, BST, HashTable, Graph
from models import Distribusi, Penerima, Posko, Relawan, Bantuan   # [DIUBAH] + Bantuan (Kelola Bantuan)
from dummy_data import generate_dummy_penerima, generate_dummy_bantuan, generate_dummy_posko, generate_dummy_relawan   # [DIUBAH] + generate_dummy_relawan
import datetime

class SistemBencana:
    def __init__(self):
        # 1. Inisialisasi semua struktur data
        self.list_penerima = ArrayList()
        self.list_bantuan = ArrayList()
        
        self.antrean_penerima = Queue()
        self.riwayat_distribusi = LinkedList()
        self.stack_undo = Stack()
        
        self.bst_penerima = BST()
        self.hash_bantuan = HashTable()   # [DIUBAH] kapasitas awal 5, resize otomatis saat load factor > 0,75
        self.graph_posko = Graph(berarah=False, berbobot=True)   # [DIUBAH] jenis graph dinyatakan eksplisit
        self.list_posko = ArrayList()      # [BARU] data master posko (untuk Kelola Posko)
        self.list_relawan = ArrayList()    # [BARU] data master relawan (untuk Kelola Relawan)
        
        self.id_distribusi_counter = 1

        # 2. Muat data dummy secara otomatis
        self.load_data_awal()

    def load_data_awal(self):
        print("[SISTEM] Memuat data simulasi...")
        
        # Load Penerima
        for p in generate_dummy_penerima(100):
            self.list_penerima.insert(p)                  # Masuk Array (Data Master)
            self.bst_penerima.insert(p.id_penerima, p)    # Masuk BST (Untuk pencarian)
            self.antrean_penerima.enqueue(p)              # Masuk Antrean (Queue)
            
        # Load Bantuan
        for b in generate_dummy_bantuan():
            self.list_bantuan.insert(b)                   # Masuk Array
            self.hash_bantuan.insert(b.id_bantuan, b)     # Masuk Hash Table (Pencarian cepat)
            
        # Load Posko ke Graph
        posko_data = generate_dummy_posko()
        for posko in posko_data:
            self.graph_posko.add_vertex(posko.nama_posko)
            self.list_posko.insert(posko)                  # [BARU] simpan juga ke Array
            
        # Buat jalur antar posko (Edge)
        self.graph_posko.add_edge("Posko Utama Terpadu", "Posko Darurat Utara", 12)      # [DIUBAH] + bobot (km)
        self.graph_posko.add_edge("Posko Utama Terpadu", "Posko Darurat Selatan", 8)     # [DIUBAH] + bobot (km)
        self.graph_posko.add_edge("Posko Darurat Utara", "Posko Medis Timur", 15)        # [DIUBAH] + bobot (km)
        # [BARU] jalur ke posko tambahan
        self.graph_posko.add_edge("Posko Darurat Utara", "Posko Logistik Barat", 10)
        self.graph_posko.add_edge("Posko Darurat Utara", "Posko Pengungsian Tengah", 7)
        self.graph_posko.add_edge("Posko Darurat Selatan", "Posko Pengungsian Tengah", 9)
        self.graph_posko.add_edge("Posko Medis Timur", "Posko Dapur Umum", 6)
        self.graph_posko.add_edge("Posko Logistik Barat", "Posko Dapur Umum", 14)

        # [BARU] Load Relawan
        for r in generate_dummy_relawan(posko_data, 15):
            self.list_relawan.insert(r)
        
        # [DIUBAH] jumlah diambil dari data sebenarnya, bukan angka tetap
        print(f"[SISTEM] {len(self.list_penerima)} Data Penerima, {len(self.list_bantuan)} Bantuan, "
              f"{len(self.list_posko)} Posko, {len(self.list_relawan)} Relawan, dan Peta Posko berhasil dimuat!\n")

    # ==========================================
    # FITUR-FITUR APLIKASI
    # ==========================================
    def lihat_antrean(self):
        if self.antrean_penerima.is_empty():
            print("\n>> Tidak ada antrean saat ini.")
        else:
            penerima_depan = self.antrean_penerima.front()
            print(f"\n>> Antrean terdepan saat ini: {penerima_depan.nama} ({penerima_depan.id_penerima})")
            print(f">> Jumlah penerima dalam antrean: {len(self.antrean_penerima)}")   # [BARU]

    def proses_distribusi(self):
        if self.antrean_penerima.is_empty():
            print("\n>> Antrean kosong. Tidak ada penerima yang menunggu.")
            return

        # [DIUBAH] Hanya MELIHAT penerima terdepan (front). Penerima baru dikeluarkan dari
        # antrean (dequeue) setelah distribusi BERHASIL, sehingga input yang salah tidak
        # membuat penerima hilang dari antrean (sebelumnya dequeue dilakukan di awal).
        penerima = self.antrean_penerima.front()
        print(f"\n--- PROSES PENYALURAN BANTUAN ---")
        print(f"Penerima : {penerima.nama} ({penerima.id_penerima}) - {penerima.lokasi}")
        print("Daftar Bantuan Tersedia:")

        for b in self.list_bantuan.get_all():
            print(b)

        id_bantuan = input("Masukkan ID Bantuan yang diberikan (Contoh: B01): ").strip().upper()

        # Cari bantuan menggunakan Hash Table (O(1))
        bantuan = self.hash_bantuan.search(id_bantuan)
        if bantuan is None:
            print("\n>> GAGAL! ID Bantuan tidak ditemukan. Penerima tetap berada di antrean.")
            return

        # [DIUBAH] validasi jumlah: harus bilangan bulat dan lebih dari 0
        try:
            jml_diambil = int(input(f"Jumlah {bantuan.satuan} yang diberikan: ").strip())
        except ValueError:
            print("\n>> GAGAL! Jumlah harus berupa angka bulat. Penerima tetap berada di antrean.")
            return
        if jml_diambil <= 0:
            print("\n>> GAGAL! Jumlah harus lebih dari 0. Penerima tetap berada di antrean.")
            return

        # Kurangi stok
        if not bantuan.kurangi_stok(jml_diambil):
            print("\n>> GAGAL! Stok bantuan tidak mencukupi. Penerima tetap berada di antrean.")
            return

        tgl_sekarang = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
        id_dist = f"DST-{self.id_distribusi_counter:03d}"
        self.id_distribusi_counter += 1

        # Buat objek Distribusi ([DIUBAH] jumlah menjadi atribut Distribusi)
        distribusi_baru = Distribusi(id_dist, penerima.id_penerima, bantuan.id_bantuan, tgl_sekarang,
                                     jumlah=jml_diambil)

        # Simpan ke Riwayat (Linked List) dan Stack (Undo)
        self.riwayat_distribusi.insert_last(distribusi_baru)
        self.stack_undo.push(distribusi_baru)   # [DIUBAH] hanya objek Distribusi, jumlah sudah ada di dalamnya

        # [DIUBAH] Baru sekarang penerima keluar dari antrean (Dequeue)
        self.antrean_penerima.dequeue()

        print(f"\n>> BERHASIL! Bantuan disalurkan kepada {penerima.nama}.")

    def batalkan_distribusi(self):
        if self.stack_undo.is_empty():
            print("\n>> Tidak ada riwayat distribusi yang bisa dibatalkan.")
            return

        # Ambil distribusi terakhir dari Stack (Pop)
        distribusi_batal = self.stack_undo.pop()
        jml_dikembalikan = distribusi_batal.jumlah   # [DIUBAH] jumlah dibaca dari objek Distribusi

        # [DIUBAH] Hapus dari Linked List berdasarkan ID (sebelumnya delete_last)
        self.riwayat_distribusi.delete(distribusi_batal.id_distribusi, "id_distribusi")

        # Kembalikan stok bantuan
        bantuan = self.hash_bantuan.search(distribusi_batal.id_bantuan)
        if bantuan:
            bantuan.tambah_stok(jml_dikembalikan)

        # Ubah status
        distribusi_batal.batalkan()

        nama_bantuan = bantuan.jenis if bantuan else distribusi_batal.id_bantuan
        print(f"\n>> UNDO BERHASIL! Distribusi {distribusi_batal.id_distribusi} dibatalkan "
              f"(status: {distribusi_batal.status}).")
        print(f">> {jml_dikembalikan} stok dikembalikan ke {nama_bantuan}.")
        print(f">> Penerima {distribusi_batal.id_penerima} tidak otomatis kembali ke antrean. "
              f"Gunakan Kelola Penerima > Masukkan Penerima ke Antrean bila perlu.")   # [BARU]

    def lihat_riwayat(self):
        print("\n--- RIWAYAT DISTRIBUSI (LINKED LIST) ---")
        riwayat = self.riwayat_distribusi.traverse()
        if not riwayat:
            print("Belum ada riwayat distribusi.")
        else:
            for r in riwayat:
                print(r)

    def lihat_jaringan_posko(self):
        """[DIUBAH] Menu Jaringan Posko: penelusuran BFS/DFS (teks) dan gambar (matplotlib)"""
        while True:
            print("\n--- JARINGAN POSKO (GRAPH) ---")
            print("1. Penelusuran BFS (teks)")
            print("2. Penelusuran DFS (teks)")
            print("3. Gambar Jaringan Posko (matplotlib)")
            print("4. Gambar Penelusuran BFS")
            print("5. Gambar Penelusuran DFS")
            print("6. Gambar Perbandingan BFS dan DFS")
            print("0. Kembali")
            pilihan = input("Pilih (0-6): ")

            if pilihan == '1':
                self._penelusuran_teks("bfs")
            elif pilihan == '2':
                self._penelusuran_teks("dfs")
            elif pilihan == '3':
                self._gambar_graf("jaringan")
            elif pilihan == '4':
                self._gambar_graf("bfs")
            elif pilihan == '5':
                self._gambar_graf("dfs")
            elif pilihan == '6':
                self._gambar_graf("banding")
            elif pilihan == '0':
                return
            else:
                print("\nPilihan tidak valid. Silakan coba lagi.")

    def _penelusuran_teks(self, mode):
        posko = self._pilih_posko_awal()
        if posko is None:
            return
        if mode == "bfs":
            jalur = self.graph_posko.bfs(posko.nama_posko)
        else:
            jalur = self.graph_posko.dfs(posko.nama_posko)
        print(f"\n--- PENELUSURAN {mode.upper()} DARI {posko.id_posko} ---")
        print(" -> ".join(jalur))

    def _pilih_posko_awal(self):
        """Menanyakan posko awal penelusuran (Enter = posko pertama). Mengembalikan objek Posko"""
        semua = self.list_posko.get_all()
        if not semua:
            print("\n>> GAGAL! Belum ada posko.")
            return None
        id_awal = input(f"ID posko awal (Enter = {semua[0].id_posko}): ").strip().upper() or semua[0].id_posko
        posko = self.list_posko.search(id_awal, "id_posko")
        if posko is None:
            print(f"\n>> GAGAL! Posko {id_awal} tidak ditemukan.")
        return posko

    def _gambar_graf(self, mode):
        import visualisasi
        if not visualisasi.matplotlib_tersedia():
            print("\n>> Fitur gambar memerlukan matplotlib. Pasang dengan: pip install matplotlib")
            return
        awal = None
        if mode != "jaringan":
            awal = self._pilih_posko_awal()
            if awal is None:
                return
        gambar, pesan = visualisasi.buat_gambar_graf(self, mode, awal.nama_posko if awal else None)
        nama_file = visualisasi.nama_file_graf(mode, awal.id_posko if awal else None)
        self._simpan_dan_tampilkan(gambar, pesan, nama_file)

    def _simpan_dan_tampilkan(self, gambar, pesan, nama_file):
        import visualisasi
        if gambar is None:
            print(f"\n>> GAGAL! {pesan}")
            return
        path = visualisasi.simpan_gambar(gambar, nama_file)
        print(f"\n>> BERHASIL! Gambar disimpan di: {path}")
        if self._ya_tidak("Tampilkan jendela gambar sekarang? (y/n): "):
            visualisasi.tampilkan_gambar(gambar)
        else:
            visualisasi.tutup_gambar(gambar)

    # ==========================================
    # [BARU] PEMBANTU INPUT & TAMPILAN
    # ==========================================
    def _baca_teks(self, prompt, boleh_kosong=False):
        """Membaca teks. Diulang sampai tidak kosong (kecuali boleh_kosong, hasilnya None)"""
        while True:
            nilai = input(prompt).strip()
            if nilai != "":
                return nilai
            if boleh_kosong:
                return None
            print(">> Input tidak boleh kosong.")

    def _baca_angka(self, prompt, minimum=None, boleh_kosong=False, desimal=False):
        """Membaca angka (bulat atau desimal). Diulang sampai valid"""
        while True:
            teks = input(prompt).strip()
            if teks == "" and boleh_kosong:
                return None
            try:
                nilai = float(teks) if desimal else int(teks)
            except ValueError:
                print(">> Masukkan angka desimal." if desimal else ">> Masukkan angka bulat.")
                continue
            if minimum is not None and nilai < minimum:
                print(f">> Angka tidak boleh kurang dari {minimum}.")
                continue
            if desimal and nilai == int(nilai):
                nilai = int(nilai)
            return nilai

    def _ya_tidak(self, prompt):
        while True:
            jawab = input(prompt).strip().lower()
            if jawab in ("y", "ya"):
                return True
            if jawab in ("n", "t", "tidak"):
                return False
            print(">> Jawab dengan y atau n.")

    def _id_berikutnya(self, daftar, atribut, awalan, lebar):
        """Membuat ID otomatis berikutnya, contoh P101 atau PSK-08"""
        terbesar = 0
        for item in daftar:
            kode = getattr(item, atribut)
            if kode.startswith(awalan) and kode[len(awalan):].isdigit():
                terbesar = max(terbesar, int(kode[len(awalan):]))
        return f"{awalan}{str(terbesar + 1).zfill(lebar)}"

    def _tampil_daftar(self, daftar, judul, pemformat=str):
        """Menampilkan daftar bernomor; jika panjang, ditanyakan dulu"""
        print(f"\n--- {judul} (total {len(daftar)}) ---")
        if not daftar:
            print("(kosong)")
            return
        batas = len(daftar)
        if batas > 20 and not self._ya_tidak(f"Ada {batas} data. Tampilkan semua? (y/n, n = 20 pertama): "):
            batas = 20
        for i in range(batas):
            print(f"{i + 1}. {pemformat(daftar[i])}")
        if batas < len(daftar):
            print(f"... ({len(daftar) - batas} data lainnya tidak ditampilkan)")

    def _ada_di_antrean(self, id_penerima):
        for p in self.antrean_penerima.items:
            if p.id_penerima == id_penerima:
                return True
        return False

    def _keluarkan_dari_antrean(self, id_penerima):
        """Mengeluarkan satu penerima dari tengah antrean dengan operasi Queue biasa
        (dequeue semua, lalu enqueue lagi yang tersisa) sehingga urutan FIFO tetap terjaga"""
        sisa = []
        while not self.antrean_penerima.is_empty():
            p = self.antrean_penerima.dequeue()
            if p.id_penerima != id_penerima:
                sisa.append(p)
        for p in sisa:
            self.antrean_penerima.enqueue(p)

    def _punya_riwayat_penerima(self, id_penerima):
        for d in self.riwayat_distribusi.traverse():
            if d.id_penerima == id_penerima:
                return True
        return False

    def _pilih_posko(self, prompt):
        id_posko = input(prompt).strip().upper()
        posko = self.list_posko.search(id_posko, "id_posko")
        if posko is None:
            print(f"\n>> GAGAL! Posko {id_posko} tidak ditemukan.")
        return posko

    def _format_relawan(self, relawan):
        posko = self.list_posko.search(relawan.id_posko, "id_posko")
        nama_posko = posko.nama_posko if posko else "-"
        return f"{relawan} ({nama_posko})"

    # ==========================================
    # [BARU] KELOLA PENERIMA (Array + BST + Queue)
    # ==========================================
    def kelola_penerima(self):
        while True:
            print("\n--- KELOLA PENERIMA ---")
            print("1. Tambah Penerima Baru")
            print("2. Lihat Semua Penerima")
            print("3. Ubah Data Penerima")
            print("4. Hapus Penerima")
            print("5. Masukkan Penerima ke Antrean")
            print("0. Kembali")
            pilihan = input("Pilih (0-5): ")

            if pilihan == '1':
                self.tambah_penerima()
            elif pilihan == '2':
                self._tampil_daftar(self.list_penerima.get_all(), "DAFTAR PENERIMA")
            elif pilihan == '3':
                self.ubah_penerima()
            elif pilihan == '4':
                self.hapus_penerima()
            elif pilihan == '5':
                self.masukkan_ke_antrean()
            elif pilihan == '0':
                return
            else:
                print("\nPilihan tidak valid. Silakan coba lagi.")

    def tambah_penerima(self):
        id_default = self._id_berikutnya(self.list_penerima.get_all(), "id_penerima", "P", 3)
        id_p = input(f"\nID penerima (Enter = {id_default}): ").strip().upper() or id_default
        if self.bst_penerima.search(id_p):
            print(f"\n>> GAGAL! ID {id_p} sudah digunakan.")
            return
        nama = self._baca_teks("Nama penerima: ")
        jml = self._baca_angka("Jumlah anggota keluarga: ", minimum=1)
        lokasi = self._baca_teks("Lokasi: ")

        penerima = Penerima(id_p, nama, jml, lokasi)
        self.list_penerima.insert(penerima)            # Array (data master)
        self.bst_penerima.insert(id_p, penerima)       # BST (pencarian)
        self.antrean_penerima.enqueue(penerima)        # Queue (masuk antrean paling belakang)
        print(f"\n>> BERHASIL! {nama} ({id_p}) ditambahkan dan masuk antrean paling belakang.")

    def ubah_penerima(self):
        id_p = input("\nID penerima yang diubah: ").strip().upper()
        penerima = self.list_penerima.search(id_p, "id_penerima")
        if penerima is None:
            print(f"\n>> GAGAL! Penerima {id_p} tidak ditemukan.")
            return
        print(f"Data saat ini: {penerima}")
        print("(Kosongkan input untuk tidak mengubah)")
        nama = self._baca_teks("Nama baru: ", boleh_kosong=True)
        jml = self._baca_angka("Jumlah keluarga baru: ", minimum=1, boleh_kosong=True)
        lokasi = self._baca_teks("Lokasi baru: ", boleh_kosong=True)
        if nama is None and jml is None and lokasi is None:
            print("\n>> Tidak ada perubahan.")
            return
        # Objek yang sama dipakai Array, BST, dan Queue, jadi cukup diubah sekali
        if nama is not None:
            penerima.nama = nama
        if jml is not None:
            penerima.jml_keluarga = jml
        if lokasi is not None:
            penerima.lokasi = lokasi
        print(f"\n>> BERHASIL! Data diperbarui: {penerima}")

    def hapus_penerima(self):
        id_p = input("\nID penerima yang dihapus: ").strip().upper()
        penerima = self.list_penerima.search(id_p, "id_penerima")
        if penerima is None:
            print(f"\n>> GAGAL! Penerima {id_p} tidak ditemukan.")
            return
        if self._punya_riwayat_penerima(id_p):
            print(f"\n>> GAGAL! {penerima.nama} sudah memiliki riwayat distribusi, tidak dapat dihapus.")
            return
        keterangan = ""
        if self._ada_di_antrean(id_p):
            self._keluarkan_dari_antrean(id_p)
            keterangan = " dan dikeluarkan dari antrean"
        self.bst_penerima.delete(id_p)
        self.list_penerima.delete(id_p, "id_penerima")
        print(f"\n>> BERHASIL! Penerima {penerima.nama} ({id_p}) dihapus{keterangan}.")

    def masukkan_ke_antrean(self):
        id_p = input("\nID penerima yang dimasukkan ke antrean: ").strip().upper()
        penerima = self.list_penerima.search(id_p, "id_penerima")
        if penerima is None:
            print(f"\n>> GAGAL! Penerima {id_p} tidak ditemukan.")
        elif self._ada_di_antrean(id_p):
            print(f"\n>> GAGAL! {penerima.nama} sudah ada dalam antrean.")
        else:
            self.antrean_penerima.enqueue(penerima)
            print(f"\n>> BERHASIL! {penerima.nama} ({id_p}) masuk antrean paling belakang.")

    # ==========================================
    # [BARU] KELOLA POSKO (Array + Graph berbobot)
    # ==========================================
    def kelola_posko(self):
        while True:
            print("\n--- KELOLA POSKO ---")
            print("1. Tambah Posko Baru")
            print("2. Lihat Semua Posko & Jalurnya")
            print("3. Ubah Data Posko")
            print("4. Hapus Posko")
            print("5. Tambah / Ubah Jalur Antarposko (bobot = jarak km)")
            print("6. Hapus Jalur Antarposko")
            print("0. Kembali")
            pilihan = input("Pilih (0-6): ")

            if pilihan == '1':
                self.tambah_posko()
            elif pilihan == '2':
                self.lihat_posko()
            elif pilihan == '3':
                self.ubah_posko()
            elif pilihan == '4':
                self.hapus_posko()
            elif pilihan == '5':
                self.atur_jalur_posko()
            elif pilihan == '6':
                self.hapus_jalur_posko()
            elif pilihan == '0':
                return
            else:
                print("\nPilihan tidak valid. Silakan coba lagi.")

    def tambah_posko(self):
        id_default = self._id_berikutnya(self.list_posko.get_all(), "id_posko", "PSK-", 2)
        id_posko = input(f"\nID posko (Enter = {id_default}): ").strip().upper() or id_default
        if self.list_posko.search(id_posko, "id_posko"):
            print(f"\n>> GAGAL! ID {id_posko} sudah digunakan.")
            return
        nama = self._baca_teks("Nama posko: ")
        if nama in self.graph_posko.adj_list:
            print(f"\n>> GAGAL! Nama posko '{nama}' sudah digunakan.")
            return
        lokasi = self._baca_teks("Lokasi: ")
        posko = Posko(id_posko, nama, lokasi)
        self.list_posko.insert(posko)
        self.graph_posko.add_vertex(nama)
        print(f"\n>> BERHASIL! Posko {nama} ({id_posko}) ditambahkan. Hubungkan dengan posko lain lewat menu 5.")

    def lihat_posko(self):
        semua = self.list_posko.get_all()
        print(f"\n--- DAFTAR POSKO & JALUR (total {len(semua)}) ---")
        if not semua:
            print("(kosong)")
            return
        for posko in semua:
            print(posko)
            tetangga = self.graph_posko.adj_list.get(posko.nama_posko, [])
            if not tetangga:
                print("     (belum ada jalur)")
            for nama_t in tetangga:
                bobot = self.graph_posko.get_bobot(posko.nama_posko, nama_t)
                print(f"     -> {nama_t} ({bobot} km)")

    def ubah_posko(self):
        id_posko = input("\nID posko yang diubah: ").strip().upper()
        posko = self.list_posko.search(id_posko, "id_posko")
        if posko is None:
            print(f"\n>> GAGAL! Posko {id_posko} tidak ditemukan.")
            return
        print(f"Data saat ini: {posko}")
        print("(Kosongkan input untuk tidak mengubah)")
        nama = self._baca_teks("Nama baru: ", boleh_kosong=True)
        lokasi = self._baca_teks("Lokasi baru: ", boleh_kosong=True)
        if nama is None and lokasi is None:
            print("\n>> Tidak ada perubahan.")
            return
        if nama is not None and nama != posko.nama_posko:
            if nama in self.graph_posko.adj_list:
                print(f"\n>> GAGAL! Nama posko '{nama}' sudah digunakan.")
                return
            self.graph_posko.rename_vertex(posko.nama_posko, nama)   # jalur dan bobot ikut terbawa
            posko.nama_posko = nama
        if lokasi is not None:
            posko.lokasi = lokasi
        print(f"\n>> BERHASIL! Data diperbarui: {posko}")

    def hapus_posko(self):
        id_posko = input("\nID posko yang dihapus: ").strip().upper()
        posko = self.list_posko.search(id_posko, "id_posko")
        if posko is None:
            print(f"\n>> GAGAL! Posko {id_posko} tidak ditemukan.")
            return
        jumlah_relawan = 0
        for r in self.list_relawan.get_all():
            if r.id_posko == id_posko:
                jumlah_relawan += 1
        if jumlah_relawan > 0:
            print(f"\n>> GAGAL! {posko.nama_posko} masih memiliki {jumlah_relawan} relawan. "
                  f"Pindahkan atau hapus relawan tersebut terlebih dahulu.")
            return
        jumlah_jalur = len(self.graph_posko.adj_list.get(posko.nama_posko, []))
        self.graph_posko.remove_vertex(posko.nama_posko)
        self.list_posko.delete(id_posko, "id_posko")
        keterangan = f" ({jumlah_jalur} jalur ikut dihapus)" if jumlah_jalur > 0 else ""
        print(f"\n>> BERHASIL! Posko {posko.nama_posko} ({id_posko}) dihapus{keterangan}.")

    def atur_jalur_posko(self):
        a = self._pilih_posko("\nID posko pertama: ")
        if a is None:
            return
        b = self._pilih_posko("ID posko kedua: ")
        if b is None:
            return
        if a.id_posko == b.id_posko:
            print("\n>> GAGAL! Posko tidak dapat dihubungkan dengan dirinya sendiri.")
            return
        bobot = self._baca_angka("Bobot jalur / jarak (km): ", minimum=0.01, desimal=True)
        if self.graph_posko.has_edge(a.nama_posko, b.nama_posko):
            lama = self.graph_posko.get_bobot(a.nama_posko, b.nama_posko)
            if not self._ya_tidak(f"Jalur sudah ada (bobot {lama} km). Ubah menjadi {bobot} km? (y/n): "):
                print("\n>> Dibatalkan.")
                return
            self.graph_posko.add_edge(a.nama_posko, b.nama_posko, bobot)
            print(f"\n>> BERHASIL! Bobot jalur {a.id_posko} - {b.id_posko} diubah menjadi {bobot} km.")
        else:
            self.graph_posko.add_edge(a.nama_posko, b.nama_posko, bobot)
            print(f"\n>> BERHASIL! Jalur {a.id_posko} - {b.id_posko} ({bobot} km) ditambahkan.")

    def hapus_jalur_posko(self):
        a = self._pilih_posko("\nID posko pertama: ")
        if a is None:
            return
        b = self._pilih_posko("ID posko kedua: ")
        if b is None:
            return
        if self.graph_posko.remove_edge(a.nama_posko, b.nama_posko):
            print(f"\n>> BERHASIL! Jalur {a.id_posko} - {b.id_posko} dihapus.")
        else:
            print(f"\n>> GAGAL! Tidak ada jalur antara {a.id_posko} dan {b.id_posko}.")

    # ==========================================
    # [BARU] KELOLA RELAWAN (Array)
    # ==========================================
    def kelola_relawan(self):
        while True:
            print("\n--- KELOLA RELAWAN ---")
            print("1. Tambah Relawan Baru")
            print("2. Lihat Semua Relawan")
            print("3. Ubah Data Relawan")
            print("4. Hapus Relawan")
            print("0. Kembali")
            pilihan = input("Pilih (0-4): ")

            if pilihan == '1':
                self.tambah_relawan()
            elif pilihan == '2':
                self._tampil_daftar(self.list_relawan.get_all(), "DAFTAR RELAWAN", self._format_relawan)
            elif pilihan == '3':
                self.ubah_relawan()
            elif pilihan == '4':
                self.hapus_relawan()
            elif pilihan == '0':
                return
            else:
                print("\nPilihan tidak valid. Silakan coba lagi.")

    def tambah_relawan(self):
        if not self.list_posko.get_all():
            print("\n>> GAGAL! Belum ada posko. Tambahkan posko terlebih dahulu.")
            return
        id_default = self._id_berikutnya(self.list_relawan.get_all(), "id_relawan", "R", 3)
        id_r = input(f"\nID relawan (Enter = {id_default}): ").strip().upper() or id_default
        if self.list_relawan.search(id_r, "id_relawan"):
            print(f"\n>> GAGAL! ID {id_r} sudah digunakan.")
            return
        nama = self._baca_teks("Nama relawan: ")
        print("Posko yang tersedia: " + ", ".join(p.id_posko for p in self.list_posko.get_all()))
        posko = self._pilih_posko("ID posko tugas: ")
        if posko is None:
            return
        self.list_relawan.insert(Relawan(id_r, nama, posko.id_posko))
        print(f"\n>> BERHASIL! Relawan {nama} ({id_r}) ditugaskan di {posko.nama_posko}.")

    def ubah_relawan(self):
        id_r = input("\nID relawan yang diubah: ").strip().upper()
        relawan = self.list_relawan.search(id_r, "id_relawan")
        if relawan is None:
            print(f"\n>> GAGAL! Relawan {id_r} tidak ditemukan.")
            return
        print(f"Data saat ini: {self._format_relawan(relawan)}")
        print("(Kosongkan input untuk tidak mengubah)")
        nama = self._baca_teks("Nama baru: ", boleh_kosong=True)
        id_posko_baru = self._baca_teks("ID posko baru: ", boleh_kosong=True)
        if nama is None and id_posko_baru is None:
            print("\n>> Tidak ada perubahan.")
            return
        if id_posko_baru is not None:
            posko = self.list_posko.search(id_posko_baru.upper(), "id_posko")
            if posko is None:
                print(f"\n>> GAGAL! Posko {id_posko_baru.upper()} tidak ditemukan.")
                return
            relawan.id_posko = posko.id_posko
        if nama is not None:
            relawan.nama = nama
        print(f"\n>> BERHASIL! Data diperbarui: {self._format_relawan(relawan)}")

    def hapus_relawan(self):
        id_r = input("\nID relawan yang dihapus: ").strip().upper()
        relawan = self.list_relawan.search(id_r, "id_relawan")
        if relawan is None:
            print(f"\n>> GAGAL! Relawan {id_r} tidak ditemukan.")
            return
        self.list_relawan.delete(id_r, "id_relawan")
        print(f"\n>> BERHASIL! Relawan {relawan.nama} ({id_r}) dihapus.")

    # ==========================================
    # [BARU] PENCARIAN DATA (BST, Hash Table, Array)
    # ==========================================
    def pencarian_data(self):
        while True:
            print("\n--- PENCARIAN DATA ---")
            print("1. Cari Penerima (BST)")
            print("2. Cari Bantuan (Hash Table)")
            print("3. Cari Relawan (Array)")
            print("4. Cari Posko (Array)")
            print("0. Kembali")
            pilihan = input("Pilih (0-4): ")

            if pilihan == '1':
                self.cari_penerima_bst()
            elif pilihan == '2':
                self.cari_bantuan_hash()
            elif pilihan == '3':
                self.cari_relawan()
            elif pilihan == '4':
                self.cari_posko()
            elif pilihan == '0':
                return
            else:
                print("\nPilihan tidak valid. Silakan coba lagi.")

    def cari_penerima_bst(self):
        id_cari = input("\nMasukkan ID Penerima (Contoh: P005): ").strip().upper()
        hasil = self.bst_penerima.search(id_cari)     # BST
        if hasil:
            print("\n>> Data Ditemukan:")
            print(hasil.data)
        else:
            print("\n>> Data tidak ditemukan.")
        if self.bst_penerima.root is None or not id_cari:
            return
        import visualisasi
        if not visualisasi.matplotlib_tersedia():
            print(">> (Gambar pohon BST memerlukan matplotlib: pip install matplotlib)")
            return
        if self._ya_tidak("Gambarkan pohon BST beserta jalur pencarian? (y/n): "):
            gambar, pesan = visualisasi.buat_gambar_bst(self.bst_penerima, id_cari)
            self._simpan_dan_tampilkan(gambar, pesan, visualisasi.nama_file_bst(id_cari))

    def cari_bantuan_hash(self):
        id_cari = input("\nMasukkan ID Bantuan (Contoh: B01): ").strip().upper()
        hasil = self.hash_bantuan.search(id_cari)     # Hash Table
        if hasil:
            print("\n>> Data Ditemukan:")
            print(hasil)
            # [BARU] tunjukkan letak data di Hash Table
            print(f"   (Hash Table: bucket indeks {self.hash_bantuan.index_of(id_cari)} dari "
                  f"{self.hash_bantuan.size}, load factor {self.hash_bantuan.load_factor():.2f})")
        else:
            print("\n>> Data tidak ditemukan.")

    def cari_relawan(self):
        id_cari = input("\nMasukkan ID Relawan (Contoh: R001): ").strip().upper()
        hasil = self.list_relawan.search(id_cari, "id_relawan")
        if hasil:
            print("\n>> Data Ditemukan:")
            print(self._format_relawan(hasil))
        else:
            print("\n>> Data tidak ditemukan.")

    def cari_posko(self):
        id_cari = input("\nMasukkan ID Posko (Contoh: PSK-01): ").strip().upper()
        hasil = self.list_posko.search(id_cari, "id_posko")
        if hasil:
            print("\n>> Data Ditemukan:")
            print(hasil)
            for nama_t in self.graph_posko.adj_list.get(hasil.nama_posko, []):
                print(f"     -> {nama_t} ({self.graph_posko.get_bobot(hasil.nama_posko, nama_t)} km)")
        else:
            print("\n>> Data tidak ditemukan.")

    # ==========================================
    # [BARU] KELOLA BANTUAN (Array + Hash Table)
    # ==========================================
    def kelola_bantuan(self):
        while True:
            print("\n--- KELOLA BANTUAN ---")
            print("1. Tambah Jenis Bantuan Baru")
            print("2. Lihat Semua Bantuan")
            print("3. Tambah Stok (Restock)")
            print("4. Ubah Data Bantuan")
            print("5. Hapus Jenis Bantuan")
            print("0. Kembali")
            pilihan = input("Pilih (0-5): ")

            if pilihan == '1':
                self.tambah_bantuan()
            elif pilihan == '2':
                self._tampil_daftar(self.list_bantuan.get_all(), "DAFTAR BANTUAN")
            elif pilihan == '3':
                self.tambah_stok_bantuan()
            elif pilihan == '4':
                self.ubah_bantuan()
            elif pilihan == '5':
                self.hapus_bantuan()
            elif pilihan == '0':
                return
            else:
                print("\nPilihan tidak valid. Silakan coba lagi.")

    def _punya_riwayat_bantuan(self, id_bantuan):
        for d in self.riwayat_distribusi.traverse():
            if d.id_bantuan == id_bantuan:
                return True
        return False

    def tambah_bantuan(self):
        id_default = self._id_berikutnya(self.list_bantuan.get_all(), "id_bantuan", "B", 2)
        id_b = input(f"\nID bantuan (Enter = {id_default}): ").strip().upper() or id_default
        if self.hash_bantuan.search(id_b):
            print(f"\n>> GAGAL! ID {id_b} sudah digunakan.")
            return
        jenis = self._baca_teks("Jenis bantuan: ")
        stok = self._baca_angka("Stok awal: ", minimum=0)
        satuan = self._baca_teks("Satuan (contoh: Paket): ")

        bantuan = Bantuan(id_b, jenis, stok, satuan)
        self.list_bantuan.insert(bantuan)                    # Array (data master)
        kapasitas_lama = self.hash_bantuan.size
        self.hash_bantuan.insert(id_b, bantuan)              # Hash Table (pencarian cepat)
        print(f"\n>> BERHASIL! Bantuan {jenis} ({id_b}) ditambahkan.")
        if self.hash_bantuan.size != kapasitas_lama:
            print(f">> Hash Table di-resize: kapasitas {kapasitas_lama} -> {self.hash_bantuan.size} "
                  f"(load factor sekarang {self.hash_bantuan.load_factor():.2f}).")

    def tambah_stok_bantuan(self):
        id_b = input("\nID bantuan yang ditambah stoknya: ").strip().upper()
        bantuan = self.hash_bantuan.search(id_b)             # Hash Table
        if bantuan is None:
            print(f"\n>> GAGAL! Bantuan {id_b} tidak ditemukan.")
            return
        print(f"Data saat ini: {bantuan}")
        jml = self._baca_angka("Jumlah stok yang ditambahkan: ", minimum=1)
        bantuan.tambah_stok(jml)
        print(f"\n>> BERHASIL! Stok {bantuan.jenis} sekarang {bantuan.jumlah} {bantuan.satuan}.")

    def ubah_bantuan(self):
        id_b = input("\nID bantuan yang diubah: ").strip().upper()
        bantuan = self.hash_bantuan.search(id_b)             # Hash Table
        if bantuan is None:
            print(f"\n>> GAGAL! Bantuan {id_b} tidak ditemukan.")
            return
        print(f"Data saat ini: {bantuan}")
        print("(Kosongkan input untuk tidak mengubah)")
        jenis = self._baca_teks("Jenis baru: ", boleh_kosong=True)
        satuan = self._baca_teks("Satuan baru: ", boleh_kosong=True)
        if jenis is None and satuan is None:
            print("\n>> Tidak ada perubahan.")
            return
        # Objek yang sama dipakai Array dan Hash Table, jadi cukup diubah sekali
        if jenis is not None:
            bantuan.jenis = jenis
        if satuan is not None:
            bantuan.satuan = satuan
        print(f"\n>> BERHASIL! Data diperbarui: {bantuan}")

    def hapus_bantuan(self):
        id_b = input("\nID bantuan yang dihapus: ").strip().upper()
        bantuan = self.hash_bantuan.search(id_b)             # Hash Table
        if bantuan is None:
            print(f"\n>> GAGAL! Bantuan {id_b} tidak ditemukan.")
            return
        if self._punya_riwayat_bantuan(id_b):
            print(f"\n>> GAGAL! {bantuan.jenis} sudah tercatat pada riwayat distribusi, tidak dapat dihapus.")
            return
        self.hash_bantuan.delete(id_b)                       # Hash Table (delete)
        self.list_bantuan.delete(id_b, "id_bantuan")         # Array (delete)
        print(f"\n>> BERHASIL! Bantuan {bantuan.jenis} ({id_b}) dihapus.")

    # ==========================================
    # [BARU] DEMONSTRASI STRUKTUR DATA
    # Urutan sesuai ketentuan demo: linear -> BST -> Hash Table -> Graph
    # ==========================================
    def menu_demonstrasi(self):
        while True:
            print("\n--- DEMONSTRASI STRUKTUR DATA ---")
            print("1. Struktur Linear (Array, Linked List, Stack, Queue)")
            print("2. BST (insert, search, delete, 3 traversal, bentuk pohon)")
            print("3. Hash Table (fungsi hash, collision, load factor, resizing)")
            print("4. Graph (adjacency list, BFS/DFS, variasi graph)")
            print("0. Kembali")
            pilihan = input("Pilih (0-4): ")

            if pilihan == '1':
                self.demo_linear()
            elif pilihan == '2':
                self.demo_bst()
            elif pilihan == '3':
                self.demo_hash()
            elif pilihan == '4':
                self.demo_graph()
            elif pilihan == '0':
                return
            else:
                print("\nPilihan tidak valid. Silakan coba lagi.")

    def _judul_demo(self, judul):
        print("\n" + "=" * 62)
        print(f" {judul}")
        print("=" * 62)

    def demo_linear(self):
        self._judul_demo("DEMONSTRASI STRUKTUR DATA LINEAR")

        # --- Array dinamis ---
        print("\n[1] ARRAY DINAMIS (ArrayList): kapasitas awal 4, digandakan saat penuh")
        arr = ArrayList()
        for i in range(1, 10):
            lama = arr.kapasitas
            arr.insert(f"Data-{i}")
            catatan = f"RESIZE {lama} -> {arr.kapasitas}" if arr.kapasitas != lama else "tanpa resize"
            print(f"    insert Data-{i}: jumlah={len(arr)}, kapasitas={arr.kapasitas} ({catatan})")
        print(f"    get(2)           -> {arr.get(2)}")
        print(f"    set(2, 'Data-X') -> {arr.set(2, 'Data-X')}, get(2) sekarang = {arr.get(2)}")
        arr.delete_at(0)
        print(f"    delete_at(0)     -> elemen setelahnya bergeser, get(0) = {arr.get(0)}, jumlah={len(arr)}")

        # --- Linked list ---
        print("\n[2] LINKED LIST: insert, search, delete, traversal")
        ll = LinkedList()
        for kode in ("DST-A", "DST-B", "DST-C"):
            ll.insert_last(kode)
        ll.insert_first("DST-0")
        print("    insert_last A, B, C lalu insert_first 0")
        print("    traversal        : " + " -> ".join(ll.traverse()))
        print(f"    search('DST-B')  -> {ll.search('DST-B')} | search('DST-Z') -> {ll.search('DST-Z')}")
        hasil = ll.delete("DST-B")
        print(f"    delete('DST-B')  -> {hasil} (node tengah) | traversal: " + " -> ".join(ll.traverse()))
        hasil = ll.delete_last()
        print(f"    delete_last()    -> {hasil} | traversal: " + " -> ".join(ll.traverse()))

        # --- Stack ---
        print("\n[3] STACK (LIFO): riwayat pembatalan distribusi")
        st = Stack()
        for kode in ("Distribusi-1", "Distribusi-2", "Distribusi-3"):
            st.push(kode)
            print(f"    push {kode}")
        print(f"    peek -> {st.peek()}")
        st.display()
        urutan = []
        while not st.is_empty():
            urutan.append(st.pop())
        print("    urutan pop: " + ", ".join(urutan) + "   (terakhir masuk, pertama keluar = LIFO)")

        # --- Queue ---
        print("\n[4] QUEUE (FIFO): antrean penerima bantuan")
        qu = Queue()
        for nama in ("Penerima-1", "Penerima-2", "Penerima-3"):
            qu.enqueue(nama)
            print(f"    enqueue {nama}")
        print(f"    front -> {qu.front()}")
        qu.display()
        urutan = []
        while not qu.is_empty():
            urutan.append(qu.dequeue())
        print("    urutan dequeue: " + ", ".join(urutan) + "   (pertama masuk, pertama keluar = FIFO)")

        # --- kondisi nyata ---
        print("\n[5] KONDISI NYATA APLIKASI SAAT INI")
        print(f"    Array penerima       : {len(self.list_penerima)} data (kapasitas {self.list_penerima.kapasitas})")
        depan = self.antrean_penerima.front()
        print(f"    Queue antrean        : {len(self.antrean_penerima)} penerima, terdepan = "
              f"{depan.id_penerima if depan else '-'}")
        print(f"    Linked List riwayat  : {len(self.riwayat_distribusi)} catatan distribusi")
        print(f"    Stack undo           : {len(self.stack_undo)} distribusi dapat dibatalkan")

    def _urutan_sisip_seimbang(self, kunci_terurut):
        """Urutan insert yang menghasilkan BST seimbang: ambil elemen tengah dulu (memakai Queue)"""
        hasil = []
        if not kunci_terurut:
            return hasil
        antrean = Queue()
        antrean.enqueue((0, len(kunci_terurut) - 1))
        while not antrean.is_empty():
            kiri, kanan = antrean.dequeue()
            if kiri > kanan:
                continue
            tengah = (kiri + kanan) // 2
            hasil.append(kunci_terurut[tengah])
            antrean.enqueue((kiri, tengah - 1))
            antrean.enqueue((tengah + 1, kanan))
        return hasil

    def demo_bst(self):
        import visualisasi   # hanya memakai fungsi penghitung jalur pencarian (tanpa matplotlib)
        self._judul_demo("DEMONSTRASI BST (BINARY SEARCH TREE)")

        print("\n[1] DATA UJI KECIL: 7 data, urutan insert P050, P030, P070, P020, P040, P060, P080")
        bst = BST()
        for kunci in ("P050", "P030", "P070", "P020", "P040", "P060", "P080"):
            bst.insert(kunci, kunci)
        print("    Bentuk pohon (diputar 90 derajat: akar di kiri, anak kanan di atas):")
        for baris in bst.bentuk_teks().split("\n"):
            print("        " + baris)
        print("    Preorder  (Root-Left-Right): " + " ".join(bst.preorder()))
        print("    Inorder   (Left-Root-Right): " + " ".join(bst.inorder()) + "   <- selalu terurut")
        print("    Postorder (Left-Right-Root): " + " ".join(bst.postorder()))
        print("    " + bst.analisis_bentuk()["keterangan"])
        print(f"    search('P060') -> {'ditemukan' if bst.search('P060') else 'tidak ada'}")
        bst.delete("P030")
        print("    delete('P030') (node dengan 2 anak, diganti penerus inorder) -> inorder: "
              + " ".join(bst.inorder()))

        print("\n[2] BST DATA PENERIMA NYATA (kunci = ID Penerima)")
        urut = self.bst_penerima.inorder()
        if not urut:
            print("    (belum ada data penerima)")
            return
        info = self.bst_penerima.analisis_bentuk()
        print("    " + info["keterangan"])
        print("    Gambaran bentuk (hanya 4 tingkat pertama):")
        for baris in self.bst_penerima.bentuk_teks(maks_tingkat=3).split("\n"):
            print("        " + baris)
        kunci_cari = urut[-1]
        jalur, _ = visualisasi.jalur_pencarian(self.bst_penerima, kunci_cari)
        langkah_skewed = len(jalur)
        print(f"    Mencari {kunci_cari}: {langkah_skewed} langkah perbandingan.")

        print("\n[3] PEMBANDING: data yang SAMA, tetapi urutan insert diatur agar pohon seimbang")
        seimbang = BST()
        for kunci in self._urutan_sisip_seimbang(urut):
            seimbang.insert(kunci, kunci)
        info2 = seimbang.analisis_bentuk()
        print("    " + info2["keterangan"])
        jalur2, _ = visualisasi.jalur_pencarian(seimbang, kunci_cari)
        print(f"    Mencari {kunci_cari}: {len(jalur2)} langkah perbandingan.")
        print(f"\n    Dampak bentuk pohon: {langkah_skewed} langkah (miring) vs {len(jalur2)} langkah (seimbang)")
        print("    untuk data yang sama. ID yang dimasukkan berurutan (P001, P002, ...) membuat BST miring,")
        print("    sehingga pencarian menjadi O(n), bukan O(log n).")

    def _jelaskan_hash(self, kunci, m):
        """Menampilkan langkah perhitungan indeks hash (sama dengan HashTable._hash)"""
        h = 0
        for ch in kunci:
            h_baru = (h * 31 + ord(ch)) % m
            print(f"        '{ch}' (ASCII {ord(ch)}): ({h} x 31 + {ord(ch)}) mod {m} = {h_baru}")
            h = h_baru
        return h

    def demo_hash(self):
        self._judul_demo("DEMONSTRASI HASH TABLE (SEPARATE CHAINING)")
        data_bantuan = generate_dummy_bantuan(10)

        print("\n[1] FUNGSI HASH dan cara menghitung indeks")
        print("    h = 0; untuk tiap karakter kunci: h = (h x 31 + kode ASCII) mod m; indeks = h akhir")
        print("    Contoh: kunci 'B01' pada tabel berkapasitas m = 5")
        indeks = self._jelaskan_hash("B01", 5)
        cocok = HashTable(size=5).index_of("B01") == indeks
        print(f"    Indeks = {indeks} (sama dengan HashTable.index_of: {cocok})")

        print("\n[2] COLLISION: tabel kecil m = 5, resize sengaja ditunda agar collision terlihat")
        tabel = HashTable(size=5, max_load=10)
        for b in data_bantuan[:7]:
            tabel.insert(b.id_bantuan, b)
            print(f"    insert {b.id_bantuan} -> indeks {tabel.index_of(b.id_bantuan)} | "
                  f"n={tabel.count}, m={tabel.size}, load factor={tabel.load_factor():.2f}")
        tabel.display()
        for indeks, kunci in tabel.collisions():
            print(f"    COLLISION di indeks {indeks}: {', '.join(kunci)} -> disambung dalam satu rantai (chaining)")
        ketemu = tabel.search("B06")
        print(f"    search('B06') tetap ditemukan lewat rantai: {ketemu}")

        print("\n[3] LOAD FACTOR dan RESIZING: tabel baru m = 5, batas load factor 0,75")
        tabel = HashTable(size=5, max_load=0.75)
        for b in data_bantuan:
            resize_sebelum = len(tabel.resize_history)
            tabel.insert(b.id_bantuan, b)
            baris = (f"    insert {b.id_bantuan}: n={tabel.count}, m={tabel.size}, "
                     f"load factor={tabel.load_factor():.2f}")
            if len(tabel.resize_history) > resize_sebelum:
                m_lama, m_baru, n, lf = tabel.resize_history[-1]
                baris += f"   <- RESIZE: load factor {lf:.2f} > 0,75, kapasitas {m_lama} -> {m_baru}, semua data di-hash ulang"
            print(baris)
        tabel.display()

        print("\n[4] TABEL BANTUAN YANG DIPAKAI APLIKASI (data nyata)")
        self.hash_bantuan.display()
        stat = self.hash_bantuan.statistik()
        print(f"    Collision: {stat['jumlah_collision']} | resize sejak program berjalan: {stat['jumlah_resize']}x")
        for m_lama, m_baru, n, lf in self.hash_bantuan.resize_history:
            print(f"    Riwayat resize: kapasitas {m_lama} -> {m_baru} saat n={n} (load factor {lf:.2f})")

    def _graph_contoh(self, berarah, berbobot):
        g = Graph(berarah=berarah, berbobot=berbobot)
        for v in ("A", "B", "C", "D"):
            g.add_vertex(v)
        g.add_edge("A", "B", 4)
        g.add_edge("A", "C", 2)
        g.add_edge("B", "D", 5)
        g.add_edge("C", "D", 1)
        return g

    def demo_graph(self):
        self._judul_demo("DEMONSTRASI GRAPH (ADJACENCY LIST, BFS, DFS)")

        print("\n[1] GRAPH UTAMA: jaringan posko")
        print(f"    Jenis  : {self.graph_posko.jenis()}")
        print("    Alasan : jalan antarposko dapat dilalui dua arah (tidak berarah); bobot = jarak dalam km (berbobot).")
        self.graph_posko.display()
        semua = self.list_posko.get_all()
        if semua:
            awal = semua[0]
            print(f"    BFS dari {awal.id_posko}: " + " -> ".join(self.graph_posko.bfs(awal.nama_posko)))
            print(f"    DFS dari {awal.id_posko}: " + " -> ".join(self.graph_posko.dfs(awal.nama_posko)))
        else:
            print("    (belum ada posko)")

        print("\n[2] EMPAT VARIASI GRAPH (contoh 4 simpul: sisi A-B=4, A-C=2, B-D=5, C-D=1)")
        for berarah, berbobot in ((False, True), (False, False), (True, True), (True, False)):
            g = self._graph_contoh(berarah, berbobot)
            print()
            g.display()
            print(f"    BFS dari A: {' -> '.join(g.bfs('A'))} | DFS dari A: {' -> '.join(g.dfs('A'))}")
            print(f"    BFS dari D: {' -> '.join(g.bfs('D'))} | DFS dari D: {' -> '.join(g.dfs('D'))}")

        print("\n[3] PERBEDAAN REPRESENTASI DAN OPERASI")
        print("    - Tidak berarah: satu sisi disimpan DUA kali di adjacency list (A->B dan B->A).")
        print("      Berarah     : satu sisi disimpan SEKALI (hanya A->B), sehingga dari D tidak ada jalan keluar.")
        print("    - Berbobot     : tiap sisi punya bobot (disimpan di dictionary bobot).")
        print("      Tidak berbobot: hanya ada atau tidaknya sisi; bobot tidak disimpan.")
        print("    - BFS/DFS tetap sama; yang berubah hanya simpul mana yang dapat dijangkau (arah sisi).")

    # ==========================================
    # [BARU] ANALISIS KINERJA (BENCHMARK) - menu 13
    # ==========================================
    def menu_benchmark(self):
        while True:
            print("\n--- ANALISIS KINERJA (BENCHMARK) ---")
            print("1. Cepat   (100 dan 1.000 data, hanya tampil di layar, beberapa detik)")
            print("2. Lengkap (100, 1.000, 10.000 data, simpan CSV dan grafik untuk laporan)")
            print("0. Kembali")
            pilihan = input("Pilih (0-2): ")

            if pilihan == '1':
                self.jalankan_benchmark((100, 1000), 3, simpan=False)
            elif pilihan == '2':
                self.jalankan_benchmark((100, 1000, 10000), 5, simpan=True)
            elif pilihan == '0':
                return
            else:
                print("\nPilihan tidak valid. Silakan coba lagi.")

    def jalankan_benchmark(self, ukuran, ulang, simpan):
        """Menjalankan benchmark.py. simpan=True: juga menulis hasil_benchmark.csv dan grafik PNG."""
        try:
            import benchmark   # diimpor saat dibutuhkan agar aplikasi tetap jalan tanpa file ini
        except ImportError:
            print("\n>> GAGAL! File benchmark.py tidak ditemukan di folder project.")
            return

        print("\nBenchmark berjalan, harap tunggu dan jangan membuka program berat lain ...\n")
        try:
            hasil = benchmark.jalankan_benchmark(ukuran, ulang)
        except KeyboardInterrupt:
            print("\n>> Benchmark dibatalkan.")
            return
        except (ValueError, AssertionError) as e:
            print(f"\n>> GAGAL menjalankan benchmark: {e}")
            return

        benchmark.cetak_laporan(hasil)
        if not simpan:
            print("\n>> Mode cepat: hasil tidak disimpan. Pilih mode Lengkap untuk membuat CSV dan grafik.")
            return
        print(f"\n>> CSV    : {benchmark.simpan_csv(hasil)}")
        gambar = benchmark.buat_grafik(hasil)
        if gambar is None:
            print(">> Grafik : matplotlib belum terpasang. Pasang dengan:  pip install matplotlib")
        else:
            for path in gambar:
                print(f">> Grafik : {path}")

    # ==========================================
    # MENU CLI
    # ==========================================
    def jalankan_menu(self):
        while True:
            print("\n" + "="*45)
            print(" SISTEM PENANGGULANGAN BENCANA (KELOMPOK 7) ")
            print("="*45)
            print("1. Panggil Antrean & Salurkan Bantuan (Queue, Hash)")
            print("2. Batalkan Distribusi Terakhir (Stack Undo)")
            print("3. Lihat Riwayat Distribusi (Linked List)")
            print("4. Pencarian Data (BST, Hash Table, Array)")        # [DIUBAH]
            print("5. Lihat Sisa Stok Bantuan (Array/Hash)")
            print("6. Jaringan Posko (Graph BFS/DFS & Gambar)")        # [DIUBAH]
            print("7. Lihat Antrean Terdepan")
            print("8. Kelola Penerima (Array, BST, Queue)")        # [BARU]
            print("9. Kelola Posko (Array, Graph Berbobot)")        # [BARU]
            print("10. Kelola Relawan (Array)")                     # [BARU]
            print("11. Kelola Bantuan (Array, Hash Table)")                       # [BARU]
            print("12. Demonstrasi Struktur Data (Linear, BST, Hash, Graph)")     # [BARU]
            print("13. Analisis Kinerja (Benchmark, Bab V)")                       # [BARU]
            print("0. Keluar")
            print("="*45)
            
            pilihan = input("Pilih menu (0-13): ")   # [DIUBAH] 0-10 -> 0-13
            
            if pilihan == '1':
                self.proses_distribusi()
            elif pilihan == '2':
                self.batalkan_distribusi()
            elif pilihan == '3':
                self.lihat_riwayat()
            elif pilihan == '4':
                self.pencarian_data()   # [DIUBAH] (sebelumnya: self.cari_penerima())
            elif pilihan == '5':
                print("\n--- SISA STOK BANTUAN ---")
                for b in self.list_bantuan.get_all():
                    print(b)
            elif pilihan == '6':
                self.lihat_jaringan_posko()
            elif pilihan == '7':
                self.lihat_antrean()
            elif pilihan == '8':      # [BARU]
                self.kelola_penerima()
            elif pilihan == '9':      # [BARU]
                self.kelola_posko()
            elif pilihan == '10':     # [BARU]
                self.kelola_relawan()
            elif pilihan == '11':     # [BARU]
                self.kelola_bantuan()
            elif pilihan == '12':     # [BARU]
                self.menu_demonstrasi()
            elif pilihan == '13':     # [BARU]
                self.menu_benchmark()
            elif pilihan == '0':
                print("\nTerima kasih telah menggunakan sistem ini. Tetap semangat!\n")
                break
            else:
                print("\nPilihan tidak valid. Silakan coba lagi.")
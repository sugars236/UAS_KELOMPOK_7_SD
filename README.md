# Sistem Manajemen Penanggulangan Bencana dan Distribusi Bantuan

Proyek UAS **Struktur Data (PIF251315)**, Kelompok 7, berbasis Python OOP dan Command Line Interface (CLI).

| | |
|---|---|
| **Mata kuliah** | Struktur Data (PIF251315), 3 SKS, Semester 3 |
| **Program studi** | Teknik Informatika, Fakultas Sains dan Teknologi |
| **Universitas** | UIN Sultan Syarif Kasim Riau |
| **Tahun akademik** | 2025/2026 |
| **Bentuk ujian** | Project-Based Learning (PjBL), kelompok |
| **Kasus** | Kelompok 7: Sistem Manajemen Penanggulangan Bencana dan Distribusi Bantuan |

## Anggota Kelompok

| No. | Nama | NIM | Peran |
|---|---|---|---|
| 1 | **[Dendi Setiawan]** | **[12550112293]** | Ketua kelompok |
| 2 | **[Sunnatul 'Aini Nurul Fitri]** | **[12550122330]** | Anggota |

Repository GitHub: **[(https://github.com/sugars236/UAS_KELOMPOK_7_SD)]**

Pembagian tugas dan persentase kontribusi masing-masing anggota ada di laporan.

## Deskripsi Aplikasi

Lembaga penanggulangan bencana membutuhkan aplikasi untuk mengelola data penerima bantuan, jenis bantuan, distribusi, relawan, dan posko. Petugas membutuhkan pencarian data yang cepat, pencatatan riwayat penyaluran, pengelolaan antrean penerima, serta penelusuran hubungan antarposko.

Aplikasi ini menjawab kebutuhan tersebut dengan menu interaktif di terminal. Setiap struktur data **diimplementasikan sendiri** (`structures.py`) dan dipakai langsung oleh fitur aplikasi, bukan sekadar dibuat:

| Kebutuhan petugas | Fitur | Struktur data |
|---|---|---|
| Menyimpan data penerima, bantuan, posko, relawan | Kelola data | Array/List (array dinamis) |
| Mencatat riwayat penyaluran bantuan | Riwayat distribusi | Linked List |
| Membatalkan penyaluran terakhir (koreksi) | Undo distribusi | Stack (LIFO) |
| Mengatur giliran penerima bantuan | Antrean penerima | Queue (FIFO) |
| Mencari penerima berdasarkan ID Penerima | Cari penerima | Binary Search Tree (BST) |
| Mencari bantuan berdasarkan ID Bantuan | Cari bantuan, stok | Hash Table |
| Menelusuri hubungan antarposko | Jaringan posko | Graph (adjacency list), BFS, DFS |

## Fitur (Menu Utama)

| Menu | Fungsi |
|---|---|
| 1 | **Panggil Antrean & Salurkan Bantuan** (Queue + Hash Table + Linked List + Stack) |
| 2 | **Batalkan Distribusi Terakhir** (Stack undo, stok dikembalikan) |
| 3 | **Lihat Riwayat Distribusi** (Linked List) |
| 4 | **Pencarian Data**: penerima (BST, dengan gambar pohon dan jalur pencarian), bantuan (Hash Table), relawan dan posko (Array) |
| 5 | **Lihat Sisa Stok Bantuan** |
| 6 | **Jaringan Posko**: penelusuran BFS dan DFS (teks), gambar jaringan, gambar penelusuran, perbandingan BFS dan DFS |
| 7 | **Lihat Antrean Terdepan** |
| 8 | **Kelola Penerima**: tambah, lihat, ubah, hapus, masukkan ke antrean |
| 9 | **Kelola Posko**: tambah, lihat, ubah, hapus posko, tambah atau ubah jalur berbobot (jarak km), hapus jalur |
| 10 | **Kelola Relawan**: tambah, lihat, ubah, hapus |
| 11 | **Kelola Bantuan**: tambah jenis, lihat, restock, ubah, hapus (Array + Hash Table) |
| 12 | **Demonstrasi Struktur Data**: struktur linear, BST, Hash Table, Graph |
| 13 | **Analisis Kinerja (Benchmark)**: waktu eksekusi, perbandingan struktur data, memori (Bab V laporan) |

Semua input dari pengguna divalidasi (angka harus bulat dan positif, ID tidak boleh duplikat, data yang tidak ditemukan ditangani dengan pesan yang jelas).

## Struktur Data yang Diimplementasikan

Seluruhnya ada di `structures.py` dan dibuat tanpa pustaka struktur data siap pakai.

| Struktur | Kelas | Rancangan | Operasi |
|---|---|---|---|
| Array/List | `ArrayList` | Array dinamis: kapasitas awal 4, digandakan saat penuh | `insert`, `get`, `set`, `insert_at`, `delete_at`, `search`, `delete`, `get_all`, `display` |
| Linked List | `LinkedList` | Single linked list dengan pointer `head` dan `tail` | `insert_last`, `insert_first`, `search`, `delete`, `delete_last`, `traverse`, `display` |
| Stack | `Stack` | Berbasis node (pointer top) | `push`, `pop`, `peek`, `is_empty`, `display` |
| Queue | `Queue` | Berbasis node (pointer front dan rear) | `enqueue`, `dequeue`, `front`, `is_empty`, `display` |
| BST | `BST` | Kunci = ID Penerima, seluruh operasi **iteratif** | `insert`, `search`, `delete`, `preorder`, `inorder`, `postorder`, `tinggi`, `analisis_bentuk`, `bentuk_teks` |
| Hash Table | `HashTable` | Separate chaining, fungsi hash polinomial basis 31, kapasitas awal 5, resize (digandakan) saat load factor > 0,75 | `insert`, `search`, `delete`, `load_factor`, `resize`, `collisions`, `statistik`, `display` |
| Graph | `Graph` | Adjacency list; satu kelas untuk empat variasi (berarah/tidak berarah, berbobot/tidak berbobot) | `add_vertex`, `add_edge`, `remove_edge`, `remove_vertex`, `bfs`, `dfs`, `display` |

Catatan implementasi:

- Python tidak punya array murni, jadi `ArrayList` memakai `[None] * kapasitas` hanya sebagai blok memori berukuran tetap. Jumlah elemen, kapasitas, penggeseran elemen, dan penggandaan kapasitas ditulis sendiri.
- Adjacency list pada `Graph` berupa dictionary (simpul menunjuk ke daftar tetangga), dan `set` dipakai hanya untuk menandai simpul yang sudah dikunjungi.
- BFS memakai `Queue` buatan sendiri dan DFS memakai `Stack` buatan sendiri.
- **Graph utama** (jaringan posko) adalah **tidak berarah dan berbobot**: jalan antarposko dapat dilalui dua arah, dan bobot adalah jarak dalam kilometer.
- `matplotlib` hanya dipakai untuk menggambar hasil (opsional), bukan untuk menyimpan data atau menjalankan algoritma.

## Kebutuhan Perangkat

- **Python 3.10 atau lebih baru.** Kode memakai pustaka standar saja (`datetime`, `random`, `math`, `time`, dan sejenisnya), jadi tidak ada yang wajib dipasang.
- **matplotlib (opsional)**, hanya untuk fitur gambar (pohon BST, jaringan posko, penelusuran BFS/DFS) dan grafik benchmark. Tanpa matplotlib aplikasi tetap berjalan penuh, dan menu gambar menampilkan petunjuk pemasangan.
- Terminal apa saja (Command Prompt, PowerShell, Terminal macOS/Linux, atau terminal VS Code).

## Cara Menjalankan

1. Unduh atau clone repository, lalu buka terminal di folder project:

   ```bash
   git clone [ISI LINK REPOSITORY]
   cd [ISI NAMA FOLDER]
   ```

2. *(Opsional)* Pasang matplotlib untuk fitur gambar dan grafik:

   ```bash
   pip install matplotlib
   ```

3. Jalankan aplikasi:

   ```bash
   python main.py
   ```

   Di sebagian sistem perintahnya `python3 main.py` atau `py main.py`.

4. Pilih menu dengan mengetik angkanya, lalu Enter. Ketik `0` untuk keluar.

Saat dijalankan, aplikasi langsung memuat data simulasi (lihat bagian berikut), jadi semua fitur bisa dicoba tanpa mengetik data apa pun.

### Contoh alur singkat

1. Menu `1`, masukkan ID bantuan `B01` dan jumlah `27`: penerima terdepan (P001) dilayani, stok Sembako berkurang 27, riwayat bertambah.
2. Menu `3`: riwayat menampilkan distribusi tersebut.
3. Menu `2`: distribusi dibatalkan, stok kembali 500, riwayat kosong lagi.
4. Menu `4` lalu `1`, ketik `P100`: BST menemukan penerima, dan Anda bisa memilih menggambar pohon beserta jalur pencarian.

## Data Simulasi

Seluruh data adalah **data simulasi** (tidak ada data pribadi atau sensitif yang nyata), dibuat otomatis oleh `dummy_data.py` dengan seed tetap (2026), sehingga hasilnya sama setiap program dijalankan.

| Entitas | Jumlah | Keterangan |
|---|---|---|
| Penerima | **100** | ID `P001` sampai `P100`, nama fiktif acak, jumlah keluarga 1 sampai 8, tersebar di 7 desa |
| Bantuan | 5 jenis | `B01` Sembako (500 Paket), `B02` Obat-obatan P3K (200 Kotak), `B03` Air Mineral (1000 Kardus), `B04` Tenda Darurat (50 Unit), `B05` Pakaian Layak Pakai (300 Karung) |
| Posko | 7 | `PSK-01` sampai `PSK-07`, dihubungkan 8 jalur berbobot (jarak 6 sampai 15 km) |
| Relawan | 15 | `R001` sampai `R015`, dibagi merata ke posko |
| Antrean | 100 | seluruh penerima mengantre sesuai urutan ID |

Untuk pengukuran kinerja, `benchmark.py` membuat data simulasi berukuran 100, 1.000, dan 10.000 record dengan generator yang sama.

## Struktur Folder

```
.
├── main.py            Titik masuk aplikasi
├── system.py          Logika aplikasi, menu CLI, integrasi struktur data
├── structures.py      Seluruh struktur data buatan sendiri
├── models.py          Entitas: Penerima, Bantuan, Distribusi, Posko, Relawan
├── dummy_data.py      Generator data simulasi (reproducible)
├── visualisasi.py     Gambar pohon BST dan jaringan posko (matplotlib, opsional)
├── benchmark.py       Pengukuran kinerja untuk Bab V laporan
├── test.py            Pengujian otomatis (unittest)
├── README.md          Berkas ini
├── hasil_benchmark.csv   (dibuat oleh benchmark mode lengkap)
└── gambar/               (dibuat otomatis: gambar pohon, graf, dan grafik benchmark)
```

## Pengujian Otomatis

```bash
python test.py          # ringkas
python test.py -v       # rinci, satu baris per tes
```

Ada **213 tes** (sekitar 8 detik) yang mencakup setiap struktur data (termasuk perbandingan acak dengan `list`/`dict` Python sebagai pembanding), validasi model, data simulasi, alur distribusi dan undo, seluruh menu, demonstrasi, dan benchmark. Semua `input()` dibuat otomatis oleh skrip, jadi tidak perlu mengetik apa pun. Tes gambar dilewati otomatis jika matplotlib belum terpasang.

## Analisis Kompleksitas dan Benchmark

Bisa dijalankan dari aplikasi (menu `13`) atau langsung:

```bash
python benchmark.py                  # 100, 1.000, 10.000 data (disarankan untuk laporan)
python benchmark.py --cepat          # 100 dan 1.000 data saja, beberapa detik
python benchmark.py --ulang 9        # lebih banyak pengulangan, hasil lebih stabil
python benchmark.py --tanpa-grafik   # hanya tabel
```

Yang dihasilkan, sesuai urutan Bab V laporan:

- **5.1** tabel Big-O (best, average, worst) sesuai implementasi;
- **5.3** waktu insert, search (ditemukan dan tidak ditemukan), dan delete untuk Array, Linked List, BST (data berurutan, acak, dan seimbang), serta Hash Table, lengkap dengan penilaian apakah hasil ukur **sejalan atau berbeda** dari teori Big-O;
- **5.2** perbandingan struktur data terpilih vs alternatif pada fitur cari penerima, cari bantuan, antrean, dan undo, plus tinggi pohon BST;
- **5.4** penggunaan memori tiap struktur;
- berkas `hasil_benchmark.csv` dan tiga grafik di folder `gambar/` (jika matplotlib terpasang).

Waktu eksekusi bergantung pada komputer. Untuk laporan, jalankan di komputer sendiri saat tidak ada program berat lain, dan cantumkan lingkungan pengujian yang dicetak di bagian atas hasil.

## Panduan Demonstrasi

Urutan di bawah mengikuti urutan demonstrasi pada ketentuan UAS:

| Langkah demo | Yang dijalankan |
|---|---|
| 1. Perkenalan anggota dan masalah | (presentasi) |
| 2. Menjalankan aplikasi, menunjukkan menu utama | `python main.py` |
| 3. Struktur data linear | Menu `12` lalu `1`, serta menu `1`, `2`, `3`, `7` pada data nyata |
| 4. BST dan tiga traversal | Menu `12` lalu `2` (bentuk pohon, preorder, inorder, postorder, perbandingan miring vs seimbang) |
| 5. Hash Table: collision, load factor, resizing | Menu `12` lalu `3` |
| 6. Graph, BFS, DFS | Menu `12` lalu `4`, serta menu `6` untuk gambar |
| 7. Pengujian, kompleksitas, perbandingan kinerja | `python test.py`, lalu menu `13` (mode Cepat) |
| 8. Tanya jawab | Setiap anggota memahami seluruh bagian project |

## Catatan Desain dan Batasan

- **Pemrosesan antrean.** Penerima terdepan hanya *dilihat* dulu, dan baru keluar dari antrean setelah distribusi berhasil. Input yang salah (ID bantuan tidak ada, jumlah bukan angka atau tidak positif, stok kurang) tidak membuat penerima hilang dari antrean.
- **Undo.** Distribusi terakhir dibatalkan lewat Stack: stok dikembalikan dan catatan dihapus dari riwayat. Penerima yang dibatalkan tidak otomatis kembali ke antrean (gunakan menu `8` lalu `5`).
- **BST dan data berurutan.** ID penerima dimasukkan berurutan (`P001`, `P002`, ...), sehingga BST menjadi miring (tinggi 100 untuk 100 data) dan pencarian O(n). Ini sengaja ditunjukkan di demo (menu `12` lalu `2`) bersama pembanding seimbang, dan diukur di benchmark.
- **Hash Table dan collision.** Dengan ID berurutan, fungsi hash tidak menghasilkan collision secara alami. Demonstrasi collision (menu `12` lalu `3`) memakai tabel kecil terpisah, misalnya `B01` dan `B06` sama-sama jatuh ke indeks 3.
- **Hapus data.** Penerima atau bantuan yang sudah tercatat pada riwayat distribusi tidak dapat dihapus.
- **Data tidak disimpan permanen.** Semua data hidup di memori selama program berjalan dan dimuat ulang dari data simulasi saat program dijalankan lagi.

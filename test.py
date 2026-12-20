

import csv                          # [BARU]
import gc                         
import io
import math                       
import os
import random
import sys                          # [BARU]
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout   # [DIUBAH] + redirect_stderr
from unittest.mock import patch

import benchmark      # [BARU]
import dummy_data      # [BARU]
import visualisasi
from models import Penerima, Bantuan, Distribusi, Posko, Relawan
from structures import ArrayList, LinkedList, Stack, Queue, BST, HashTable, Graph
from system import SistemBencana

MATPLOTLIB_ADA = visualisasi.matplotlib_tersedia()


# ======================================================================
# PEMBANTU
# ======================================================================
def buat_sistem():
    """Membuat SistemBencana (pesan pemuatan data disembunyikan)."""
    with redirect_stdout(io.StringIO()):
        return SistemBencana()


def jalankan(masukan, fungsi, *args):
    """Menjalankan fungsi dengan input() terskrip. Mengembalikan teks layar.
    Gagal jika input kurang atau berlebih, sehingga skrip selalu sejalan dengan menu."""
    sisa = iter(masukan)
    layar = io.StringIO()

    def input_palsu(prompt=""):
        try:
            nilai = next(sisa)
        except StopIteration:
            raise AssertionError(f"Input habis pada prompt: {prompt!r}")
        print(prompt + nilai)
        return nilai

    with patch("builtins.input", input_palsu), redirect_stdout(layar):
        fungsi(*args)
    tersisa = list(sisa)
    if tersisa:
        raise AssertionError(f"Input berlebih, tidak terpakai: {tersisa}")
    return layar.getvalue()


def id_antrean(s):
    return [p.id_penerima for p in s.antrean_penerima.items]


# ======================================================================
# STRUKTUR DATA ASLI (tidak diubah, diuji agar tetap bekerja seperti semula)
# ======================================================================
class TestStrukturAsli(unittest.TestCase):
    def test_arraylist(self):
        a = ArrayList()
        a.insert(Penerima("P001", "A", 1, "X"))
        a.insert(Penerima("P002", "B", 2, "Y"))
        self.assertEqual(a.search("P002", "id_penerima").nama, "B")
        self.assertIsNone(a.search("P999", "id_penerima"))
        self.assertTrue(a.delete("P001", "id_penerima"))
        self.assertFalse(a.delete("P001", "id_penerima"))
        self.assertEqual(len(a.get_all()), 1)

    def test_linked_list(self):
        ll = LinkedList()
        self.assertIsNone(ll.delete_last())
        for n in (1, 2, 3):
            ll.insert_last(n)
        self.assertEqual(ll.traverse(), [1, 2, 3])
        self.assertEqual(ll.delete_last(), 3)
        self.assertEqual(ll.traverse(), [1, 2])
        ll.delete_last()
        ll.delete_last()
        self.assertEqual(ll.traverse(), [])
        self.assertIsNone(ll.head)

    def test_stack_lifo(self):
        s = Stack()
        self.assertIsNone(s.pop())
        for n in (1, 2, 3):
            s.push(n)
        self.assertEqual(s.peek(), 3)
        self.assertEqual([s.pop(), s.pop(), s.pop()], [3, 2, 1])
        self.assertTrue(s.is_empty())

    def test_queue_fifo(self):
        q = Queue()
        self.assertIsNone(q.dequeue())
        for n in (1, 2, 3):
            q.enqueue(n)
        self.assertEqual(q.front(), 1)
        self.assertEqual([q.dequeue(), q.dequeue(), q.dequeue()], [1, 2, 3])
        self.assertTrue(q.is_empty())

    def test_bst(self):
        t = BST()
        for k in ("P5", "P2", "P8", "P1", "P3", "P7", "P9"):
            t.insert(k, k)
        self.assertEqual(t.preorder(), ["P5", "P2", "P1", "P3", "P8", "P7", "P9"])
        self.assertEqual(t.inorder(), ["P1", "P2", "P3", "P5", "P7", "P8", "P9"])
        self.assertEqual(t.postorder(), ["P1", "P3", "P2", "P7", "P9", "P8", "P5"])
        self.assertEqual(t.search("P7").data, "P7")
        self.assertIsNone(t.search("P4"))
        t.delete("P8")
        t.delete("P5")
        self.assertEqual(t.inorder(), ["P1", "P2", "P3", "P7", "P9"])

    def test_hash_table(self):
        h = HashTable(size=5)
        for k in ("B01", "B02", "B03", "B04", "B05", "B06"):
            h.insert(k, k.lower())
        self.assertEqual(h.search("B03"), "b03")
        h.insert("B03", "baru")                                   # key sama diperbarui
        self.assertEqual(h.search("B03"), "baru")
        self.assertTrue(h.delete("B03"))
        self.assertIsNone(h.search("B03"))
        self.assertFalse(h.delete("B03"))

    def test_graph_bfs_dfs_asli(self):
        g = Graph()
        for v in "ABCD":
            g.add_vertex(v)
        g.add_edge("A", "B")
        g.add_edge("A", "C")
        g.add_edge("B", "D")
        self.assertEqual(g.bfs("A"), ["A", "B", "C", "D"])
        self.assertEqual(g.dfs("A"), ["A", "B", "D", "C"])
        self.assertEqual(g.bfs("Z"), [])


# ======================================================================
# GRAPH BERBOBOT (tambahan pada Graph)
# ======================================================================
class TestGraphBerbobot(unittest.TestCase):
    def setUp(self):
        self.g = Graph()
        for v in "ABCD":
            self.g.add_vertex(v)
        self.g.add_edge("A", "B", 5)
        self.g.add_edge("B", "C", 7)
        self.g.add_edge("A", "D")

    def test_bobot_dua_arah_dan_default(self):
        self.assertEqual(self.g.get_bobot("A", "B"), 5)
        self.assertEqual(self.g.get_bobot("B", "A"), 5)
        self.assertEqual(self.g.get_bobot("A", "D"), 1)
        self.assertIsNone(self.g.get_bobot("C", "D"))

    def test_ubah_bobot_tidak_menggandakan_jalur(self):
        self.g.add_edge("A", "B", 20)
        self.assertEqual(self.g.get_bobot("B", "A"), 20)
        self.assertEqual(self.g.adj_list["A"].count("B"), 1)

    def test_has_edge_dan_remove_edge(self):
        self.assertTrue(self.g.has_edge("A", "B"))
        self.assertFalse(self.g.has_edge("C", "D"))
        self.assertTrue(self.g.remove_edge("A", "B"))
        self.assertFalse(self.g.has_edge("B", "A"))
        self.assertIsNone(self.g.get_bobot("A", "B"))
        self.assertFalse(self.g.remove_edge("A", "B"))

    def test_remove_vertex_membuang_semua_jalurnya(self):
        self.assertTrue(self.g.remove_vertex("B"))
        self.assertNotIn("B", self.g.adj_list)
        self.assertEqual(self.g.adj_list["A"], ["D"])
        self.assertEqual(self.g.adj_list["C"], [])
        self.assertTrue(all("B" not in pasangan for pasangan in self.g.bobot))
        self.assertFalse(self.g.remove_vertex("B"))

    def test_rename_vertex_menjaga_jalur_dan_bobot(self):
        self.assertTrue(self.g.rename_vertex("B", "BB"))
        self.assertEqual(self.g.adj_list["A"], ["BB", "D"])
        self.assertEqual(self.g.adj_list["BB"], ["A", "C"])
        self.assertEqual(self.g.get_bobot("A", "BB"), 5)
        self.assertEqual(self.g.get_bobot("C", "BB"), 7)
        self.assertEqual(self.g.bfs("A"), ["A", "BB", "D", "C"])
        self.assertFalse(self.g.rename_vertex("Z", "ZZ"))
        self.assertFalse(self.g.rename_vertex("A", "C"))          # nama sudah dipakai

    def test_bfs_dfs_tidak_terpengaruh_bobot(self):
        self.assertEqual(self.g.bfs("A"), ["A", "B", "D", "C"])
        self.assertEqual(self.g.dfs("A"), ["A", "B", "C", "D"])


# ======================================================================
# DATA AWAL DAN ALUR MENU ASLI
# ======================================================================
class TestDataAwalDanAlurAsli(unittest.TestCase):
    def setUp(self):
        self.s = buat_sistem()

    def test_data_awal(self):
        self.assertEqual(len(self.s.list_penerima.get_all()), 100)
        self.assertEqual(len(self.s.list_bantuan.get_all()), 5)
        self.assertEqual(len(self.s.list_posko.get_all()), 7)
        self.assertEqual(len(self.s.list_relawan.get_all()), 15)
        self.assertEqual(len(self.s.antrean_penerima.items), 100)
        self.assertEqual(self.s.antrean_penerima.front().id_penerima, "P001")
        self.assertEqual(len(self.s.graph_posko.adj_list), 7)
        self.assertEqual(self.s.graph_posko.get_bobot("Posko Utama Terpadu", "Posko Darurat Utara"), 12)

    def test_bfs_dfs_jaringan_awal(self):
        self.assertEqual(self.s.graph_posko.bfs("Posko Utama Terpadu"), [
            "Posko Utama Terpadu", "Posko Darurat Utara", "Posko Darurat Selatan", "Posko Medis Timur",
            "Posko Logistik Barat", "Posko Pengungsian Tengah", "Posko Dapur Umum"])
        self.assertEqual(self.s.graph_posko.dfs("Posko Utama Terpadu"), [
            "Posko Utama Terpadu", "Posko Darurat Utara", "Posko Medis Timur", "Posko Dapur Umum",
            "Posko Logistik Barat", "Posko Pengungsian Tengah", "Posko Darurat Selatan"])

    def test_menu_1_panggil_antrean_dan_salurkan(self):
        layar = jalankan(["B01", "27"], self.s.proses_distribusi)
        self.assertIn("Penerima : ", layar)
        self.assertIn(">> BERHASIL! Bantuan disalurkan kepada", layar)
        self.assertEqual(self.s.hash_bantuan.search("B01").jumlah, 473)
        self.assertEqual(self.s.antrean_penerima.front().id_penerima, "P002")     # FIFO
        self.assertEqual(len(self.s.riwayat_distribusi.traverse()), 1)

    def test_menu_1_input_salah(self):
        self.assertIn("Stok bantuan tidak mencukupi", jalankan(["B04", "51"], self.s.proses_distribusi))
        self.assertIn("Jumlah harus berupa angka", jalankan(["B01", "abc"], self.s.proses_distribusi))
        self.assertIn("ID Bantuan tidak ditemukan", jalankan(["B99"], self.s.proses_distribusi))
        self.assertEqual(self.s.hash_bantuan.search("B01").jumlah, 500)
        self.assertEqual(self.s.riwayat_distribusi.traverse(), [])

    def test_menu_2_undo_mengembalikan_stok(self):
        jalankan(["B02", "40"], self.s.proses_distribusi)
        self.assertEqual(self.s.hash_bantuan.search("B02").jumlah, 160)
        layar = jalankan([], self.s.batalkan_distribusi)
        self.assertIn("UNDO BERHASIL", layar)
        self.assertEqual(self.s.hash_bantuan.search("B02").jumlah, 200)
        self.assertEqual(self.s.riwayat_distribusi.traverse(), [])
        self.assertIn("Tidak ada riwayat distribusi", jalankan([], self.s.batalkan_distribusi))

    def test_menu_3_5_7_tampilan(self):
        self.assertIn("Belum ada riwayat distribusi", jalankan([], self.s.lihat_riwayat))
        self.assertIn("Antrean terdepan saat ini:", jalankan([], self.s.lihat_antrean))
        stok = jalankan(["5", "0"], self.s.jalankan_menu)
        self.assertIn("SISA STOK BANTUAN", stok)
        self.assertIn("[B03] Air Mineral | Stok: 1000 Kardus", stok)


# ======================================================================
# KELOLA PENERIMA
# ======================================================================
class TestKelolaPenerima(unittest.TestCase):
    def setUp(self):
        self.s = buat_sistem()

    def test_tambah_id_otomatis_masuk_array_bst_dan_antrean_belakang(self):
        layar = jalankan(["", "Dewi Contoh", "abc", "0", "4", "Desa Baru"], self.s.tambah_penerima)
        self.assertIn(">> BERHASIL! Dewi Contoh (P101)", layar)
        self.assertIn("Masukkan angka bulat.", layar)
        self.assertIn("Angka tidak boleh kurang dari 1.", layar)
        p = self.s.list_penerima.search("P101", "id_penerima")
        self.assertEqual((p.nama, p.jml_keluarga, p.lokasi), ("Dewi Contoh", 4, "Desa Baru"))
        self.assertIs(self.s.bst_penerima.search("P101").data, p)
        self.assertEqual(id_antrean(self.s)[-1], "P101")

    def test_tambah_id_manual_huruf_kecil_dinormalkan(self):
        jalankan(["p150", "Nama", "2", "Lokasi"], self.s.tambah_penerima)
        self.assertIsNotNone(self.s.list_penerima.search("P150", "id_penerima"))

    def test_tambah_id_duplikat_ditolak(self):
        layar = jalankan(["P050"], self.s.tambah_penerima)
        self.assertIn(">> GAGAL! ID P050 sudah digunakan.", layar)
        self.assertEqual(len(self.s.list_penerima.get_all()), 100)

    def test_tambah_input_kosong_diulang(self):
        layar = jalankan(["", "", "Nama", "3", "", "Lokasi"], self.s.tambah_penerima)
        self.assertEqual(layar.count("Input tidak boleh kosong."), 2)

    def test_ubah_objek_sama_di_array_bst_dan_antrean(self):
        jalankan(["P010", "Nama Baru", "7", ""], self.s.ubah_penerima)
        p = self.s.list_penerima.search("P010", "id_penerima")
        self.assertEqual((p.nama, p.jml_keluarga), ("Nama Baru", 7))
        self.assertIs(self.s.bst_penerima.search("P010").data, p)
        self.assertIn(p, self.s.antrean_penerima.items)

    def test_ubah_tanpa_perubahan_dan_tidak_ditemukan(self):
        self.assertIn(">> Tidak ada perubahan.", jalankan(["P010", "", "", ""], self.s.ubah_penerima))
        self.assertIn(">> GAGAL! Penerima P999 tidak ditemukan.", jalankan(["P999"], self.s.ubah_penerima))

    def test_hapus_dari_antrean_urutan_fifo_tetap(self):
        sebelum = id_antrean(self.s)
        layar = jalankan(["P010"], self.s.hapus_penerima)
        self.assertIn("dikeluarkan dari antrean", layar)
        self.assertEqual(id_antrean(self.s), [x for x in sebelum if x != "P010"])
        self.assertIsNone(self.s.bst_penerima.search("P010"))
        self.assertIsNone(self.s.list_penerima.search("P010", "id_penerima"))

    def test_hapus_tidak_ditemukan(self):
        self.assertIn(">> GAGAL! Penerima P999 tidak ditemukan.", jalankan(["P999"], self.s.hapus_penerima))

    def test_hapus_penerima_yang_punya_riwayat_ditolak(self):
        jalankan(["B01", "5"], self.s.proses_distribusi)                  # P001 dilayani
        layar = jalankan(["P001"], self.s.hapus_penerima)
        self.assertIn("sudah memiliki riwayat distribusi", layar)
        self.assertIsNotNone(self.s.list_penerima.search("P001", "id_penerima"))

    def test_masukkan_ke_antrean(self):
        jalankan(["B01", "5"], self.s.proses_distribusi)                  # P001 keluar dari antrean
        self.assertNotIn("P001", id_antrean(self.s))
        self.assertIn(">> BERHASIL!", jalankan(["P001"], self.s.masukkan_ke_antrean))
        self.assertEqual(id_antrean(self.s)[-1], "P001")
        self.assertIn("sudah ada dalam antrean", jalankan(["P001"], self.s.masukkan_ke_antrean))
        self.assertIn(">> GAGAL! Penerima P999 tidak ditemukan.", jalankan(["P999"], self.s.masukkan_ke_antrean))

    def test_lihat_semua_menanyakan_dulu_jika_panjang(self):
        layar = jalankan(["n"], self.s._tampil_daftar, self.s.list_penerima.get_all(), "DAFTAR PENERIMA")
        self.assertIn("(80 data lainnya tidak ditampilkan)", layar)
        self.assertIn("20. [P020]", layar)
        self.assertNotIn("21. [P021]", layar)
        layar = jalankan(["y"], self.s._tampil_daftar, self.s.list_penerima.get_all(), "DAFTAR PENERIMA")
        self.assertIn("100. [P100]", layar)

    def test_menu_kelola_penerima_lengkap(self):
        layar = jalankan(["x", "2", "n", "0"], self.s.kelola_penerima)
        self.assertIn("Pilihan tidak valid", layar)
        self.assertIn("KELOLA PENERIMA", layar)


# ======================================================================
# KELOLA POSKO
# ======================================================================
class TestKelolaPosko(unittest.TestCase):
    def setUp(self):
        self.s = buat_sistem()
        self.g = self.s.graph_posko

    def test_tambah_posko_menjadi_simpul_graph(self):
        layar = jalankan(["", "Posko Baru", "Kecamatan Baru"], self.s.tambah_posko)
        self.assertIn(">> BERHASIL! Posko Posko Baru (PSK-08)", layar)
        self.assertIsNotNone(self.s.list_posko.search("PSK-08", "id_posko"))
        self.assertIn("Posko Baru", self.g.adj_list)
        self.assertEqual(self.g.adj_list["Posko Baru"], [])

    def test_tambah_posko_id_dan_nama_duplikat_ditolak(self):
        self.assertIn("sudah digunakan", jalankan(["PSK-01"], self.s.tambah_posko))
        layar = jalankan(["", "Posko Dapur Umum"], self.s.tambah_posko)
        self.assertIn("Nama posko 'Posko Dapur Umum' sudah digunakan", layar)
        self.assertEqual(len(self.s.list_posko.get_all()), 7)

    def test_lihat_posko_menampilkan_jalur_dan_bobot(self):
        layar = jalankan([], self.s.lihat_posko)
        self.assertIn("-> Posko Darurat Utara (12 km)", layar)
        self.assertIn("-> Posko Darurat Selatan (8 km)", layar)

    def test_ubah_nama_posko_jalur_dan_bobot_ikut_terbawa(self):
        sebelum = self.g.bfs("Posko Utama Terpadu")
        jalankan(["PSK-02", "Posko Utara Baru", ""], self.s.ubah_posko)
        self.assertEqual(self.s.list_posko.search("PSK-02", "id_posko").nama_posko, "Posko Utara Baru")
        self.assertNotIn("Posko Darurat Utara", self.g.adj_list)
        self.assertEqual(self.g.get_bobot("Posko Utama Terpadu", "Posko Utara Baru"), 12)
        self.assertEqual(len(self.g.bfs("Posko Utama Terpadu")), len(sebelum))

    def test_ubah_lokasi_saja_dan_nama_duplikat(self):
        jalankan(["PSK-03", "", "Kecamatan Baru"], self.s.ubah_posko)
        self.assertEqual(self.s.list_posko.search("PSK-03", "id_posko").lokasi, "Kecamatan Baru")
        self.assertIn("sudah digunakan", jalankan(["PSK-03", "Posko Dapur Umum", ""], self.s.ubah_posko))
        self.assertIn(">> Tidak ada perubahan.", jalankan(["PSK-03", "", ""], self.s.ubah_posko))
        self.assertIn("tidak ditemukan", jalankan(["PSK-99"], self.s.ubah_posko))

    def test_hapus_posko_yang_masih_punya_relawan_ditolak(self):
        layar = jalankan(["PSK-01"], self.s.hapus_posko)
        self.assertIn("masih memiliki 3 relawan", layar)
        self.assertIsNotNone(self.s.list_posko.search("PSK-01", "id_posko"))
        self.assertIn("Posko Utama Terpadu", self.g.adj_list)

    def test_hapus_posko_tanpa_relawan_jalurnya_ikut_terhapus(self):
        jalankan(["", "Posko Baru", "Kecamatan Baru"], self.s.tambah_posko)
        jalankan(["PSK-08", "PSK-01", "5"], self.s.atur_jalur_posko)
        jalankan(["PSK-08", "PSK-04", "9"], self.s.atur_jalur_posko)
        layar = jalankan(["PSK-08"], self.s.hapus_posko)
        self.assertIn("(2 jalur ikut dihapus)", layar)
        self.assertNotIn("Posko Baru", self.g.adj_list)
        self.assertNotIn("Posko Baru", self.g.adj_list["Posko Utama Terpadu"])
        self.assertEqual(len(self.s.list_posko.get_all()), 7)

    def test_hapus_posko_tidak_ditemukan(self):
        self.assertIn("tidak ditemukan", jalankan(["PSK-99"], self.s.hapus_posko))

    def test_posko_dapat_dihapus_setelah_relawannya_dipindah(self):
        jalankan(["", "Posko Baru", "Kecamatan Baru"], self.s.tambah_posko)
        jalankan(["", "Relawan Baru", "PSK-08"], self.s.tambah_relawan)
        self.assertIn("masih memiliki 1 relawan", jalankan(["PSK-08"], self.s.hapus_posko))
        jalankan(["R016", "", "PSK-01"], self.s.ubah_relawan)
        self.assertIn(">> BERHASIL!", jalankan(["PSK-08"], self.s.hapus_posko))

    def test_jalur_baru_dan_ubah_bobot(self):
        jalankan(["", "Posko Baru", "Kecamatan Baru"], self.s.tambah_posko)
        layar = jalankan(["PSK-08", "PSK-01", "5"], self.s.atur_jalur_posko)
        self.assertIn("(5 km) ditambahkan", layar)
        self.assertEqual(self.g.get_bobot("Posko Baru", "Posko Utama Terpadu"), 5)
        jalankan(["PSK-01", "PSK-02", "20", "y"], self.s.atur_jalur_posko)
        self.assertEqual(self.g.get_bobot("Posko Utama Terpadu", "Posko Darurat Utara"), 20)
        self.assertEqual(self.g.adj_list["Posko Utama Terpadu"].count("Posko Darurat Utara"), 1)
        layar = jalankan(["PSK-01", "PSK-02", "99", "n"], self.s.atur_jalur_posko)
        self.assertIn(">> Dibatalkan.", layar)
        self.assertEqual(self.g.get_bobot("Posko Utama Terpadu", "Posko Darurat Utara"), 20)

    def test_jalur_validasi(self):
        self.assertIn("dirinya sendiri", jalankan(["PSK-01", "PSK-01"], self.s.atur_jalur_posko))
        self.assertIn("tidak ditemukan", jalankan(["PSK-99"], self.s.atur_jalur_posko))
        self.assertIn("tidak ditemukan", jalankan(["PSK-01", "PSK-99"], self.s.atur_jalur_posko))
        jalankan(["PSK-03", "PSK-04", "abc", "0", "-3", "7.5"], self.s.atur_jalur_posko)
        self.assertEqual(self.g.get_bobot("Posko Darurat Selatan", "Posko Medis Timur"), 7.5)

    def test_hapus_jalur(self):
        self.assertIn(">> BERHASIL! Jalur PSK-01 - PSK-02 dihapus.", jalankan(["PSK-01", "PSK-02"], self.s.hapus_jalur_posko))
        self.assertFalse(self.g.has_edge("Posko Utama Terpadu", "Posko Darurat Utara"))
        self.assertIn("Tidak ada jalur", jalankan(["PSK-01", "PSK-02"], self.s.hapus_jalur_posko))
        self.assertIn("tidak ditemukan", jalankan(["PSK-99"], self.s.hapus_jalur_posko))

    def test_menu_kelola_posko(self):
        layar = jalankan(["x", "2", "0"], self.s.kelola_posko)
        self.assertIn("Pilihan tidak valid", layar)
        self.assertIn("DAFTAR POSKO & JALUR", layar)


# ======================================================================
# KELOLA RELAWAN
# ======================================================================
class TestKelolaRelawan(unittest.TestCase):
    def setUp(self):
        self.s = buat_sistem()

    def test_tambah_relawan(self):
        layar = jalankan(["", "Relawan Baru", "PSK-03"], self.s.tambah_relawan)
        self.assertIn(">> BERHASIL! Relawan Relawan Baru (R016) ditugaskan di Posko Darurat Selatan", layar)
        r = self.s.list_relawan.search("R016", "id_relawan")
        self.assertEqual((r.nama, r.id_posko), ("Relawan Baru", "PSK-03"))

    def test_tambah_relawan_validasi(self):
        self.assertIn("sudah digunakan", jalankan(["R001"], self.s.tambah_relawan))
        layar = jalankan(["", "Relawan Baru", "PSK-99"], self.s.tambah_relawan)
        self.assertIn(">> GAGAL! Posko PSK-99 tidak ditemukan.", layar)
        self.assertEqual(len(self.s.list_relawan.get_all()), 15)

    def test_ubah_relawan(self):
        jalankan(["R001", "Nama Baru", "PSK-02"], self.s.ubah_relawan)
        r = self.s.list_relawan.search("R001", "id_relawan")
        self.assertEqual((r.nama, r.id_posko), ("Nama Baru", "PSK-02"))
        self.assertIn("tidak ditemukan", jalankan(["R999"], self.s.ubah_relawan))
        self.assertIn(">> Tidak ada perubahan.", jalankan(["R001", "", ""], self.s.ubah_relawan))
        self.assertIn(">> GAGAL! Posko PSK-99", jalankan(["R001", "", "PSK-99"], self.s.ubah_relawan))
        self.assertEqual(self.s.list_relawan.search("R001", "id_relawan").id_posko, "PSK-02")

    def test_hapus_relawan(self):
        self.assertIn(">> BERHASIL!", jalankan(["R001"], self.s.hapus_relawan))
        self.assertIsNone(self.s.list_relawan.search("R001", "id_relawan"))
        self.assertIn("tidak ditemukan", jalankan(["R001"], self.s.hapus_relawan))

    def test_lihat_relawan_menampilkan_nama_posko(self):
        layar = jalankan([], self.s._tampil_daftar, self.s.list_relawan.get_all(), "DAFTAR RELAWAN", self.s._format_relawan)
        self.assertIn("(Posko Utama Terpadu)", layar)

    def test_relawan_dibagi_merata_ke_posko(self):
        jumlah = {}
        for r in self.s.list_relawan.get_all():
            jumlah[r.id_posko] = jumlah.get(r.id_posko, 0) + 1
        self.assertEqual(sorted(jumlah.values()), [2, 2, 2, 2, 2, 2, 3])
        self.assertTrue(all(self.s.list_posko.search(k, "id_posko") for k in jumlah))


# ======================================================================
# PENCARIAN DATA
# ======================================================================
class TestPencarianData(unittest.TestCase):
    def setUp(self):
        self.s = buat_sistem()

    def test_cari_penerima_ditemukan_dan_tidak(self):
        with patch("visualisasi.matplotlib_tersedia", return_value=True):
            layar = jalankan(["P050", "n"], self.s.cari_penerima_bst)
            self.assertIn(">> Data Ditemukan:", layar)
            self.assertIn("[P050]", layar)
            self.assertIn(">> Data tidak ditemukan.", jalankan(["P999", "n"], self.s.cari_penerima_bst))

    def test_tanpa_matplotlib_ada_petunjuk_dan_tidak_menanyakan_gambar(self):
        with patch("visualisasi.matplotlib_tersedia", return_value=False):
            layar = jalankan(["P050"], self.s.cari_penerima_bst)
        self.assertIn("pip install matplotlib", layar)

    @unittest.skipUnless(MATPLOTLIB_ADA, "matplotlib belum terpasang")
    def test_cari_penerima_dengan_gambar_bst(self):
        with tempfile.TemporaryDirectory() as folder, patch("visualisasi.FOLDER_GAMBAR", folder):
            layar = jalankan(["P050", "y", "n"], self.s.cari_penerima_bst)
            self.assertIn(">> BERHASIL! Gambar disimpan di:", layar)
            self.assertTrue(os.path.exists(os.path.join(folder, "bst_P050.png")))

    def test_cari_bantuan_relawan_dan_posko(self):
        self.assertIn("[B02] Obat-obatan P3K", jalankan(["b02"], self.s.cari_bantuan_hash))
        self.assertIn("tidak ditemukan", jalankan(["B99"], self.s.cari_bantuan_hash))
        self.assertIn("(Posko Utama Terpadu)", jalankan(["R001"], self.s.cari_relawan))
        self.assertIn("tidak ditemukan", jalankan(["R999"], self.s.cari_relawan))
        layar = jalankan(["PSK-01"], self.s.cari_posko)
        self.assertIn("-> Posko Darurat Utara (12 km)", layar)
        self.assertIn("tidak ditemukan", jalankan(["PSK-99"], self.s.cari_posko))

    def test_menu_pencarian_data(self):
        with patch("visualisasi.matplotlib_tersedia", return_value=False):
            layar = jalankan(["x", "1", "P005", "2", "B02", "3", "R003", "4", "PSK-01", "0"], self.s.pencarian_data)
        self.assertIn("PENCARIAN DATA", layar)
        self.assertIn("Pilihan tidak valid", layar)


# ======================================================================
# MENU UTAMA
# ======================================================================
class TestMenuUtama(unittest.TestCase):
    def setUp(self):
        self.s = buat_sistem()


    def test_pilihan_tidak_valid_dan_semua_submenu_terbuka(self):
        layar = jalankan(["abc", "99", "4", "0", "6", "0", "8", "0", "9", "0", "10", "0", "0"], self.s.jalankan_menu)
        self.assertEqual(layar.count("Pilihan tidak valid"), 2)
        for judul in ("PENCARIAN DATA", "JARINGAN POSKO (GRAPH)", "KELOLA PENERIMA", "KELOLA POSKO", "KELOLA RELAWAN"):
            self.assertIn(judul, layar)

    def test_alur_lengkap_lewat_menu_utama(self):
        layar = jalankan(["1", "B01", "27", "3", "7", "2", "5", "0"], self.s.jalankan_menu)
        self.assertIn(">> BERHASIL! Bantuan disalurkan", layar)
        self.assertIn("RIWAYAT DISTRIBUSI", layar)
        self.assertIn("UNDO BERHASIL", layar)
        self.assertIn("[B01] Sembako Lengkap | Stok: 500 Paket", layar)

    def test_penelusuran_teks_bfs_dfs(self):
        layar = jalankan(["1", "", "2", "PSK-02", "1", "PSK-99", "0"], self.s.lihat_jaringan_posko)
        self.assertIn("PENELUSURAN BFS DARI PSK-01", layar)
        self.assertIn("Posko Utama Terpadu -> Posko Darurat Utara -> Posko Darurat Selatan", layar)
        self.assertIn("PENELUSURAN DFS DARI PSK-02", layar)
        self.assertIn("Posko PSK-99 tidak ditemukan", layar)

    def test_menu_gambar_tanpa_matplotlib(self):
        with patch("visualisasi.matplotlib_tersedia", return_value=False):
            layar = jalankan(["3", "4", "0"], self.s.lihat_jaringan_posko)
        self.assertEqual(layar.count("pip install matplotlib"), 2)

    @unittest.skipUnless(MATPLOTLIB_ADA, "matplotlib belum terpasang")
    def test_menu_gambar_graf_menyimpan_png(self):
        with tempfile.TemporaryDirectory() as folder, patch("visualisasi.FOLDER_GAMBAR", folder):
            layar = jalankan(["3", "n", "4", "", "n", "5", "PSK-02", "n", "6", "PSK-01", "n", "4", "PSK-99", "0"],
                             self.s.lihat_jaringan_posko)
            for nama in ("jaringan_posko.png", "bfs_PSK-01.png", "dfs_PSK-02.png", "banding_PSK-01.png"):
                self.assertTrue(os.path.exists(os.path.join(folder, nama)), nama)
            self.assertIn("Posko PSK-99 tidak ditemukan.", layar)
            self.assertFalse(os.path.exists(os.path.join(folder, "bfs_PSK-99.png")))

    @unittest.skipUnless(MATPLOTLIB_ADA, "matplotlib belum terpasang")
    def test_menu_gambar_membuka_jendela_jika_y(self):
        with tempfile.TemporaryDirectory() as folder, patch("visualisasi.FOLDER_GAMBAR", folder), \
                patch("visualisasi.tampilkan_gambar") as tampil:
            jalankan(["3", "y", "0"], self.s.lihat_jaringan_posko)
            self.assertEqual(tampil.call_count, 1)


# ======================================================================
# [BARU] PEMBANTU UNTUK TES TAMBAHAN
# ======================================================================
class _Obj:
    """Objek sederhana ber-atribut `id` untuk menguji pencarian berdasarkan atribut."""
    def __init__(self, id_):
        self.id = id_

    def __repr__(self):
        return f"_Obj({self.id})"


def _layar(fungsi, *args):
    """Menjalankan fungsi yang hanya print() (tanpa input) dan mengembalikan teks layarnya."""
    layar = io.StringIO()
    with redirect_stdout(layar):
        fungsi(*args)
    return layar.getvalue()


# ======================================================================
# [BARU] ARRAY DINAMIS (ArrayList versi manual: kapasitas + penggandaan)
# ======================================================================
class TestArrayListDinamis(unittest.TestCase):
    def test_kapasitas_awal_dan_penggandaan(self):
        a = ArrayList()
        self.assertEqual((len(a), a.kapasitas, a.jumlah_resize), (0, 4, 0))
        for i in range(4):
            a.insert(i)
        self.assertEqual((a.kapasitas, a.jumlah_resize), (4, 0))      # masih muat
        a.insert(4)
        self.assertEqual((a.kapasitas, a.jumlah_resize), (8, 1))      # penuh -> digandakan
        for i in range(5, 9):
            a.insert(i)
        self.assertEqual((a.kapasitas, a.jumlah_resize), (16, 2))
        self.assertEqual(a.get_all(), list(range(9)))                 # isi tidak rusak saat disalin

    def test_kapasitas_awal_kustom_dan_minimum(self):
        self.assertEqual(ArrayList(10).kapasitas, 10)
        self.assertEqual(ArrayList(0).kapasitas, 1)
        self.assertEqual(ArrayList(-5).kapasitas, 1)
        a = ArrayList(1)
        for i in range(5):
            a.insert(i)
        self.assertEqual(a.get_all(), [0, 1, 2, 3, 4])

    def test_get_dan_set(self):
        a = ArrayList()
        for x in "abc":
            a.insert(x)
        self.assertEqual((a.get(0), a.get(2)), ("a", "c"))
        self.assertIsNone(a.get(3))
        self.assertIsNone(a.get(-1))
        self.assertTrue(a.set(1, "B"))
        self.assertEqual(a.get_all(), ["a", "B", "c"])
        self.assertFalse(a.set(3, "x"))
        self.assertFalse(a.set(-1, "x"))
        self.assertEqual(len(a), 3)

    def test_insert_at_awal_tengah_akhir_dan_tidak_valid(self):
        a = ArrayList(2)
        a.insert(1)
        a.insert(2)                                                   # kapasitas 2 sudah penuh
        self.assertTrue(a.insert_at(0, 0))                            # awal (memicu resize)
        self.assertTrue(a.insert_at(2, 99))                           # tengah
        self.assertTrue(a.insert_at(len(a), 100))                     # akhir
        self.assertEqual(a.get_all(), [0, 1, 99, 2, 100])
        self.assertFalse(a.insert_at(-1, 5))
        self.assertFalse(a.insert_at(6, 5))
        self.assertEqual(len(a), 5)

    def test_delete_at_menggeser_elemen(self):
        a = ArrayList()
        for x in range(5):
            a.insert(x)
        self.assertTrue(a.delete_at(1))
        self.assertEqual(a.get_all(), [0, 2, 3, 4])
        self.assertTrue(a.delete_at(3))                               # elemen terakhir
        self.assertEqual(a.get_all(), [0, 2, 3])
        self.assertTrue(a.delete_at(0))                               # elemen pertama
        self.assertEqual(a.get_all(), [2, 3])
        self.assertFalse(a.delete_at(2))
        self.assertFalse(a.delete_at(-1))
        self.assertIsNone(a.get(2))                                   # slot bekas sudah dikosongkan
        self.assertEqual(len(a), 2)

    def test_search_index_of_dan_delete_berdasarkan_atribut(self):
        a = ArrayList()
        objs = [_Obj(f"K{i}") for i in range(6)]
        for o in objs:
            a.insert(o)
        self.assertEqual(a.index_of("K3", "id"), 3)
        self.assertEqual(a.index_of("Z", "id"), -1)
        self.assertIs(a.search("K4", "id"), objs[4])
        self.assertIsNone(a.search("Z", "id"))
        self.assertTrue(a.delete("K0", "id"))
        self.assertFalse(a.delete("K0", "id"))
        self.assertEqual([o.id for o in a], ["K1", "K2", "K3", "K4", "K5"])   # __iter__

    def test_acak_sama_dengan_list_python_sebagai_pembanding(self):
        rng = random.Random(7)
        a, model = ArrayList(), []
        for _ in range(2000):
            op = rng.choice(["ins", "ins", "insat", "del", "set"])
            if op == "ins":
                v = rng.randint(0, 99)
                a.insert(v)
                model.append(v)
            elif op == "insat":
                i, v = rng.randint(0, len(model)), rng.randint(0, 99)
                self.assertTrue(a.insert_at(i, v))
                model.insert(i, v)
            elif op == "del" and model:
                i = rng.randrange(len(model))
                self.assertTrue(a.delete_at(i))
                del model[i]
            elif op == "set" and model:
                i, v = rng.randrange(len(model)), rng.randint(0, 99)
                self.assertTrue(a.set(i, v))
                model[i] = v
            self.assertEqual(a.get_all(), model)
            self.assertEqual(len(a), len(model))
            self.assertLessEqual(len(a), a.kapasitas)

    def test_display_dan_is_empty(self):
        a = ArrayList()
        self.assertTrue(a.is_empty())
        a.insert("satu")
        self.assertFalse(a.is_empty())
        layar = _layar(a.display)
        self.assertIn("jumlah=1, kapasitas=4", layar)
        self.assertIn("[0] satu", layar)


# ======================================================================
# [BARU] LINKED LIST LENGKAP (search, delete berdasarkan kunci, insert_first)
# ======================================================================
class TestLinkedListLengkap(unittest.TestCase):
    def test_search_dengan_dan_tanpa_atribut(self):
        ll = LinkedList()
        for i in (1, 2, 3):
            ll.insert_last(_Obj(f"D{i}"))
        self.assertEqual(ll.search("D2", "id").id, "D2")
        self.assertIsNone(ll.search("D9", "id"))
        teks = LinkedList()
        for x in ("a", "b"):
            teks.insert_last(x)
        self.assertEqual(teks.search("b"), "b")
        self.assertIsNone(teks.search("z"))
        self.assertIsNone(LinkedList().search("a"))

    def test_insert_first_pada_list_kosong_dan_berisi(self):
        ll = LinkedList()
        ll.insert_first(1)
        self.assertIs(ll.head, ll.tail)
        ll.insert_first(0)
        ll.insert_last(2)
        self.assertEqual(ll.traverse(), [0, 1, 2])
        self.assertEqual((ll.head.data, ll.tail.data, len(ll)), (0, 2, 3))

    def test_delete_awal_tengah_akhir_dan_tidak_ada(self):
        ll = LinkedList()
        for x in range(1, 6):
            ll.insert_last(x)
        self.assertTrue(ll.delete(3))                                 # tengah
        self.assertEqual(ll.traverse(), [1, 2, 4, 5])
        self.assertTrue(ll.delete(1))                                 # awal
        self.assertEqual((ll.traverse(), ll.head.data), ([2, 4, 5], 2))
        self.assertTrue(ll.delete(5))                                 # akhir -> tail harus pindah
        self.assertEqual((ll.traverse(), ll.tail.data), ([2, 4], 4))
        self.assertIsNone(ll.tail.next)
        self.assertFalse(ll.delete(99))
        self.assertEqual(len(ll), 2)
        ll.insert_last(6)                                             # tail masih benar setelah hapus ujung
        self.assertEqual(ll.traverse(), [2, 4, 6])

    def test_delete_node_satu_satunya_mengosongkan_head_dan_tail(self):
        ll = LinkedList()
        ll.insert_last("x")
        self.assertTrue(ll.delete("x"))
        self.assertIsNone(ll.head)
        self.assertIsNone(ll.tail)
        self.assertTrue(ll.is_empty())
        ll.insert_last("y")                                           # masih bisa dipakai lagi
        self.assertEqual(ll.traverse(), ["y"])

    def test_delete_berdasarkan_atribut(self):
        ll = LinkedList()
        for i in (1, 2, 3):
            ll.insert_last(_Obj(f"D{i}"))
        self.assertTrue(ll.delete("D2", "id"))
        self.assertEqual([o.id for o in ll.traverse()], ["D1", "D3"])
        self.assertFalse(ll.delete("D2", "id"))

    def test_delete_last_memperbarui_tail_dan_panjang(self):
        ll = LinkedList()
        for x in (1, 2, 3):
            ll.insert_last(x)
        self.assertEqual(ll.delete_last(), 3)
        self.assertEqual((ll.tail.data, len(ll)), (2, 2))
        ll.insert_last(7)
        self.assertEqual(ll.traverse(), [1, 2, 7])

    def test_acak_sama_dengan_list_python_sebagai_pembanding(self):
        rng = random.Random(11)
        ll, model = LinkedList(), []
        for _ in range(2000):
            op = rng.choice(["last", "first", "dellast", "delkey"])
            if op == "last":
                v = rng.randint(1, 30)
                ll.insert_last(v)
                model.append(v)
            elif op == "first":
                v = rng.randint(1, 30)
                ll.insert_first(v)
                model.insert(0, v)
            elif op == "dellast":
                self.assertEqual(ll.delete_last(), model.pop() if model else None)
            else:
                v = rng.randint(1, 30)
                self.assertEqual(ll.delete(v), v in model)
                if v in model:
                    model.remove(v)
            self.assertEqual(ll.traverse(), model)
            self.assertEqual(len(ll), len(model))
            self.assertEqual(ll.tail.data if ll.tail else None, model[-1] if model else None)

    def test_display(self):
        ll = LinkedList()
        ll.insert_last("A")
        ll.insert_last("B")
        layar = _layar(ll.display)
        self.assertIn("LinkedList (2 node)", layar)
        self.assertIn("1. A", layar)
        self.assertIn("2. B", layar)


# ======================================================================
# [BARU] STACK & QUEUE BERBASIS NODE
# ======================================================================
class TestStackQueueBerbasisNode(unittest.TestCase):
    def test_stack_items_len_dan_peek(self):
        s = Stack()
        for x in (1, 2, 3):
            s.push(x)
        self.assertEqual(s.items, [1, 2, 3])                          # dasar -> puncak
        self.assertEqual((len(s), s.peek(), len(s)), (3, 3, 3))       # peek tidak menghapus
        s.pop()
        self.assertEqual((s.items, len(s)), ([1, 2], 2))

    def test_stack_bisa_dipakai_lagi_setelah_kosong(self):
        s = Stack()
        s.push("a")
        self.assertEqual(s.pop(), "a")
        self.assertTrue(s.is_empty())
        self.assertIsNone(s.peek())
        s.push("b")
        self.assertEqual((s.peek(), s.items), ("b", ["b"]))

    def test_stack_display_puncak_di_atas(self):
        s = Stack()
        for x in ("pertama", "kedua"):
            s.push(x)
        layar = _layar(s.display)
        self.assertIn("Stack (2 data)", layar)
        self.assertLess(layar.index("kedua"), layar.index("pertama"))

    def test_queue_items_len_dan_pointer_belakang_direset_saat_kosong(self):
        q = Queue()
        q.enqueue(1)
        q.enqueue(2)
        self.assertEqual((q.items, len(q)), ([1, 2], 2))
        q.dequeue()
        q.dequeue()
        self.assertTrue(q.is_empty())
        self.assertIsNone(q.front())
        q.enqueue(9)                                                  # pointer rear harus sudah direset
        q.enqueue(10)
        self.assertEqual((q.items, q.front()), ([9, 10], 9))

    def test_queue_display_depan_di_atas(self):
        q = Queue()
        for x in ("pertama", "kedua"):
            q.enqueue(x)
        layar = _layar(q.display)
        self.assertIn("Queue (2 data)", layar)
        self.assertLess(layar.index("pertama"), layar.index("kedua"))

    def test_acak_stack_dan_queue_sama_dengan_list_python(self):
        rng = random.Random(5)
        s, q, ms, mq = Stack(), Queue(), [], []
        for _ in range(2000):
            if rng.random() < 0.55:
                v = rng.randint(1, 99)
                s.push(v)
                ms.append(v)
                q.enqueue(v)
                mq.append(v)
            else:
                self.assertEqual(s.pop(), ms.pop() if ms else None)
                self.assertEqual(q.dequeue(), mq.pop(0) if mq else None)
            self.assertEqual((s.items, q.items), (ms, mq))
            self.assertEqual((len(s), len(q)), (len(ms), len(mq)))

    def test_data_besar_tidak_error(self):
        s, q = Stack(), Queue()
        for i in range(20000):
            s.push(i)
            q.enqueue(i)
        self.assertEqual((s.pop(), q.dequeue()), (19999, 0))
        self.assertEqual((len(s), len(q)), (19999, 19999))


# ======================================================================
# [BARU] BST ITERATIF (tanpa batas rekursi) + ANALISIS BENTUK
# ======================================================================
def _pre(n, out):
    if n:
        out.append(n.key_id)
        _pre(n.left, out)
        _pre(n.right, out)
    return out


def _in(n, out):
    if n:
        _in(n.left, out)
        out.append(n.key_id)
        _in(n.right, out)
    return out


def _post(n, out):
    if n:
        _post(n.left, out)
        _post(n.right, out)
        out.append(n.key_id)
    return out


def _pohon_7():
    t = BST()
    for k in (4, 2, 6, 1, 3, 5, 7):
        t.insert(f"K{k}", k)
    return t


class TestBSTIteratif(unittest.TestCase):
    def test_data_berurutan_melebihi_batas_rekursi_python(self):
        # Versi rekursif lama gagal (RecursionError) pada >= 1.000 data berurutan.
        n = 3000
        t = BST()
        for i in range(n):
            self.assertTrue(t.insert(f"P{i:05d}", i))
        self.assertEqual(len(t), n)
        self.assertEqual(t.tinggi(), n)                               # pohon miring: tinggi = jumlah node
        self.assertEqual(t.search(f"P{n - 1:05d}").data, n - 1)
        urut = t.inorder()
        self.assertEqual((len(urut), urut == sorted(urut)), (n, True))
        self.assertEqual(len(t.preorder()), n)
        self.assertEqual(len(t.postorder()), n)
        self.assertTrue(t.analisis_bentuk()["miring"])

    def test_data_acak_sepuluh_ribu(self):
        rng = random.Random(1)
        ids = [f"P{i:05d}" for i in range(1, 10001)]
        rng.shuffle(ids)
        t = BST()
        for k in ids:
            t.insert(k, k)
        self.assertEqual(len(t), 10000)
        self.assertEqual(t.inorder(), sorted(ids))
        self.assertTrue(all(t.search(k) is not None for k in ids[:500]))
        for k in ids[:5000]:
            self.assertTrue(t.delete(k))
        self.assertEqual((len(t), t.inorder()), (5000, sorted(ids[5000:])))

    def test_duplikat_diabaikan(self):
        t = BST()
        self.assertTrue(t.insert("P1", "a"))
        self.assertFalse(t.insert("P1", "b"))
        self.assertEqual((len(t), t.search("P1").data), (1, "a"))

    def test_delete_semua_kasus(self):
        t = BST()
        for k in ("P50", "P30", "P70", "P20", "P40", "P60", "P80", "P35"):
            t.insert(k, k)
        self.assertEqual(len(t), 8)
        self.assertTrue(t.delete("P20"))                              # daun
        self.assertTrue(t.delete("P40"))                              # satu anak (P35)
        self.assertEqual(t.search("P30").right.key_id, "P35")
        self.assertTrue(t.delete("P70"))                              # dua anak -> diganti penerus P80
        self.assertEqual(t.root.right.key_id, "P80")
        self.assertTrue(t.delete("P50"))                              # akar dengan dua anak
        self.assertEqual(t.root.key_id, "P60")                        # penerus inorder akar
        self.assertFalse(t.delete("P99"))
        self.assertEqual(len(t), 4)
        self.assertEqual(t.inorder(), ["P30", "P35", "P60", "P80"])
        for k in ("P30", "P35", "P60", "P80"):
            self.assertTrue(t.delete(k))
        self.assertIsNone(t.root)
        self.assertFalse(t.delete("P30"))                             # pohon kosong
        self.assertEqual((len(t), t.preorder(), t.inorder(), t.postorder()), (0, [], [], []))

    def test_traversal_iteratif_sama_dengan_rekursif_pada_pohon_acak(self):
        rng = random.Random(21)
        for _ in range(300):
            t = BST()
            for _ in range(rng.randint(0, 40)):
                k = f"P{rng.randint(1, 60):03d}"
                t.insert(k, k)
            for _ in range(rng.randint(0, 25)):
                t.delete(f"P{rng.randint(1, 60):03d}")
                self.assertEqual(t.preorder(), _pre(t.root, []))
            self.assertEqual(t.inorder(), _in(t.root, []))
            self.assertEqual(t.postorder(), _post(t.root, []))
            self.assertEqual(len(t), len(t.inorder()))

    def test_tinggi_dan_analisis_bentuk(self):
        kosong = BST()
        self.assertEqual(kosong.tinggi(), 0)
        info = kosong.analisis_bentuk()
        self.assertEqual((info["jumlah_node"], info["keterangan"]), (0, "Pohon kosong."))

        info = _pohon_7().analisis_bentuk()                           # seimbang sempurna
        self.assertEqual((info["tinggi"], info["tinggi_minimum"]), (3, 3))
        self.assertTrue(info["seimbang"])
        self.assertFalse(info["miring"])
        self.assertIn("SEIMBANG", info["keterangan"])

        miring = BST()
        for i in range(10):
            miring.insert(f"K{i:02d}", i)
        info = miring.analisis_bentuk()
        self.assertEqual((info["tinggi"], info["jumlah_node"]), (10, 10))
        self.assertTrue(info["miring"])
        self.assertFalse(info["seimbang"])
        self.assertIn("MIRING", info["keterangan"])

        satu = BST()
        satu.insert("A", 1)
        self.assertEqual((satu.tinggi(), satu.analisis_bentuk()["seimbang"]), (1, True))

    def test_tinggi_minimum_dan_pohon_acak_relatif_rendah(self):
        for n, minimum in ((1, 1), (2, 2), (7, 3), (8, 4), (100, 7), (1000, 10)):
            t = BST()
            for i in range(n):
                t.insert(f"K{i:04d}", i)
            self.assertEqual(t.analisis_bentuk()["tinggi_minimum"], minimum, n)
        rng = random.Random(1)
        ids = [f"P{i:04d}" for i in range(1, 1001)]
        rng.shuffle(ids)
        t = BST()
        for k in ids:
            t.insert(k, k)
        info = t.analisis_bentuk()
        self.assertFalse(info["miring"])
        self.assertLess(info["tinggi"], 40)                           # jauh dari 1000 (pohon miring)

    def test_bentuk_teks(self):
        self.assertEqual(BST().bentuk_teks(), "(pohon kosong)")
        baris = _pohon_7().bentuk_teks().split("\n")
        self.assertEqual(len(baris), 7)
        self.assertEqual(baris[3], "K4")                              # akar di tengah, tanpa indentasi
        self.assertEqual(baris[0].strip(), "(R) K7")                  # anak kanan di atas
        self.assertEqual(baris[6].strip(), "(L) K1")                  # anak kiri di bawah
        self.assertTrue(baris[0].startswith(" " * 8))                 # tingkat 2 menjorok 8 spasi
        terpotong = _pohon_7().bentuk_teks(maks_tingkat=1).split("\n")
        self.assertEqual(len(terpotong), 4)                           # K6, K4, K2 + catatan
        self.assertIn("tidak ditampilkan", terpotong[-1])


# ======================================================================
# [BARU] HASH TABLE: load factor, resizing, collision
# ======================================================================
class TestHashTableLengkap(unittest.TestCase):
    def test_nilai_awal_default(self):
        h = HashTable()
        self.assertEqual((h.size, h.max_load, h.count), (5, 0.75, 0))
        self.assertEqual(h.load_factor(), 0)

    def test_resize_terjadi_saat_load_factor_melebihi_batas(self):
        h = HashTable()
        for k in ("B01", "B02", "B03"):
            h.insert(k, k)
        self.assertEqual((h.size, len(h.resize_history)), (5, 0))     # 3/5 = 0,6 belum melebihi 0,75
        h.insert("B04", "B04")                                        # 4/5 = 0,8 > 0,75
        self.assertEqual((h.size, h.count), (10, 4))
        self.assertAlmostEqual(h.load_factor(), 0.4)
        m_lama, m_baru, n, lf = h.resize_history[0]
        self.assertEqual((m_lama, m_baru, n), (5, 10, 4))
        self.assertAlmostEqual(lf, 0.8)
        for k in ("B05", "B06", "B07", "B08"):
            h.insert(k, k)
        self.assertEqual(h.size, 20)                                  # 8/10 = 0,8 > 0,75
        self.assertEqual(len(h.resize_history), 2)

    def test_tepat_di_batas_tidak_resize(self):
        h = HashTable(size=4, max_load=0.75)
        for k in ("A", "B", "C"):
            h.insert(k, k)
        self.assertEqual(h.size, 4)                                   # 3/4 = 0,75 (tidak lebih)
        h.insert("D", "D")
        self.assertEqual(h.size, 8)

    def test_semua_data_tetap_ditemukan_setelah_resize(self):
        h = HashTable()
        kunci = [f"K{i:03d}" for i in range(300)]
        for i, k in enumerate(kunci):
            h.insert(k, i)
        self.assertGreater(len(h.resize_history), 5)
        self.assertLessEqual(h.load_factor(), h.max_load)
        for i, k in enumerate(kunci):
            self.assertEqual(h.search(k), i)
        self.assertIsNone(h.search("K999"))

    def test_collision_dan_rantai(self):
        h = HashTable(size=5, max_load=10)                            # resize ditunda agar collision terlihat
        for i in range(1, 8):
            h.insert(f"B0{i}", i)
        self.assertEqual((h.index_of("B01"), h.index_of("B06")), (3, 3))
        self.assertEqual(h.collisions(), [(3, ["B01", "B06"]), (4, ["B02", "B07"])])
        self.assertEqual((h.search("B01"), h.search("B06")), (1, 6))  # keduanya tetap ditemukan
        self.assertTrue(h.delete("B01"))                              # hapus kepala rantai
        self.assertEqual((h.search("B06"), h.search("B01")), (6, None))
        self.assertTrue(h.delete("B07"))                              # hapus ekor rantai
        self.assertEqual(h.collisions(), [])
        self.assertEqual(h.count, 5)
        self.assertFalse(h.delete("B07"))

    def test_hapus_tengah_rantai(self):
        h = HashTable(size=1, max_load=100)                           # semua kunci satu bucket
        for k in ("a", "b", "c"):
            h.insert(k, k)
        self.assertTrue(h.delete("b"))
        self.assertEqual((h.search("a"), h.search("b"), h.search("c")), ("a", None, "c"))
        self.assertEqual(h.collisions(), [(0, ["a", "c"])])

    def test_insert_mengembalikan_status_dan_update_tidak_menambah_jumlah(self):
        h = HashTable()
        self.assertTrue(h.insert("B01", "lama"))
        self.assertFalse(h.insert("B01", "baru"))
        self.assertEqual((h.count, h.search("B01")), (1, "baru"))

    def test_statistik(self):
        h = HashTable(size=5, max_load=10)
        for i in range(1, 8):
            h.insert(f"B0{i}", i)
        st = h.statistik()
        self.assertEqual((st["kapasitas"], st["jumlah_elemen"]), (5, 7))
        self.assertAlmostEqual(st["load_factor"], 1.4)
        self.assertEqual((st["bucket_terpakai"], st["bucket_kosong"]), (5, 0))
        self.assertEqual((st["rantai_terpanjang"], st["jumlah_collision"], st["jumlah_resize"]), (2, 2, 0))

    def test_fungsi_hash_polinomial_dan_peka_urutan(self):
        h = HashTable(size=1009)
        manual = 0
        for ch in "B12":
            manual = (manual * 31 + ord(ch)) % 1009
        self.assertEqual(h.index_of("B12"), manual)
        self.assertNotEqual(h.index_of("B12"), h.index_of("B21"))     # anagram tidak otomatis bertabrakan
        self.assertEqual(h.index_of("B12"), h.index_of("B12"))        # deterministik
        self.assertTrue(0 <= h.index_of("kunci apa saja") < 1009)

    def test_acak_sama_dengan_dict_sebagai_pembanding(self):
        rng = random.Random(9)
        h, model = HashTable(), {}
        for langkah in range(4000):
            k = f"K{rng.randint(1, 300)}"
            if rng.random() < 0.65:
                h.insert(k, langkah)
                model[k] = langkah
            else:
                self.assertEqual(h.delete(k), model.pop(k, None) is not None)
            self.assertEqual(h.count, len(model))
        for i in range(1, 301):
            self.assertEqual(h.search(f"K{i}"), model.get(f"K{i}"))
        self.assertLessEqual(h.load_factor(), h.max_load)

    def test_display(self):
        h = HashTable(size=5, max_load=10)
        for k in ("B01", "B06"):
            h.insert(k, k)
        layar = _layar(h.display)
        self.assertIn("n=2, m=5", layar)
        self.assertIn("[3] B01 -> B06", layar)
        self.assertIn("(kosong)", layar)


# ======================================================================
# [BARU] GRAPH: empat variasi (berarah/tidak, berbobot/tidak)
# ======================================================================
def _graph_empat(berarah, berbobot):
    g = Graph(berarah=berarah, berbobot=berbobot)
    for v in "ABCD":
        g.add_vertex(v)
    g.add_edge("A", "B", 4)
    g.add_edge("A", "C", 2)
    g.add_edge("B", "D", 5)
    g.add_edge("C", "D", 1)
    return g


class TestGraphVariasi(unittest.TestCase):
    def test_default_tidak_berarah_berbobot(self):
        g = Graph()
        self.assertEqual((g.berarah, g.berbobot), (False, True))
        self.assertEqual(g.jenis(), "tidak berarah, berbobot")

    def test_tidak_berarah_berbobot(self):
        g = _graph_empat(False, True)
        self.assertEqual(g.adj_list["B"], ["A", "D"])                 # tersimpan dua arah
        self.assertEqual((g.get_bobot("A", "B"), g.get_bobot("B", "A")), (4, 4))
        self.assertEqual((g.jumlah_vertex(), g.jumlah_edge()), (4, 4))
        self.assertEqual(g.daftar_sisi(), [("A", "B", 4), ("A", "C", 2), ("B", "D", 5), ("C", "D", 1)])
        self.assertEqual(g.bfs("D"), ["D", "B", "C", "A"])            # D dapat menjangkau semua

    def test_tidak_berarah_tidak_berbobot(self):
        g = _graph_empat(False, False)
        self.assertEqual(g.adj_list["B"], ["A", "D"])
        self.assertEqual(g.bobot, {})                                 # bobot tidak disimpan
        self.assertIsNone(g.get_bobot("A", "B"))
        self.assertEqual(g.jenis(), "tidak berarah, tidak berbobot")
        self.assertTrue(g.add_edge("A", "D", -7))                     # bobot diabaikan, tidak ditolak
        self.assertTrue(g.has_edge("D", "A"))

    def test_berarah_berbobot(self):
        g = _graph_empat(True, True)
        self.assertEqual(g.adj_list["B"], ["D"])                      # hanya satu arah
        self.assertEqual(g.adj_list["D"], [])
        self.assertEqual((g.get_bobot("A", "B"), g.get_bobot("B", "A")), (4, None))
        self.assertFalse(g.has_edge("B", "A"))
        self.assertEqual(g.jumlah_edge(), 4)
        self.assertEqual(g.bfs("A"), ["A", "B", "C", "D"])
        self.assertEqual(g.bfs("D"), ["D"])                           # D tidak punya jalan keluar
        self.assertEqual(g.dfs("D"), ["D"])
        self.assertEqual(g.jenis(), "berarah, berbobot")

    def test_berarah_tidak_berbobot(self):
        g = _graph_empat(True, False)
        self.assertEqual((g.adj_list["A"], g.bobot), (["B", "C"], {}))
        self.assertEqual(g.dfs("A"), ["A", "B", "D", "C"])
        self.assertEqual(g.jenis(), "berarah, tidak berbobot")

    def test_dua_arah_berarah_bisa_dibuat_terpisah(self):
        g = Graph(berarah=True, berbobot=True)
        g.add_vertex("A")
        g.add_vertex("B")
        g.add_edge("A", "B", 3)
        g.add_edge("B", "A", 9)
        self.assertEqual((g.get_bobot("A", "B"), g.get_bobot("B", "A")), (3, 9))
        self.assertEqual(g.jumlah_edge(), 2)

    def test_add_edge_menolak_kasus_tidak_valid(self):
        g = Graph()
        g.add_vertex("A")
        g.add_vertex("B")
        self.assertFalse(g.add_edge("A", "A", 3))                     # jalur ke diri sendiri
        self.assertFalse(g.add_edge("A", "Z", 3))                     # posko tidak ada
        self.assertFalse(g.add_edge("Z", "A", 3))
        self.assertFalse(g.add_edge("A", "B", 0))                     # bobot harus > 0
        self.assertFalse(g.add_edge("A", "B", -2))
        self.assertEqual((g.adj_list["A"], g.bobot), ([], {}))
        self.assertTrue(g.add_edge("A", "B", 2.5))
        self.assertTrue(g.add_edge("A", "B", 6))                      # perbarui bobot
        self.assertEqual((g.get_bobot("B", "A"), g.adj_list["A"]), (6, ["B"]))

    def test_remove_vertex_pada_graph_berarah_membuang_jalur_masuk_dan_keluar(self):
        g = _graph_empat(True, True)
        self.assertTrue(g.remove_vertex("B"))
        self.assertNotIn("B", g.adj_list)
        self.assertEqual(g.adj_list["A"], ["C"])                      # jalur masuk A->B ikut hilang
        self.assertTrue(all("B" not in pasangan for pasangan in g.bobot))
        self.assertEqual(g.jumlah_edge(), 2)

    def test_remove_edge_berarah_hanya_satu_arah(self):
        g = Graph(berarah=True)
        g.add_vertex("A")
        g.add_vertex("B")
        g.add_edge("A", "B", 1)
        g.add_edge("B", "A", 1)
        self.assertTrue(g.remove_edge("A", "B"))
        self.assertTrue(g.has_edge("B", "A"))
        self.assertFalse(g.has_edge("A", "B"))
        self.assertIsNone(g.get_bobot("A", "B"))

    def test_rename_vertex_pada_graph_berarah(self):
        g = _graph_empat(True, True)
        self.assertTrue(g.rename_vertex("B", "BB"))
        self.assertEqual(g.adj_list["A"], ["BB", "C"])
        self.assertEqual((g.get_bobot("A", "BB"), g.get_bobot("BB", "D")), (4, 5))
        self.assertEqual(g.bfs("A"), ["A", "BB", "C", "D"])

    def test_display(self):
        layar = _layar(_graph_empat(True, True).display)
        self.assertIn("Graph (berarah, berbobot): 4 simpul, 4 sisi", layar)
        self.assertIn("A -> B (4), C (2)", layar)
        self.assertIn("D -> (tidak ada tetangga)", layar)
        self.assertIn("A -> B, C", _layar(_graph_empat(False, False).display))

    def test_bfs_dfs_iteratif_sama_dengan_pembanding_rekursif_pada_graph_acak(self):
        rng = random.Random(33)
        for _ in range(400):
            berarah = rng.random() < 0.5
            n = rng.randint(1, 10)
            nama = [f"V{i}" for i in range(n)]
            g = Graph(berarah=berarah, berbobot=False)
            for v in nama:
                g.add_vertex(v)
            for _ in range(rng.randint(0, 22)):
                if n >= 2:
                    a, b = rng.sample(nama, 2)
                    g.add_edge(a, b)
            for awal in nama:
                # BFS pembanding (list biasa)
                urutan, antre, sudah = [], [awal], {awal}
                while antre:
                    v = antre.pop(0)
                    urutan.append(v)
                    for u in g.adj_list[v]:
                        if u not in sudah:
                            sudah.add(u)
                            antre.append(u)
                self.assertEqual(g.bfs(awal), urutan)

                # DFS pembanding (rekursif)
                hasil, kunjungi = [], set()

                def masuk(v):
                    kunjungi.add(v)
                    hasil.append(v)
                    for u in g.adj_list[v]:
                        if u not in kunjungi:
                            masuk(u)
                masuk(awal)
                self.assertEqual(g.dfs(awal), hasil)


# ======================================================================
# [BARU] MODELS: validasi, stok, jumlah distribusi
# ======================================================================
class TestModelsBaru(unittest.TestCase):
    def test_validasi_saat_objek_dibuat(self):
        kasus = [
            lambda: Penerima("", "A", 1, "X"),
            lambda: Penerima("P1", "   ", 1, "X"),
            lambda: Penerima("P1", "A", 0, "X"),
            lambda: Penerima("P1", "A", "3", "X"),
            lambda: Penerima("P1", "A", True, "X"),
            lambda: Penerima("P1", "A", 1, ""),
            lambda: Bantuan("B1", "J", -1, "S"),
            lambda: Bantuan("B1", "J", 1.5, "S"),
            lambda: Bantuan("B1", "", 1, "S"),
            lambda: Distribusi("D1", "P1", "B1", "t", jumlah=0),
            lambda: Distribusi("D1", "P1", "B1", "", jumlah=1),
            lambda: Posko("PSK-1", "N", ""),
            lambda: Relawan("", "N", "PSK-1"),
            lambda: Relawan("R1", "N", " "),
        ]
        for i, buat in enumerate(kasus):
            with self.subTest(kasus=i):
                with self.assertRaises(ValueError):
                    buat()

    def test_teks_dirapikan_dan_stok_nol_diizinkan(self):
        p = Penerima("  P1 ", " Nama ", 2, " Desa ")
        self.assertEqual((p.id_penerima, p.nama, p.lokasi), ("P1", "Nama", "Desa"))
        self.assertEqual(Bantuan("B1", "J", 0, "S").jumlah, 0)

    def test_kurangi_stok_menolak_jumlah_tidak_valid_tanpa_mengubah_stok(self):
        b = Bantuan("B01", "Sembako", 500, "Paket")
        for buruk in (-100, 0, 9999, "abc", 2.5, True, None):
            with self.subTest(jumlah=buruk):
                self.assertFalse(b.kurangi_stok(buruk))
                self.assertEqual(b.jumlah, 500)
        self.assertTrue(b.kurangi_stok(500))                          # tepat habis diizinkan
        self.assertEqual(b.jumlah, 0)
        self.assertFalse(b.kurangi_stok(1))

    def test_tambah_stok_menolak_jumlah_tidak_valid(self):
        b = Bantuan("B01", "Sembako", 10, "Paket")
        for buruk in (-5, 0, "5", 1.5, True):
            with self.subTest(jumlah=buruk):
                self.assertFalse(b.tambah_stok(buruk))
                self.assertEqual(b.jumlah, 10)
        self.assertTrue(b.tambah_stok(5))
        self.assertEqual(b.jumlah, 15)

    def test_distribusi_jumlah_dan_batalkan_idempoten(self):
        d = Distribusi("DST-001", "P001", "B01", "2026-12-04 10:00", jumlah=27)
        self.assertEqual(d.jumlah, 27)
        self.assertIn("B01 x27", str(d))
        self.assertEqual(Distribusi("D2", "P1", "B1", "t").jumlah, 1)  # default untuk pemanggilan lama
        self.assertEqual(d.status, "Selesai")
        self.assertTrue(d.batalkan())
        self.assertEqual(d.status, "Dibatalkan")
        self.assertFalse(d.batalkan())                                # kedua kali tidak berubah


# ======================================================================
# [BARU] DUMMY DATA: reproducible, ID adaptif, jenis bantuan
# ======================================================================
class TestDummyDataBaru(unittest.TestCase):
    def test_penerima_reproducible_dan_seed_berbeda_menghasilkan_data_berbeda(self):
        a = [str(p) for p in dummy_data.generate_dummy_penerima(100)]
        self.assertEqual(a, [str(p) for p in dummy_data.generate_dummy_penerima(100)])
        self.assertNotEqual(a, [str(p) for p in dummy_data.generate_dummy_penerima(100, seed=1)])
        self.assertEqual(len(a), 100)

    def test_random_global_tidak_terganggu(self):
        random.seed(5)
        x1 = random.random()
        random.seed(5)
        dummy_data.generate_dummy_penerima(50)
        dummy_data.generate_dummy_relawan(dummy_data.generate_dummy_posko(), 10)
        self.assertEqual(random.random(), x1)

    def test_lebar_id_menyesuaikan_jumlah_data(self):
        for n, awal, akhir in ((100, "P001", "P100"), (1000, "P0001", "P1000"), (10000, "P00001", "P10000")):
            with self.subTest(n=n):
                ids = [p.id_penerima for p in dummy_data.generate_dummy_penerima(n)]
                self.assertEqual((ids[0], ids[-1], len(set(ids))), (awal, akhir, n))
                self.assertEqual(ids, sorted(ids))

    def test_jumlah_nol_dan_negatif(self):
        self.assertEqual(dummy_data.generate_dummy_penerima(0), [])
        with self.assertRaises(ValueError):
            dummy_data.generate_dummy_penerima(-1)

    def test_bantuan_default_lima_dan_maksimal_sepuluh(self):
        lima = dummy_data.generate_dummy_bantuan()
        self.assertEqual([b.id_bantuan for b in lima], ["B01", "B02", "B03", "B04", "B05"])
        self.assertEqual(str(lima[0]), "[B01] Sembako Lengkap | Stok: 500 Paket")
        sepuluh = dummy_data.generate_dummy_bantuan(10)
        self.assertEqual(len({b.id_bantuan for b in sepuluh}), 10)
        self.assertEqual([str(b) for b in sepuluh[:5]], [str(b) for b in lima])
        for buruk in (0, 11, -1):
            with self.assertRaises(ValueError):
                dummy_data.generate_dummy_bantuan(buruk)

    def test_relawan_dibagi_merata_reproducible_dan_aman_tanpa_posko(self):
        posko = dummy_data.generate_dummy_posko()
        a = [str(r) for r in dummy_data.generate_dummy_relawan(posko, 15)]
        self.assertEqual(a, [str(r) for r in dummy_data.generate_dummy_relawan(posko, 15)])
        self.assertEqual(dummy_data.generate_dummy_relawan([], 15), [])
        self.assertEqual(dummy_data.generate_dummy_relawan(posko, 0), [])
        self.assertEqual(len(posko), 7)


# ======================================================================
# [BARU] PERBAIKAN ALUR DISTRIBUSI & UNDO (regresi bug yang ditemukan)
# ======================================================================
class TestPerbaikanDistribusi(unittest.TestCase):
    def setUp(self):
        self.s = buat_sistem()

    def _pastikan_tidak_ada_yang_berubah(self):
        self.assertEqual(len(self.s.antrean_penerima), 100)
        self.assertEqual(self.s.antrean_penerima.front().id_penerima, "P001")
        self.assertEqual(self.s.hash_bantuan.search("B01").jumlah, 500)
        self.assertEqual(len(self.s.riwayat_distribusi), 0)
        self.assertEqual(len(self.s.stack_undo), 0)

    def test_input_salah_tidak_membuat_penerima_hilang_dari_antrean(self):
        kasus = [(["B99"], "ID Bantuan tidak ditemukan"),
                 (["B01", "abc"], "Jumlah harus berupa angka"),
                 (["B01", "2.5"], "Jumlah harus berupa angka"),
                 (["B01", ""], "Jumlah harus berupa angka"),
                 (["B01", "0"], "Jumlah harus lebih dari 0"),
                 (["B01", "-100"], "Jumlah harus lebih dari 0"),
                 (["B01", "501"], "Stok bantuan tidak mencukupi"),
                 ([""], "ID Bantuan tidak ditemukan")]
        for masukan, pesan in kasus:
            with self.subTest(masukan=masukan):
                layar = jalankan(masukan, self.s.proses_distribusi)
                self.assertIn(pesan, layar)
                self.assertIn("Penerima tetap berada di antrean", layar)
                self._pastikan_tidak_ada_yang_berubah()

    def test_jumlah_negatif_tidak_lagi_menambah_stok(self):
        jalankan(["B01", "-100"], self.s.proses_distribusi)
        self.assertEqual(self.s.hash_bantuan.search("B01").jumlah, 500)    # dulu menjadi 600

    def test_stok_tepat_habis_diizinkan(self):
        layar = jalankan(["B04", "50"], self.s.proses_distribusi)
        self.assertIn(">> BERHASIL!", layar)
        self.assertEqual(self.s.hash_bantuan.search("B04").jumlah, 0)
        self.assertIn("Stok bantuan tidak mencukupi", jalankan(["B04", "1"], self.s.proses_distribusi))

    def test_distribusi_berhasil_menyimpan_objek_dengan_jumlah(self):
        jalankan(["B01", "27"], self.s.proses_distribusi)
        d = self.s.stack_undo.peek()
        self.assertIsInstance(d, Distribusi)
        self.assertEqual((d.id_distribusi, d.id_penerima, d.id_bantuan, d.jumlah, d.status),
                         ("DST-001", "P001", "B01", 27, "Selesai"))
        self.assertIs(self.s.riwayat_distribusi.traverse()[0], d)          # objek yang sama di Stack dan Linked List
        self.assertEqual(self.s.antrean_penerima.front().id_penerima, "P002")
        self.assertEqual(len(self.s.antrean_penerima), 99)

    def test_gagal_lalu_berhasil_melayani_penerima_yang_sama(self):
        jalankan(["B01", "abc"], self.s.proses_distribusi)
        jalankan(["B01", "10"], self.s.proses_distribusi)
        self.assertEqual(self.s.riwayat_distribusi.traverse()[0].id_penerima, "P001")
        self.assertEqual(self.s.antrean_penerima.front().id_penerima, "P002")

    def test_antrean_kosong(self):
        while not self.s.antrean_penerima.is_empty():
            self.s.antrean_penerima.dequeue()
        self.assertIn("Antrean kosong", jalankan([], self.s.proses_distribusi))

    def test_id_distribusi_bertambah(self):
        jalankan(["B01", "1"], self.s.proses_distribusi)
        jalankan(["B02", "1"], self.s.proses_distribusi)
        self.assertEqual([d.id_distribusi for d in self.s.riwayat_distribusi.traverse()], ["DST-001", "DST-002"])

    def test_undo_mengembalikan_stok_sesuai_jumlah_dan_mengubah_status(self):
        jalankan(["B02", "40"], self.s.proses_distribusi)
        d = self.s.stack_undo.peek()
        layar = jalankan([], self.s.batalkan_distribusi)
        self.assertIn("UNDO BERHASIL", layar)
        self.assertIn("status: Dibatalkan", layar)
        self.assertIn("40 stok dikembalikan ke Obat-obatan P3K", layar)
        self.assertEqual(d.status, "Dibatalkan")
        self.assertEqual(self.s.hash_bantuan.search("B02").jumlah, 200)
        self.assertEqual((len(self.s.riwayat_distribusi), len(self.s.stack_undo)), (0, 0))

    def test_undo_berurutan_lifo_dan_riwayat_dihapus_berdasarkan_id(self):
        jalankan(["B01", "5"], self.s.proses_distribusi)
        jalankan(["B02", "6"], self.s.proses_distribusi)
        jalankan(["B03", "7"], self.s.proses_distribusi)
        jalankan([], self.s.batalkan_distribusi)                           # membatalkan DST-003 dulu
        self.assertEqual([d.id_distribusi for d in self.s.riwayat_distribusi.traverse()], ["DST-001", "DST-002"])
        self.assertEqual(self.s.hash_bantuan.search("B03").jumlah, 1000)
        jalankan([], self.s.batalkan_distribusi)
        self.assertEqual([d.id_distribusi for d in self.s.riwayat_distribusi.traverse()], ["DST-001"])
        self.assertEqual((self.s.hash_bantuan.search("B01").jumlah, self.s.hash_bantuan.search("B02").jumlah),
                         (495, 200))

    def test_undo_memberi_petunjuk_penerima_tidak_kembali_ke_antrean(self):
        jalankan(["B01", "5"], self.s.proses_distribusi)
        layar = jalankan([], self.s.batalkan_distribusi)
        self.assertIn("tidak otomatis kembali ke antrean", layar)
        self.assertNotIn("P001", id_antrean(self.s))
        self.assertIn(">> BERHASIL!", jalankan(["P001"], self.s.masukkan_ke_antrean))

    def test_lihat_antrean_menampilkan_jumlah(self):
        self.assertIn("Jumlah penerima dalam antrean: 100", jalankan([], self.s.lihat_antrean))
        while not self.s.antrean_penerima.is_empty():
            self.s.antrean_penerima.dequeue()
        self.assertIn("Tidak ada antrean saat ini", jalankan([], self.s.lihat_antrean))

    def test_pencarian_bantuan_menampilkan_bucket_hash(self):
        layar = jalankan(["b02"], self.s.cari_bantuan_hash)
        self.assertIn("[B02] Obat-obatan P3K", layar)
        self.assertIn(f"bucket indeks {self.s.hash_bantuan.index_of('B02')} dari 10", layar)
        self.assertNotIn("bucket indeks", jalankan(["B99"], self.s.cari_bantuan_hash))

    def test_data_awal_memakai_hash_table_yang_di_resize(self):
        h = self.s.hash_bantuan
        self.assertEqual((h.count, h.size, len(h.resize_history)), (5, 10, 1))    # resize 5 -> 10 saat memuat data
        self.assertEqual(self.s.graph_posko.jenis(), "tidak berarah, berbobot")
        self.assertTrue(all(h.search(b.id_bantuan) is b for b in self.s.list_bantuan.get_all()))


# ======================================================================
# [BARU] KELOLA BANTUAN (Array + Hash Table) - menu 11
# ======================================================================
class TestKelolaBantuan(unittest.TestCase):
    def setUp(self):
        self.s = buat_sistem()

    def test_tambah_id_otomatis_masuk_array_dan_hash_sebagai_objek_sama(self):
        layar = jalankan(["", "Selimut", "400", "Lembar"], self.s.tambah_bantuan)
        self.assertIn(">> BERHASIL! Bantuan Selimut (B06) ditambahkan.", layar)
        b = self.s.list_bantuan.search("B06", "id_bantuan")
        self.assertEqual((b.jenis, b.jumlah, b.satuan), ("Selimut", 400, "Lembar"))
        self.assertIs(self.s.hash_bantuan.search("B06"), b)
        self.assertEqual(len(self.s.list_bantuan), 6)

    def test_tambah_id_manual_dinormalkan_dan_id_otomatis_berikutnya_melanjutkan(self):
        jalankan(["b20", "Tali", "3", "Gulung"], self.s.tambah_bantuan)
        self.assertIsNotNone(self.s.hash_bantuan.search("B20"))
        jalankan(["", "Terpal", "3", "Lembar"], self.s.tambah_bantuan)
        self.assertIsNotNone(self.s.hash_bantuan.search("B21"))

    def test_tambah_id_duplikat_ditolak(self):
        layar = jalankan(["b01"], self.s.tambah_bantuan)
        self.assertIn(">> GAGAL! ID B01 sudah digunakan.", layar)
        self.assertEqual(len(self.s.list_bantuan), 5)

    def test_tambah_validasi_stok(self):
        layar = jalankan(["", "Selimut", "abc", "-1", "0", "Lembar"], self.s.tambah_bantuan)
        self.assertIn("Masukkan angka bulat.", layar)
        self.assertIn("Angka tidak boleh kurang dari 0.", layar)
        self.assertEqual(self.s.hash_bantuan.search("B06").jumlah, 0)      # stok awal 0 diizinkan

    def test_hash_table_di_resize_saat_bantuan_bertambah(self):
        self.assertEqual(self.s.hash_bantuan.size, 10)
        jalankan(["", "X6", "1", "U"], self.s.tambah_bantuan)
        layar = jalankan(["", "X7", "1", "U"], self.s.tambah_bantuan)
        self.assertNotIn("di-resize", layar)                               # 7/10 = 0,7
        layar = jalankan(["", "X8", "1", "U"], self.s.tambah_bantuan)      # 8/10 = 0,8 > 0,75
        self.assertIn("Hash Table di-resize: kapasitas 10 -> 20", layar)
        self.assertEqual((self.s.hash_bantuan.size, len(self.s.hash_bantuan.resize_history)), (20, 2))
        for i in range(1, 9):
            self.assertIsNotNone(self.s.hash_bantuan.search(f"B{i:02d}"))

    def test_tambah_stok(self):
        layar = jalankan(["b04", "abc", "0", "25"], self.s.tambah_stok_bantuan)
        self.assertIn("Angka tidak boleh kurang dari 1.", layar)
        self.assertIn("Stok Tenda Darurat sekarang 75 Unit", layar)
        self.assertEqual(self.s.list_bantuan.search("B04", "id_bantuan").jumlah, 75)    # objek sama di Array
        self.assertIn(">> GAGAL! Bantuan B99 tidak ditemukan.", jalankan(["B99"], self.s.tambah_stok_bantuan))

    def test_ubah_data_bantuan(self):
        jalankan(["B01", "Sembako Premium", ""], self.s.ubah_bantuan)
        b = self.s.hash_bantuan.search("B01")
        self.assertEqual((b.jenis, b.satuan), ("Sembako Premium", "Paket"))
        jalankan(["B01", "", "Dus"], self.s.ubah_bantuan)
        self.assertEqual((b.jenis, b.satuan), ("Sembako Premium", "Dus"))
        self.assertIs(self.s.list_bantuan.search("B01", "id_bantuan"), b)
        self.assertIn(">> Tidak ada perubahan.", jalankan(["B01", "", ""], self.s.ubah_bantuan))
        self.assertIn("tidak ditemukan", jalankan(["B99"], self.s.ubah_bantuan))

    def test_hapus_bantuan(self):
        layar = jalankan(["B05"], self.s.hapus_bantuan)
        self.assertIn(">> BERHASIL! Bantuan Pakaian Layak Pakai (B05) dihapus.", layar)
        self.assertIsNone(self.s.hash_bantuan.search("B05"))
        self.assertIsNone(self.s.list_bantuan.search("B05", "id_bantuan"))
        self.assertEqual((self.s.hash_bantuan.count, len(self.s.list_bantuan)), (4, 4))
        self.assertIn("tidak ditemukan", jalankan(["B05"], self.s.hapus_bantuan))
        self.assertIsNotNone(self.s.hash_bantuan.search("B01"))            # data lain tidak terganggu

    def test_hapus_bantuan_yang_sudah_ada_di_riwayat_ditolak_kecuali_setelah_undo(self):
        jalankan(["B03", "5"], self.s.proses_distribusi)
        layar = jalankan(["B03"], self.s.hapus_bantuan)
        self.assertIn("sudah tercatat pada riwayat distribusi", layar)
        self.assertIsNotNone(self.s.hash_bantuan.search("B03"))
        jalankan([], self.s.batalkan_distribusi)
        self.assertIn(">> BERHASIL!", jalankan(["B03"], self.s.hapus_bantuan))

    def test_menu_kelola_bantuan(self):
        layar = jalankan(["x", "2", "0"], self.s.kelola_bantuan)
        self.assertIn("KELOLA BANTUAN", layar)
        self.assertIn("Pilihan tidak valid", layar)
        self.assertIn("DAFTAR BANTUAN", layar)
        self.assertIn("[B01] Sembako Lengkap", layar)
        layar = jalankan(["1", "", "Selimut", "400", "Lembar", "3", "B06", "10", "4", "B06", "", "Dus",
                          "5", "B06", "0"], self.s.kelola_bantuan)
        self.assertIn("Selimut (B06) ditambahkan", layar)
        self.assertIn("Bantuan Selimut (B06) dihapus", layar)


# ======================================================================
# [BARU] DEMONSTRASI STRUKTUR DATA - menu 12
# ======================================================================
class TestDemonstrasi(unittest.TestCase):
    def setUp(self):
        self.s = buat_sistem()

    def test_demo_linear(self):
        layar = jalankan([], self.s.demo_linear)
        for teks in ("kapasitas=8 (RESIZE 4 -> 8)", "kapasitas=16 (RESIZE 8 -> 16)",
                     "traversal        : DST-0 -> DST-A -> DST-B -> DST-C",
                     "delete('DST-B')  -> True", "delete_last()    -> DST-C",
                     "urutan pop: Distribusi-3, Distribusi-2, Distribusi-1", "LIFO",
                     "urutan dequeue: Penerima-1, Penerima-2, Penerima-3", "FIFO",
                     "Array penerima       : 100 data", "Queue antrean        : 100 penerima, terdepan = P001"):
            self.assertIn(teks, layar)

    def test_demo_bst(self):
        layar = jalankan([], self.s.demo_bst)
        for teks in ("Preorder  (Root-Left-Right): P050 P030 P020 P040 P070 P060 P080",
                     "Inorder   (Left-Root-Right): P020 P030 P040 P050 P060 P070 P080",
                     "Postorder (Left-Right-Root): P020 P040 P030 P060 P080 P070 P050",
                     "Pohon SEIMBANG", "Pohon MIRING (skewed): tinggi 100 = jumlah node 100",
                     "Mencari P100: 100 langkah", "Mencari P100: 7 langkah",
                     "100 langkah (miring) vs 7 langkah (seimbang)",
                     "delete('P030')"):
            self.assertIn(teks, layar)

    def test_demo_bst_tanpa_data(self):
        self.s.bst_penerima = BST()
        layar = jalankan([], self.s.demo_bst)
        self.assertIn("belum ada data penerima", layar)

    def test_demo_hash(self):
        layar = jalankan([], self.s.demo_hash)
        for teks in ("Indeks = 3 (sama dengan HashTable.index_of: True)",
                     "COLLISION di indeks 3: B01, B06", "COLLISION di indeks 4: B02, B07",
                     "load factor=1.40", "kapasitas 5 -> 10", "kapasitas 10 -> 20",
                     "insert B04: n=4, m=10, load factor=0.40", "[3] B01 -> B06",
                     "n=5, m=10", "Collision: 0 | resize sejak program berjalan: 1x"):
            self.assertIn(teks, layar)

    def test_demo_graph(self):
        layar = jalankan([], self.s.demo_graph)
        for teks in ("Jenis  : tidak berarah, berbobot", "Graph (tidak berarah, tidak berbobot)",
                     "Graph (berarah, berbobot)", "Graph (berarah, tidak berbobot)",
                     "BFS dari PSK-01: Posko Utama Terpadu -> Posko Darurat Utara",
                     "BFS dari D: D | DFS dari D: D", "D -> (tidak ada tetangga)"):
            self.assertIn(teks, layar)

    def test_demo_graph_tanpa_posko(self):
        s = buat_sistem_kosong()
        self.assertIn("belum ada posko", jalankan([], s.demo_graph))

    def test_demo_tidak_mengubah_data_aplikasi(self):
        def kondisi():
            s = self.s
            return (len(s.list_penerima), len(s.antrean_penerima), len(s.riwayat_distribusi), len(s.stack_undo),
                    s.hash_bantuan.count, s.hash_bantuan.size, len(s.hash_bantuan.resize_history),
                    s.graph_posko.jumlah_edge(), len(s.bst_penerima), s.bst_penerima.inorder())
        sebelum = kondisi()
        for demo in (self.s.demo_linear, self.s.demo_bst, self.s.demo_hash, self.s.demo_graph):
            jalankan([], demo)
        self.assertEqual(kondisi(), sebelum)

    def test_urutan_sisip_seimbang(self):
        self.assertEqual(self.s._urutan_sisip_seimbang([]), [])
        self.assertEqual(self.s._urutan_sisip_seimbang(["a"]), ["a"])
        urutan = self.s._urutan_sisip_seimbang(list("abcdefg"))
        self.assertEqual(urutan, ["d", "b", "f", "a", "c", "e", "g"])
        t = BST()
        for k in urutan:
            t.insert(k, k)
        self.assertEqual(t.tinggi(), 3)




# ======================================================================
# [BARU] BENCHMARK (benchmark.py) dan MENU 13
# ======================================================================
_JALANKAN_ASLI = benchmark.jalankan_benchmark   # disimpan sebelum ada tes yang mengganti (patch) fungsinya


def _senyap(*_):
    pass


class _JamPalsu:
    """Pengganti time.perf_counter(): waktu hanya bergerak ketika tes memajukannya."""
    def __init__(self):
        self.sekarang = 0.0

    def __call__(self):
        return self.sekarang


class TestBenchmarkPengukur(unittest.TestCase):
    def test_eksponen_dan_kelas_pada_data_sintetis(self):
        ukuran = (100, 1000, 10000)
        kasus = (({100: 1e-3, 1000: 1e-3, 10000: 1e-3}, 0.0, "A"),       # konstan
                 ({100: 1e-3, 1000: 1e-2, 10000: 1e-1}, 1.0, "B"),       # linear
                 ({100: 1e-3, 1000: 1e-1, 10000: 10.0}, 2.0, "C"))       # kuadratik
        for data, harapan, kelas in kasus:
            with self.subTest(eksponen=harapan):
                k = benchmark.eksponen(data, ukuran)
                self.assertAlmostEqual(k, harapan)
                self.assertEqual(benchmark.kelas_eksponen(k), kelas)

    def test_batas_kelas(self):
        for k, kelas in ((0.0, "A"), (0.59, "A"), (0.6, "B"), (1.15, "B"), (1.49, "B"), (1.5, "C"), (2.4, "C")):
            with self.subTest(k=k):
                self.assertEqual(benchmark.kelas_eksponen(k), kelas)

    def test_eksponen_tidak_bermakna_jika_rentang_kurang_dari_10x(self):
        self.assertIsNone(benchmark.eksponen({100: 1.0, 900: 9.0}, (100, 900)))
        self.assertIsNotNone(benchmark.eksponen({100: 1.0, 1000: 9.0}, (100, 1000)))

    def test_waktu_nol_tidak_membagi_nol(self):
        self.assertTrue(math.isfinite(benchmark.eksponen({100: 0.0, 10000: 1.0}, (100, 10000))))
        self.assertTrue(math.isfinite(benchmark.eksponen({100: 0.0, 10000: 0.0}, (100, 10000))))

    def _sintetis(self, data, ukuran=(100, 1000, 10000)):
        return {"ukuran": ukuran,
                "waktu": {kode: {st: dict(data) for st in benchmark.STRUKTUR} for kode, _ in benchmark.OPERASI}}

    def test_penilaian_mendeteksi_ketidaksesuaian_dengan_teori(self):
        # Semua struktur dibuat tumbuh LINEAR: yang secara teori konstan/logaritmik/kuadratik harus BEDA.
        nilai = benchmark.nilai_kesesuaian(self._sintetis({100: 1e-3, 1000: 1e-2, 10000: 1e-1}))
        indeks = {(p["operasi"], p["struktur"]): p for p in nilai}
        self.assertEqual(len(nilai), len(benchmark.OPERASI) * len(benchmark.STRUKTUR))
        for kunci in (("search_ada", "HashTable"), ("search_ada", "BST (acak)"), ("delete", "BST (seimbang)"),
                      ("insert", "BST (urut)")):
            self.assertTrue(indeks[kunci]["status"].startswith("BEDA"), kunci)
        for kunci in (("search_ada", "ArrayList"), ("delete", "LinkedList"), ("insert", "HashTable"),
                      ("insert", "BST (acak)"), ("search_tidak_ada", "BST (urut)")):
            self.assertTrue(indeks[kunci]["status"].startswith("SEJALAN"), kunci)

    def test_penilaian_menandai_waktu_sangat_kecil_dan_rentang_sempit(self):
        kecil = benchmark.nilai_kesesuaian(self._sintetis({100: 5e-6, 1000: 5e-5, 10000: 5e-4}))
        self.assertTrue(all("rentan derau" in p["status"] for p in kecil))
        cukup = benchmark.nilai_kesesuaian(self._sintetis({100: 1e-3, 1000: 1e-2, 10000: 1e-1}))
        self.assertFalse(any("rentan derau" in p["status"] for p in cukup))
        sempit = benchmark.nilai_kesesuaian(self._sintetis({100: 1e-3, 500: 5e-3}, ukuran=(100, 500)))
        self.assertTrue(all(p["status"].startswith("n/a") and p["eksponen"] is None for p in sempit))

    def _ukur(self, durasi, ulang, batas=1e9):
        jam = _JamPalsu()
        catat = {"siap": 0, "jalan": 0}

        def siapkan():
            catat["siap"] += 1
            return catat["siap"]

        def jalankan(obj):
            jam.sekarang += durasi[catat["jalan"] % len(durasi)]
            catat["jalan"] += 1
            return f"hasil{catat['jalan']}"

        with patch.object(benchmark.time, "perf_counter", jam), patch.object(benchmark, "BATAS_DETIK", batas):
            keluaran = benchmark.ukur(siapkan, jalankan, ulang)
        return keluaran, catat

    def test_ukur_mengambil_median_dan_mengembalikan_objek_dan_hasil_terakhir(self):
        (median, obj, hasil), catat = self._ukur([3.0, 1.0, 2.0], 3)
        self.assertEqual(median, 2.0)
        self.assertEqual((catat["siap"], catat["jalan"]), (3, 3))          # siapkan() dipanggil tiap ulangan
        self.assertEqual((obj, hasil), (3, "hasil3"))
        (median, _, _), _ = self._ukur([1.0, 2.0, 3.0, 4.0], 4)
        self.assertEqual(median, 2.5)                                       # median untuk jumlah genap
        (median, _, _), _ = self._ukur([1.0, 1.0, 10.0], 3)
        self.assertEqual(median, 1.0)                                       # lonjakan sesaat tidak ikut terbawa (bukan rata-rata)

    def test_ukur_berhenti_dini_jika_terlalu_lama_tetapi_minimal_tiga_ulangan(self):
        _, catat = self._ukur([1.0], 10, batas=2.5)
        self.assertEqual(catat["jalan"], benchmark.MINIMAL_ULANG)
        _, catat = self._ukur([1.0], 10)                                    # batas tidak terlampaui
        self.assertEqual(catat["jalan"], 10)
        _, catat = self._ukur([1.0], 2, batas=0.0)                          # ulang < minimum: ikut ulang
        self.assertEqual(catat["jalan"], 2)

    def test_garbage_collector_dimatikan_saat_ukur_dan_selalu_dipulihkan(self):
        status = []
        gc.enable()
        benchmark.ukur(lambda: None, lambda x: status.append(gc.isenabled()), 2)
        self.assertEqual(status, [False, False])                            # mati selama operasi diukur
        self.assertTrue(gc.isenabled())                                     # hidup lagi sesudahnya
        with self.assertRaises(ZeroDivisionError):
            benchmark.ukur(lambda: None, lambda x: 1 / 0, 2)
        self.assertTrue(gc.isenabled())                                     # tetap dipulihkan walau error
        gc.disable()
        try:
            benchmark.ukur(lambda: None, lambda x: None, 1)
            self.assertFalse(gc.isenabled())                                # jika semula mati, tetap mati
        finally:
            gc.enable()


class TestBenchmarkDataUji(unittest.TestCase):
    def test_reproducible_dan_kunci_unik(self):
        a, b = benchmark.DataUji(1000, 50), benchmark.DataUji(1000, 50)
        self.assertEqual((a.kunci_ada, a.kunci_hapus), (b.kunci_ada, b.kunci_hapus))
        self.assertEqual([p.id_penerima for p in a.urutan_acak], [p.id_penerima for p in b.urutan_acak])
        self.assertEqual((len(set(a.kunci_ada)), len(set(a.kunci_hapus)), a.k), (50, 50, 50))
        self.assertNotEqual(benchmark.DataUji(1000, 50, seed=1).kunci_ada, a.kunci_ada)

    def test_kunci_tidak_ada_benar_benar_tidak_ada(self):
        d = benchmark.DataUji(500, 30)
        semua = {p.id_penerima for p in d.records}
        self.assertTrue(all(k in semua for k in d.kunci_ada))
        self.assertFalse(any(k in semua for k in d.kunci_tidak_ada))
        self.assertEqual(len(d.kunci_tidak_ada), d.k)

    def test_jumlah_operasi_dibatasi_setengah_data(self):
        self.assertEqual([benchmark.DataUji(n, 50).k for n in (2, 3, 10, 100, 1000)], [1, 1, 5, 50, 50])

    def test_urutan_acak_dan_seimbang_adalah_permutasi_data(self):
        d = benchmark.DataUji(300, 20)
        urut = [p.id_penerima for p in d.records]
        self.assertEqual(urut, sorted(urut))
        for susunan in (d.urutan_acak, d.urutan_seimbang):
            self.assertEqual(sorted(p.id_penerima for p in susunan), urut)
        self.assertNotEqual([p.id_penerima for p in d.urutan_acak], urut)

    def test_urutan_sisip_seimbang(self):
        self.assertEqual(benchmark.urutan_sisip_seimbang([]), [])
        self.assertEqual(benchmark.urutan_sisip_seimbang(["a"]), ["a"])
        self.assertEqual(benchmark.urutan_sisip_seimbang(list("abcdefg")), ["d", "b", "f", "a", "c", "e", "g"])

    def test_urutan_seimbang_menghasilkan_bst_setinggi_minimum(self):
        for n in (7, 100, 1000):
            d = benchmark.DataUji(n, 5)
            info = benchmark.bangun("BST (seimbang)", d).analisis_bentuk()
            with self.subTest(n=n):
                self.assertEqual(info["tinggi"], info["tinggi_minimum"])
                self.assertTrue(info["seimbang"])
        self.assertTrue(benchmark.bangun("BST (urut)", benchmark.DataUji(100, 5)).analisis_bentuk()["miring"])

    def test_semua_struktur_dibangun_dicari_dan_dihapus_dengan_benar(self):
        d = benchmark.DataUji(200, 20)
        for st in benchmark.STRUKTUR:
            with self.subTest(struktur=st):
                s = benchmark.bangun(st, d)
                self.assertEqual(benchmark.jumlah_isi(st, s), 200)
                self.assertEqual(benchmark.PENCARI[st](s, d.kunci_ada), d.k)
                self.assertEqual(benchmark.PENCARI[st](s, d.kunci_tidak_ada), 0)
                self.assertEqual(benchmark.PENGHAPUS[st](s, d.kunci_hapus), d.k)
                self.assertEqual(benchmark.jumlah_isi(st, s), 200 - d.k)
                self.assertEqual(benchmark.PENCARI[st](s, d.kunci_hapus), 0)      # yang dihapus benar-benar hilang
                kosong = benchmark._kosong(st)
                benchmark.ISI[st](kosong, benchmark._urutan_insert(st, d))
                self.assertEqual(benchmark.jumlah_isi(st, kosong), 200)

    def test_tabel_teori_lengkap(self):
        for kode, _ in benchmark.OPERASI:
            self.assertEqual(set(benchmark.TEORI[kode]), set(benchmark.STRUKTUR))
            for notasi, kelas in benchmark.TEORI[kode].values():
                self.assertTrue(notasi.startswith("O("))
                self.assertIn(kelas, ("A", "B", "C"))
        pasangan = {(baris[0], baris[1]) for baris in benchmark.TABEL_BIG_O}
        for struktur in ("Array/List", "Linked List", "BST", "Hash Table"):
            for operasi in ("Insert", "Search", "Delete"):
                self.assertIn((struktur, operasi), pasangan)
        for baris in benchmark.TABEL_BIG_O:
            self.assertEqual(len(baris), 6)
            self.assertTrue(all(sel.startswith("O(") for sel in baris[2:5]))


class TestBenchmarkHasil(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.hasil = _JALANKAN_ASLI((100, 1000), 2, log=_senyap)

    def test_bentuk_hasil_dan_semua_waktu_valid(self):
        h = self.hasil
        self.assertEqual((h["ukuran"], h["jumlah_operasi"], h["ulang"], h["seed"]), ((100, 1000), 50, 2, 2026))
        for kode, _ in benchmark.OPERASI:
            for st in benchmark.STRUKTUR:
                for n in h["ukuran"]:
                    t = h["waktu"][kode][st][n]
                    self.assertTrue(0 < t < 60, (kode, st, n, t))
        for kunci, jumlah_struktur in (("antrean", 2), ("undo", 3)):
            self.assertEqual(len(h["fitur"][kunci]), jumlah_struktur)
            for data in h["fitur"][kunci].values():
                self.assertTrue(all(0 < data[n] < 60 for n in h["ukuran"]))
        self.assertEqual(set(h["memori"]), {"ArrayList", "LinkedList", "Stack", "Queue", "BST", "HashTable"})
        self.assertIn("python", h["lingkungan"])

    def test_perbedaan_besar_antar_struktur_terlihat(self):
        w, n = self.hasil["waktu"], 1000
        self.assertGreater(w["insert"]["BST (urut)"][n], 3 * w["insert"]["BST (acak)"][n])          # pohon miring
        self.assertGreater(w["search_ada"]["ArrayList"][n], 3 * w["search_ada"]["HashTable"][n])
        self.assertGreater(w["search_ada"]["BST (urut)"][n], 3 * w["search_ada"]["BST (seimbang)"][n])
        self.assertGreater(w["search_tidak_ada"]["LinkedList"][n], 3 * w["search_tidak_ada"]["HashTable"][n])
        self.assertGreater(w["delete"]["LinkedList"][n], 3 * w["delete"]["HashTable"][n])
        antrean, undo = self.hasil["fitur"]["antrean"], self.hasil["fitur"]["undo"]
        self.assertGreater(antrean["ArrayList (delete_at(0))"][n], 3 * antrean["Queue (berbasis node)"][n])
        self.assertGreater(undo["LinkedList (delete_last)"][n], 3 * undo["Stack (pop)"][n])

    def test_bentuk_bst(self):
        for n in (100, 1000):
            bentuk = self.hasil["bentuk"][n]
            self.assertEqual(set(bentuk), {"BST (urut)", "BST (acak)", "BST (seimbang)"})
            self.assertEqual(bentuk["BST (urut)"]["tinggi"], n)
            self.assertTrue(bentuk["BST (urut)"]["miring"])
            self.assertEqual(bentuk["BST (seimbang)"]["tinggi"], bentuk["BST (seimbang)"]["tinggi_minimum"])
            self.assertFalse(bentuk["BST (acak)"]["miring"])
            self.assertLess(bentuk["BST (acak)"]["tinggi"], n // 4)

    def test_memori(self):
        m = self.hasil["memori"]
        for nama in m:
            self.assertTrue(all(m[nama][n] > 0 for n in (100, 1000)), nama)
        self.assertLess(m["ArrayList"][1000] * 3, m["LinkedList"][1000])       # array jauh lebih hemat dari node
        for nama in ("Stack", "Queue"):                                        # kelas Node yang sama
            self.assertAlmostEqual(m[nama][1000] / m["LinkedList"][1000], 1.0, delta=0.1)
        for nama in ("LinkedList", "Stack", "Queue", "BST"):                   # tumbuh kira-kira linear
            self.assertTrue(8 < m[nama][1000] / m[nama][100] < 12, nama)
        for nama in ("BST", "HashTable"):
            self.assertGreaterEqual(m[nama][1000], 0.9 * m["LinkedList"][1000])

    def test_jalankan_benchmark_menormalkan_dan_memvalidasi_argumen(self):
        h = _JALANKAN_ASLI((200, 100, 200), 1, 10, log=_senyap)
        self.assertEqual((h["ukuran"], h["jumlah_operasi"]), ((100, 200), 10))
        for argumen in ({"ukuran": ()}, {"ukuran": (1,)}, {"ukuran": (100,), "ulang": 0},
                        {"ukuran": (100,), "jumlah_operasi": 0}):
            with self.subTest(argumen=argumen):
                with self.assertRaises(ValueError):
                    _JALANKAN_ASLI(log=_senyap, **argumen)

    def test_laporan_memuat_semua_bagian_bab_v(self):
        layar = _layar(benchmark.cetak_laporan, self.hasil)
        for teks in ("5.1 ANALISIS BIG-O", "5.3 PENGUKURAN WAKTU EKSEKUSI", "KESESUAIAN HASIL UKUR DENGAN ANALISIS BIG-O",
                     "BENTUK BST", "5.2 PERBANDINGAN STRUKTUR DATA", "FITUR 1", "FITUR 2", "FITUR 3", "FITUR 4",
                     "5.4 PENGGUNAAN MEMORI", "Python     :", "Prosesor   :", "median dari maksimal 2 pengulangan",
                     "total 50 operasi", "100, 1.000 record", "[INSERT:", "[DELETE:", "Eksponen"):
            self.assertIn(teks, layar)
        self.assertEqual(layar.count("(pilihan awal)"), 4)                  # satu per fitur
        self.assertTrue(("Semua hasil pengukuran sejalan" in layar) or ("baris BEDA" in layar))
        self.assertTrue(all(ord(c) < 128 for c in layar), "laporan harus ASCII agar aman di konsol Windows")

    def test_laporan_satu_ukuran_tidak_error(self):
        h = _JALANKAN_ASLI((200,), 1, log=_senyap)
        layar = _layar(benchmark.cetak_laporan, h)
        self.assertIn("n/a (rentang ukuran < 10x)", layar)
        self.assertIn("200 data", layar)

    def test_csv(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "hasil.csv")
            self.assertEqual(benchmark.simpan_csv(self.hasil, path), path)
            with open(path, encoding="utf-8", newline="") as f:
                baris = list(csv.reader(f))
            with open(path, encoding="utf-8") as f:
                isi = f.read()
        self.assertEqual(baris[0], ["bagian", "operasi", "struktur", "ukuran_data", "nilai", "satuan"])
        self.assertEqual(len(baris) - 1, 4 * 6 * 2 + 5 * 2 + 6 * 2 + 3 * 2)
        self.assertEqual({r[0] for r in baris[1:]}, {"waktu", "fitur", "memori", "bentuk_bst"})
        self.assertEqual({r[5] for r in baris[1:]}, {"detik", "byte", "tingkat"})
        self.assertTrue(all(float(r[4]) >= 0 for r in baris[1:]))
        self.assertTrue(all(ord(c) < 128 for c in isi))
        cocok = [r for r in baris if r[:4] == ["waktu", "search_ada", "HashTable", "1000"]]
        self.assertEqual(len(cocok), 1)
        self.assertAlmostEqual(float(cocok[0][4]), self.hasil["waktu"]["search_ada"]["HashTable"][1000], places=8)

    @unittest.skipUnless(MATPLOTLIB_ADA, "matplotlib belum terpasang")
    def test_grafik_png(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(visualisasi, "FOLDER_GAMBAR", os.path.join(tmp, "g")):
            path = benchmark.buat_grafik(self.hasil)
            self.assertEqual(sorted(os.path.basename(p) for p in path),
                             ["grafik_memori.png", "grafik_perbandingan_fitur.png", "grafik_waktu_eksekusi.png"])
            for p in path:
                self.assertTrue(p.startswith(os.path.join(tmp, "g")))
                with open(p, "rb") as f:
                    self.assertEqual(f.read(8), b"\x89PNG\r\n\x1a\n")
                self.assertGreater(os.path.getsize(p), 5000)

    def test_grafik_mengembalikan_none_tanpa_matplotlib(self):
        import builtins
        asli = builtins.__import__

        def tolak(nama, *a, **k):
            if nama.startswith("matplotlib"):
                raise ImportError("simulasi: matplotlib tidak terpasang")
            return asli(nama, *a, **k)

        with patch("builtins.__import__", tolak):
            self.assertIsNone(benchmark.buat_grafik(self.hasil))


class TestBenchmarkFormat(unittest.TestCase):
    def test_pemformat_angka(self):
        self.assertEqual((benchmark._fmt_n(100), benchmark._fmt_n(10000), benchmark._fmt_n(1234567)),
                         ("100", "10.000", "1.234.567"))
        self.assertEqual((benchmark._fmt_detik(0.5), benchmark._fmt_detik(1.8724631)), ("0.500000", "1.872463"))
        self.assertEqual((benchmark._fmt_byte(2048), benchmark._fmt_byte(3 * 1024 * 1024)), ("2.0 KB", "3.00 MB"))

    def test_banding_terhadap_pilihan_awal(self):
        self.assertEqual(benchmark._banding(10.0, 1.0), "10.0x lebih lambat")
        self.assertEqual(benchmark._banding(1.0, 4.0), "4.0x lebih cepat")
        self.assertEqual(benchmark._banding(1.02, 1.0), "setara")
        self.assertEqual(benchmark._banding(0.97, 1.0), "setara")
        self.assertEqual(benchmark._banding(1.04, 1.0), "setara")               # tepat di bawah ambang 1,05
        self.assertEqual(benchmark._banding(1.2, 1.0), "1.2x lebih lambat")     # di antara 1,05 dan 1,5 tetap dilaporkan
        self.assertEqual(benchmark._banding(0.9, 1.0), "1.1x lebih cepat")      # di bawah ambang 0,95
        self.assertEqual(benchmark._banding(0.96, 1.0), "setara")
        self.assertEqual(benchmark._banding(0.0, 0.0), "setara")                # timer kasar: dua-duanya nol
        self.assertEqual(benchmark._banding(5.0, 0.0), "5000000000000.0x lebih lambat")   # pembanding nol: tidak error
        self.assertTrue(benchmark._banding(0.0, 5.0).endswith("x lebih cepat"))             # waktu nol: tidak error

    def test_tabel_teks_rapi(self):
        layar = _layar(benchmark._tabel, ("Nama", "Nilai"), [("a", 1), ("panjang sekali", 12345)], (1,))
        baris = layar.splitlines()
        self.assertEqual(len(baris), 4)
        self.assertEqual(len({len(b) for b in baris}), 1)                      # semua baris sama lebar
        self.assertTrue(baris[2].endswith("    1"))                             # kolom angka rata kanan


class TestBenchmarkCLI(unittest.TestCase):
    def _main(self, argv):
        keluar = io.StringIO()
        with redirect_stdout(keluar):
            kode = benchmark.main(argv)
        return kode, keluar.getvalue()

    def test_cepat_tanpa_grafik_hanya_menulis_csv(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(visualisasi, "FOLDER_GAMBAR", os.path.join(tmp, "g")):
            path = os.path.join(tmp, "h.csv")
            kode, layar = self._main(["--cepat", "--tanpa-grafik", "--csv", path])
            self.assertEqual(kode, 0)
            self.assertTrue(os.path.exists(path))
            self.assertFalse(os.path.exists(os.path.join(tmp, "g")))
            self.assertIn("Grafik : dilewati", layar)
            self.assertIn("100, 1.000 record", layar)
            self.assertIn("median dari maksimal 3 pengulangan", layar)

    @unittest.skipUnless(MATPLOTLIB_ADA, "matplotlib belum terpasang")
    def test_dengan_grafik(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(visualisasi, "FOLDER_GAMBAR", os.path.join(tmp, "g")):
            kode, layar = self._main(["--ukuran", "100,1000", "--ulang", "2", "--operasi", "10",
                                      "--csv", os.path.join(tmp, "h.csv")])
            self.assertEqual(kode, 0)
            self.assertEqual(layar.count("Grafik : "), 3)
            self.assertEqual(len(os.listdir(os.path.join(tmp, "g"))), 3)
            self.assertIn("total 10 operasi", layar)

    def test_tanpa_matplotlib_memberi_petunjuk(self):
        import builtins
        asli = builtins.__import__

        def tolak(nama, *a, **k):
            if nama.startswith("matplotlib"):
                raise ImportError("simulasi")
            return asli(nama, *a, **k)

        with tempfile.TemporaryDirectory() as tmp:
            with patch("builtins.__import__", tolak):
                kode, layar = self._main(["--cepat", "--csv", os.path.join(tmp, "h.csv")])
        self.assertEqual(kode, 0)
        self.assertIn("pip install matplotlib", layar)

    def test_argumen_tidak_valid(self):
        with tempfile.TemporaryDirectory() as tmp:
            kode, layar = self._main(["--ukuran", "1", "--csv", os.path.join(tmp, "h.csv")])
            self.assertEqual(kode, 2)
            self.assertIn("Pengaturan tidak valid: Ukuran data minimal 2", layar)
            self.assertFalse(os.path.exists(os.path.join(tmp, "h.csv")))        # tidak ada file setengah jadi
        with redirect_stderr(io.StringIO()) as galat:
            with self.assertRaises(SystemExit) as konteks:
                benchmark.main(["--ukuran", "abc"])
        self.assertEqual(konteks.exception.code, 2)
        self.assertIn("Format --ukuran", galat.getvalue())

    def test_peringatan_ukuran_terlalu_besar(self):
        with patch.object(benchmark, "jalankan_benchmark", side_effect=ValueError("dihentikan tes")):
            kode, layar = self._main(["--ukuran", "30000"])
        self.assertEqual(kode, 2)
        self.assertIn("Peringatan: BST (urut) bersifat O(n^2)", layar)

    def test_csv_default_ada_di_folder_project(self):
        self.assertEqual(os.path.dirname(benchmark.FILE_CSV), os.path.dirname(os.path.abspath(benchmark.__file__)))
        self.assertEqual(os.path.basename(benchmark.FILE_CSV), "hasil_benchmark.csv")


class TestMenuBenchmark(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.hasil_kecil = _JALANKAN_ASLI((100, 1000), 1, log=_senyap)

    def setUp(self):
        self.s = buat_sistem()

    def _patch_semua(self):
        """Mengganti benchmark berat dan penulisan file dengan tiruan; mengembalikan (jalan, csv, grafik)."""
        jalan = patch.object(benchmark, "jalankan_benchmark", return_value=self.hasil_kecil)
        simpan = patch.object(benchmark, "simpan_csv", return_value="/tmp/hasil_benchmark.csv")
        grafik = patch.object(benchmark, "buat_grafik", return_value=["/tmp/a.png", "/tmp/b.png", "/tmp/c.png"])
        return jalan, simpan, grafik

    def test_submenu_dan_pilihan_tidak_valid(self):
        layar = jalankan(["x", "0"], self.s.menu_benchmark)
        self.assertIn("--- ANALISIS KINERJA (BENCHMARK) ---", layar)
        self.assertIn("1. Cepat", layar)
        self.assertIn("2. Lengkap", layar)
        self.assertIn("Pilihan tidak valid", layar)

    def test_mode_cepat_tidak_menyimpan_apa_pun(self):
        jalan, simpan, grafik = self._patch_semua()
        with jalan as m_jalan, simpan as m_csv, grafik as m_grafik:
            layar = jalankan(["1", "0"], self.s.menu_benchmark)
        m_jalan.assert_called_once_with((100, 1000), 3)
        m_csv.assert_not_called()
        m_grafik.assert_not_called()
        self.assertIn("HASIL BENCHMARK", layar)
        self.assertIn("Mode cepat: hasil tidak disimpan", layar)
        self.assertNotIn(">> CSV", layar)

    def test_mode_lengkap_menyimpan_csv_dan_grafik(self):
        jalan, simpan, grafik = self._patch_semua()
        with jalan as m_jalan, simpan as m_csv, grafik as m_grafik:
            layar = jalankan(["2", "0"], self.s.menu_benchmark)
        m_jalan.assert_called_once_with((100, 1000, 10000), 5)
        m_csv.assert_called_once_with(self.hasil_kecil)
        m_grafik.assert_called_once_with(self.hasil_kecil)
        self.assertIn(">> CSV    : /tmp/hasil_benchmark.csv", layar)
        self.assertEqual(layar.count(">> Grafik :"), 3)
        self.assertNotIn("Mode cepat", layar)

    def test_mode_lengkap_tanpa_matplotlib(self):
        jalan, simpan, _ = self._patch_semua()
        with jalan, simpan, patch.object(benchmark, "buat_grafik", return_value=None):
            layar = jalankan(["2", "0"], self.s.menu_benchmark)
        self.assertIn("pip install matplotlib", layar)
        self.assertIn(">> CSV", layar)

    def test_dari_menu_utama(self):
        jalan, simpan, grafik = self._patch_semua()
        with jalan, simpan, grafik:
            layar = jalankan(["12", "1", "0", "0"], self.s.jalankan_menu)
        self.assertIn("--- ANALISIS KINERJA (BENCHMARK) ---", layar)
        self.assertIn("HASIL BENCHMARK", layar)
        self.assertIn("Terima kasih telah menggunakan sistem ini", layar)

    def test_benchmark_py_tidak_ditemukan(self):
        with patch.dict(sys.modules, {"benchmark": None}):                    # import benchmark -> ImportError
            layar = jalankan([], self.s.jalankan_benchmark, (100,), 1, True)
        self.assertIn(">> GAGAL! File benchmark.py tidak ditemukan", layar)
        self.assertNotIn("HASIL BENCHMARK", layar)

    def test_galat_dan_pembatalan_kembali_ke_menu_tanpa_crash(self):
        kasus = ((KeyboardInterrupt(), ">> Benchmark dibatalkan."),
                 (ValueError("ukuran jelek"), ">> GAGAL menjalankan benchmark: ukuran jelek"),
                 (AssertionError("data tidak sesuai"), ">> GAGAL menjalankan benchmark: data tidak sesuai"))
        for galat, pesan in kasus:
            with self.subTest(galat=type(galat).__name__):
                with patch.object(benchmark, "jalankan_benchmark", side_effect=galat), \
                        patch.object(benchmark, "simpan_csv") as m_csv:
                    try:
                        layar = jalankan(["2", "0"], self.s.menu_benchmark)
                    except KeyboardInterrupt:       # jangan sampai menghentikan seluruh proses tes
                        self.fail("KeyboardInterrupt (Ctrl+C) tidak ditangani oleh menu benchmark")
                self.assertIn(pesan, layar)
                self.assertNotIn("HASIL BENCHMARK", layar)
                m_csv.assert_not_called()

    def test_benchmark_asli_mode_cepat_tidak_menulis_file_dan_tidak_mengubah_data(self):
        sebelum = (len(self.s.list_penerima), len(self.s.antrean_penerima), self.s.hash_bantuan.count,
                   len(self.s.riwayat_distribusi), self.s.bst_penerima.inorder())
        csv_ada = os.path.exists(benchmark.FILE_CSV)
        layar = jalankan([], self.s.jalankan_benchmark, (100, 1000), 1, False)
        self.assertIn("5.3 PENGUKURAN WAKTU EKSEKUSI", layar)
        self.assertIn("Mode cepat", layar)
        self.assertEqual(os.path.exists(benchmark.FILE_CSV), csv_ada)
        self.assertEqual(sebelum, (len(self.s.list_penerima), len(self.s.antrean_penerima),
                                   self.s.hash_bantuan.count, len(self.s.riwayat_distribusi),
                                   self.s.bst_penerima.inorder()))


# ======================================================================
# VISUALISASI
# ======================================================================
class TestVisualisasi(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if MATPLOTLIB_ADA:
            import matplotlib
            matplotlib.use("Agg")

    def setUp(self):
        self.s = buat_sistem()

    # ---- jalur penemuan harus sama dengan traversal pencatat induk (tanpa matplotlib) ----
    def test_pohon_penemuan_sama_dengan_traversal_sebenarnya(self):
        rng = random.Random(3)
        for _ in range(300):
            n = rng.randint(2, 10)
            g = Graph()
            nama = [f"V{i}" for i in range(n)]
            for v in nama:
                g.add_vertex(v)
            for _ in range(rng.randint(1, 18)):
                a, b = rng.sample(nama, 2)
                g.add_edge(a, b)
            awal = rng.choice(nama)

            # BFS pencatat induk (implementasi pembanding)
            urutan, induk, antre, sudah = [], {}, [awal], {awal}
            while antre:
                v = antre.pop(0)
                urutan.append(v)
                for u in g.adj_list[v]:
                    if u not in sudah:
                        sudah.add(u)
                        induk[u] = v
                        antre.append(u)
            self.assertEqual(g.bfs(awal), urutan)
            self.assertEqual(set(visualisasi.pohon_penemuan(g, urutan, "bfs")), {(p, c) for c, p in induk.items()})

            # DFS pencatat induk (implementasi pembanding)
            urutan2, induk2, sudah2 = [], {}, set()

            def masuk(v):
                sudah2.add(v)
                urutan2.append(v)
                for u in g.adj_list[v]:
                    if u not in sudah2:
                        induk2[u] = v
                        masuk(u)
            masuk(awal)
            self.assertEqual(g.dfs(awal), urutan2)
            self.assertEqual(set(visualisasi.pohon_penemuan(g, urutan2, "dfs")), {(p, c) for c, p in induk2.items()})

    def test_tata_letak_awal_di_tengah_dan_lapis_berurutan(self):
        g = self.s.graph_posko
        awal = "Posko Utama Terpadu"
        urutan = g.bfs(awal)
        posisi = visualisasi.hitung_posisi(g, awal, urutan, visualisasi.pohon_penemuan(g, urutan, "bfs"))
        self.assertEqual(posisi[awal], (0.0, 0.0))
        self.assertEqual(len(posisi), 7)
        r = {v: (x * x + y * y) ** 0.5 for v, (x, y) in posisi.items()}
        for v in ("Posko Darurat Utara", "Posko Darurat Selatan"):
            self.assertAlmostEqual(r[v], 3.2, places=6)

    def test_posko_tak_terjangkau_di_lingkaran_terluar(self):
        jalankan(["", "Posko Terpisah", "Kecamatan Jauh"], self.s.tambah_posko)
        g = self.s.graph_posko
        awal = "Posko Utama Terpadu"
        urutan = g.bfs(awal)
        posisi = visualisasi.hitung_posisi(g, awal, urutan, visualisasi.pohon_penemuan(g, urutan, "bfs"))
        x, y = posisi["Posko Terpisah"]
        self.assertGreater((x * x + y * y) ** 0.5, max((px * px + py * py) ** 0.5
                                                       for v, (px, py) in posisi.items() if v != "Posko Terpisah"))

    def test_jalur_pencarian_bst(self):
        jalur, ditemukan = visualisasi.jalur_pencarian(self.s.bst_penerima, "P050")
        self.assertTrue(ditemukan)
        self.assertEqual(len(jalur), 50)                           # pohon miring: 50 langkah
        jalur, ditemukan = visualisasi.jalur_pencarian(self.s.bst_penerima, "P999")
        self.assertFalse(ditemukan)
        self.assertEqual(len(jalur), 100)

    def test_susun_pohon_inorder_terurut(self):
        urut = visualisasi.susun_pohon(self.s.bst_penerima)
        kunci = [n.key_id for n, _ in urut]
        self.assertEqual(kunci, sorted(kunci))
        self.assertEqual(len(urut), 100)
        self.assertEqual(max(d for _, d in urut) + 1, 100)         # tinggi pohon = 100

    @unittest.skipUnless(MATPLOTLIB_ADA, "matplotlib belum terpasang")
    def test_semua_jenis_gambar_graf(self):
        for mode, sumbu in (("jaringan", 1), ("bfs", 1), ("dfs", 1), ("banding", 2)):
            with self.subTest(mode=mode):
                gambar, pesan = visualisasi.buat_gambar_graf(self.s, mode, "Posko Utama Terpadu")
                self.assertIsNotNone(gambar, pesan)
                self.assertEqual(len(gambar.axes), sumbu)
                visualisasi.tutup_gambar(gambar)

    @unittest.skipUnless(MATPLOTLIB_ADA, "matplotlib belum terpasang")
    def test_kasus_gagal_gambar_graf(self):
        self.assertIn("tidak ditemukan", visualisasi.buat_gambar_graf(self.s, "bfs", "Posko Fiktif")[1])
        self.assertIsNone(visualisasi.buat_gambar_graf(self.s, "pie", "Posko Utama Terpadu")[0])
        self.assertIn("Belum ada posko", visualisasi.buat_gambar_graf(buat_sistem_kosong(), "jaringan")[1])
        with patch("visualisasi.matplotlib_tersedia", return_value=False):
            self.assertIn("pip install matplotlib", visualisasi.buat_gambar_graf(self.s, "bfs", "x")[1])

    @unittest.skipUnless(MATPLOTLIB_ADA, "matplotlib belum terpasang")
    def test_gambar_dengan_posko_tak_terjangkau(self):
        jalankan(["", "Posko Terpisah", "Kecamatan Jauh"], self.s.tambah_posko)
        gambar, pesan = visualisasi.buat_gambar_graf(self.s, "banding", "Posko Utama Terpadu")
        self.assertIsNotNone(gambar, pesan)
        visualisasi.tutup_gambar(gambar)

    @unittest.skipUnless(MATPLOTLIB_ADA, "matplotlib belum terpasang")
    def test_gambar_bst_dan_simpan_png(self):
        gambar, pesan = visualisasi.buat_gambar_bst(self.s.bst_penerima, "P050")
        self.assertIsNotNone(gambar, pesan)
        with tempfile.TemporaryDirectory() as folder, patch("visualisasi.FOLDER_GAMBAR", folder):
            path = visualisasi.simpan_gambar(gambar, visualisasi.nama_file_bst("P050"))
            with open(path, "rb") as f:
                isi = f.read()
        visualisasi.tutup_gambar(gambar)
        self.assertEqual(isi[:8], b"\x89PNG\r\n\x1a\n")
        self.assertGreater(len(isi), 5000)
        self.assertIsNone(visualisasi.buat_gambar_bst(BST())[0])

    def test_nama_file(self):
        self.assertEqual(visualisasi.nama_file_graf("jaringan"), "jaringan_posko.png")
        self.assertEqual(visualisasi.nama_file_graf("dfs", "PSK-02"), "dfs_PSK-02.png")
        self.assertEqual(visualisasi.nama_file_bst("P050"), "bst_P050.png")


def buat_sistem_kosong():
    s = buat_sistem()
    for p in list(s.list_posko.get_all()):
        s.graph_posko.remove_vertex(p.nama_posko)
        s.list_posko.delete(p.id_posko, "id_posko")
    return s


if __name__ == "__main__":
    unittest.main()

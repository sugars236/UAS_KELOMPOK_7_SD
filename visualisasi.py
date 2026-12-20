import math
import os
import textwrap

FOLDER_GAMBAR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "gambar")

WARNA = {"bfs": "#0F6E56", "dfs": "#C2571A"}
WARNA_BELUM = "#8A8880"
WARNA_GARIS = "#C9C7BE"
WARNA_JARINGAN = "#4A6FA5"
KETERANGAN_MODE = {"bfs": "menjelajah per lapis (memakai Queue)",
                   "dfs": "masuk sedalam mungkin lalu mundur (memakai Stack)"}
MODE_VALID = ("jaringan", "bfs", "dfs", "banding")


def matplotlib_tersedia():
    try:
        import matplotlib          # noqa: F401
        return True
    except ImportError:
        return False


def nama_file_graf(mode, id_awal=None):
    return "jaringan_posko.png" if mode == "jaringan" else f"{mode}_{id_awal}.png"


def nama_file_bst(id_cari):
    return f"bst_{id_cari}.png"


def simpan_gambar(figure, nama):
    os.makedirs(FOLDER_GAMBAR, exist_ok=True)
    path = os.path.join(FOLDER_GAMBAR, nama)
    figure.savefig(path, dpi=160, bbox_inches="tight", facecolor="white")
    return path


def tampilkan_gambar(figure):
    import matplotlib.pyplot as plt
    plt.show()
    plt.close(figure)


def tutup_gambar(figure):
    import matplotlib.pyplot as plt
    plt.close(figure)

def pohon_penemuan(graph, urutan, mode):
    nomor = {v: i for i, v in enumerate(urutan)}
    hasil = []
    for i in range(1, len(urutan)):
        v = urutan[i]
        kandidat = [u for u in graph.adj_list[v] if u in nomor and nomor[u] < i]
        induk = min(kandidat, key=nomor.get) if mode == "bfs" else max(kandidat, key=nomor.get)
        hasil.append((induk, v))
    return hasil


def hitung_posisi(graph, awal, urutan_bfs, tepi_bfs):
    JARAK_LAPIS = 3.2
    lapis = {awal: 0}
    anak = {}
    for induk, v in tepi_bfs:
        lapis[v] = lapis[induk] + 1
        anak.setdefault(induk, []).append(v)
    posisi = {awal: (0.0, 0.0)}
    sudut = {awal: 0.0}
    for induk, v in tepi_bfs:
        saudara = anak[induk]
        n = saudara.index(v)
        if induk == awal:
            sudut[v] = math.pi / 2 + 2 * math.pi * (n + 0.5) / len(saudara)
        else:
            sudut[v] = sudut[induk] + (n - (len(saudara) - 1) / 2) * 0.62
        r = lapis[v] * JARAK_LAPIS
        posisi[v] = (r * math.cos(sudut[v]), r * math.sin(sudut[v]))
    tak_terjangkau = [v for v in graph.adj_list if v not in posisi]
    r = (max(lapis.values()) + 1) * JARAK_LAPIS
    for n, v in enumerate(tak_terjangkau):
        a = 3 * math.pi / 2 + 2 * math.pi * n / len(tak_terjangkau)
        posisi[v] = (r * math.cos(a), r * math.sin(a))
    return posisi


def buat_gambar_graf(sistem, mode, awal_nama=None):
    if not matplotlib_tersedia():
        return None, "matplotlib belum terpasang. Pasang dengan: pip install matplotlib"
    if mode not in MODE_VALID:
        return None, "Jenis gambar tidak dikenal."
    graph = sistem.graph_posko
    if not graph.adj_list:
        return None, "Belum ada posko yang dapat digambar."
    import matplotlib.pyplot as plt

    kode = {p.nama_posko: p.id_posko for p in sistem.list_posko.get_all()}
    pertama = next(iter(graph.adj_list))
    if mode == "jaringan":
        awal = pertama
    else:
        if awal_nama not in graph.adj_list:
            return None, f"Posko {awal_nama} tidak ditemukan."
        awal = awal_nama

    urutan_bfs = graph.bfs(awal)
    tepi_bfs = pohon_penemuan(graph, urutan_bfs, "bfs")
    posisi = hitung_posisi(graph, awal, urutan_bfs, tepi_bfs)

    if mode == "jaringan":
        figure, sumbu = plt.subplots(figsize=(10, 8.6))
        _garis_dasar(sumbu, graph, posisi)
        for v in graph.adj_list:
            _simpul(sumbu, posisi, v, kode, WARNA_JARINGAN)
        _rapikan(sumbu, posisi)
        figure.suptitle("Jaringan Antarposko", fontsize=15, fontweight="bold")
        figure.subplots_adjust(left=0.02, right=0.98, top=0.92, bottom=0.18)
        _legenda(figure, kode)
        _keterangan(figure, "Angka pada garis = bobot jalur (jarak km). Graph tidak berarah dan berbobot.")
        return figure, "Gambar jaringan posko dibuat."

    if mode == "banding":
        figure, (kiri, kanan) = plt.subplots(1, 2, figsize=(18, 8.6))
        _penelusuran(kiri, graph, posisi, awal, "bfs", urutan_bfs, tepi_bfs, kode)
        urutan_dfs = graph.dfs(awal)
        _penelusuran(kanan, graph, posisi, awal, "dfs", urutan_dfs,
                     pohon_penemuan(graph, urutan_dfs, "dfs"), kode)
        figure.suptitle(f"Perbandingan BFS dan DFS dari {kode.get(awal, awal)}", fontsize=16, fontweight="bold")
    else:
        figure, sumbu = plt.subplots(figsize=(10, 8.6))
        if mode == "bfs":
            urutan, tepi = urutan_bfs, tepi_bfs
        else:
            urutan = graph.dfs(awal)
            tepi = pohon_penemuan(graph, urutan, "dfs")
        _penelusuran(sumbu, graph, posisi, awal, mode, urutan, tepi, kode)
    figure.subplots_adjust(left=0.02, right=0.98, top=0.88, bottom=0.2)
    _legenda(figure, kode)
    _keterangan(figure, "Angka dalam lingkaran = urutan kunjungan  |  Panah tebal = jalur penemuan  |  "
                        "Garis abu-abu = jalur lain  |  Angka pada garis = bobot (km)")
    return figure, "Gambar penelusuran dibuat."


def _sisi(graph):
    nomor = {v: i for i, v in enumerate(graph.adj_list)}
    hasil = []
    for a in graph.adj_list:
        for b in graph.adj_list[a]:
            if nomor[a] < nomor[b]:
                hasil.append((a, b))
    return hasil


def _garis_dasar(sumbu, graph, posisi):
    for a, b in _sisi(graph):
        (xa, ya), (xb, yb) = posisi[a], posisi[b]
        sumbu.plot([xa, xb], [ya, yb], color=WARNA_GARIS, lw=1.8, zorder=1)
        panjang = math.hypot(xb - xa, yb - ya) or 1.0
        gx, gy = -(yb - ya) / panjang * 0.34, (xb - xa) / panjang * 0.34
        sumbu.text((xa + xb) / 2 + gx, (ya + yb) / 2 + gy, str(graph.get_bobot(a, b)), fontsize=10.5,
                   color="#444441", ha="center", va="center", zorder=6,
                   bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="#C9C7BE", lw=0.6))


def _simpul(sumbu, posisi, v, kode, warna, nomor=None, awal=False):
    x, y = posisi[v]
    sumbu.scatter([x], [y], s=2800, color=warna, edgecolors="#2C2C2A" if awal else "white",
                  linewidths=4 if awal else 2, zorder=4)
    label = kode.get(v, v[:6])
    if nomor is not None:
        sumbu.annotate(str(nomor), xy=(x, y), xytext=(0, 7), textcoords="offset points", color="white",
                       fontsize=18, fontweight="bold", ha="center", va="center", zorder=5)
        sumbu.annotate(label, xy=(x, y), xytext=(0, -14), textcoords="offset points", color="white",
                       fontsize=8.5, fontweight="bold", ha="center", va="center", zorder=5)
    else:
        sumbu.annotate(label, xy=(x, y), xytext=(0, 0), textcoords="offset points", color="white",
                       fontsize=10.5, fontweight="bold", ha="center", va="center", zorder=5)


def _penelusuran(sumbu, graph, posisi, awal, mode, urutan, tepi, kode):
    warna = WARNA[mode]
    _garis_dasar(sumbu, graph, posisi)
    for induk, anak in tepi:
        sumbu.annotate("", xy=posisi[anak], xytext=posisi[induk], zorder=3,
                       arrowprops=dict(arrowstyle="-|>", color=warna, lw=3.2, shrinkA=31,
                                       shrinkB=31, mutation_scale=24))
    nomor = {v: i + 1 for i, v in enumerate(urutan)}
    for v in graph.adj_list:
        _simpul(sumbu, posisi, v, kode, warna if v in nomor else WARNA_BELUM, nomor.get(v), awal=(v == awal))
    rangkaian = " \u2192 ".join(kode.get(v, v) for v in urutan)
    sumbu.set_title(f"{mode.upper()} dari {kode.get(awal, awal)}", fontsize=15, fontweight="bold",
                    color=warna, pad=26)
    sumbu.text(0.5, 1.015, KETERANGAN_MODE[mode], transform=sumbu.transAxes, fontsize=10.5,
               ha="center", va="bottom", color="#5F5E5A")
    sumbu.text(0.5, -0.02, "\n".join(textwrap.wrap("Urutan: " + rangkaian, 62)), transform=sumbu.transAxes,
               fontsize=10, ha="center", va="top", color="#2C2C2A")
    _rapikan(sumbu, posisi)


def _rapikan(sumbu, posisi):
    xs = [p[0] for p in posisi.values()]
    ys = [p[1] for p in posisi.values()]
    sumbu.set_xlim(min(xs) - 1.5, max(xs) + 1.5)
    sumbu.set_ylim(min(ys) - 1.5, max(ys) + 1.3)
    sumbu.set_aspect("equal")
    sumbu.axis("off")


def _legenda(figure, kode):
    bagian = []
    for nama, id_posko in kode.items():
        singkat = nama[6:] if nama.startswith("Posko ") else nama
        bagian.append(f"{id_posko} = {singkat}")
    baris = ["   |   ".join(bagian[i:i + 4]) for i in range(0, len(bagian), 4)]
    figure.text(0.5, 0.045, "\n".join(baris), ha="center", va="bottom", fontsize=10,
                color="#2C2C2A", linespacing=1.6)


def _keterangan(figure, teks):
    figure.text(0.5, 0.005, teks, ha="center", va="bottom", fontsize=9.5, color="#5F5E5A")

def jalur_pencarian(bst, key):
    jalur = []
    node = bst.root
    while node is not None:
        jalur.append(node)
        if key == node.key_id:
            return jalur, True
        node = node.right if node.key_id < key else node.left
    return jalur, False


def susun_pohon(bst):
    hasil, tumpukan = [], []
    node, kedalaman = bst.root, 0
    while tumpukan or node is not None:
        while node is not None:
            tumpukan.append((node, kedalaman))
            node = node.left
            kedalaman += 1
        node, kedalaman = tumpukan.pop()
        hasil.append((node, kedalaman))
        node = node.right
        kedalaman += 1
    return hasil


def buat_gambar_bst(bst, id_cari=None):

    if not matplotlib_tersedia():
        return None, "matplotlib belum terpasang. Pasang dengan: pip install matplotlib"
    if bst.root is None:
        return None, "Belum ada data penerima untuk digambar."
    import matplotlib.pyplot as plt

    urut = susun_pohon(bst)
    posisi = {id(node): (i, d) for i, (node, d) in enumerate(urut)}
    jumlah = len(urut)
    tinggi = max(d for _, d in urut) + 1
    ideal = math.ceil(math.log2(jumlah + 1))
    jalur, ditemukan = jalur_pencarian(bst, id_cari) if id_cari else ([], False)
    di_jalur = {id(n) for n in jalur}

    figure, sumbu = plt.subplots(figsize=(11, 8.6))
    for node, _ in urut:                                  # garis induk-anak
        x, y = posisi[id(node)]
        for anak in (node.left, node.right):
            if anak is not None:
                xa, ya = posisi[id(anak)]
                dipakai = id(node) in di_jalur and id(anak) in di_jalur
                sumbu.plot([x, xa], [y, ya], color="#C2571A" if dipakai else WARNA_GARIS,
                        lw=2.4 if dipakai else 1.0, zorder=2 if dipakai else 1)
    ukuran = 14 if jumlah > 60 else 40
    sumbu.scatter([posisi[id(n)][0] for n, _ in urut], [posisi[id(n)][1] for n, _ in urut],
                s=ukuran, color=WARNA_JARINGAN, zorder=3)
    if jalur:
        sumbu.scatter([posisi[id(n)][0] for n in jalur], [posisi[id(n)][1] for n in jalur],
                      s=ukuran * 2.2, color="#C2571A", zorder=4)
    sumbu.annotate(f"akar: {bst.root.key_id}", xy=posisi[id(bst.root)], xytext=(10, 6),
                textcoords="offset points", fontsize=10, fontweight="bold")
    if jalur:
        akhir = jalur[-1]
        sumbu.scatter([posisi[id(akhir)][0]], [posisi[id(akhir)][1]],
                      s=ukuran * 6, color="#0F6E56" if ditemukan else "#A32D2D", zorder=5)
        sumbu.annotate(akhir.key_id if ditemukan else f"berhenti di {akhir.key_id}", xy=posisi[id(akhir)],
                    xytext=(12, -14), textcoords="offset points", fontsize=11, fontweight="bold",
                    color="#0F6E56" if ditemukan else "#A32D2D")
    if jumlah <= 25:
        for node, _ in urut:
            sumbu.annotate(node.key_id, xy=posisi[id(node)], xytext=(0, -13), textcoords="offset points",
                        fontsize=8, ha="center")
    sumbu.invert_yaxis()
    sumbu.axis("off")
    if id_cari:
        hasil = (f"ditemukan setelah {len(jalur)} langkah" if ditemukan
                else f"TIDAK ditemukan ({len(jalur)} langkah)")
        judul = f"Pencarian {id_cari} di BST: {hasil}"
    else:
        judul = "Pohon BST Data Penerima"
    figure.suptitle(judul, fontsize=15, fontweight="bold")
    catatan = f"Jumlah node: {jumlah}  |  Tinggi pohon: {tinggi}  |  Tinggi pohon seimbang untuk {jumlah} data: {ideal}"
    if tinggi > 2 * ideal:
        catatan += ("\nPohon MIRING: data dimasukkan berurutan (P001, P002, ...) sehingga setiap pencarian "
                    "mendekati O(n), bukan O(log n).")
    figure.text(0.5, 0.01, catatan, ha="center", va="bottom", fontsize=10, color="#444441")
    figure.subplots_adjust(top=0.93, bottom=0.1)
    return figure, "Gambar pohon BST dibuat."

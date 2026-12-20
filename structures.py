class Node:
    def __init__(self, data):
        self.data = data  
        self.next = None  

class ArrayList:
    def __init__(self, kapasitas_awal=4):
        if kapasitas_awal < 1:
            kapasitas_awal = 1
        self._kapasitas = kapasitas_awal
        self._data = [None] * self._kapasitas   
        self._jumlah = 0                       
        self.jumlah_resize = 0                 

    def __len__(self):
        return self._jumlah

    def __iter__(self):
        for i in range(self._jumlah):
            yield self._data[i]

    @property
    def kapasitas(self):
        return self._kapasitas

    def is_empty(self):
        return self._jumlah == 0

    def _perbesar(self):
        kapasitas_baru = self._kapasitas * 2
        data_baru = [None] * kapasitas_baru
        for i in range(self._jumlah):
            data_baru[i] = self._data[i]
        self._data = data_baru
        self._kapasitas = kapasitas_baru
        self.jumlah_resize += 1

    def insert(self, data):
        if self._jumlah == self._kapasitas:
            self._perbesar()
        self._data[self._jumlah] = data
        self._jumlah += 1

    def insert_at(self, index, data):
        if index < 0 or index > self._jumlah:
            return False
        if self._jumlah == self._kapasitas:
            self._perbesar()
        for i in range(self._jumlah, index, -1):
            self._data[i] = self._data[i - 1]
        self._data[index] = data
        self._jumlah += 1
        return True

    def get(self, index):
        if 0 <= index < self._jumlah:
            return self._data[index]
        return None

    def set(self, index, data):
        if 0 <= index < self._jumlah:
            self._data[index] = data
            return True
        return False

    def index_of(self, id_data, key_attr):
        for i in range(self._jumlah):
            if getattr(self._data[i], key_attr) == id_data:
                return i
        return -1

    def search(self, id_data, key_attr):
        i = self.index_of(id_data, key_attr)
        if i == -1:
            return None
        return self._data[i]

    def delete_at(self, index):
        if index < 0 or index >= self._jumlah:
            return False
        for i in range(index, self._jumlah - 1):
            self._data[i] = self._data[i + 1]
        self._data[self._jumlah - 1] = None
        self._jumlah -= 1
        return True

    def delete(self, id_data, key_attr):
        i = self.index_of(id_data, key_attr)
        if i == -1:
            return False
        return self.delete_at(i)

    def get_all(self):
        hasil = []
        for i in range(self._jumlah):
            hasil.append(self._data[i])
        return hasil

    def display(self):
        print(f"ArrayList: jumlah={self._jumlah}, kapasitas={self._kapasitas}")
        for i in range(self._jumlah):
            print(f"  [{i}] {self._data[i]}")

class LinkedList:
    def __init__(self):
        self.head = None  
        self.tail = None  
        self._jumlah = 0

    def __len__(self):
        return self._jumlah

    def is_empty(self):
        return self.head is None

    def insert_first(self, data):
        new_node = Node(data)
        new_node.next = self.head
        self.head = new_node
        if self.tail is None:
            self.tail = new_node
        self._jumlah += 1

    def insert_last(self, data):
        new_node = Node(data)
        if self.head is None:
            self.head = new_node
            self.tail = new_node
        else:
            self.tail.next = new_node
            self.tail = new_node
        self._jumlah += 1

    def search(self, nilai, key_attr=None):
        current = self.head
        while current is not None:
            cocok = (getattr(current.data, key_attr) == nilai) if key_attr else (current.data == nilai)
            if cocok:
                return current.data
            current = current.next
        return None

    def delete(self, nilai, key_attr=None):
        prev = None
        current = self.head
        while current is not None:
            cocok = (getattr(current.data, key_attr) == nilai) if key_attr else (current.data == nilai)
            if cocok:
                if prev is None:
                    self.head = current.next        
                else:
                    prev.next = current.next
                if current is self.tail:
                    self.tail = prev                  
                self._jumlah -= 1
                return True
            prev = current
            current = current.next
        return False

    def delete_last(self):
        if self.head is None:
            return None 
        if self.head.next is None:
            deleted_data = self.head.data
            self.head = None
            self.tail = None
            self._jumlah = 0
            return deleted_data

        current = self.head
        while current.next is not self.tail:
            current = current.next

        deleted_data = self.tail.data
        current.next = None
        self.tail = current
        self._jumlah -= 1
        return deleted_data

    def traverse(self):
        result = []
        current = self.head
        while current is not None:
            result.append(current.data)
            current = current.next
        return result

    def display(self):
        print(f"LinkedList ({self._jumlah} node):")
        current = self.head
        nomor = 1
        while current is not None:
            print(f"  {nomor}. {current.data}")
            current = current.next
            nomor += 1

class Stack:
    def __init__(self):
        self._top_node = None  
        self._jumlah = 0

    def __len__(self):
        return self._jumlah

    def push(self, data):
        node = Node(data)
        node.next = self._top_node
        self._top_node = node
        self._jumlah += 1

    def pop(self):
        if self._top_node is None:
            return None
        data = self._top_node.data
        self._top_node = self._top_node.next
        self._jumlah -= 1
        return data

    def peek(self):
        if self._top_node is None:
            return None
        return self._top_node.data

    def is_empty(self):
        return self._top_node is None

    @property
    def items(self):
        hasil = []
        current = self._top_node
        while current is not None:
            hasil.append(current.data)
            current = current.next
        terbalik = []
        for i in range(len(hasil) - 1, -1, -1):
            terbalik.append(hasil[i])
        return terbalik

    def display(self):
        print(f"Stack ({self._jumlah} data), puncak di atas:")
        current = self._top_node
        while current is not None:
            print(f"  | {current.data}")
            current = current.next

class Queue:
    def __init__(self):
        self._front_node = None  
        self._rear_node = None    
        self._jumlah = 0

    def __len__(self):
        return self._jumlah

    def enqueue(self, data):
        node = Node(data)
        if self._rear_node is None:
            self._front_node = node
            self._rear_node = node
        else:
            self._rear_node.next = node
            self._rear_node = node
        self._jumlah += 1

    def dequeue(self):
        if self._front_node is None:
            return None
        data = self._front_node.data
        self._front_node = self._front_node.next
        if self._front_node is None:
            self._rear_node = None
        self._jumlah -= 1
        return data

    def front(self):
        if self._front_node is None:
            return None
        return self._front_node.data

    def is_empty(self):
        return self._front_node is None

    @property
    def items(self):
        hasil = []
        current = self._front_node
        while current is not None:
            hasil.append(current.data)
            current = current.next
        return hasil

    def display(self):
        print(f"Queue ({self._jumlah} data), depan di atas:")
        current = self._front_node
        nomor = 1
        while current is not None:
            print(f"  {nomor}. {current.data}")
            current = current.next
            nomor += 1

class NodeBST:
    def __init__(self, key_id, data):
        self.key_id = key_id  
        self.data = data      
        self.left = None
        self.right = None


class BST:
    def __init__(self):
        self.root = None
        self._jumlah = 0

    def __len__(self):
        return self._jumlah

    def insert(self, key_id, data):

        baru = NodeBST(key_id, data)
        if self.root is None:
            self.root = baru
            self._jumlah += 1
            return True

        current = self.root
        while True:
            if key_id < current.key_id:
                if current.left is None:
                    current.left = baru
                    break
                current = current.left
            elif key_id > current.key_id:
                if current.right is None:
                    current.right = baru
                    break
                current = current.right
            else:
                return False  
        self._jumlah += 1
        return True

    def search(self, key_id):
        current = self.root
        while current is not None and current.key_id != key_id:
            if key_id < current.key_id:
                current = current.left
            else:
                current = current.right
        return current

    def delete(self, key_id):
        parent = None
        current = self.root
        while current is not None and current.key_id != key_id:
            parent = current
            if key_id < current.key_id:
                current = current.left
            else:
                current = current.right

        if current is None:
            return False  
        if current.left is not None and current.right is not None:
            parent_penerus = current
            penerus = current.right
            while penerus.left is not None:
                parent_penerus = penerus
                penerus = penerus.left
            current.key_id = penerus.key_id
            current.data = penerus.data
            parent = parent_penerus
            current = penerus

        anak = current.left if current.left is not None else current.right
        if parent is None:
            self.root = anak
        elif parent.left is current:
            parent.left = anak
        else:
            parent.right = anak
        self._jumlah -= 1
        return True

    def preorder(self):
        result = []
        if self.root is None:
            return result
        stack = Stack()
        stack.push(self.root)
        while not stack.is_empty():
            node = stack.pop()
            result.append(node.key_id)
            if node.right is not None:     
                stack.push(node.right)
            if node.left is not None:
                stack.push(node.left)
        return result

    def inorder(self):
        result = []
        stack = Stack()
        current = self.root
        while current is not None or not stack.is_empty():
            while current is not None:
                stack.push(current)
                current = current.left
            current = stack.pop()
            result.append(current.key_id)
            current = current.right
        return result

    def _node_postorder(self):
        hasil = []
        if self.root is None:
            return hasil
        s1 = Stack()
        s2 = Stack()
        s1.push(self.root)
        while not s1.is_empty():
            node = s1.pop()
            s2.push(node)
            if node.left is not None:
                s1.push(node.left)
            if node.right is not None:
                s1.push(node.right)
        while not s2.is_empty():
            hasil.append(s2.pop())
        return hasil

    def postorder(self):
        result = []
        for node in self._node_postorder():
            result.append(node.key_id)
        return result

    def tinggi(self):
        if self.root is None:
            return 0
        antrean = Queue()
        antrean.enqueue(self.root)
        tingkat = 0
        while not antrean.is_empty():
            for _ in range(len(antrean)):
                node = antrean.dequeue()
                if node.left is not None:
                    antrean.enqueue(node.left)
                if node.right is not None:
                    antrean.enqueue(node.right)
            tingkat += 1
        return tingkat

    def analisis_bentuk(self):
        n = self._jumlah
        tinggi_pohon = self.tinggi()

        tinggi_min = 0
        kapasitas = 0
        while kapasitas < n:
            tinggi_min += 1
            kapasitas = kapasitas * 2 + 1

        seimbang = True
        tinggi_node = {}  
        for node in self._node_postorder():  
            tl = tinggi_node[id(node.left)] if node.left is not None else 0
            tr = tinggi_node[id(node.right)] if node.right is not None else 0
            tinggi_node[id(node)] = 1 + (tl if tl > tr else tr)
            if abs(tl - tr) > 1:
                seimbang = False

        miring = n > 2 and tinggi_pohon == n   

        if n == 0:
            ket = "Pohon kosong."
        elif miring:
            ket = (f"Pohon MIRING (skewed): tinggi {tinggi_pohon} = jumlah node {n}. "
                   f"Pencarian memburuk menjadi O(n), bentuknya seperti linked list.")
        elif seimbang:
            ket = (f"Pohon SEIMBANG (balanced): tinggi {tinggi_pohon} "
                   f"(minimum mungkin {tinggi_min}). Pencarian mendekati O(log n).")
        elif tinggi_pohon <= 2 * tinggi_min:
            ket = (f"Pohon belum seimbang sempurna tetapi RELATIF RENDAH: tinggi {tinggi_pohon} "
                   f"(minimum mungkin {tinggi_min}). Pencarian tetap sekitar O(log n).")
        else:
            ket = (f"Pohon TIDAK SEIMBANG: tinggi {tinggi_pohon} "
                   f"(minimum mungkin {tinggi_min}). Pencarian di antara O(log n) dan O(n).")

        return {
            "jumlah_node": n,
            "tinggi": tinggi_pohon,
            "tinggi_minimum": tinggi_min,
            "seimbang": seimbang,
            "miring": miring,
            "keterangan": ket,
        }

    def bentuk_teks(self, maks_tingkat=None):
        baris = []
        if self.root is None:
            return "(pohon kosong)"
        stack = Stack()
        current, kedalaman, sisi = self.root, 0, "Root"
        dipotong = False
        while current is not None or not stack.is_empty():
            while current is not None:
                stack.push((current, kedalaman, sisi))
                current, kedalaman, sisi = current.right, kedalaman + 1, "R"
            node, k, s = stack.pop()
            if maks_tingkat is None or k <= maks_tingkat:
                label = node.key_id if k == 0 else f"({s}) {node.key_id}"
                baris.append("    " * k + label)
            else:
                dipotong = True
            current, kedalaman, sisi = node.left, k + 1, "L"
        if dipotong:
            baris.append(f"... (tingkat di bawah {maks_tingkat} tidak ditampilkan)")
        return "\n".join(baris)

class NodeHash:
    def __init__(self, key, data):
        self.key = key
        self.data = data
        self.next = None


class HashTable:


    def __init__(self, size=5, max_load=0.75):
        if size < 1:
            size = 1
        self.size = size             
        self.max_load = max_load     
        self.count = 0              
        self.table = [None] * self.size   
        self.resize_history = []     
    def _hash(self, key_id, kapasitas=None):
        m = kapasitas if kapasitas is not None else self.size
        h = 0
        for char in str(key_id):
            h = (h * 31 + ord(char)) % m
        return h

    def index_of(self, key_id):
        return self._hash(key_id)

    def load_factor(self):
        return self.count / self.size

    def insert(self, key_id, data):

        index = self._hash(key_id)
        terakhir = None
        current = self.table[index]
        while current is not None:
            if current.key == key_id:
                current.data = data   
                return False
            terakhir = current
            current = current.next

        baru = NodeHash(key_id, data)
        if terakhir is None:
            self.table[index] = baru   
        else:
            terakhir.next = baru       
        self.count += 1

        if self.load_factor() > self.max_load:
            self.resize()
        return True

    def resize(self):
        m_lama = self.size
        m_baru = m_lama * 2
        lf_sebelum = self.load_factor()
        tabel_lama = self.table

        self.size = m_baru
        self.table = [None] * m_baru
        for i in range(m_lama):
            current = tabel_lama[i]
            while current is not None:
                berikutnya = current.next
                current.next = None
                self._sambung_node(current)   
                current = berikutnya
        self.resize_history.append((m_lama, m_baru, self.count, lf_sebelum))

    def _sambung_node(self, node):
        index = self._hash(node.key)
        if self.table[index] is None:
            self.table[index] = node
        else:
            current = self.table[index]
            while current.next is not None:
                current = current.next
            current.next = node

    def search(self, key_id):
        current = self.table[self._hash(key_id)]
        while current is not None:
            if current.key == key_id:
                return current.data  
            current = current.next
        return None

    def delete(self, key_id):
        index = self._hash(key_id)
        prev = None
        current = self.table[index]
        while current is not None:
            if current.key == key_id:
                if prev is None:
                    self.table[index] = current.next
                else:
                    prev.next = current.next
                self.count -= 1
                return True
            prev = current
            current = current.next
        return False

    def collisions(self):
        hasil = []
        for i in range(self.size):
            kunci = []
            current = self.table[i]
            while current is not None:
                kunci.append(current.key)
                current = current.next
            if len(kunci) > 1:
                hasil.append((i, kunci))
        return hasil

    def statistik(self):
        terpakai = 0
        terpanjang = 0
        collision = 0
        for i in range(self.size):
            panjang = 0
            current = self.table[i]
            while current is not None:
                panjang += 1
                current = current.next
            if panjang > 0:
                terpakai += 1
                collision += panjang - 1
            if panjang > terpanjang:
                terpanjang = panjang
        return {
            "kapasitas": self.size,
            "jumlah_elemen": self.count,
            "load_factor": self.load_factor(),
            "bucket_terpakai": terpakai,
            "bucket_kosong": self.size - terpakai,
            "rantai_terpanjang": terpanjang,
            "jumlah_collision": collision,
            "jumlah_resize": len(self.resize_history),
        }

    def display(self):
        print(f"HashTable: n={self.count}, m={self.size}, load factor={self.load_factor():.2f}")
        for i in range(self.size):
            kunci = []
            current = self.table[i]
            while current is not None:
                kunci.append(str(current.key))
                current = current.next
            isi = " -> ".join(kunci) if kunci else "(kosong)"
            print(f"  [{i}] {isi}")

class Graph:

    def __init__(self, berarah=False, berbobot=True):
        self.berarah = berarah
        self.berbobot = berbobot
        self.adj_list = {}
        self.bobot = {}

    def jenis(self):
        arah = "berarah" if self.berarah else "tidak berarah"
        beban = "berbobot" if self.berbobot else "tidak berbobot"
        return f"{arah}, {beban}"

    def add_vertex(self, vertex_id):
        if vertex_id not in self.adj_list:
            self.adj_list[vertex_id] = []

    def add_edge(self, v1, v2, bobot=1):
       
        if v1 not in self.adj_list or v2 not in self.adj_list:
            return False
        if v1 == v2:
            return False
        if self.berbobot and bobot <= 0:
            return False

        if v2 not in self.adj_list[v1]:
            self.adj_list[v1].append(v2)
        if not self.berarah and v1 not in self.adj_list[v2]:
            self.adj_list[v2].append(v1)

        if self.berbobot:
            self.bobot[(v1, v2)] = bobot
            if not self.berarah:
                self.bobot[(v2, v1)] = bobot
        return True

    def bfs(self, start_vertex):
        if start_vertex not in self.adj_list:
            return []

        visited = set()
        antrean = Queue()
        antrean.enqueue(start_vertex)
        visited.add(start_vertex)
        result = []

        while not antrean.is_empty():
            current = antrean.dequeue()
            result.append(current)

            for neighbor in self.adj_list[current]:
                if neighbor not in visited:
                    visited.add(neighbor)
                    antrean.enqueue(neighbor)
        return result

    def dfs(self, start_vertex):
        if start_vertex not in self.adj_list:
            return []

        visited = set()
        result = []
        stack = Stack()
        stack.push(start_vertex)

        while not stack.is_empty():
            vertex = stack.pop()
            if vertex in visited:
                continue
            visited.add(vertex)
            result.append(vertex)

            tetangga = self.adj_list[vertex]
            for i in range(len(tetangga) - 1, -1, -1):
                if tetangga[i] not in visited:
                    stack.push(tetangga[i])
        return result

    def get_bobot(self, v1, v2):
        return self.bobot.get((v1, v2))

    def has_edge(self, v1, v2):
        return v1 in self.adj_list and v2 in self.adj_list[v1]

    def remove_edge(self, v1, v2):
        if not self.has_edge(v1, v2):
            return False
        self.adj_list[v1].remove(v2)
        self.bobot.pop((v1, v2), None)
        if not self.berarah:
            self.adj_list[v2].remove(v1)
            self.bobot.pop((v2, v1), None)
        return True

    def remove_vertex(self, vertex_id):
        if vertex_id not in self.adj_list:
            return False
        for tujuan in self.adj_list[vertex_id]:         
            self.bobot.pop((vertex_id, tujuan), None)
        for asal in self.adj_list:                      
            if vertex_id in self.adj_list[asal]:
                self.adj_list[asal].remove(vertex_id)
                self.bobot.pop((asal, vertex_id), None)
        del self.adj_list[vertex_id]
        return True

    def rename_vertex(self, lama, baru):
        if lama not in self.adj_list or baru in self.adj_list:
            return False
        ganti = lambda v: baru if v == lama else v
        self.adj_list = {ganti(k): [ganti(n) for n in v] for k, v in self.adj_list.items()}
        self.bobot = {(ganti(a), ganti(b)): w for (a, b), w in self.bobot.items()}
        return True

    def jumlah_vertex(self):
        return len(self.adj_list)

    def jumlah_edge(self):
        total = 0
        for v in self.adj_list:
            total += len(self.adj_list[v])
        return total if self.berarah else total // 2

    def daftar_sisi(self):
        hasil = []
        sudah = set()
        for a in self.adj_list:
            for b in self.adj_list[a]:
                if not self.berarah:
                    if (b, a) in sudah:
                        continue
                    sudah.add((a, b))
                hasil.append((a, b, self.bobot.get((a, b))))
        return hasil

    def display(self):
        print(f"Graph ({self.jenis()}): {self.jumlah_vertex()} simpul, {self.jumlah_edge()} sisi")
        for v in self.adj_list:
            bagian = []
            for u in self.adj_list[v]:
                if self.berbobot:
                    bagian.append(f"{u} ({self.bobot.get((v, u))})")
                else:
                    bagian.append(str(u))
            print(f"  {v} -> " + (", ".join(bagian) if bagian else "(tidak ada tetangga)"))

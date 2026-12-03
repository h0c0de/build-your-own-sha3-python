"""Irisan 3: Spons inkremental — update bertahap, peras
berlanjut, salin di tengah jalan."""
import hashlib

from keccakku import Spons

lulus = 0


def cek(kondisi, pesan):
    global lulus
    assert kondisi, pesan
    lulus += 1
    print("  ok:", pesan)


data = bytes(range(256)) * 3  # 768 byte, banyak blok

# Update sepotong-sepotong (ukuran ganjil) == satu-tembak.
s = Spons(512, 0x06)
for i in range(0, len(data), 7):
    s.update(data[i:i + 7])
cek(s.peras(32) == hashlib.sha3_256(data).digest(),
    "update per 7 byte == SHA3-256 satu-tembak")

# digest() tidak mengonsumsi keadaan.
s = Spons(512, 0x06)
s.update(data)
d1 = s.digest(32)
d2 = s.digest(32)
cek(d1 == d2 == hashlib.sha3_256(data).digest(),
    "digest() berulang stabil, keadaan utuh")

# Peras berlanjut: dua panggilan menyambung satu aliran.
s = Spons(256, 0x1F)
s.update(b"abc")
gabung = s.peras(100) + s.peras(100)
cek(gabung == hashlib.shake_128(b"abc").digest(200),
    "peras 100+100 == SHAKE128 200 byte")

# Salin di tengah serap, lalu kedua cabang menyimpang.
dasar = Spons(512, 0x06)
dasar.update(b"bersama-")
cabang = dasar.salin()
dasar.update(b"A")
cabang.update(b"B")
cek(dasar.peras(32) == hashlib.sha3_256(b"bersama-A").digest()
    and cabang.peras(32) == hashlib.sha3_256(b"bersama-B").digest(),
    "salin() bercabang bebas")

# Update sesudah peras harus ditolak.
s = Spons(512, 0x06)
s.update(b"x")
s.peras(4)
try:
    s.update(b"y")
    cek(False, "update sesudah peras harus ditolak")
except ValueError:
    cek(True, "update sesudah peras ditolak")

print(f"IRISAN 3 LULUS: {lulus} cek")

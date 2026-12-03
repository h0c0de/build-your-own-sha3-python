"""Irisan 2: keluarga penuh SHA-3 + SHAKE melawan jangkar
resmi dan diferensial hashlib lintas batas rate."""
import hashlib
import random

import keccakku
from uji_bersama import POLA200, SHA3_224_POLA, SHA3_384_POLA, \
    SHA3_512_POLA, SHAKE_128_KOSONG_32, SHAKE_128_POLA_64, \
    SHAKE_256_KOSONG_32, SHAKE_256_POLA_64

lulus = 0


def cek(kondisi, pesan):
    global lulus
    assert kondisi, pesan
    lulus += 1
    print("  ok:", pesan)


cek(keccakku.sha3_224(POLA200).hex() == SHA3_224_POLA,
    "SHA3-224(pola200) cocok")
cek(keccakku.sha3_384(POLA200).hex() == SHA3_384_POLA,
    "SHA3-384(pola200) cocok")
cek(keccakku.sha3_512(POLA200).hex() == SHA3_512_POLA,
    "SHA3-512(pola200) cocok")
cek(keccakku.shake_128(b"", 32).hex() == SHAKE_128_KOSONG_32,
    "SHAKE128('', 32) = contoh resmi")
cek(keccakku.shake_256(b"", 32).hex() == SHAKE_256_KOSONG_32,
    "SHAKE256('', 32) = contoh resmi")
cek(keccakku.shake_128(POLA200, 64).hex() == SHAKE_128_POLA_64,
    "SHAKE128(pola200, 64) cocok")
cek(keccakku.shake_256(POLA200, 64).hex() == SHAKE_256_POLA_64,
    "SHAKE256(pola200, 64) cocok")

# Diferensial: panjang di sekitar semua rate (136, 104,
# 72, 168, 144 byte) dan keluaran SHAKE multi-blok.
acak = random.Random(0x5A3)
panjang = [0, 1, 71, 72, 73, 103, 104, 105, 135, 136, 137,
           143, 144, 145, 167, 168, 169, 500, 2000]
for n in panjang:
    data = bytes(acak.getrandbits(8) for _ in range(n))
    assert keccakku.sha3_224(data) == hashlib.sha3_224(data).digest()
    assert keccakku.sha3_256(data) == hashlib.sha3_256(data).digest()
    assert keccakku.sha3_384(data) == hashlib.sha3_384(data).digest()
    assert keccakku.sha3_512(data) == hashlib.sha3_512(data).digest()
    assert keccakku.shake_128(data, 300) \
        == hashlib.shake_128(data).digest(300)
    assert keccakku.shake_256(data, 300) \
        == hashlib.shake_256(data).digest(300)
cek(True, f"diferensial hashlib {len(panjang)} panjang x 6 fungsi "
          "(SHAKE 300 byte = perasan multi-blok)")

print(f"IRISAN 2 LULUS: {lulus} cek")

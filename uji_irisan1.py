"""Irisan 1: permutasi Keccak-f + sponge — SHA3-256
melawan jangkar contoh resmi."""
from keccakku import _RC, keccak_f, sha3_256
from uji_bersama import POLA200, SHA3_256_ABC, SHA3_256_KOSONG, \
    SHA3_256_POLA

lulus = 0


def cek(kondisi, pesan):
    global lulus
    assert kondisi, pesan
    lulus += 1
    print("  ok:", pesan)


# Konstanta putaran hasil turunan LFSR harus cocok dengan
# dua nilai ujung yang tercetak di literatur Keccak.
cek(_RC[0] == 0x0000000000000001, "RC[0] turunan = 0x...0001")
cek(_RC[1] == 0x0000000000008082, "RC[1] turunan = 0x...8082")
cek(_RC[23] == 0x8000000080008008, "RC[23] turunan cocok")
cek(len(_RC) == 24, "24 konstanta putaran")

# Permutasi atas keadaan nol: lajur (0,0) hasil adalah
# nilai rujukan Keccak yang dikenal luas.
a = keccak_f([0] * 25)
cek(a[0] == 0xF1258F7940E1DDE7,
    "Keccak-f(0)[0,0] = 0xF1258F7940E1DDE7")
cek(a[1] == 0x84D5CCF933C0478A,
    "Keccak-f(0)[1,0] = 0x84D5CCF933C0478A")

cek(sha3_256(b"").hex() == SHA3_256_KOSONG,
    "SHA3-256('') = contoh resmi")
cek(sha3_256(b"abc").hex() == SHA3_256_ABC,
    "SHA3-256('abc') = contoh resmi")
cek(sha3_256(POLA200).hex() == SHA3_256_POLA,
    "SHA3-256(pola 200 byte, dua blok serap)")

print(f"IRISAN 1 LULUS: {lulus} cek")

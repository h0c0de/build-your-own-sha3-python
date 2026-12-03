# Bangun SHA-3 / Keccak Sendiri (Python)

SHA-3 dan SHAKE dari nol mengikuti FIPS PUB 202: permutasi
KECCAK-p[1600, 24] (θ, ρ, π, χ, ι) di atas keadaan 5×5
lajur 64-bit, konstruksi sponge KECCAK yang menyerap pesan
dan memeras keluaran, dan konstanta putaran yang
**diturunkan dari LFSR `rc(t)`** sesuai Algoritme 5 —
bukan tabel tempelan.

Bagian dari seri [build-your-own-x](https://github.com/h0c0de/build-your-own-x)
— build #55. Lihat `CATATAN.md` untuk temuan per irisan
dan `RENCANA.md` untuk pagar penyelesaiannya.

## Isi

- `keccakku.py` — intinya: `keccak_f` (permutasi),
  kelas `Spons` (serap/peras inkremental), dan fungsi
  `sha3_224/256/384/512`, `shake_128/256`.
- `uji_irisan1.py` — permutasi & SHA3-256 vs jangkar
  resmi (9 cek).
- `uji_irisan2.py` — keluarga penuh + diferensial
  hashlib lintas batas rate (8 cek).
- `uji_irisan3.py` — perilaku inkremental Spons (5 cek).

## Cara menjalankan

```bash
python3 uji_irisan1.py
python3 uji_irisan2.py
python3 uji_irisan3.py
```

## Contoh pakai

```python
from keccakku import sha3_256, shake_128, Spons

print(sha3_256(b"abc").hex())
# 3a985da74fe225b2045c172d6bd390bd855f086e3e9d525b46bfe24511431532

print(shake_128(b"", 16).hex())   # XOF: panjang bebas
s = Spons(512, 0x06)              # SHA3-256 inkremental
s.update(b"ab"); s.update(b"c")
assert s.peras(32) == sha3_256(b"abc")
```

## Keputusan lingkup

- **Hanya KECCAK-p[1600, 24]** — lebar lain (200–1400)
  dan mode turunan SP 800-185 (cSHAKE/KMAC/TupleHash)
  tidak dibuat; arsitektur Spons-nya sudah siap
  menampung mereka.
- Pesan diperlakukan sebagai byte utuh; API bit-string
  FIPS (pesan tak selaras byte) tidak dibuat — sufiks
  terdelimitasi 0x06/0x1F mengandaikan keselarasan itu.

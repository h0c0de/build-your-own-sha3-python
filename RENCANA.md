# Rencana Build 55 — SHA-3 / Keccak (FIPS 202)

Panduan: FIPS PUB 202 (dokumen standarnya sendiri, domain
publik AS) — permutasi KECCAK-p[1600, 24] alias Keccak-f,
konstruksi sponge KECCAK, dan enam fungsi SHA-3/SHAKE.
Konstanta putaran RC **diturunkan** dari LFSR `rc(t)`
Algoritme 5, bukan ditempel. Wasit: hashlib (sha3_* dan
shake_*) + contoh-contoh resmi Apendiks B FIPS 202.

## Irisan

1. **Permutasi + sponge satu-tembak** — Keccak-f[1600]
   (θ ρ π χ ι, 24 putaran), serap/peras byte-oriented,
   `sha3_256` satu-tembak. Uji: contoh Apendiks B utk
   SHA3-256 (pesan kosong, "abc", pola panjang) byte-exact.
2. **Keluarga penuh** — SHA3-224/384/512 + SHAKE128/256.
   Uji: contoh Apendiks B semua fungsi + diferensial
   hashlib lintas panjang termasuk batas rate.
3. **Sponge inkremental** — kelas `Spons`: update
   bertahap == satu-tembak, peras multi-blok (keluaran
   SHAKE melebihi rate), salin di tengah serap.

## Pagar selesai

- [x] Irisan 1 lulus uji
- [x] Irisan 2 lulus uji
- [x] Irisan 3 lulus uji
- [x] README + CATATAN lengkap
- [x] Total 22 cek, semua lulus

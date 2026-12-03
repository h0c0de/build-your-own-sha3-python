# Catatan Build 55 — SHA-3 / Keccak

## Irisan 1 — Permutasi dan sponge

Konsep inti: SHA-3 bukan rantai kompresi seperti SHA-256
(build #26) melainkan *sponge* — keadaan 1600 bit yang
diaduk permutasi tetap, pesan diserap ke bagian `rate`,
dan kapasitas `c` bit yang tak pernah tersentuh masukan
adalah margin keamanannya. Lima langkah putarannya
masing-masing punya tugas: θ menyebar paritas kolom,
ρ memutar tiap lajur dengan offset berbeda, π memindah
posisi lajur, χ satu-satunya langkah tak-linear, dan
ι menyuntik konstanta agar putaran tak simetris.

Konstanta ι diturunkan, tidak ditempel: `rc(t)` adalah
LFSR Galois 8-bit dari Algoritme 5, dan RC[i] hanya
berbit di posisi 2^j − 1. Jangkar ganda membuktikannya —
RC[0], RC[1], RC[23] cocok dengan nilai tercetak, dan
Keccak-f atas keadaan nol menghasilkan lajur rujukan
0xF1258F7940E1DDE7… persis.

## Irisan 2 — Keluarga penuh

Satu-satunya perbedaan keenam fungsi adalah pasangan
(kapasitas, sufiks): SHA-3 memakai sufiks bit `01`
(byte terdelimitasi 0x06), SHAKE memakai `1111` (0x1F).
Diferensial melawan hashlib pada 19 panjang yang dipilih
mengelilingi *semua* rate (72/104/136/144/168 byte)
menangkap kesalahan padding di tepi blok — tempat
implementasi sponge paling sering diam-diam salah.

Pelajaran jangkar build ini: nilai SHAKE256 dari ingatan
ternyata kurang satu byte di ekornya (…ed576 vs …ed5762f)
dan protokol seri menangkapnya *sebelum* diterima —
jangkar yang tidak diverifikasi ke wasit bukan jangkar.

## Irisan 3 — Spons inkremental

Fase serap dan peras dipisah tegas: update sesudah peras
ditolak, `digest()` bekerja atas salinan keadaan, dan
perasan SHAKE bisa dilanjutkan lintas panggilan melewati
batas blok rate. Bahwa update per 7 byte identik dengan
satu-tembak membuktikan mesin posisi bloknya benar —
bukan sekadar kasus mudah yang lulus.

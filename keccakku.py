"""SHA-3 & SHAKE dari nol mengikuti FIPS PUB 202.

Jantungnya adalah permutasi KECCAK-p[1600, 24] (dikenal
sebagai Keccak-f[1600]): keadaan 5x5 lajur 64-bit yang
diaduk 24 putaran langkah theta, rho, pi, chi, iota.
Di atasnya konstruksi sponge KECCAK menyerap pesan ke
`rate` bit terluar keadaan dan memeras keluaran dari
tempat yang sama; `capacity` bit sisanya tak pernah
tersentuh langsung — di situlah letak keamanannya.

Konstanta putaran RC tidak ditempel sebagai tabel jadi:
ia diturunkan dari fungsi rc(t) berbasis LFSR persis
seperti Algoritme 5 FIPS 202. Offset rotasi rho mengikuti
Tabel 2.

API:
  Spons(kapasitas, sufiks)   kelas inkremental
  sha3_224/256/384/512(data) -> bytes
  shake_128/256(data, n)     -> bytes (n byte keluaran)
"""

_M64 = (1 << 64) - 1

# Offset rotasi rho per (x, y) — FIPS 202 Tabel 2.
_ROT = (
    (0, 36, 3, 41, 18),
    (1, 44, 10, 45, 2),
    (62, 6, 43, 15, 61),
    (28, 55, 25, 21, 56),
    (27, 20, 39, 8, 14),
)


def _rc(t):
    """Fungsi rc FIPS 202 Algoritme 5 (LFSR Galois)."""
    if t % 255 == 0:
        return 1
    r = [1, 0, 0, 0, 0, 0, 0, 0]
    for _ in range(t % 255):
        r = [0] + r
        r[0] ^= r[8]
        r[4] ^= r[8]
        r[5] ^= r[8]
        r[6] ^= r[8]
        r = r[:8]
    return r[0]


def _konstanta_putaran():
    """RC[i] berbit di posisi 2**j - 1 sebesar rc(j + 7i)."""
    tabel = []
    for i in range(24):
        nilai = 0
        for j in range(7):
            if _rc(j + 7 * i):
                nilai |= 1 << ((1 << j) - 1)
        tabel.append(nilai)
    return tuple(tabel)


_RC = _konstanta_putaran()


def _rot(x, n):
    if n == 0:
        return x
    return ((x << n) | (x >> (64 - n))) & _M64


def keccak_f(a):
    """Permutasi KECCAK-p[1600, 24] di tempat.

    `a` adalah daftar 25 lajur; lajur (x, y) di indeks
    x + 5*y.
    """
    for rc in _RC:
        # theta: paritas kolom menyebar ke tetangga
        c = [a[x] ^ a[x + 5] ^ a[x + 10] ^ a[x + 15] ^ a[x + 20]
             for x in range(5)]
        d = [c[(x - 1) % 5] ^ _rot(c[(x + 1) % 5], 1)
             for x in range(5)]
        for x in range(5):
            for y in range(5):
                a[x + 5 * y] ^= d[x]
        # rho + pi: putar tiap lajur lalu pindahkan
        b = [0] * 25
        for x in range(5):
            for y in range(5):
                b[y + 5 * ((2 * x + 3 * y) % 5)] = \
                    _rot(a[x + 5 * y], _ROT[x][y])
        # chi: satu-satunya langkah tak-linear
        for y in range(5):
            baris = b[5 * y:5 * y + 5]
            for x in range(5):
                a[x + 5 * y] = baris[x] ^ (
                    (~baris[(x + 1) % 5] & _M64)
                    & baris[(x + 2) % 5])
        # iota: pecah simetri antar-putaran
        a[0] ^= rc
    return a


class Spons:
    """Konstruksi sponge KECCAK[c] dgn sufiks terdelimitasi.

    sufiks adalah byte terdelimitasi FIPS 202: 0x06 untuk
    SHA-3 (bit sufiks 01 + bit pad pertama), 0x1F untuk
    SHAKE (1111 + bit pad pertama).
    """

    def __init__(self, kapasitas, sufiks):
        if kapasitas % 8 or not (0 < kapasitas < 1600):
            raise ValueError("kapasitas harus kelipatan 8 bit")
        self.rate = (1600 - kapasitas) // 8  # dalam byte
        self._sufiks = sufiks
        self._a = [0] * 25
        self._pos = 0          # posisi serap di blok berjalan
        self._memeras = False
        self._sisa = b""       # sisa perasan blok berjalan

    # -- serap ------------------------------------------------
    def update(self, data):
        if self._memeras:
            raise ValueError("spons sudah masuk fase peras")
        data = bytes(data)
        i = 0
        while i < len(data):
            ambil = min(self.rate - self._pos, len(data) - i)
            for k in range(ambil):
                lajur = (self._pos + k) // 8
                geser = 8 * ((self._pos + k) % 8)
                self._a[lajur] ^= data[i + k] << geser
            self._pos += ambil
            i += ambil
            if self._pos == self.rate:
                keccak_f(self._a)
                self._pos = 0
        return self

    def _tutup_serap(self):
        # pad10*1: byte sufiks di posisi berjalan, bit 1
        # terakhir di byte penutup blok rate.
        lajur = self._pos // 8
        self._a[lajur] ^= self._sufiks << (8 * (self._pos % 8))
        lajur = (self.rate - 1) // 8
        self._a[lajur] ^= 0x80 << (8 * ((self.rate - 1) % 8))
        keccak_f(self._a)
        self._memeras = True
        self._pos = 0

    # -- peras ------------------------------------------------
    def peras(self, n):
        """Peras n byte; panggilan berikutnya melanjutkan."""
        if not self._memeras:
            self._tutup_serap()
        hasil = bytearray()
        while len(hasil) < n:
            if not self._sisa:
                blok = bytearray()
                for i in range(self.rate):
                    blok.append(
                        (self._a[i // 8] >> (8 * (i % 8))) & 0xFF)
                self._sisa = bytes(blok)
            ambil = min(n - len(hasil), len(self._sisa))
            hasil += self._sisa[:ambil]
            self._sisa = self._sisa[ambil:]
            if not self._sisa and len(hasil) < n:
                keccak_f(self._a)
        return bytes(hasil)

    def digest(self, n):
        """Peras n byte dari salinan (keadaan tak berubah)."""
        klon = Spons.__new__(Spons)
        klon.rate = self.rate
        klon._sufiks = self._sufiks
        klon._a = list(self._a)
        klon._pos = self._pos
        klon._memeras = self._memeras
        klon._sisa = self._sisa
        return klon.peras(n)

    def salin(self):
        klon = Spons.__new__(Spons)
        klon.rate = self.rate
        klon._sufiks = self._sufiks
        klon._a = list(self._a)
        klon._pos = self._pos
        klon._memeras = self._memeras
        klon._sisa = self._sisa
        return klon


def _satu_tembak(kapasitas, sufiks, data, n):
    s = Spons(kapasitas, sufiks)
    s.update(data)
    return s.peras(n)


def sha3_224(data=b""):
    return _satu_tembak(448, 0x06, data, 28)


def sha3_256(data=b""):
    return _satu_tembak(512, 0x06, data, 32)


def sha3_384(data=b""):
    return _satu_tembak(768, 0x06, data, 48)


def sha3_512(data=b""):
    return _satu_tembak(1024, 0x06, data, 64)


def shake_128(data=b"", n=32):
    return _satu_tembak(256, 0x1F, data, n)


def shake_256(data=b"", n=64):
    return _satu_tembak(512, 0x1F, data, n)

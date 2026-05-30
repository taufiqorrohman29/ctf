# Hilal Roots - Ramadhan CTF Crypto (Medium)

`Hilal Roots` adalah challenge RSA yang didesain agar peserta wajib memakai Coppersmith (`small_roots`) di SageMath untuk mendapatkan flag.

## Ringkasan

- Nama: `Hilal Roots`
- Kategori: `Cryptography`
- Level: `Medium`
- Flag format: `RAMADHANCTF{...}`
- Solusi utama: univariate Coppersmith (small root modulo `N`)

## Struktur Folder

```text
hilal_roots/
├── challenge.yaml
├── Dockerfile
├── Makefile
├── README.md
├── requirements-sage.txt
├── dist/
│   ├── chall.txt
│   └── README_player.txt
├── private/
│   ├── flag.txt
│   └── instance.json
├── solve/
│   └── solve.sage
└── src/
    └── generate_instance.py
```

## Deskripsi Peserta (siap copy)

```text
Hilal terlihat jelas, tapi isi langitnya masih tersembunyi.

Kami mengenkripsi sebuah pesan dengan RSA:
  c = m^e mod N

Kamu tahu format flag selalu:
  RAMADHANCTF{...}

Kamu juga tahu panjang bagian plaintext yang belum diketahui.
Sisanya, cari sendiri.
```

## File yang Diberikan ke Peserta

Berikan hanya:

- `dist/chall.txt`
- `dist/README_player.txt`

Jangan berikan folder `private/` dan `solve/`.

## Cara Regenerate Instance

Jalankan:

```bash
make generate
```

Atau manual:

```bash
python3 src/generate_instance.py \
  --output-dist dist/chall.txt \
  --output-private private/instance.json \
  --output-flag private/flag.txt \
  --bits 640 \
  --body-len 20
```

Jika ingin flag tetap (deterministik), set nilai `--flag-body`:

```bash
python3 src/generate_instance.py \
  --flag-body "ramadhan_root_26work" \
  --output-dist dist/chall.txt \
  --output-private private/instance.json \
  --output-flag private/flag.txt
```

## Cara Menjalankan Solver Resmi

```bash
make solve
```

Atau:

```bash
sage solve/solve.sage dist/chall.txt
```

## Validasi Difficulty (Medium)

- Tidak bisa integer cube-root langsung (`m^3 > N`).
- Unknown body cukup panjang (20 byte) namun masih `x < N^(1/3)` sehingga Coppersmith tetap feasible (untuk default 640-bit).
- Peserta pemula RSA dasar akan mentok, tapi peserta yang paham lattice/Coppersmith bisa solve dalam waktu wajar.

## Catatan Organiser

- Ubah `body_len` bila ingin tuning:
  - Lebih mudah: 13-17
  - Medium stabil: 18-22
  - Lebih sulit: 23-25 (dekat batas Coppersmith untuk 640-bit)
- Untuk eksponen `e=3`, jaga agar `m^3 > N` (hindari body terlalu pendek).
- Jika perlu variasi lain, bisa naikkan modulus ke 1024/1536-bit lalu sesuaikan `body_len`.

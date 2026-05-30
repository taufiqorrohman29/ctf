# Organizer Guide - Kode Imsak

## Challenge profile
- Nama: `Kode Imsak`
- Kategori: Reverse Engineering
- Variants:
  - `medium`: transform 1 round, tanpa timing guard/env guard.
  - `hard`: transform 2 round + chain mode + round shuffle + timing/env guard.
- Format flag default:
  - `RAMADHANCTF{1m54k_c0d3_s4hur_0n_t1m3}`

## Mekanisme validasi
1. Panjang flag divalidasi (`FLAG_LEN = 37`).
2. Prefix/suffix dicek (`RAMADHANCTF{` dan `}`).
3. Payload 24 byte dipermutasi (`kPerm`).
4. Transformasi per-round:
   - XOR dengan `kKey` + seed schedule.
   - rotate-left dinamis.
   - penambahan offset `kAdd`.
   - optional chain mix (`hard`).
5. Optional round shuffle (`hard`).
6. Hasil akhir dibandingkan ke `kTarget`.
7. CRC32 payload diverifikasi dengan masked constant (`kCrcXor`, `kCrcExpected`).

## Anti-analysis yang dipakai
- `ptrace(PTRACE_TRACEME)` + parsing `/proc/self/status` (`TracerPid`).
- Seed berubah jika terdeteksi debugger.
- String prompt disimpan XOR-encoded.
- Opaque predicate + shadow validator (decoy path).
- Hard variant:
  - env check (`LD_PRELOAD`, `LD_LIBRARY_PATH`).
  - timing guard (latency tinggi => seed berubah).

## Estimasi solve time
- Medium: 40-90 menit.
- Hard: 90-180 menit.

## Hint yang disarankan
1. "Fokus ke fungsi transform payload 24 byte."
2. "Perilaku dapat berubah saat runtime ter-trace debugger."
3. "Konstanta transform bisa di-invert secara matematis."

## Build dan packaging
```bash
cd /root/kode_imsak_factory
./tools/build_all.sh
./tools/make_release.sh
```

Hasil zip:
- `dist/kode_imsak_medium-dist.zip`
- `dist/kode_imsak_hard-dist.zip`

## Verifikasi internal author
```bash
cd /root/kode_imsak_factory
python3 solver/author_solver.py build/manifest_medium.json build/manifest_hard.json
```

## Tuning difficulty cepat
- Lebih mudah:
  - nonaktifkan `enable_chain` / `enable_round_shuffle` di hard.
  - naikkan `timing_threshold_ns`.
- Lebih susah:
  - tambah `rounds`.
  - aktifkan chain + shuffle di medium.
  - ganti seed/konstanta agar setiap event unik.

## Operasional event
- Rilis hanya binary stripped + README player.
- Jangan rilis file `build/manifest_*.json` ke peserta.
- Simpan `build/manifest_*.json` untuk validasi internal/backup.

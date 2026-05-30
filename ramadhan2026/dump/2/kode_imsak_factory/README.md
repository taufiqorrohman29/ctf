# Kode Imsak Challenge Factory

Generator lengkap untuk challenge reverse engineering `Kode Imsak`.

## Output utama
- `dist/kode_imsak_medium` (stripped release)
- `dist/kode_imsak_hard` (stripped release)
- `build/kode_imsak_medium_dbg` (debug binary)
- `build/kode_imsak_hard_dbg` (debug binary)
- `build/generated_<variant>.h` (konstanta C hasil generator)
- `build/manifest_<variant>.json` (metadata author)

## Quick start
```bash
cd /root/kode_imsak_factory
chmod +x tools/*.sh tools/*.py solver/*.py
./tools/build_all.sh
./tools/make_release.sh
python3 tools/make_gzctf_import.py --variant all
```

## Ubah flag
Edit `config/challenge.json` lalu rebuild. Bisa juga override langsung:
```bash
python3 tools/generate_constants.py --config config/challenge.json --all --out-dir build \
  --flag 'RAMADHANCTF{contoh_payload_24_charsxx}'
```

## Struktur
- `src/kode_imsak.c` : engine validasi + anti-debug ringan.
- `tools/generate_constants.py` : generator konstanta per variant.
- `tools/build_all.sh` : compile semua binary.
- `tools/make_release.sh` : bikin paket zip siap distribusi.
- `tools/make_gzctf_import.py` : bikin ZIP import game untuk GZCTF.
- `solver/author_solver.py` : solver internal untuk verifikasi author.
- `docs/` : panduan organizer + player README.

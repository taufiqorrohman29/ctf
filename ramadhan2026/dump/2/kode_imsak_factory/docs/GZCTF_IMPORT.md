# GZCTF Import - Kode Imsak

## Generate package
```bash
cd /root/kode_imsak_factory
./tools/build_all.sh
python3 tools/make_gzctf_import.py --variant all
```

Output:
- `dist/kode_imsak_medium-gzctf-import.zip`
- `dist/kode_imsak_hard-gzctf-import.zip`

## Import di GZCTF
1. Login admin.
2. Buka menu game edit.
3. Pilih `Import Game`.
4. Upload salah satu ZIP package di atas.
5. Setelah import selesai:
   - unhide game,
   - enable challenge,
   - review waktu game (start/end),
   - publish.

## Catatan
- Paket ini pakai format transfer `GZCTF-GAME` (`manifest.json`, `game.json`, `challenges/`, `files/`).
- Binary challenge dimasukkan sebagai attachment lokal dan hash file sudah sinkron.
- Flag challenge diambil otomatis dari `build/manifest_<variant>.json`.

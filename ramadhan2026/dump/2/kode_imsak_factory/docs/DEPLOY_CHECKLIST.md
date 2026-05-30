# Deploy Checklist

1. Build sukses:
```bash
./tools/build_all.sh
```
2. Solver author cocok dengan flag:
```bash
python3 solver/author_solver.py build/manifest_medium.json build/manifest_hard.json
```
3. Paket release jadi:
```bash
./tools/make_release.sh
```
4. Cek isi zip hanya:
- `kode_imsak`
- `README.txt`
- `SHA256SUMS`
5. Upload artifact ke platform CTF.
6. Siapkan hints bertahap (minimal 2).

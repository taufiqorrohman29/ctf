# Kode Imsak (Hard) - Detail Organizer

## Metadata rekomendasi
- Title: `Kode Imsak (Hard)`
- Category: `Reverse`
- Type: `StaticAttachment`
- Original Score: `450`
- Min Score Rate: `0.20`
- Difficulty: `7.0`
- Submission Limit: `0` (unlimited)
- Enable Traffic Capture: `false`

## Flag
Lihat file `FLAG.txt`.

## Attachment
- File: `kode_imsak`
- SHA256: `ed4d9fc1c67391f471871f0bc0342a3c5237deefa8c21a5b39c50c719fafab08`

## Add ke game existing (UI)
1. Buka game existing di GZCTF -> `Edit`.
2. `Challenges` -> `Add Challenge`.
3. Isi Title/Category/Type sesuai metadata di atas.
4. Simpan, lalu buka detail challenge.
5. Upload attachment `kode_imsak`.
6. Tambahkan static flag dari `FLAG.txt`.
7. Set hint dari `HINTS.txt`.
8. Enable challenge ketika siap rilis.

## Verifikasi lokal
```bash
chmod +x kode_imsak
printf 'RAMADHANCTF{1m54k_c0d3_s4hur_0n_t1m3}\n' | ./kode_imsak
```
Expected: `Akses admin terbuka...`

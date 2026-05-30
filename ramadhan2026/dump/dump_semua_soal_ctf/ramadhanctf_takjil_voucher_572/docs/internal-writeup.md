# Internal Writeup (Organizer Only)

## Vulnerability
- Type: IDOR (Broken Access Control)
- Location: `GET /api/voucher/:id`
- Root cause: tidak ada validasi `voucher.owner_id == current_user.id`

## Reproduce
1. Login dengan akun player:
   - username: `player`
   - password: `ramadhan123`
2. Buka `http://<host>:572/voucher/2001`
3. Ubah URL menjadi `http://<host>:572/voucher/2003`
4. Lihat response JSON voucher admin
5. Ambil nilai `code`

## Flag
`RAMADHANCTF{v0ucher_nya_kamu_kok_aku_bisa_liat}`

## Why Easy
- Tidak butuh tooling kompleks.
- Cukup observasi endpoint dan ganti angka ID.
- Tidak ada chaining vuln.

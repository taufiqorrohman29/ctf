# Organizer Validation Checklist

## A. Functional
1. `GET /login` terbuka.
2. Login `player / ramadhan123` sukses.
3. Dashboard menampilkan 2 voucher milik player (`2001`, `2002`).
4. Voucher admin (`2003`) tidak muncul di dashboard player.
5. Logout bekerja.

## B. Intended Solve Path
1. Peserta login pakai akun player.
2. Peserta membuka detail voucher dan melihat pattern endpoint `/api/voucher/<id>`.
3. Peserta mengubah id ke `2003`.
4. API mengembalikan voucher admin.
5. Field `code` berisi flag valid.

## C. Security Hygiene (Unintended Path Control)
1. Query DB memakai parameterized query.
2. Tidak ada endpoint debug terbuka.
3. Tidak ada leak `.env`/backup file.
4. Tidak ada SQLi/XSS/RCE yang disengaja.
5. Hanya 1 intended vuln: IDOR pada `/api/voucher/:id`.

## D. Infra
1. `docker compose ps` status `Up` + `healthy`.
2. Port publish `572:572` aktif.
3. `restart: unless-stopped` aktif di compose.
4. Container restart tetap bisa serve challenge normal.

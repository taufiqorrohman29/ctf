# Voucher Zakat (Web CTF - Medium)

Challenge web Ramadhan dengan jalur intended:

1. Path traversal di endpoint preview template.
2. Leak `SESSION_SECRET` dari file `.env`.
3. Forge signed cookie agar `role=admin`.
4. Akses `/admin/flag`.

## Stack

- Node.js + Express + EJS
- Signed cookie kustom (HMAC-SHA256)
- UI custom CSS tema Ramadhan

## Jalankan dengan Docker Compose

```bash
cd /root/voucherzakat
docker compose up -d --build
```

Service akan berjalan dengan:

- Host port: `23`
- Container port: `3000`
- Restart policy: `unless-stopped`

Cek status:

```bash
docker compose ps
docker compose logs -f
```

Stop:

```bash
docker compose down
```

## Jalankan Tanpa Docker

```bash
cd /root/voucherzakat
npm install
npm start
```

Default listen pada `PORT=3000` (lihat `.env`).

## Endpoint Penting

- `/` beranda
- `/register` daftar user
- `/login` login
- `/dashboard` panel user
- `/api/voucher/preview?template=...` endpoint vuln
- `/admin` panel admin
- `/admin/flag` flag endpoint

## Variabel Environment

File `.env`:

- `PORT`
- `SESSION_SECRET`
- `FLAG`
- `ADMIN_PASSWORD`

## Catatan Organizer

- Intended vuln hanya traversal + cookie forgery.
- Tidak ada jalur SQLi/XSS yang dibutuhkan untuk solve.
- `robots.txt` berisi hint halus untuk peserta.

## Verifikasi Intended Solve

Setelah service hidup, jalankan:

```bash
cd /root/voucherzakat
pip install -r requirements.txt
python3 solve.py
```

Script akan otomatis:

1. Register user biasa.
2. Leak `.env` via traversal.
3. Forge cookie admin.
4. Ambil flag dari `/admin/flag`.

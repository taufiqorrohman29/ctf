# Takjil Voucher (Web Easy) - RamadhanCTF

Challenge web easy bertema Ramadhan dengan kerentanan **IDOR** pada endpoint detail voucher.

## 1) Challenge Metadata
- Nama: `Takjil Voucher`
- Kategori: `Web`
- Level: `Easy`
- Flag: `RAMADHANCTF{v0ucher_nya_kamu_kok_aku_bisa_liat}`
- Akun peserta:
  - Username: `player`
  - Password: `ramadhan123`

## 2) Deskripsi Publik (No Hint)
Gunakan teks berikut di platform CTF:

`Platform internal pembagian voucher takjil sudah online. Login pakai akun peserta yang diberikan, lalu cari voucher spesial Ramadhan.`

Tidak ada hint publik.

## 3) Struktur Proyek
```
ramadhanctf_takjil_voucher_572/
├── app/
│   ├── app.py
│   ├── init_db.py
│   └── entrypoint.sh
├── docs/
│   ├── ctfd-config.md
│   ├── organizer-validation.md
│   └── internal-writeup.md
├── Dockerfile
├── docker-compose.yml
└── README.md
```

## 4) Deploy (Port 572 + Unless Stopped)
Dari folder ini jalankan:

```bash
docker compose up -d --build
```

Cek status:

```bash
docker compose ps
docker compose logs --tail=100
```

Akses challenge:

- `http://<host>:572`

Stop service:

```bash
docker compose down
```

Karena policy restart sudah `unless-stopped`, container otomatis hidup lagi saat daemon Docker restart kecuali kamu stop manual.

## 5) Endpoint
- `GET /` -> redirect login/dashboard
- `GET /login` -> form login
- `POST /login` -> autentikasi
- `POST /logout` -> logout
- `GET /dashboard` -> daftar voucher user login
- `GET /voucher/:id` -> halaman detail voucher
- `GET /api/voucher/:id` -> endpoint rentan IDOR

## 6) Vulnerability Intent
Endpoint `GET /api/voucher/:id` hanya mengecek user sudah login, tetapi **tidak mengecek kepemilikan voucher** (`owner_id`).

## 7) Catatan Operasional
- DB SQLite di-reset tiap container start oleh `init_db.py` untuk menjaga state challenge konsisten.
- Tidak ada attachment file untuk peserta.
- Tidak ada hint pada platform.

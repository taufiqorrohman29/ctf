# Qiyam Ledger - Player Notes

Aplikasi ini menyediakan:
- register/login
- personalisasi theme
- report URL untuk moderator review

## Tujuan
Ambil flag dari server challenge.

## Batasan
- Challenge ini **bukan blackbox**: source code dan infra disertakan.
- Fokus pada analisis kode dan chaining bug antar-service.

## Akses Lokal
- Endpoint publik: `http://localhost:126`
- API publik: lihat `openapi-public.yaml`

## Quickstart
```bash
docker compose up -d --build
```

## Catatan
- Service internal tidak diekspos lewat reverse proxy.
- Fitur report berjalan asynchronous, cek status report secara berkala.

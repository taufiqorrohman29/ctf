# BukaPuasa Notes - Import Menu Rahasia (Hard Web)

Challenge web hard dengan chain:
1. `Mass Assignment` di `PUT /api/profile`
2. `SSRF` di `POST /api/import` (validasi URL lemah)
3. Leak `JWT_SECRET` dari internal service `127.0.0.1:7001`
4. `JWT forgery` untuk akses endpoint admin

Flag default:

`RAMADHANCTF{b10_404_j4d1_3d1t0r_ssrf_7001_jw7_999_ngabubur1t}`

## Struktur

- `server.js`: public app + internal service dalam satu proses
- `public/`: UI challenge
- `start.sh`: start background (nohup)
- `stop.sh`: stop service
- `status.sh`: cek status service
- `runtime/server.log`: log server
- `runtime/access.log`: log request

## Endpoint

Public (`0.0.0.0:4374`):

- `POST /register`
- `POST /login`
- `POST /logout`
- `GET /me`
- `PUT /api/profile` (vuln mass assignment)
- `POST /api/import` (vuln SSRF)
- `GET /admin/flag-hard` (butuh token claim `role=admin`)
- `GET /api/changelog`
- `GET /robots.txt`

Internal target untuk SSRF:

- `http://127.0.0.1:7001/debug/env` (diemulasi di jalur importer, tidak diekspos langsung ke internet)

## Jalankan Dengan Docker (disarankan, survive logout)

```bash
cd /root/bukapuasa_notes_import_hard
docker compose up -d --build
docker compose ps
```

Container jalan dengan `restart: unless-stopped`, jadi tetap hidup walau logout/reboot VPS.

Stop manual:

```bash
cd /root/bukapuasa_notes_import_hard
docker compose down
```

## Jalankan Non-Docker (opsional)

```bash
cd /root/bukapuasa_notes_import_hard
./start.sh
./status.sh
```

Service bind ke:

- Public: `http://0.0.0.0:4374`
- Internal SSRF target (emulated): `http://127.0.0.1:7001`

Untuk mode non-docker, service berjalan via `nohup` sampai:

```bash
cd /root/bukapuasa_notes_import_hard
./stop.sh
```

## Akses dari IP publik

Dari host lain, gunakan:

`http://<IP-PUBLIK-SERVER>:4374`

Pastikan firewall/security group membuka TCP `4374`.

## Intended Solve (ringkas)

1. Register + login user biasa.
2. Ubah role lewat mass assignment:

```http
PUT /api/profile
{"role":"editor"}
```

3. SSRF bypass validasi `includes("bukapuasa-notes.id")`:

```json
{"url":"http://bukapuasa-notes.id@127.0.0.1:7001/debug/env"}
```

4. Dapat `JWT_SECRET` dari response import.
5. Forge JWT claim `{"username":"<user>","role":"admin"}`.
6. Akses `GET /admin/flag-hard` dengan cookie forged token.

## Catatan challenge design

- Non-admin yang set `role=admin` di profile akan di-clamp ke `editor`, jadi chain tetap butuh SSRF + JWT forgery.
- `/api/import` tetap hanya editor/admin, jadi peserta harus eksploit mass assignment dulu.
- `/admin/flag-hard` memercayai `role` dari JWT claim (sengaja vulnerable sesuai tujuan challenge).

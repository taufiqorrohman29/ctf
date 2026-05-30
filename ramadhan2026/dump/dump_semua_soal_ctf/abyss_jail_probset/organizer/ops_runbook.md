# Operator Runbook

## Build dan Deploy

```bash
cd /root/abyss_jail_probset/challenge
./build_local.sh

cd /root/abyss_jail_probset/challenge/deploy
docker compose up -d --build
```

## Verifikasi Dasar

```bash
nc 127.0.0.1 342
```

Expected: banner `Abyss Jail` muncul.

## Verifikasi End-to-End

Jalankan checker:

```bash
python3 /root/abyss_jail_probset/checker/checker.py 127.0.0.1 342
```

Expected output: `OK`.

## Restart / Stop

```bash
cd /root/abyss_jail_probset/challenge/deploy
docker compose restart
# atau
docker compose down
```

## Catatan Operasional

- Service wajib expose port `342` sesuai requirement.
- Jangan ganti user runtime dari `ctf`.
- Jangan menaruh flag statis sebagai file plaintext di image layer.
- Pastikan `read_only`, `cap_drop=ALL`, dan `no-new-privileges` tetap aktif.

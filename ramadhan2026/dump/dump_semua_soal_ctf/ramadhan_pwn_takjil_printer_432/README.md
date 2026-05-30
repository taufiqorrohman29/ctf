# Takjil Printer (Pwn - Medium)

`masuk cuma liat ">>", sisanya antara hoki, halu, dan doa sebelum sahur`

## Flag

`RAMADHANCTF{format_string_bukan_tempat_curhat_bang}`

## Ringkasan Konsep

- Challenge pwn tanpa shell interaktif.
- Bug utama: dua kali `printf(user_input)` (format string).
- Proteksi: `NX`, `Canary`, `PIE`, `Partial RELRO`.
- Jalur intended: leak alamat `win`, hitung base PIE, lalu hijack `dprintf@GOT` ke `win`.

## File

- `src/chall.c`: source challenge.
- `Dockerfile`: build + runtime container.
- `docker-compose.yml`: deploy port `432` dengan `restart: unless-stopped`.
- `flag.txt`: flag.
- `solve/solve.py`: solver panitia.
- `solve/intended-solve.md`: writeup intended.
- `challenge.yml`: metadata challenge.

## Build Lokal

```bash
cd /root/ramadhan_pwn_takjil_printer_432
make
```

## Deploy Docker (Recommended)

```bash
cd /root/ramadhan_pwn_takjil_printer_432
make dist
docker compose up -d --build
```

Service listen di:

```text
nc <host> 432
```

Stop service:

```bash
docker compose down
```

## Verifikasi Solve

```bash
cd /root/ramadhan_pwn_takjil_printer_432
python3 solve/solve.py 127.0.0.1 432
```

## Hint (opsional untuk platform)

1. `Input kamu dipakai sebagai format string, bukan string biasa.`
2. `Leak dulu, nulis belakangan.`
3. `Target yang enak adalah GOT function yang dipanggil setelah input kedua.`

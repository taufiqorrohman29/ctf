# Abyss Jail Probset (RAMADHAN CTF)

Paket ini berisi challenge pwn lengkap dengan deployment `nc` di port `342`, solver intended, checker, dan dokumentasi penyelenggara.

## Flag

`RAMADHANCTF{b1nsh_k3jeb4k_gr3p_nang1s_sed_nyengir}`

## Struktur

- `challenge/src/` source code binary vuln + restricted jail shell.
- `challenge/deploy/` Docker + compose deploy ready.
- `challenge/dist/` artefak build untuk distribusi.
- `solver/` script solve intended path.
- `checker/` health checker eksploit + validasi flag.
- `organizer/` metadata challenge dan panduan operator.
- `docs/` detail probset lengkap (design, exploit path, hints, QA).

## Quick Start

1. Build lokal artefak dist:

```bash
cd /root/abyss_jail_probset/challenge
./build_local.sh
```

2. Deploy container (listen port `342`):

```bash
cd /root/abyss_jail_probset/challenge/deploy
docker compose up -d --build
```

3. Cek service:

```bash
nc 127.0.0.1 342
```

4. Jalankan checker:

```bash
python3 /root/abyss_jail_probset/checker/checker.py 127.0.0.1 342
```

## Intended Exploit Ringkas

1. Leak alamat PIE via format-string di input nickname.
2. Gunakan UAF (stale pointer edit) untuk overwrite function pointer `printer` ke `win()` sambil menjaga `magic` tetap valid.
3. Trigger `show` untuk lompat ke `win()` dan masuk restricted interactive shell.
4. Baca `flag.txt` pakai bypass command: `echo "$(<fla?.tx?)"`.

Detail lengkap ada di `docs/probset_detail.md`.

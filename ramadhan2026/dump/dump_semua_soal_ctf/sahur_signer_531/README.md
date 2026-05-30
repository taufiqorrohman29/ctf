# Sahur Signer - RAMADHANCTF Crypto (Medium)

`Sahur Signer` adalah challenge ECDSA partial-nonce leakage dengan akses **remote-only** via `nc <host> 531`.

Peserta harus mengambil signature dari service, menyusun model Hidden Number Problem, lalu menyelesaikannya dengan lattice (SageMath + fpylll). Setelah private key ditemukan, peserta submit private key ke service untuk mendapatkan flag.

## Ringkasan

- Nama: `Sahur Signer`
- Kategori: `Cryptography`
- Level: `Medium`
- Mode akses: `Remote service` (`nc host 531`)
- Solusi intended: CVP/LLL lattice untuk ECDSA nonce leakage

## Struktur Folder

```text
sahur_signer_531/
├── challenge.yml
├── Dockerfile
├── docker-compose.yml
├── entrypoint.sh
├── Makefile
├── README.md
├── requirements.txt
├── dist/
│   └── README_player.txt
├── private/
│   ├── flag.txt
│   └── instance.env
├── solve/
│   ├── intended-solve.md
│   └── solve.sage
└── src/
    ├── chall.py
    ├── crypto_core.py
    └── generate_instance.py
```

## Model Kerentanan

Server melakukan ECDSA pada `secp256k1` dengan nonce bocor sebagian:

- `k = (hint << tail_bits) + e`
- `0 <= e < 2^tail_bits`

Persamaan ECDSA:

- `s = k^{-1}(h + d*r) mod n`

Definisikan:

- `t = r * s^{-1} mod n`
- `u = (hint << tail_bits) - h * s^{-1} mod n`

Maka:

- `t*d - u = e (mod n)` dengan `e` kecil.

Kumpulan persamaan ini menjadi Hidden Number Problem. Solver intended membangun lattice:

- `L = { n*q + d*t }`

Lalu menyelesaikan CVP terhadap target `u` untuk mendapatkan vektor terdekat, kemudian merekonstruksi `d`.

## Parameter Default (Recommended Medium)

- `TAIL_BITS=40`
- `MAX_SIGN=30`
- Signature praktis untuk solve stabil: `~22-28`

## Jalankan Lokal (Docker)

```bash
cd /root/sahur_signer_531
make up
```

Cek service:

```bash
nc 127.0.0.1 531
```

Stop:

```bash
make down
```

## Jalankan Solver Intended

Contoh terhadap service lokal:

```bash
sage solve/solve.sage --host 127.0.0.1 --port 531 --count 26
```

## Generate Instance Baru

```bash
python3 src/generate_instance.py \
  --flag 'RAMADHANCTF{ganti_dengan_flag_real}' \
  --seed 'seed-instance-baru' \
  --tail-bits 40 \
  --max-sign 30 \
  --out private/instance.env
```

## Environment Penting

- `FLAG`: flag final.
- `PRIVKEY_HEX`: private key tetap (hex) untuk instance statis.
- `INSTANCE_SEED`: dipakai bila `PRIVKEY_HEX` tidak diset.
- `TAIL_BITS`: jumlah bit tail nonce yang tidak diketahui.
- `MAX_SIGN`: batas query signature per koneksi.
- `PORT`: port listener (`531` default).

## Catatan Organiser

- Untuk deployment CTF, set `PRIVKEY_HEX` eksplisit agar instance konsisten.
- Jangan distribusikan folder `solve/` dan `private/` ke peserta.
- File publik cukup `dist/README_player.txt`.

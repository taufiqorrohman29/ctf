# Bedug Bytecode (Easy)

Challenge kategori **misc/web hybrid** bertema Ramadhan dengan VM emoji sederhana.

## Deskripsi Publik
Mesin bedug digital masjid sedang error. Operator cuma bisa masukin rangkaian emoji sebagai bytecode. Kalau irama bytecode benar, mesin akan menampilkan hadiah rahasia. Coba pahami VM-nya dan bunyikan pola yang tepat.

## Flag
`RAMADHANCTF{bedug_bytecode_gampang_tapi_gacor}`

## Spesifikasi Teknis
- Framework: Flask
- Port default: `445`
- Endpoint:
  - `GET /` halaman challenge
  - `POST /api/run` eksekusi program emoji
  - `GET /api/opcodes` daftar opcode yang diizinkan
  - `GET /healthz` health check

## Mekanisme VM
- Mapping opcode didefinisikan di server (`app.py`) dan client (`static/vm.js`).
- `✅` adalah opcode finalizer wajib di akhir program.
- Server menghasilkan string output dari rangkaian emoji.
- Jika output == `BEDUG_GACOR_1447`, server mengembalikan flag.

## Struktur File
- `app.py` backend challenge
- `templates/index.html` UI challenge
- `static/style.css` styling frontend
- `static/vm.js` VM client-side (intentionally readable for easy)
- `static/app.js` integrasi UI dan API
- `flag.txt` flag challenge
- `challenge.yml` metadata platform CTF
- `solve/solve.py` solver otomatis panitia
- `solve/intended-solve.md` writeup intended path
- `start.sh` / `stop.sh` / `status.sh` kontrol service lokal

## Run Lokal
```bash
cd /root/bedug_bytecode_easy
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
PORT=445 python3 app.py
```

## Kontrol Service Cepat
```bash
cd /root/bedug_bytecode_easy
./start.sh
./status.sh
./stop.sh
```

## Run Docker
```bash
cd /root/bedug_bytecode_easy
docker build -t bedug-bytecode-easy:latest .
docker run --rm -p 445:445 bedug-bytecode-easy:latest
```

## Verifikasi Solve
```bash
cd /root/bedug_bytecode_easy
python3 solve/solve.py
```

Output sukses akan menampilkan flag.

## Catatan Penyelenggara
- Untuk deployment platform CTF, cukup expose port `445`.
- Untuk mode easy, tidak perlu handout file; cukup berikan URL instance.
- Hint opsional:
  1. `Cek JavaScript static.`
  2. `Program harus ditutup simbol tertentu.`

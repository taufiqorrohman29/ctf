# Kalkulator Tarawih (Web - Hidden SSTI)

Challenge web dengan tampilan depan berupa kalkulator biasa. Di bawah kalkulator ada tombol `Play Music` yang memutar lagu dari:
`https://i.top4top.io/m_3711o88h51.mp3`

## Flag
`RAMADHANCTF{h3k3r_s3jati_ng3h3k_p4k3_k4lkul4t0r}`

## Komponen
- `app.py`: Flask app (kalkulator + endpoint preview tersembunyi rentan SSTI).
- `templates/index.html`: UI kalkulator.
- `static/style.css`: styling tampilan.
- `static/app.js`: logic kalkulator dan tombol musik.
- `flag.txt`: flag target.
- `solve/solve.py`: solver panitia.
- `solve/intended-solve.md`: penjelasan jalur solve.
- `challenge.yml`: metadata challenge.

## Endpoint
- `GET /` -> kalkulator biasa.
- `POST /api/eval` -> kalkulasi aritmatika aman.
- `GET /api/v1/preview?tpl=...` -> endpoint rentan (hidden path).
- `GET /healthz` -> health check.

## Jalankan Lokal
```bash
cd /root/ramadhan_calc_music
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python3 app.py
```
Default berjalan di `0.0.0.0:329`.

## Kontrol Service Cepat
```bash
cd /root/ramadhan_calc_music
./start.sh
./status.sh
./stop.sh
```

## Jalankan Docker
```bash
cd /root/ramadhan_calc_music
docker build -t kalkulator-tarawih:latest .
docker run --rm -p 329:329 kalkulator-tarawih:latest
```

## Verifikasi
```bash
cd /root/ramadhan_calc_music
python3 solve/solve.py
```

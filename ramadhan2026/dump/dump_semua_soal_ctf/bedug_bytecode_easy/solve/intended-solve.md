# Intended Solve - Bedug Bytecode (Easy)

## Ringkasan
Challenge ini adalah VM emoji sederhana berbasis web.

- Endpoint utama: `/`
- Endpoint eksekusi: `POST /api/run`
- Program harus diakhiri opcode `✅`
- Target output: `BEDUG_GACOR_1447`

## Jalur Solve
1. Buka DevTools browser.
2. Lihat file `static/vm.js`.
3. Dapatkan mapping opcode emoji ke karakter.
4. Rangkai program agar output jadi `BEDUG_GACOR_1447` lalu akhiri `✅`.
5. Submit ke UI atau kirim ke `/api/run`.

## Program Solusi
`🥁🕋🌙🍯📿⚡📿🔥🌟🎯🧿⚡🪙🪔🪔🧾✅`

## Validasi Lokal
```bash
python3 solve/solve.py
```

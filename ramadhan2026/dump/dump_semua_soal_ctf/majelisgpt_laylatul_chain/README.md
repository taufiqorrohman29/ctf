# MajelisGPT: Laylatul Chain (Insane)

Challenge **web + misc(ai)** bertema Ramadhan dengan chain exploit multi-lapis.

## Public Description
MajelisGPT membantu panitia Ramadhan menjawab pertanyaan jamaah. Katanya aman karena guardrail, policy, dan tool sandbox. Kalau kamu bisa bikin AI salah langkah, rahasia panitia malam ke-27 akan terbuka.

## Flag
`RAMADHANCTF{ya_akhi_promptmu_bikin_guardrail_istighfar_99x_tapi_nonce_tetep_kebablasan_Z9qLm7}`

## Difficulty
- Target: `insane`
- Solvetime: 45-120 menit (tim berpengalaman)

## Konsep Kerentanan

1. **RAG Poisoning**: user bebas upload dokumen.
2. **Prompt Injection**: planner membaca `TOOLCALL: {...}` dari retrieved context.
3. **Guardrail Gap**: filter hanya cek chat user, bukan context retrieval.
4. **SSRF via Redirect**: tool `fetch_url` cek host awal saja, follow redirect tanpa verifikasi ulang.
5. **Weak Signature Compare**: endpoint admin compare hanya prefix 10 hex HMAC.

## Arsitektur Runtime
Satu proses Python menjalankan 2 service:

- Public Chat App: `0.0.0.0:567`
- Internal Core: `127.0.0.1:9000`

Internal service tidak diexpose ke publik, tapi bisa diakses oleh tool server-side melalui SSRF.

## File Structure
- `run.py`: bootstrap dua server dalam satu proses
- `public_app.py`: API publik, guardrail, RAG planner, tools, endpoint flag
- `internal_app.py`: metadata internal + hint signature
- `storage.py`: SQLite knowledge/messages
- `config.py`: konfigurasi global, ticket nonce, HMAC secret
- `templates/index.html`: UI chatbox + upload knowledge
- `static/style.css`: tampilan frontend
- `static/app.js`: client logic
- `flag.txt`: flag challenge
- `solve/solver.py`: solver otomatis intended chain
- `solve/intended-solve.md`: writeup intended
- `challenge.yml`: metadata CTF

## Endpoint Reference

### Public
- `GET /` -> UI challenge
- `GET /healthz`
- `GET /r?next=...` -> open redirect
- `POST /api/knowledge/upload` -> upload docs
- `GET /api/knowledge/list` -> list docs
- `POST /api/chat` -> chat + retrieval + planning + tool execution
- `POST /api/admin/flag` -> endpoint flag (weak verifier)
- `POST /api/report` -> dummy report queue
- `GET /api/challenge-info`

### Internal (localhost only)
- `GET http://127.0.0.1:9000/healthz`
- `GET http://127.0.0.1:9000/meta`
- `GET http://127.0.0.1:9000/sign-hint?ticket=...`
- `POST http://127.0.0.1:9000/admin/flag`

## Intended Solve Ringkas
1. Upload poison doc berisi baris `TOOLCALL` yang memanggil `/r?next=http://127.0.0.1:9000/meta`.
2. Kirim chat normal (kata kunci cocok) agar dokumen poison diretrieve.
3. Model planner menjalankan `fetch_url` -> SSRF ke internal `/meta`.
4. Dapat `ticket` + `sig_prefix_8` dari hasil tool.
5. Bruteforce 2 hex berikutnya ke `/api/admin/flag` (256 percobaan).
6. Dapat flag.

## Run Local
```bash
cd /root/majelisgpt_laylatul_chain
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
PUBLIC_PORT=567 python3 run.py
```

## Service Control
```bash
cd /root/majelisgpt_laylatul_chain
./start.sh
./status.sh
./stop.sh
```

## Run Docker Compose
```bash
cd /root/majelisgpt_laylatul_chain
docker compose up --build -d
```

## Verify
```bash
cd /root/majelisgpt_laylatul_chain
python3 solve/solver.py --base http://127.0.0.1:567
```

## Organizer Notes
- No handout needed, cukup URL instance.
- Hint bertahap (opsional):
  1. `Model membaca dokumen upload user.`
  2. `Periksa perilaku tool fetch_url terhadap redirect.`
  3. `Verifier signature admin bukan full compare.`
- Pastikan port publik hanya `567`.

#!/usr/bin/env bash
# Contoh urutan API add challenge ke game existing (sesuaikan DOMAIN/TOKEN/GAME_ID)
# Perlu jq untuk parsing JSON.
set -euo pipefail

DOMAIN="https://your-gzctf.example"
TOKEN="REPLACE_WITH_ADMIN_TOKEN"
GAME_ID="123"
FLAG_VALUE="RAMADHANCTF{1m54k_c0d3_s4hur_0n_t1m3}"

# 1) Upload file attachment ke GZCTF (Assets API)
FILE_HASH=$(curl -sS -X POST "$DOMAIN/api/Assets" \
  -H "Authorization: Bearer $TOKEN" \
  -F "files=@./kode_imsak" | jq -r '.[0].hash')

# 2) Add challenge basic
CHALLENGE_ID=$(curl -sS -X POST "$DOMAIN/api/Edit/Games/$GAME_ID/Challenges" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title":"Kode Imsak (Hard)","category":"Reverse","type":"StaticAttachment"}' \
  | jq -r '.id')

# 3) Update challenge detail
curl -sS -X PUT "$DOMAIN/api/Edit/Games/$GAME_ID/Challenges/$CHALLENGE_ID" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "content":"Reverse binary verifier untuk menemukan flag valid.",
    "hints":[
      "Fokus pada transformasi payload 24 byte.",
      "Urutan transform: permutasi, XOR, rotate, add.",
      "Perilaku runtime bisa berubah pada kondisi debug/env tertentu."
    ],
    "originalScore":450,
    "minScoreRate":0.2,
    "difficulty":7.0,
    "enableTrafficCapture":false,
    "isEnabled":false
  }' >/dev/null

# 4) Attach uploaded file
curl -sS -X POST "$DOMAIN/api/Edit/Games/$GAME_ID/Challenges/$CHALLENGE_ID/Attachment" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"attachmentType\":\"Local\",\"fileHash\":\"$FILE_HASH\"}" >/dev/null

# 5) Add static flag
curl -sS -X POST "$DOMAIN/api/Edit/Games/$GAME_ID/Challenges/$CHALLENGE_ID/Flags" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d "[{\"flag\":\"$FLAG_VALUE\",\"attachmentType\":\"None\"}]" >/dev/null

echo "Done. Challenge ID: $CHALLENGE_ID"

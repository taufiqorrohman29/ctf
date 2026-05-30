#!/bin/bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OUT_DIR="$ROOT_DIR/public_handout"

rm -rf "$OUT_DIR"
mkdir -p "$OUT_DIR"

cp "$ROOT_DIR/dist/abyss_jail" "$OUT_DIR/"
cp "$ROOT_DIR/dist/README-player.md" "$OUT_DIR/README.md"

cd "$OUT_DIR"
zip -r ../abyss-jail-public.zip .

echo "[+] public handout: $ROOT_DIR/abyss-jail-public.zip"

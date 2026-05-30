#!/bin/bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SRC_DIR="$ROOT_DIR/src"
DIST_DIR="$ROOT_DIR/dist"

mkdir -p "$DIST_DIR"

gcc "$SRC_DIR/abyss_jail.c" -o "$DIST_DIR/abyss_jail" \
  -O2 -fPIE -pie -fstack-protector-all -D_FORTIFY_SOURCE=2 \
  -Wl,-z,relro,-z,now,-z,noexecstack

gcc "$SRC_DIR/jailsh.c" -o "$DIST_DIR/jailsh" \
  -O2 -fPIE -pie -fstack-protector-all -D_FORTIFY_SOURCE=2 \
  -Wl,-z,relro,-z,now,-z,noexecstack

strip "$DIST_DIR/jailsh"

cp "$ROOT_DIR/deploy/run_chall.sh" "$DIST_DIR/run_chall.sh"
chmod +x "$DIST_DIR/run_chall.sh"

echo "[+] build complete in $DIST_DIR"

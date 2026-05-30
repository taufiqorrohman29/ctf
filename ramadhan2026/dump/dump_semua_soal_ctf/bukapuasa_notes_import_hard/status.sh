#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"
PID_FILE="$ROOT_DIR/runtime/server.pid"

if [[ ! -f "$PID_FILE" ]]; then
  echo "[!] Server belum jalan (PID file tidak ada)."
  exit 1
fi

PID="$(cat "$PID_FILE")"
if kill -0 "$PID" 2>/dev/null; then
  echo "[+] Server aktif PID=$PID"
  echo "[+] Public URL: http://0.0.0.0:4374"
  exit 0
fi

echo "[!] PID file ada, tapi proses mati (PID=$PID)"
exit 1

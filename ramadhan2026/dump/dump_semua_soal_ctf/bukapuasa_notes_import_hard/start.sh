#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"
PID_FILE="$ROOT_DIR/runtime/server.pid"
LOG_FILE="$ROOT_DIR/runtime/server.log"

mkdir -p "$ROOT_DIR/runtime"

if [[ -f "$PID_FILE" ]]; then
  OLD_PID="$(cat "$PID_FILE")"
  if [[ -n "$OLD_PID" ]] && kill -0 "$OLD_PID" 2>/dev/null; then
    echo "[!] Server sudah jalan dengan PID $OLD_PID"
    echo "[i] Log: $LOG_FILE"
    exit 0
  fi
fi

export PUBLIC_HOST="0.0.0.0"
export PUBLIC_PORT="4374"

nohup node "$ROOT_DIR/server.js" >>"$LOG_FILE" 2>&1 &
NEW_PID=$!
echo "$NEW_PID" > "$PID_FILE"

echo "[+] Server started"
echo "[+] PID: $NEW_PID"
echo "[+] URL: http://0.0.0.0:4374"
echo "[+] Log: $LOG_FILE"

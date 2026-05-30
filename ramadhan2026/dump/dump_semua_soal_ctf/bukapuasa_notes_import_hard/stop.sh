#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"
PID_FILE="$ROOT_DIR/runtime/server.pid"

if [[ ! -f "$PID_FILE" ]]; then
  echo "[!] PID file tidak ditemukan. Server kemungkinan sudah berhenti."
  exit 0
fi

PID="$(cat "$PID_FILE")"

if [[ -z "$PID" ]]; then
  echo "[!] PID kosong."
  rm -f "$PID_FILE"
  exit 0
fi

if kill -0 "$PID" 2>/dev/null; then
  kill "$PID"
  sleep 1
  if kill -0 "$PID" 2>/dev/null; then
    kill -9 "$PID" 2>/dev/null || true
  fi
  echo "[+] Server dengan PID $PID dihentikan"
else
  echo "[!] Proses PID $PID tidak aktif"
fi

rm -f "$PID_FILE"

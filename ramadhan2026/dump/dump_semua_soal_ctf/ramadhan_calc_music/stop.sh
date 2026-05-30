#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

if [[ ! -f server.pid ]]; then
  echo "Tidak ada server.pid"
  exit 0
fi

PID="$(cat server.pid)"
if kill -0 "$PID" 2>/dev/null; then
  kill "$PID"
  echo "Server dihentikan (PID $PID)."
else
  echo "Proses PID $PID sudah tidak aktif."
fi

rm -f server.pid
rm -f server.port

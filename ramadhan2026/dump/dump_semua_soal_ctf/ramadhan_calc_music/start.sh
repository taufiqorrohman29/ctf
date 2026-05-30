#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"
PORT="${PORT:-329}"

if [[ -f server.pid ]] && kill -0 "$(cat server.pid)" 2>/dev/null; then
  echo "Server sudah jalan (PID $(cat server.pid))."
  exit 0
fi

nohup env PORT="$PORT" python3 app.py >server.log 2>&1 &
echo $! >server.pid
echo "$PORT" >server.port
sleep 1

if kill -0 "$(cat server.pid)" 2>/dev/null; then
  echo "Server aktif di port $PORT (PID $(cat server.pid))."
else
  echo "Server gagal start. Lihat server.log"
  exit 1
fi

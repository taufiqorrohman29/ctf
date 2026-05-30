#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"
PORT=329
if [[ -f server.port ]]; then
  PORT="$(cat server.port)"
fi

if [[ -f server.pid ]] && kill -0 "$(cat server.pid)" 2>/dev/null; then
  echo "running pid=$(cat server.pid) port=$PORT"
else
  echo "stopped"
fi

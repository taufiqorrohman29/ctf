#!/usr/bin/env sh
set -eu

PORT="${PORT:-329}"
curl -fsS "http://127.0.0.1:${PORT}/healthz" >/dev/null
curl -fsS "http://127.0.0.1:${PORT}/" | grep -qi "Kalkulator"

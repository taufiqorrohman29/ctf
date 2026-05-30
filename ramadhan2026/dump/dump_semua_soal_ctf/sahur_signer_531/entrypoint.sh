#!/bin/sh
set -eu

PORT="${PORT:-531}"
exec socat "TCP-LISTEN:${PORT},reuseaddr,fork" EXEC:"python3 -u /app/src/chall.py",stderr

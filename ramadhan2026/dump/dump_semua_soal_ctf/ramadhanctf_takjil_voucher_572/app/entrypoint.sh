#!/bin/sh
set -eu

python3 /app/init_db.py
exec python3 /app/app.py

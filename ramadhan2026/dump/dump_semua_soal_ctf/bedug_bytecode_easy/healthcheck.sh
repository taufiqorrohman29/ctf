#!/usr/bin/env sh
set -eu

curl -fsS http://127.0.0.1:445/healthz >/dev/null

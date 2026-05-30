#!/usr/bin/env sh
set -eu

curl -fsS http://127.0.0.1:567/healthz >/dev/null

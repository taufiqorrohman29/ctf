#!/bin/sh
set -eu

PORT="${PORT:-214}"
exec /home/ctf/ld-linux-x86-64.so.2 \
    --library-path /home/ctf \
    /home/ctf/imsak_blindpwn "${PORT}"

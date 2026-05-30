#!/bin/sh
set -eu

PORT="${PORT:-432}"
exec socat "TCP-LISTEN:${PORT},reuseaddr,fork" EXEC:/home/ctf/chall,stderr

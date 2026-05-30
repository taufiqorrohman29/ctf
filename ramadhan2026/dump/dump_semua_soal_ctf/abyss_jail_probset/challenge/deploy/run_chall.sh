#!/bin/bash
set -eu

ulimit -t 60
ulimit -n 64
ulimit -u 128

cd /home/ctf
exec timeout 120 /home/ctf/abyss_jail

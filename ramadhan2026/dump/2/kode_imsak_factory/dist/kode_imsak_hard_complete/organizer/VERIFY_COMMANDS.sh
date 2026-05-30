#!/usr/bin/env bash
set -euo pipefail

chmod +x ./kode_imsak

echo '[*] Test valid flag'
printf 'RAMADHANCTF{1m54k_c0d3_s4hur_0n_t1m3}\n' | ./kode_imsak || true

echo

echo '[*] Test invalid flag'
printf 'RAMADHANCTF{wrong_wrong_wrong_wrong}\n' | ./kode_imsak || true

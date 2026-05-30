# imsak_blindpwn

Final pwn challenge package for RamadhanCTF.

## Quick metadata

- Name: `imsak_blindpwn`
- Category: `Pwn`
- Difficulty: `Insane`
- Author: `Panitia RamadhanCTF`
- Service port: `214/tcp`
- Final flag: `RAMADHANCTF{aku_bukan_jago_pwn_cuma_jago_ngetes_crash}`

## Story (player-facing)

> Alarm imsak nyala, service cuma jawab `OK` kalau kamu sopan. Salah dikit, langsung putus.  
> Bisa gak dapetin isi `flag.txt` tanpa output leak yang manis?

## Player objective

Read `/home/ctf/flag.txt` from a blind oracle service.

## Handout to players

1. `imsak_blindpwn` (ELF)
2. `libc.so.6`
3. `ld-linux-x86-64.so.2`

## Build locally

```bash
cd /root/imsak_blindpwn
make clean && make && make dist
```

## Run locally (native)

```bash
cd /root/imsak_blindpwn
./imsak_blindpwn 214
```

## Run with Docker (recommended for infra)

```bash
cd /root/imsak_blindpwn
docker compose up --build -d
```

Service endpoint:

```text
nc <host> 214
```

## Challenge behavior

1. Parent process does `accept + fork` (no `exec`) so stack canary and libc mapping stay stable across connections.
2. Child duplicates socket to stdin/stdout/stderr, sets `alarm(2)`, then applies seccomp.
3. Vulnerable function reads `0x300` bytes into `0x80` stack buffer.
4. If function returns safely, service prints `OK\n`.
5. If stack canary or return path invalid, connection drops (crash oracle).

## Security profile

- `Canary`: ON
- `NX`: ON
- `RELRO`: Full
- `PIE`: OFF
- `seccomp`: allowlist `read`, `write`, `openat`, `exit`, `exit_group`, `rt_sigreturn`

## Intended solve path

1. Blind brute-force canary byte-by-byte using `OK` vs disconnect.
2. Build ROP stage-1 to leak `write@GLIBC`.
3. Compute libc base.
4. Build ROP stage-2 ORW:
   - `read(0, bss, ...)` path string
   - `open(path, O_RDONLY)` (glibc internally uses `openat`)
   - `read(3, bss+0x100, 0x100)`
   - `write(1, bss+0x100, 0x100)`

## Suggested scoreboard setup

- Initial points: `500`
- Minimum points: `350`
- Decay: medium
- Solve estimate: `40-120 minutes` for strong pwn teams

## Hint set (optional)

1. Hint 1 (100 pts): "Output bukan leak, tapi crash oracle."
2. Hint 2 (150 pts): "Fork server tanpa exec bikin canary stabil."
3. Hint 3 (200 pts): "Seccomp blok `execve`; pikirkan ORW."

## Organizer checklist

1. Confirm service exposed at host port `214`.
2. Confirm `flag.txt` permission readable only by service user/group.
3. Confirm exploit script works against deployed container.
4. Confirm attachments match runtime libc/ld.

## Included solver

`solve.py` already performs:

1. blind canary brute-force,
2. libc leak,
3. ORW chain to print flag.

Usage:

```bash
cd /root/imsak_blindpwn
python3 solve.py HOST=127.0.0.1 PORT=214 FLAG_PATH=/root/imsak_blindpwn/flag.txt
```

Mode tambahan:

```bash
# default, ambil flag
python3 solve.py HOST=127.0.0.1 PORT=214 MODE=flag

# stop setelah leak canary + libc
python3 solve.py HOST=127.0.0.1 PORT=214 MODE=leak

# coba shell interaktif (di chall ini expected gagal karena seccomp blok execve/system)
python3 solve.py HOST=127.0.0.1 PORT=214 MODE=shell
```

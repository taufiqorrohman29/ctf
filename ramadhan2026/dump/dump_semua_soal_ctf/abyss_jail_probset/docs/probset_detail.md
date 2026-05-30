# Probset Detail - Abyss Jail

## 1. Identitas Challenge

- Nama: `Abyss Jail: grep nangis, sed nyengir`
- Kategori: `Pwn`
- Kesulitan target: `Hard/Insane`
- Endpoint: `nc <host> 342`
- Flag final (single static):
  - `RAMADHANCTF{b1nsh_k3jeb4k_gr3p_nang1s_sed_nyengir}`

## 2. Narasi untuk Peserta

Service notes sederhana ternyata punya bug memori. Bahkan kalau sudah dapat shell, command tetap dibatasi filter ketat. Target kamu bukan root, tapi cukup baca `flag.txt` di shell interaktif.

## 3. Tujuan Design

- Wajib chain 2 tahap:
  1. Info leak (`format string`) untuk recover PIE base.
  2. Memory corruption (`UAF stale-pointer edit`) untuk hijack function pointer.
- Post-exploit tidak langsung selesai:
  - Shell yang didapat adalah `jail shell` dengan allowlist + blacklist naif.
  - Akses flag butuh bypass command.
- Non-root by design:
  - Service jalan sebagai user `ctf`, tanpa privilege escalation path.

## 4. Arsitektur Teknis

### 4.1 Binary vuln (`abyss_jail`)

- Proteksi compile:
  - PIE
  - Full RELRO
  - Canary
  - NX
  - FORTIFY
- Primitive bug:
  - Format string di nickname: `printf(nick)`.
  - UAF logic bug:
    - `free` tidak men-NULL pointer slot.
    - Slot stale tetap bisa `edit`.
    - Saat stale, size edit membesar sehingga bisa overwrite function pointer.
- Trigger RIP control:
  - `show` memanggil `note->printer(note->data)`.
  - Jika `printer` diganti ke `win`, masuk jail shell.

### 4.2 Restricted shell (`jailsh`)

- Hanya bisa diakses melalui `win()`.
- Wajib interactive TTY (`isatty` check).
- Shell policy:
  - First token command harus masuk allowlist (`echo`, `printf`, `id`, `whoami`, `ls`, `pwd`, `uname`, plus `help`/`exit`).
  - Ada filter naif untuk token terlarang (`cat`, `grep`, `sed`, dst, dan substring `flag`).
- Flag handling:
  - `flag.txt` berupa symlink ke `/tmp/.flag_ephemeral`.
  - Isi flag dibuat saat shell interaktif start.
  - Dihapus saat sesi shell selesai (`atexit` cleanup).

### 4.3 Deployment

- `socat` listener di port `342`.
- Per koneksi menjalankan instance challenge baru.
- `EXEC:...,pty,...` dipakai agar `isatty` valid di dalam proses challenge.

## 5. Intended Solve Path

1. Kirim payload format string multi `%p` pada nickname.
2. Ambil leak stack index intended (`84`) untuk dapat pointer return di area PIE.
3. Hitung PIE base dari offset leak.
4. `new` note index `0`.
5. `delete` note index `0` (menciptakan stale pointer/UAF).
6. `edit` index `0` (stale) dengan payload:
   - `0x40` padding.
   - overwrite `printer` -> alamat `win`.
   - set `magic` tetap `0x1337c0defeedbabe` agar integrity check lolos.
7. `show` index `0` untuk trigger callback.
8. Di jail shell, baca flag dengan bypass intended:
   - `echo "$(<fla?.tx?)"`

## 6. Kenapa Ini Tetap Sulit

- Peserta harus sadar bahwa leak format-string dipakai untuk PIE (bukan libc ROP).
- Ada integrity field (`magic`) yang harus dipertahankan; overwrite asal akan gagal di `show`.
- Akses shell belum endgame karena ada command gate.
- Perlu creative shell bypass meski command reader umum diblokir.

## 7. Hardening dan Security Posture

- Runtime user: non-root (`ctf`, UID 1000).
- Container hardening:
  - `cap_drop: ALL`
  - `no-new-privileges: true`
  - `read_only: true`
  - `tmpfs /tmp`
  - `pids_limit`
- Tidak ada SUID binary.
- Tidak ada akses root shell di jalur intended.

## 8. Hint Ladder (Opsional untuk Event)

- Hint 1 (ringan): "Input nama diprint ulang tanpa sanitasi format."
- Hint 2 (sedang): "Slot note yang di-free ternyata masih bisa di-edit."
- Hint 3 (berat): "`show` memanggil function pointer; jangan rusak field magic."
- Hint 4 (post-exploit): "`cat flag.txt` bukan satu-satunya cara baca file di bash."

## 9. Penilaian dan Scoring Rekomendasi

- Base points: `500`
- Dynamic minimum: `100`
- Difficulty tag: `hard`
- Solves expectation untuk event menengah: `3-12%` dari total tim.

## 10. Checklist QA Sebelum Rilis

- [ ] `checksec` sesuai target proteksi.
- [ ] Service `nc host 342` stabil restart-safe.
- [ ] Exploit intended berhasil end-to-end.
- [ ] `cat flag.txt` terblokir di jail shell.
- [ ] Bypass intended benar-benar bisa baca flag.
- [ ] Saat koneksi putus, file flag ephemeral hilang.
- [ ] Runtime process bukan root (`id` -> `uid=1000(ctf)`).

## 11. Known Tradeoff

- Filter command didesain sengaja naif agar ada bypass challenge; ini bukan mekanisme sandbox produksi.
- Karena challenge CTF, fokus adalah exploitability path yang edukatif, bukan shell policy yang sempurna.

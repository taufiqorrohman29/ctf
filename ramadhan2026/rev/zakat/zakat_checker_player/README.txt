Zakat License Checker v2 - RAMADHANCTF
======================================

Category: Reverse Engineering
Difficulty: Medium-Hard

Story:
Finance activation module gagal melakukan verifikasi lisensi.
Tim internal memberikan akun resmi, tetapi token aktivasi hilang.
Tugasmu: temukan token valid untuk akun berikut.

Official Account:
- Name : LembagaAmalRamadhan
- Email: finance@ramadhanctf.id

Token format:
ZKT2-XXXX-XXXX-XXXX-XXXX-XXXX
(XXXX = uppercase hex)

Usage:
./zakat_checker "<name>" "<email>" "<token>"

Example:
./zakat_checker "LembagaAmalRamadhan" "finance@ramadhanctf.id" "ZKT2-AAAA-BBBB-CCCC-DDDD-EEEE"

Notes:
- Binary is Linux ELF 64-bit.
- No bruteforce intended.
- Solve by reverse engineering.

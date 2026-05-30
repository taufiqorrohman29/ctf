# Intended Solve - Takjil Printer

## Vulnerability

- `printf(name, (void *)win)` menerima format string user.
- `printf(msg)` juga menerima format string user.
- Setelah itu, program memanggil `dprintf(...)`.

## Proteksi

- PIE aktif, jadi alamat runtime berubah.
- Canary dan NX aktif.
- RELRO partial, sehingga GOT masih bisa ditulis.

## Jalur Solve

1. Kirim `%1$p` pada prompt pertama untuk leak alamat runtime `win`.
2. Hitung base PIE:
   - `pie_base = leak_win - offset_win`
3. Hitung alamat target:
   - `dprintf_got = pie_base + offset_dprintf_got`
4. Pada prompt kedua, kirim payload format string `%n` untuk overwrite `dprintf@GOT` ke alamat `win`.
5. Program memanggil `dprintf`, eksekusi lompat ke `win`, dan flag terbaca.

## Offset yang dipakai solver

- `WIN_OFF = 0x1310`
- `DPRINTF_GOT_OFF = 0x4050`
- `FMT_OFFSET = 70`

## Output sukses

`RAMADHANCTF{format_string_bukan_tempat_curhat_bang}`

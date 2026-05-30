# Intended Writeup (Internal)

## TL;DR Solve

1. Leak PIE via format string pada nickname.
2. Create note 0, delete note 0.
3. Edit note 0 (stale/UAF): overwrite
   - `printer` -> `win`
   - `magic` -> `0x1337c0defeedbabe`
4. Show note 0 => masuk jail shell.
5. Bypass baca flag:

```bash
echo "$(<fla?.tx?)"
```

## Kenapa `fla?.tx?`?

- Filter memblokir substring `flag` literal.
- Pattern wildcard `fla?.tx?` tidak mengandung token `flag` langsung, tapi tetap resolve ke `flag.txt`.

## Validasi Flag

Output expected:

`RAMADHANCTF{b1nsh_k3jeb4k_gr3p_nang1s_sed_nyengir}`

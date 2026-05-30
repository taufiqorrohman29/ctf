# Player Handout - Abyss Jail

## Files

- `abyss_jail` : binary challenge (ELF 64-bit, PIE).

## Remote

- `nc <HOST> 342`

## Objective

Dapatkan interactive shell dari binary, lalu baca `flag.txt` dari shell terbatas.

## Catatan

- Challenge tidak berjalan sebagai root.
- Jalur intended membutuhkan kombinasi bug memory + bypass command di shell.

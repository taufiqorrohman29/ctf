# Source Notes

## Files

- `abyss_jail.c`: binary pwn utama.
- `jailsh.c`: restricted shell yang memunculkan flag ephemeral.

## Compile Flags

Gunakan (sudah ada di script build):

- `-O2`
- `-fPIE -pie`
- `-fstack-protector-all`
- `-D_FORTIFY_SOURCE=2`
- `-Wl,-z,relro,-z,now,-z,noexecstack`

## Intended Vulnerability Chain

1. Format string leak PIE.
2. UAF stale-pointer edit untuk overwrite callback pointer.
3. Trigger callback ke `win()`.
4. Shell command bypass untuk baca `flag.txt`.

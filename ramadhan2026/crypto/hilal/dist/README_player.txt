Hilal Roots - Player Files

1) Baca parameter di chall.txt.
2) Plaintext memakai model:
   m = bytes_to_long(prefix || x)
   dengan x sepanjang unknown_length byte.
3) Format akhir flag:
   RAMADHANCTF{...}
4) Recover x dari persamaan:
   (prefix || x)^e = c (mod N)

Hint: ini kasus small-root pada RSA partial known plaintext.

#!/usr/bin/env sage
import sys

#data
N = 2599262849857101043718769766221548090826384226412826760952122256692587431896206661244431019155473210133432901447837978989642447898473257039862479953901191283375956693786999966330689272735100207
e = 3
c = 1794311697715372746008677651669399305251601143757785827579153046551728295914533333439520337140812474901185595662142216075240133841329258901364476854442600795533341359808584737159984934683361159

prefix = b"RAMADHANCTF{"
unknown_length = 21

print("[*] Memulai Operasi: Coppersmith PKPA (Approach 1)")

#menyediakan space untuk x, kita bisa mengakalinya dengan memangkatkan 256^lenx
P_int = int.from_bytes(prefix, 'big')
P_shifted = P_int * (256 ** unknown_length)

#biar bekerja dalam ruang mod
ZmodN = Zmod(N)
PR.<x> = PolynomialRing(ZmodN)

# Membangun fungsi: f(x) = (x + P_shifted)^3 - c mod N
f = (x + P_shifted)^e - c
f = f.monic()

#LLL
# X adalah batas atas pencarian (21 bytes)
roots = f.small_roots(X=(256 ** unknown_length), beta=1.0, epsilon=0.1)

if roots:
    print("Akar ditemukan")

    # Ekstraksi hasil
    x_val = int(roots[0])
    x_bytes = x_val.to_bytes(unknown_length, 'big')
    full_msg = prefix + x_bytes

    # Validasi Kriptografis Mandiri
    m_int = int.from_bytes(full_msg, 'big')
    if pow(m_int, e, N) == c:
        print("[V] Validasi RSA: C == M^E mod N (Sukses)")
        print(f"\n[!] FLAG: {full_msg.decode('utf-8')}")
    else:
        print("tidak valid, ada yang salah dengan operasi modulo")
else:
    print("Eksploitasi gagal.")
    sys.exit(1)

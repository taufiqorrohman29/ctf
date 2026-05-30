#!/usr/bin/env sage
"""
Hilal Roots - Coppersmith Small Root Attack (RSA e=3, partial known plaintext)

Model: m = bytes_to_long(prefix || x)
       c = m^e mod N
       prefix = "RAMADHANCTF{", x = 21 unknown bytes (termasuk "}" di akhir)

Approach: Coppersmith's method via SageMath small_roots()
"""
import sys

# ==========================================
# 1. PARAMETER DARI SOAL (chall.txt)
# ==========================================
N = 2599262849857101043718769766221548090826384226412826760952122256692587431896206661244431019155473210133432901447837978989642447898473257039862479953901191283375956693786999966330689272735100207
e = 3
c = 1794311697715372746008677651669399305251601143757785827579153046551728295914533333439520337140812474901185595662142216075240133841329258901364476854442600795533341359808584737159984934683361159

prefix = b"RAMADHANCTF{"
unknown_length = 21  # termasuk "}" di akhir

print("[*] Hilal Roots Solver")
print(f"    N bits   : {Integer(N).nbits()}")
print(f"    e        : {e}")
print(f"    unknown  : {unknown_length} bytes")
print(f"    prefix   : {prefix.decode()}")

# ==========================================
# 2. KONVERSI PREFIX KE INTEGER DAN SHIFT
# ==========================================
P_int = int.from_bytes(prefix, 'big')
P_shifted = P_int * (256 ** unknown_length)

print(f"    P_shifted bits: {Integer(P_shifted).nbits()}")

# ==========================================
# 3. BANGUN POLINOMIAL MODULAR
# ==========================================
ZmodN = Zmod(N)
PR.<x> = PolynomialRing(ZmodN)

# f(x) = (P_shifted + x)^e - c  mod N
# x mewakili 21 byte unknown
f = (x + P_shifted)^e - c
f = f.monic()

# ==========================================
# 4. COPPERSMITH SMALL ROOTS
# ==========================================
print("[*] Running Coppersmith small_roots (LLL)...")
print("[*] Bound X = 256^21 ~ 2^168")

# beta=1.0 karena kita cari root mod N (bukan mod faktor N)
# epsilon bisa di-tune jika default gagal
roots = f.small_roots(X=256^unknown_length, beta=1.0)

print(f"[*] Found {len(roots)} root(s)")

if roots:
    for i, root in enumerate(roots):
        x_val = int(root)
        x_bytes = x_val.to_bytes(unknown_length, 'big')
        full_msg = prefix + x_bytes

        print(f"\n[+] Root {i}: {x_val}")
        print(f"    x (hex): {x_bytes.hex()}")
        print(f"    x (raw): {x_bytes}")

        # Verifikasi
        m_int = int.from_bytes(full_msg, 'big')
        if pow(m_int, e, N) == c:
            print(f"    [V] Verified: pow(m, e, N) == c")
        else:
            print(f"    [X] Verification FAILED")
            continue

        try:
            flag = full_msg.decode('utf-8')
            print(f"\n[+] FLAG: {flag}")
        except Exception as err:
            print(f"\n[!] Decode error: {err}")
            print(f"    RAW bytes: {full_msg}")
else:
    print("\n[-] No roots found!")
    print("[-] Try adjusting epsilon or using a larger lattice dimension.")
    sys.exit(1)

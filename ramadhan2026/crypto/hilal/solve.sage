#!/usr/bin/env sage
"""
Hilal Roots - Coppersmith Small Root Attack (RSA e=3, partial known plaintext)

Model: m = bytes_to_long(prefix || unknown_bytes)
       c = m^e mod N
       prefix = "RAMADHANCTF{", unknown = 21 bytes (termasuk "}" di akhir)
"""
import sys

# ==========================================
# 1. PARAMETER
# ==========================================
N = 2599262849857101043718769766221548090826384226412826760952122256692587431896206661244431019155473210133432901447837978989642447898473257039862479953901191283375956693786999966330689272735100207
e = 3
c = 1794311697715372746008677651669399305251601143757785827579153046551728295914533333439520337140812474901185595662142216075240133841329258901364476854442600795533341359808584737159984934683361159

prefix = b"RAMADHANCTF{"
suffix = b"}"
unknown_length = 21  # total unknown bytes including suffix

print("[*] Hilal Roots Solver v2")
print(f"    N bits   : {Integer(N).nbits()}")
print(f"    e        : {e}")
print(f"    unknown  : {unknown_length} bytes ({unknown_length*8} bits)")

# ==========================================
# 2. APPROACH 1: Full unknown (prefix + x)
# ==========================================
P_int = int.from_bytes(prefix, 'big')
P_shifted = P_int * (256 ** unknown_length)

ZmodN = Zmod(N)
PR.<x> = PolynomialRing(ZmodN)

f = (x + P_shifted)^e - c
f = f.monic()

print("\n[*] Approach 1: f(x) = (P_shifted + x)^3 - c mod N")
print("[*] Trying various epsilon values for small_roots()...")

# Try different epsilon values (smaller = larger lattice = more likely to find root)
for eps in [1/10, 1/15, 1/20, 1/25, 1/30, 1/40, 1/50]:
    print(f"    epsilon = {float(eps):.4f} ...", end=" ", flush=True)
    try:
        roots = f.small_roots(X=256^unknown_length, beta=1.0, epsilon=eps)
        if roots:
            print(f"FOUND {len(roots)} root(s)!")
            x_val = int(roots[0])
            x_bytes = x_val.to_bytes(unknown_length, 'big')
            full_msg = prefix + x_bytes
            m_int = int.from_bytes(full_msg, 'big')
            if pow(m_int, e, N) == c:
                print(f"    [V] Verified!")
                try:
                    flag = full_msg.decode('utf-8')
                    print(f"\n[+] FLAG: {flag}")
                    sys.exit(0)
                except:
                    print(f"    RAW: {full_msg}")
                    sys.exit(0)
            else:
                print(f"    [X] Verification failed, trying next...")
        else:
            print("no roots")
    except Exception as ex:
        print(f"error: {ex}")

# ==========================================
# 3. APPROACH 2: Account for suffix "}"
#    m = prefix_shifted + x_middle_shifted + suffix_int
#    where x_middle is the unknown part between { and }
# ==========================================
print("\n[*] Approach 2: Accounting for known suffix '}'")
inner_unknown = unknown_length - 1  # 20 bytes between { and }
P_shifted2 = P_int * (256 ** unknown_length)
S_int = int.from_bytes(suffix, 'big')

# m = P_shifted2 + x * 256 + S_int  (x shifted by 1 byte for the "}")
# f(x) = (P_shifted2 + x*256 + S_int)^e - c mod N

PR2.<y> = PolynomialRing(ZmodN)
K = P_shifted2 + S_int
f2 = (K + y * 256)^e - c
f2 = f2.monic()

for eps in [1/10, 1/15, 1/20, 1/25, 1/30, 1/40, 1/50]:
    print(f"    epsilon = {float(eps):.4f} ...", end=" ", flush=True)
    try:
        roots = f2.small_roots(X=256^inner_unknown, beta=1.0, epsilon=eps)
        if roots:
            print(f"FOUND {len(roots)} root(s)!")
            y_val = int(roots[0])
            y_bytes = y_val.to_bytes(inner_unknown, 'big')
            full_msg = prefix + y_bytes + suffix
            m_int = int.from_bytes(full_msg, 'big')
            if pow(m_int, e, N) == c:
                print(f"    [V] Verified!")
                try:
                    flag = full_msg.decode('utf-8')
                    print(f"\n[+] FLAG: {flag}")
                    sys.exit(0)
                except:
                    print(f"    RAW: {full_msg}")
                    sys.exit(0)
            else:
                print(f"    [X] Verification failed")
        else:
            print("no roots")
    except Exception as ex:
        print(f"error: {ex}")

# ==========================================
# 4. APPROACH 3: Brute cube root (e=3, maybe m^3 < N)
# ==========================================
print("\n[*] Approach 3: Direct integer cube root (no modular reduction)")
from sage.all import Integer as SageInt

# Maybe m^3 < k*N for small k
for k in range(10000):
    val = k * N + c
    m_candidate, is_exact = SageInt(val).nth_root(e, truncate_mode=True)
    if m_candidate^e == val:
        m_bytes = int(m_candidate).to_bytes((int(m_candidate).bit_length() + 7) // 8, 'big')
        try:
            flag = m_bytes.decode('utf-8')
            if 'RAMADHANCTF{' in flag:
                print(f"    k = {k}")
                print(f"\n[+] FLAG: {flag}")
                sys.exit(0)
        except:
            pass

print("    No exact cube root found for k < 10000")
print("\n[-] All approaches failed.")
sys.exit(1)

from Crypto.Util.number import bytes_to_long, long_to_bytes
import decimal

# --- DATA DARI CHALL.TXT ---
N = 2599262849857101043718769766221548090826384226412826760952122256692587431896206661244431019155473210133432901447837978989642447898473257039862479953901191283375956693786999966330689272735100207
e = 3
c = 1794311697715372746008677651669399305251601143757785827579153046551728295914533333439520337140812474901185595662142216075240133841329258901364476854442600795533341359808584737159984934683361159

prefix = b"RAMADHANCTF{"
suffix = b"}"
unknown_len = 21
X = 2**(unknown_len * 8) # Batas atas nilai x yang dicari

# --- FUNGSI LLL SEDERHANA (Gram-Schmidt Orthogonalization) ---
def lll(basis):
    def dot(u, v): return sum(a*b for a, b in zip(u, v))
    def mu(u, v): return dot(u, v) / dot(u, u)
    def sub(u, v, scalar): return [a - int(scalar * b) for a, b in zip(u, v)]
    
    n = len(basis)
    ortho = [list(b) for b in basis]
    for i in range(n):
        for j in range(i):
            ortho[i] = [a - (dot(basis[i], ortho[j])/dot(ortho[j], ortho[j]))*b for a, b in zip(ortho[i], ortho[j])]
            
    while True:
        changed = False
        for i in range(1, n):
            for j in reversed(range(i)):
                m = round(dot(basis[i], ortho[j]) / dot(ortho[j], ortho[j]))
                if m != 0:
                    basis[i] = sub(basis[i], basis[j], m)
                    changed = True
            # Lovasz condition check (simplified)
            if dot(ortho[i], ortho[i]) < (0.75 - (dot(basis[i], ortho[i-1])/dot(ortho[i-1], ortho[i-1]))**2) * dot(ortho[i-1], ortho[i-1]):
                basis[i], basis[i-1] = basis[i-1], basis[i]
                # Re-orthogonalize
                for k in range(n):
                    ortho[k] = list(basis[k])
                    for l in range(k):
                        ortho[k] = [a - (dot(basis[k], ortho[l])/dot(ortho[l], ortho[l]))*b for a, b in zip(ortho[k], ortho[l])]
                changed = True
        if not changed: break
    return basis

# --- SETUP POLINOMIAL ---
# m(x) = K + B*x, di mana B = 2^8
K = (bytes_to_long(prefix) << ((unknown_len + 1) * 8)) + bytes_to_long(suffix)
B = 2**8

# f(x) = (K + Bx)^3 - c = a3*x^3 + a2*x^2 + a1*x + a0
a3 = pow(B, 3, N)
a2 = (3 * K * pow(B, 2, N)) % N
a1 = (3 * pow(K, 2, N) * B) % N
a0 = (pow(K, 3, N) - c) % N

# Buat Monic: f(x) * inv(a3) mod N
inv_a3 = pow(a3, -1, N)
a2 = (a2 * inv_a3) % N
a1 = (a1 * inv_a3) % N
a0 = (a0 * inv_a3) % N

# --- KONSTRUKSI KISI (LATTICE) ---
# Matriks Coppersmith sederhana untuk degree 3
matrix = [
    [N, 0, 0, 0],
    [0, N*X, 0, 0],
    [0, 0, N*X**2, 0],
    [a0, a1*X, a2*X**2, X**3]
]

print("[*] Running LLL reduction (this may take a few seconds)...")
reduced = lll(matrix)

# Baris pertama biasanya mengandung root
v = reduced[0]

# Rekonstruksi polinomial g(x) dari vektor v
# v[0] + v[1]*(x/X) + v[2]*(x/X^2) + v[3]*(x/X^3) = 0
# Karena kita hanya butuh root, kita bisa pakai library solver atau binary search
# Untuk degree 3, kita bisa pakai cara simpel mencari akar integer

def find_root_simple(coeffs, bounds):
    low, high = bounds
    while low <= high:
        mid = (low + high) // 2
        # g(mid) = v0 + v1*mid/X + v2*mid^2/X^2 + v3*mid^3/X^3
        val = v[0] + (v[1]*mid)//X + (v[2]*mid**2)//X**2 + (v[3]*mid**3)//X**3
        if val == 0: return mid
        if v[3] > 0: # Asumsi koefisien utama positif
            if val < 0: low = mid + 1
            else: high = mid - 1
        else:
            if val > 0: low = mid + 1
            else: high = mid - 1
    return None

x_found = find_root_simple(v, (0, X))

if x_found:
    m_final = K + B * x_found
    print(f"\n[+] SUCCESS!")
    print(f"Flag: {long_to_bytes(m_final).decode()}")
else:
    print("\n[-] Root not found. The lattice might need to be larger.")

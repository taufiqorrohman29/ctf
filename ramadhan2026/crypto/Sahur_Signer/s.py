from pwn import *
import json
from sage.all import *

# --- Parameter Kurva ---
n = 0xfffffffffffffffffffffffffffffffebaaedce6af48a03bbfd25e8cd0364141

HOST = '178.128.24.96'
PORT = 531

def solve():
    io = remote(HOST, PORT)

    io.recvuntil(b"tail_bits = ")
    tail_bits = int(io.recvline().strip())
    io.recvuntil(b"max_sign  = ")
    max_sign = int(io.recvline().strip())

    print(f"[+] Terkoneksi! Tail bits: {tail_bits}, Max Sign: {max_sign}")

    collected_data = []

    # --- 1. Ambil Data ---
    for i in range(max_sign):
        io.sendlineafter(b"> ", b"1")
        raw_json = io.recvline().decode().strip()
        try:
            data = json.loads(raw_json)
            h = int(data['h'], 16)
            r = int(data['r'], 16)
            s = int(data['s'], 16)
            hint = int(data['hint'], 16)
            collected_data.append((h, r, s, hint))
            print(f"[*] Mengambil Signature {i+1}/{max_sign}...", end='\r')
        except:
            continue
            
    print("\n[+] Data komplit! Membangun Matriks HNP...")

    m = len(collected_data)
    
    # --- 2. Prekomputasi A dan B ---
    # k = A + B*d mod n
    A = []
    B = []
    for i in range(m):
        h, r, s, hint = collected_data[i]
        s_inv = pow(s, -1, n)
        A.append((s_inv * h) % n)
        B.append((s_inv * r) % n)
        
    B0_inv = pow(B[0], -1, n)
    
    # --- 3. Bangun Matriks Eliminasi ---
    dim = m + 1
    L = Matrix(ZZ, dim, dim)
    
    # Kita geser (shift) nilai tebakan agar jadi minus/plus (simetris)
    # Ini membuat LLL bekerja jauh lebih akurat
    shift = 2**(tail_bits - 1) # 2^39
    W = shift 
    
    for i in range(1, m):
        idx = i - 1
        M_i = (B[i] * B0_inv) % n
        
        hint0_val = collected_data[0][3] << tail_bits
        hintI_val = collected_data[i][3] << tail_bits
        
        # Eliminasi d
        E_i = (A[i] - M_i * A[0] - hintI_val + M_i * hint0_val) % n
        E_prime_i = (E_i - shift + M_i * shift) % n
        
        # Isi baris Lattice
        L[idx, idx] = n
        L[m-1, idx] = M_i
        L[m, idx] = E_prime_i
        
    L[m-1, m-1] = 1
    L[m, m] = W
    
    # --- 4. Eksekusi LLL ---
    print("[*] Menjalankan LLL (mencari vektor terpendek)...")
    L_reduced = L.LLL()
    
    priv_key = None
    
    # --- 5. Ekstraksi dan Verifikasi ---
    for row in L_reduced:
        # Kita cari baris yang ujungnya adalah W atau -W
        if abs(row[-1]) == W:
            z0 = row[-2]
            if row[-1] == -W:
                z0 = -z0
            
            x0 = z0 + shift # Kembalikan ke nilai asli
            
            # Cek apakah nilai 40-bit masuk akal
            if 0 <= x0 < 2**tail_bits:
                k0 = (collected_data[0][3] << tail_bits) + x0
                potential_d = (B0_inv * (k0 - A[0])) % n
                
                # VERIFIKASI: Coba cocokkan dengan Signature ke-2
                k1_test = (A[1] + B[1] * potential_d) % n
                if (k1_test >> tail_bits) == collected_data[1][3]:
                    priv_key = potential_d
                    break
                    
    if priv_key:
        hex_priv = hex(priv_key)
        print(f"[!] PRIVATE KEY VALID DITEMUKAN: {hex_priv}")

        # --- 6. Submit ---
        io.sendlineafter(b"> ", b"2")
        io.sendlineafter(b"d (hex): ", hex_priv.encode())

        print("\n=== MENGAMBIL FLAG ===")
        # Ambil sisa output sampai selesai
        try:
            print(io.recvall(timeout=3).decode())
        except:
            io.interactive()
    else:
        print("[-] LLL gagal. Kurang hoki dengan datanya, coba jalankan ulang script ini!")
        io.close()

if __name__ == "__main__":
    solve()

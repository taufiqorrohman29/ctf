from pwn import *
import json
from sage.all import *

# --- 1. Parameter Kurva (secp256k1) ---
# Hampir semua CTF menggunakan kurva ini untuk ECDSA
n = 0xfffffffffffffffffffffffffffffffebaaedce6af48a03bbfd25e8cd0364141

# --- 2. Konfigurasi Koneksi ---
HOST = '178.128.24.96'
PORT = 531

def solve():
    io = remote(HOST, PORT)
    
    # Baca info awal
    io.recvuntil(b"tail_bits = ")
    tail_bits = int(io.recvline().strip())
    io.recvuntil(b"max_sign  = ")
    max_sign = int(io.recvline().strip())
    
    print(f"[+] Terkoneksi! Tail bits: {tail_bits}, Max Sign: {max_sign}")

    collected_data = []
    
    # --- 3. Pengambilan Data Otomatis ---
    # Kita ambil 25-30 signature agar LLL lebih akurat
    for i in range(max_sign):
        io.sendlineafter(b"> ", b"1")
        raw_json = io.recvline().decode().strip()
        data = json.loads(raw_json)
        
        # Ambil nilai h, r, s, dan hint dari JSON
        h = int(data['h'], 16)
        r = int(data['r'], 16)
        s = int(data['s'], 16)
        hint = int(data['hint'], 16)
        
        # Simpan data yang diperlukan
        collected_data.append((h, r, s, hint))
        print(f"[*] Berhasil mengambil signature ke-{i+1}")

    # --- 4. Membangun Matriks Lattice (HNP) ---
    m = len(collected_data)
    # Matriks berukuran (m+2) x (m+2)
    L = Matrix(QQ, m + 2, m + 2)
    
    # Skala untuk bobot (X = 2^tail_bits)
    X = 2**tail_bits
    
    for i in range(m):
        h, r, s, hint = collected_data[i]
        
        # Rumus: k = s^-1 * (h + r*d) mod n
        # k = (s^-1 * h) + (s^-1 * r) * d  mod n
        # k = A + B*d mod n
        s_inv = pow(s, -1, n)
        A = (s_inv * h) % n
        B = (s_inv * r) % n
        
        # k = (hint << tail_bits) + delta
        # delta = (A - (hint << tail_bits)) + B*d mod n
        # Let C = (A - (hint << tail_bits)) mod n
        known_k = (hint << tail_bits)
        C = (A - known_k) % n
        
        # Isi matriks
        L[i, i] = n
        L[m, i] = B
        L[m + 1, i] = C

    # Parameter penyeimbang (Kannan Embedding)
    L[m, m] = 1  # Bagian ini akan menampung Private Key (d)
    L[m + 1, m + 1] = X # Target error (delta)

    # --- 5. Eksekusi LLL ---
    print("[*] Menjalankan algoritma LLL (tunggu sebentar)...")
    L_reduced = L.LLL()

    priv_key = None
    for row in L_reduced:
        # Kita mencari baris yang memiliki d di kolom index 'm'
        # Biasanya d atau -d
        potential_d = abs(int(row[m]))
        
        # Verifikasi: d tidak boleh 0 dan harus konsisten
        if potential_d > 0 and potential_d < n:
            # Coba verifikasi dengan salah satu signature (r, s)
            # Karena verifikasi penuh butuh Public Key, kita coba submit saja
            priv_key = potential_d
            break

    if priv_key:
        hex_priv = hex(priv_key)
        print(f"[!] PRIVATE KEY DITEMUKAN: {hex_priv}")
        
        # --- 6. Submit ke Server ---
        io.sendlineafter(b"> ", b"2")
        io.sendlineafter(b"submit: ", hex_priv.encode())
        
        # Baca respon server (Flag)
        response = io.recvall().decode()
        print("\n=== RESPON SERVER ===")
        print(response)
    else:
        print("[-] Gagal menemukan Private Key. Coba jalankan lagi.")

if __name__ == "__main__":
    solve()

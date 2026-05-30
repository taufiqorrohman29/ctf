#!/usr/bin/env sage

import sys

# ==========================================
# 1. PARAMETER DARI SOAL (chall.txt)
# ==========================================
N = 2599262849857101043718769766221548090826384226412826760952122256692587431896206661244431019155473210133432901447837978989642447898473257039862479953901191283375956693786999966330689272735100207
e = 3
c = 1794311697715372746008677651669399305251601143757785827579153046551728295914533333439520337140812474901185595662142216075240133841329258901364476854442600795533341359808584737159984934683361159

prefix = b"RAMADHANCTF{"
unknown_length = 21

print("[*] Inisialisasi parameter...")
print(f"    Panjang N (bits) : {N.nbits()}")
print(f"    Eksponen (e)     : {e}")
print(f"    Target x (bytes) : {unknown_length}")

# ==========================================
# 2. KONVERSI DAN PERGESERAN BYTE
# ==========================================
# Mengubah string prefix menjadi integer besar (Big-Endian)
P_int = int.from_bytes(prefix, 'big')

# Menggeser prefix ke kiri sebanyak 21 byte (menyediakan ruang kosong untuk x)
# Secara matematis: dikali dengan 256 pangkat panjang x
P_shifted = P_int * (256 ** unknown_length)

# ==========================================
# 3. MEMBANGUN RING POLINOMIAL MODULO N
# ==========================================
ZmodN = Zmod(N)
PR.<x> = PolynomialRing(ZmodN)

# Membangun fungsi: f(x) = (x + P_shifted)^e - c
f = (x + P_shifted)^e - c

# Fungsi wajib berbentuk monic (koefisien x pangkat tertinggi adalah 1)
# Secara bawaan (x + P)^3 sudah monic, tetapi ini adalah best practice
f = f.monic()

# ==========================================
# 4. EKSEKUSI COPPERSMITH (LLL)
# ==========================================
print("[*] Menjalankan algoritma LLL Coppersmith...")
print("[*] Operasi ini memakan waktu beberapa detik. Harap tunggu...")

# X adalah batas pencarian maksimum untuk nilai x (256^21)
# beta=1 berarti kita mencari akar penuh dari N, bukan faktornya
roots = f.small_roots(X=(256 ** unknown_length), beta=1)

if roots:
    print("\n[+] EKSPLOITASI BERHASIL!")
    # Mengambil akar pertama yang ditemukan dan mengubahnya ke integer
    x_val = int(roots[0])
    
    # Mengubah integer kembali menjadi sekumpulan byte
    x_bytes = x_val.to_bytes(unknown_length, 'big')
    print(f"    Nilai x (hex) : {x_bytes.hex()}")
    print(f"    Nilai x (str) : {x_bytes}")
    
    # Menggabungkan prefix dan x untuk mendapatkan flag utuh
    try:
        flag = (prefix + x_bytes).decode('utf-8')
        print(f"\n[+] FLAG LENGKAP: {flag}")
    except Exception as err:
        print(f"\n[!] Flag ditemukan tetapi gagal di-decode UTF-8. RAW: {prefix + x_bytes}")
else:
    print("\n[-] EKSPLOITASI GAGAL. Akar x tidak ditemukan dalam batas yang ditentukan.")
    sys.exit(1)

from z3 import *

# Data dari Ghidra yang sudah kamu temukan sebelumnya
encrypted_data = [0x08, 0x2f, 0x25, 0x7d, 0xfc, 0x01, 0x6e, 0xef, 0x21, 0xa0, 0xef, 0x25]
prefix = b"RAMADHANCTF{"

# Menghitung 12 byte pertama dari keystream (kunci)
keystream_target = [encrypted_data[i] ^ prefix[i] for i in range(12)]

print("[*] Menyiapkan persamaan Xorshift...")
solver = Solver()

# S_init adalah uVar32 awal yang sedang kita cari (64-bit)
S_init = BitVec('S_init', 64)
S = S_init

for i in range(12):
    # Algoritma PRNG persis seperti di Ghidra
    S = S ^ (S << 13)
    uVar24 = S ^ LShR(S, 7) # LShR = Logical Shift Right
    S = (uVar24 << 17) ^ uVar24
    
    # Kita beritahu Z3 bahwa 8 bit terakhir uVar24 harus sama dengan keystream kita
    solver.add(Extract(7, 0, uVar24) == keystream_target[i])

print("[*] Memecahkan Xorshift PRNG menggunakan Z3...")
if solver.check() == sat:
    m = solver.model()
    seed = m[S_init].as_long()
    print(f"[+] Berhasil! Initial State (uVar32) = {hex(seed)}")
    
    # Generate full 50 bytes keystream
    full_keystream = []
    S_sim = seed
    for _ in range(50):
        S_sim = (S_sim ^ (S_sim << 13)) & 0xFFFFFFFFFFFFFFFF
        u24 = S_sim ^ (S_sim >> 7)
        S_sim = ((u24 << 17) ^ u24) & 0xFFFFFFFFFFFFFFFF
        full_keystream.append(u24 & 0xFF)
        
    print(f"[+] Full Keystream (50 bytes): {[hex(b) for b in full_keystream]}")
else:
    print("[-] Gagal menemukan seed.")

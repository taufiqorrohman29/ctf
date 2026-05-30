from z3 import *

def solve():
    # Data dari hasil ekstrak kamu
    TARGET = bytes.fromhex('1d2231ca843770e139ad498964d8285097c939306ed070a8')
    SHUFFLE_INIT = bytes.fromhex('0b040f11050703171201160d020e0c15080a060910140013')
    S_BOX_POS = bytes.fromhex('0308040a16111310070215120b0e050c140d001701060f090d06170214121016150a0113000f08110c0309040b070e05')
    XOR_MASK = bytes.fromhex('8b5ef8074373962054d055836f71a4c66cdc8609f8bc45532c0b31fe0145a250dec123e058749d4b094beb29debc8196')
    ADD_CONST = bytes.fromhex('6208a17b097ee0ad0e9512222fa7fd2789745fe9afbf0f94234db372d83c75d362428b6289a1681baf1a2fd569e6b18f')

    s = Solver()

    # Flag yang kita cari (24 byte isi di dalam kurung kurawal)
    flag = [BitVec(f'f_{i}', 8) for i in range(24)]
    
    # Karakter harus printable (opsional tapi membantu mempercepat)
    for f in flag:
        s.add(f >= 32, f <= 126)

    # local_189 saat normal (tanpa debug) adalah 115 (0x73)
    v1 = 0x73

    # Step 1: Initial Shuffle
    v5 = [None] * 24
    for i in range(24):
        v5[i] = flag[SHUFFLE_INIT[i]]

    # Step 2: Dua Ronde Enkripsi
    for ronde in range(2):
        uVar3 = BitVecVal(ronde * 0x33 ^ v1 ^ 0xffffffa7, 32)
        iVar12 = ronde * 0x1d + v1
        
        # Transformasi per byte
        new_v5 = [None] * 24
        for i in range(24):
            uVar1 = i
            uVar17_const = ronde + 2 + uVar1
            
            # XOR dengan mask dan iVar12
            bVar11 = v5[i] ^ XOR_MASK[ronde * 24 + i] ^ (iVar12 & 0xFF)
            iVar12 = (iVar12 + 0x2f) & 0xFFFFFFFF
            
            # Rotasi Bit (ROL)
            # Logika: (char)uVar17 + (char)(uVar17 / 7) + 1U & 7
            shift = (uVar17_const + (uVar17_const // 7) + 1) & 7
            rotated = LShR(bVar11, 8 - shift) | (bVar11 << shift)
            
            # Tambah konstanta dan XOR dengan state uVar3
            res_byte = (rotated + ADD_CONST[ronde * 24 + i]) ^ (uVar3 & 0xFF)
            new_v5[i] = res_byte
            
            # Update state uVar3
            uVar3 = uVar3 + (ronde * 0xd ^ uVar1) + ZeroExt(24, res_byte)

        # Step 3: S-Box / Shuffle di akhir ronde
        v10 = [None] * 24
        for i in range(24):
            v10[i] = new_v5[S_BOX_POS[ronde * 24 + i]]
        
        v5 = v10

    # Bandingkan hasil akhir dengan TARGET_HARD
    for i in range(24):
        s.add(v5[i] == TARGET[i])

    print("Sedang menghitung flag... Mohon tunggu sebentar.")
    if s.check() == sat:
        m = s.model()
        res = "".join([chr(m[f].as_long()) for f in flag])
        print(f"Hasil: RAMADHANCTF{{{res}}}")
    else:
        print("Tidak ditemukan solusi. Coba cek kembali nilai v1 atau data input.")

solve()

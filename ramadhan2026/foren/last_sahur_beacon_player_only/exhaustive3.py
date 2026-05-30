import base64

chunks_8841 = {
    1: 'gQz+fh5UTKk=', 2: 'kBn1RC1vUoo=', 3: 'sj7YWj5Db4I=',
    4: 'si7cUQV4bJU=', 5: 'uhLAXjJpf7g=', 6: 'oCzeTz9DfpI=',
    7: 'sTjbYC9veYY=', 8: 'tzfsTzt/ZoI=', 9: 'pxLaVC9obIk=',
    10: 'jDnSVzZ1Ybg=', 11: 'i3TVDRZxcA=='
}
data = b''.join([base64.b64decode(chunks_8841[i]) for i in range(1, 12)])

iv = data[0:16]
c_0 = data[16:32]
key_prefix = b'asked_beacon'

# Block 4 (7 bytes) is fixed
p4 = bytearray()
for i in range(7):
    p4.append(data[80+i] ^ key_prefix[i] ^ c_0[i])
print("Block 4 (fixed):", bytes(p4))

# Flag-safe chars
FC = set(b'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_')

valid = {}
for off in range(12, 16):
    valid[off] = []
    for k in range(256):
        # Block 0: data[16+off] ^ k ^ iv[off]
        c0 = data[16 + off] ^ k ^ iv[off]
        if c0 not in FC: continue
        # Block 1: data[32+off] ^ k ^ c_0[off]
        c1 = data[32 + off] ^ k ^ c_0[off]
        if c1 not in FC: continue
        # Block 2: data[48+off] ^ k ^ c_0[off]
        c2 = data[48 + off] ^ k ^ c_0[off]
        if c2 not in FC: continue
        # Block 3: data[64+off] ^ k ^ c_0[off]
        c3 = data[64 + off] ^ k ^ c_0[off]
        if c3 not in FC: continue
        valid[off].append((k, chr(c0), chr(c1), chr(c2), chr(c3)))
    
    print(f"\nOffset {off}: {len(valid[off])} valid keys")
    for k, c0, c1, c2, c3 in valid[off]:
        print(f"  key=0x{k:02x}: {c0} {c1} {c2} {c3}")

# Enumerate all valid flag combinations
print(f"\n{'='*60}")
print(f"Total combos: {len(valid[12])} * {len(valid[13])} * {len(valid[14])} * {len(valid[15])}")
n = 0
for k12, b0_12, b1_12, b2_12, b3_12 in valid[12]:
    for k13, b0_13, b1_13, b2_13, b3_13 in valid[13]:
        for k14, b0_14, b1_14, b2_14, b3_14 in valid[14]:
            for k15, b0_15, b1_15, b2_15, b3_15 in valid[15]:
                gap0 = b0_12 + b0_13 + b0_14 + b0_15
                gap1 = b1_12 + b1_13 + b1_14 + b1_15
                gap2 = b2_12 + b2_13 + b2_14 + b2_15
                gap3 = b3_12 + b3_13 + b3_14 + b3_15
                
                flag_inner = f"{gap0}i_sahur_samp{gap1}buh_ustadz_p{gap2}t_ikutan_tah{gap3}"
                # Only print flags with recognizable words
                flag = f"RAMADHANCTF{{{flag_inner}X9f2Lm}}"
                n += 1
                
                # Filter: gap should make Indonesian words
                # gap0 connects to i_sahur -> should end with something logical
                # gap1 connects sampe -> subuh, etc
                if n <= 10 or '_' in gap0 or '_' in gap1:
                    pass  # just count
                    
print(f"Total valid flag-safe combinations: {n}")

# Print all of them (if manageable)
if n <= 1000:
    for k12, b0_12, b1_12, b2_12, b3_12 in valid[12]:
        for k13, b0_13, b1_13, b2_13, b3_13 in valid[13]:
            for k14, b0_14, b1_14, b2_14, b3_14 in valid[14]:
                for k15, b0_15, b1_15, b2_15, b3_15 in valid[15]:
                    gap0 = b0_12 + b0_13 + b0_14 + b0_15
                    gap1 = b1_12 + b1_13 + b1_14 + b1_15
                    gap2 = b2_12 + b2_13 + b2_14 + b2_15
                    gap3 = b3_12 + b3_13 + b3_14 + b3_15
                    print(f"RAMADHANCTF{{{gap0}i_sahur_samp{gap1}buh_ustadz_p{gap2}t_ikutan_tah{gap3}X9f2Lm}}")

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

# The flag format is RAMADHANCTF{...}
# Block 4 = data[80:87], decrypted using key[0:7] = 'asked_b' XOR c_0[0:7]
# This is FIXED regardless of suffix. Let me compute it:
p4 = bytearray()
for i in range(7):
    p4.append(data[80+i] ^ key_prefix[i] ^ c_0[i])
print(f"Block 4 (fixed): {bytes(p4)}")

# The flag MUST end with }. p4[6] must be '}'
assert p4[6] == ord('}'), f"p4[6] = {chr(p4[6])}, not }!"
print("Confirmed: flag ends with }")

# Block 0 first 12 chars = RAMADHANCTF{ (fixed by key_prefix)
# So the flag structure is: RAMADHANCTF{[4 chars][12 chars][4 chars][12 chars][4 chars][12 chars][4 chars]X9f2Lm}
# The [12 chars] parts are fixed: i_sahur_samp, buh_ustadz_p, t_ikutan_tah

# For a valid flag, the text MUST be readable.
# Let me restrict to flag-safe chars: a-z, A-Z, 0-9, _, {, }
FLAG_CHARS = set(b'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_{}')

valid_per_offset = {}
for offset in range(12, 16):
    valid_keys = []
    for k_byte in range(256):
        chars = []
        all_valid = True
        
        # Block 0: uses IV
        p_char = data[16 + offset] ^ k_byte ^ iv[offset]
        chars.append(p_char)
        if p_char not in FLAG_CHARS:
            all_valid = False
        
        if not all_valid: continue
        
        # Blocks 1-3: use C_0
        for b_idx in range(1, 4):
            pos = 32 + b_idx * 16 + offset - 12
            # Wait, wrong! For block b_idx (0-indexed from the "first ciphertext block"):
            # Block 0 = data[16:32], Block 1 = data[32:48], etc
            # In flawed CBC, blocks 1+ use C_0 feedback
            # P[block_idx][offset] = data[16 + block_idx*16 + offset] ^ key[offset] ^ c_0[offset]
            byte_pos = 16 + (b_idx + 1) * 16 + offset  # +1 because block 0 is separate
            # Wait, let me be more careful:
            # Block 0: data[16:32], P = data[16:32] ^ key ^ iv
            # Block 1: data[32:48], P = data[32:48] ^ key ^ c_0
            # Block 2: data[48:64], P = data[48:64] ^ key ^ c_0
            # Block 3: data[64:80], P = data[64:80] ^ key ^ c_0
            
            byte_pos = 16 + (b_idx + 1) * 16 + offset
            if byte_pos >= len(data):
                break
            p_char = data[byte_pos] ^ k_byte ^ c_0[offset]
            chars.append(p_char)
            if p_char not in FLAG_CHARS:
                all_valid = False
                break
        
        if all_valid and len(chars) == 4:
            valid_keys.append((k_byte, [chr(c) for c in chars]))
    
    valid_per_offset[offset] = valid_keys
    print(f"Offset {offset}: {len(valid_keys)} valid (flag-safe) keys")
    for k, chars in valid_keys:
        print(f"  0x{k:02x} ({chr(k) if 32<=k<=126 else '?'}): block0={chars[0]} block1={chars[1]} block2={chars[2]} block3={chars[3]}")

# Now enumerate ALL valid flag combinations
print(f"\nTotal combos: {len(valid_per_offset[12])} * {len(valid_per_offset[13])} * {len(valid_per_offset[14])} * {len(valid_per_offset[15])}")

for k12, c12 in valid_per_offset[12]:
    for k13, c13 in valid_per_offset[13]:
        for k14, c14 in valid_per_offset[14]:
            for k15, c15 in valid_per_offset[15]:
                # Build the full 4-char gaps
                gap0 = c12[0] + c13[0] + c14[0] + c15[0]
                gap1 = c12[1] + c13[1] + c14[1] + c15[1]
                gap2 = c12[2] + c13[2] + c14[2] + c15[2]
                gap3 = c12[3] + c13[3] + c14[3] + c15[3]
                
                flag = f"RAMADHANCTF{{{gap0}i_sahur_samp{gap1}buh_ustadz_p{gap2}t_ikutan_tah{gap3}X9f2Lm}}"
                print(flag)


import base64
import string

chunks_8841 = {
    1: 'gQz+fh5UTKk=', 2: 'kBn1RC1vUoo=', 3: 'sj7YWj5Db4I=',
    4: 'si7cUQV4bJU=', 5: 'uhLAXjJpf7g=', 6: 'oCzeTz9DfpI=',
    7: 'sTjbYC9veYY=', 8: 'tzfsTzt/ZoI=', 9: 'pxLaVC9obIk=',
    10: 'jDnSVzZ1Ybg=', 11: 'i3TVDRZxcA=='
}
data = b''.join([base64.b64decode(chunks_8841[i]) for i in range(1, 12)])

iv = data[0:16]
c_0 = data[16:32]

key_prefix = b'asked_beacon'  # Proven 12 bytes

# For flawed CBC (C_0 feedback), check ALL 2^32 4-byte suffixes
# But we can do it independently per byte position (256 * 4 = 1024 checks)

PRINTABLE = set(range(32, 127))  # All printable ASCII

# For each of the 4 suffix positions (12, 13, 14, 15):
# Calculate which key byte values produce printable output across ALL blocks
valid_per_offset = {}

for offset in range(12, 16):
    valid_keys = []
    for k_byte in range(256):
        chars = []
        all_printable = True
        
        # Block 0: uses IV
        p_char = data[16 + offset] ^ k_byte ^ iv[offset]
        chars.append(p_char)
        if p_char not in PRINTABLE:
            continue
        
        # Blocks 1-3: use C_0
        for b_idx in range(1, 4):
            start = 16 + b_idx * 16
            pos = start + (offset - 12)  # position 0-3 within each block's suffix
            # Wait, offset is absolute (12-15), within each 16-byte block that maps to position offset
            # For block b_idx, the byte at position offset within the block is:
            # data[start + offset] ^ k_byte ^ c_0[offset]
            if start + offset < len(data):
                p_char = data[start + offset] ^ k_byte ^ c_0[offset]
                chars.append(p_char)
                if p_char not in PRINTABLE:
                    all_printable = False
                    break
        
        if not all_printable:
            continue
        
        # Block 4 (partial, 7 bytes): only if offset < 7
        # Block 4 starts at 16 + 4*16 = 80
        # Block 4 offset maps to global offset (offset - 12) within the block
        # Wait no. Block 4 starts at position 80 in the data.
        # In the flawed CBC, P_4[i] = data[80+i] ^ key[i] ^ c_0[i]
        # key[i] for i in 0..6 is asked_beacon[0:7] = 'asked_b'
        # So the suffix bytes (offset 12-15) DON'T appear in block 4 at all!
        # Block 4 only has 7 bytes, using key[0:7] = 'asked_b'
        
        if all_printable:
            valid_keys.append((k_byte, [chr(c) for c in chars]))
    
    valid_per_offset[offset] = valid_keys
    print(f"Offset {offset}: {len(valid_keys)} valid key bytes")

# Now enumerate ALL combinations
print(f"\nTotal combinations: {len(valid_per_offset[12])} * {len(valid_per_offset[13])} * {len(valid_per_offset[14])} * {len(valid_per_offset[15])}")

results = []
for k12, c12 in valid_per_offset[12]:
    for k13, c13 in valid_per_offset[13]:
        for k14, c14 in valid_per_offset[14]:
            for k15, c15 in valid_per_offset[15]:
                suffix = bytes([k12, k13, k14, k15])
                key = key_prefix + suffix
                
                # Full decryption
                p = bytearray()
                for i in range(16):
                    p.append(data[16+i] ^ key[i] ^ iv[i])
                for i in range(32, len(data)):
                    p.append(data[i] ^ key[(i-32)%16] ^ c_0[(i-32)%16])
                
                # Check if ALL bytes are printable
                if all(32 <= b <= 126 for b in p):
                    flag = bytes(p).decode('ascii')
                    # Check if it looks like a valid flag
                    if flag.startswith('RAMADHANCTF{') and flag.endswith('}'):
                        results.append((suffix, flag))

print(f"\nValid flags found: {len(results)}")
for suffix, flag in results:
    suffix_str = suffix.decode('ascii', errors='replace')
    print(f"\n  Key suffix: {suffix.hex()} ('{suffix_str}')")
    print(f"  Flag: {flag}")


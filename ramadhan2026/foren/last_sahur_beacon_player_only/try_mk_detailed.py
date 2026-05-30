import base64
from itertools import cycle

chunks_8841 = {
    1: 'gQz+fh5UTKk=', 2: 'kBn1RC1vUoo=', 3: 'sj7YWj5Db4I=',
    4: 'si7cUQV4bJU=', 5: 'uhLAXjJpf7g=', 6: 'oCzeTz9DfpI=',
    7: 'sTjbYC9veYY=', 8: 'tzfsTzt/ZoI=', 9: 'pxLaVC9obIk=',
    10: 'jDnSVzZ1Ybg=', 11: 'i3TVDRZxcA=='
}
data_8841 = b''.join([base64.b64decode(chunks_8841[i]) for i in range(1, 12)])

mk_hex = "219e78cd2c242f1cf5df706aa1eb481a9db03ab6c680a925ec6bfc13d9ac6c42536b617e7e4c99de6d522aec7e77694c5630277302bb73c3d2e3973d58cede54"
master_key = bytes.fromhex(mk_hex)

key = b'asked_beacon_dar'

# Theory: xor-v1 works in 2 steps:
# Step 1: XOR-CBC decrypt with key
# Step 2: XOR result with master_key
# Let's test this!

print("=== Theory: Flawed CBC decrypt, then XOR with master_key ===")
iv = data_8841[0:16]
c_0 = data_8841[16:32]
p = bytearray()
for i in range(16):
    p.append(data_8841[16+i] ^ key[i] ^ iv[i])
for i in range(32, len(data_8841)):
    p.append(data_8841[i] ^ key[(i-32)%16] ^ c_0[(i-32)%16])

# Now XOR with master_key
p_final = bytearray()
for i in range(len(p)):
    p_final.append(p[i] ^ master_key[i % len(master_key)])
print(f"  Result: {bytes(p_final)}")

# Theory B: XOR with master_key FIRST, then do CBC
print("\n=== Theory B: XOR data with master_key, then standard CBC ===")
modified = bytearray(data_8841)
for i in range(len(data_8841)):
    modified[i] ^= master_key[i % len(master_key)]
p2 = bytearray()
for i in range(16, len(modified)):
    p2.append(modified[i] ^ key[(i-16)%16] ^ modified[i-16])
print(f"  Result: {bytes(p2)}")

# Theory C: What if master_key replaces part of the key?
# Key for block n = asked_beacon + master_key[n*4 : n*4+4]
print("\n=== Theory C: Dynamic key suffix from master_key, flawed CBC ===")
for approach in ['c0_feedback', 'standard_cbc']:
    p3 = bytearray()
    for b_idx in range(5):  # 5 blocks
        start = 16 + b_idx * 16
        end = min(start + 16, len(data_8841))
        if start >= len(data_8841): break
        
        # Build key for this block
        mk_suffix = master_key[b_idx*4 : b_idx*4 + 4]
        k_block = b'asked_beacon' + mk_suffix
        
        for i in range(start, end):
            if approach == 'c0_feedback':
                if b_idx == 0:
                    p3.append(data_8841[i] ^ k_block[(i-start)%16] ^ iv[(i-start)%16])
                else:
                    p3.append(data_8841[i] ^ k_block[(i-start)%16] ^ c_0[(i-start)%16])
            else:
                p3.append(data_8841[i] ^ k_block[(i-start)%16] ^ data_8841[i-16])
    
    print(f"  [{approach}] Result: {bytes(p3)}")

# Theory D: What if the key itself is Sah3urBeaconKey! XOR with something?
# The KPA always gives asked_beacon for first 12 bytes.
# But what if we're wrong about the flag format?
print("\n=== Theory D: What if flag doesn't start with RAMADHANCTF{ ? ===")
# Check other common formats
for prefix in [b'RAMADHANCTF{', b'ramadhanctf{', b'RamadhanCTF{', b'flag{', b'FLAG{']:
    k = bytearray()
    for i in range(min(12, len(prefix))):
        k.append(prefix[i] ^ data_8841[16+i] ^ iv[i])
    print(f"  Prefix '{prefix.decode()}' -> Key: {bytes(k)}")


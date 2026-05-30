import base64

# mx-8841 data (ciphertext, 87 bytes)
chunks_8841 = {
    1: 'gQz+fh5UTKk=', 2: 'kBn1RC1vUoo=', 3: 'sj7YWj5Db4I=',
    4: 'si7cUQV4bJU=', 5: 'uhLAXjJpf7g=', 6: 'oCzeTz9DfpI=',
    7: 'sTjbYC9veYY=', 8: 'tzfsTzt/ZoI=', 9: 'pxLaVC9obIk=',
    10: 'jDnSVzZ1Ybg=', 11: 'i3TVDRZxcA=='
}
data_8841 = b''.join([base64.b64decode(chunks_8841[i]) for i in range(1, 12)])

# mx-7712 data (partial key? 64 bytes, 8 of 16 chunks)
chunks_7712 = {
    1: 'YbX7BYW+wy4=', 2: '9GavfaSpmK4=', 3: 'G3TsgK+sBpQ=',
    4: 'IZK4YUrtJOc=', 5: 'ku9xZfRtPDU=', 6: 'iaun/feBnUk=',
    7: 'o3vlLB+RoKw=', 8: 'g4dDNi7qkhc='
}
data_7712 = b''.join([base64.b64decode(chunks_7712[i]) for i in range(1, 9)])

# Ping masking keys (16 * 4 bytes = 64 bytes)
kb_masks = {
    0: bytes.fromhex('219e78cd'), 1: bytes.fromhex('2c242f1c'),
    2: bytes.fromhex('f5df706a'), 3: bytes.fromhex('a1eb481a'),
    4: bytes.fromhex('9db03ab6'), 5: bytes.fromhex('c680a925'),
    6: bytes.fromhex('ec6bfc13'), 7: bytes.fromhex('d9ac6c42'),
    8: bytes.fromhex('536b617e'), 9: bytes.fromhex('7e4c99de'),
    10: bytes.fromhex('6d522aec'), 11: bytes.fromhex('7e77694c'),
    12: bytes.fromhex('56302773'), 13: bytes.fromhex('02bb73c3'),
    14: bytes.fromhex('d2e3973d'), 15: bytes.fromhex('58cede54')
}
master_key = b''.join([kb_masks[i] for i in range(16)])

print(f"data_8841: {len(data_8841)} bytes")
print(f"data_7712: {len(data_7712)} bytes") 
print(f"master_key: {len(master_key)} bytes")

# Theory: full mx-7712 = data_7712 (chunks 1-8) + ping_masks_paired (chunks 9-16)
# Pair ping masks: chunk 9 = kb:00+kb:01, chunk 10 = kb:02+kb:03, etc.
ping_chunks = b''
for i in range(0, 16, 2):
    ping_chunks += kb_masks[i] + kb_masks[i+1]
print(f"ping_chunks (paired masks): {len(ping_chunks)} bytes")

# Try ALL orderings of the key
orderings = [
    ("7712 + paired_masks", data_7712 + ping_chunks),
    ("paired_masks + 7712", ping_chunks + data_7712),
    ("7712 + master_key", data_7712 + master_key),
    ("master_key + 7712", master_key + data_7712),
]

for name, full_key in orderings:
    p = bytes([data_8841[i] ^ full_key[i % len(full_key)] for i in range(len(data_8841))])
    printable = sum(1 for b in p if 32 <= b <= 126)
    has_ramadhan = b'RAMADHAN' in p or b'ramadhan' in p or b'CTF{' in p
    print(f"\n{name} ({len(full_key)} bytes):")
    print(f"  printable: {printable}/{len(p)}, has_flag: {has_ramadhan}")
    print(f"  result: {p}")

# Also try: each chunk XORed individually with its kb mask
print("\n\n=== Per-chunk XOR with kb masks ===")
for approach_name, offset in [("kb:idx-1 (chunk1=kb:00)", 0), ("kb:idx (chunk1=kb:01)", 1)]:
    result = bytearray()
    for idx in range(1, 12):
        chunk = base64.b64decode(chunks_8841[idx])
        kb_idx = (idx + offset - 1) % 16
        mask = kb_masks[kb_idx]
        decrypted = bytes([chunk[i] ^ mask[i % 4] for i in range(len(chunk))])
        result.extend(decrypted)
    printable = sum(1 for b in result if 32 <= b <= 126)
    print(f"\n{approach_name}: printable={printable}/{len(result)}")
    print(f"  result: {bytes(result)}")

# Try: mx-8841 XOR mx-7712 (direct XOR of ciphertexts)
print("\n\n=== Direct XOR: mx-8841 XOR mx-7712 ===")
p = bytes([data_8841[i] ^ data_7712[i % len(data_7712)] for i in range(len(data_8841))])
printable = sum(1 for b in p if 32 <= b <= 126)
print(f"printable: {printable}/{len(p)}")
print(f"result: {p}")

# Try: mx-8841 XOR Sah3urBeaconKey! XOR master_key
print("\n\n=== Triple XOR: mx-8841 XOR Sah3urBeaconKey! XOR master_key ===")
sah_key = b'Sah3urBeaconKey!'
p = bytes([data_8841[i] ^ sah_key[i % 16] ^ master_key[i % 64] for i in range(len(data_8841))])
printable = sum(1 for b in p if 32 <= b <= 126)
print(f"printable: {printable}/{len(p)}")
print(f"result: {p}")

# Try: mx-8841 XOR Sah3urBeaconKey! XOR data_7712
print("\n\n=== Triple XOR: mx-8841 XOR Sah3urBeaconKey! XOR data_7712 ===")
p = bytes([data_8841[i] ^ sah_key[i % 16] ^ data_7712[i % 64] for i in range(len(data_8841))])
printable = sum(1 for b in p if 32 <= b <= 126)
print(f"printable: {printable}/{len(p)}")
print(f"result: {p}")

# Now the MOST IMPORTANT test: what if the key for xor-v1 is 
# Sah3urBeaconKey! and EACH CHUNK is individually XOR'd?
# But the "enc" base64 data was ALREADY XOR encrypted before base64 encoding
# So: original_data = base64_decode(enc) XOR Sah3urBeaconKey![0:8]
print("\n\n=== Per-chunk XOR with Sah3urBeaconKey! ===")
result = bytearray()
for idx in range(1, 12):
    chunk = base64.b64decode(chunks_8841[idx])
    decrypted = bytes([chunk[i] ^ sah_key[i % 16] for i in range(len(chunk))])
    result.extend(decrypted)
printable = sum(1 for b in result if 32 <= b <= 126)
print(f"printable: {printable}/{len(result)}")
print(f"result: {bytes(result)}")

# What about per-chunk with offset based on idx?
# chunk idx=N starts at key offset (N-1)*8
print("\n=== Per-chunk XOR with Sah3urBeaconKey! (offset by idx) ===")
result = bytearray()
for idx in range(1, 12):
    chunk = base64.b64decode(chunks_8841[idx])
    key_offset = (idx - 1) * 8
    decrypted = bytes([chunk[i] ^ sah_key[(key_offset + i) % 16] for i in range(len(chunk))])
    result.extend(decrypted)
printable = sum(1 for b in result if 32 <= b <= 126)
print(f"printable: {printable}/{len(result)}")
print(f"result: {bytes(result)}")


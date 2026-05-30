import base64
from itertools import cycle

# mx-8841 data
chunks_8841 = {
    1: 'gQz+fh5UTKk=', 2: 'kBn1RC1vUoo=', 3: 'sj7YWj5Db4I=',
    4: 'si7cUQV4bJU=', 5: 'uhLAXjJpf7g=', 6: 'oCzeTz9DfpI=',
    7: 'sTjbYC9veYY=', 8: 'tzfsTzt/ZoI=', 9: 'pxLaVC9obIk=',
    10: 'jDnSVzZ1Ybg=', 11: 'i3TVDRZxcA=='
}
data_8841 = b''.join([base64.b64decode(chunks_8841[i]) for i in range(1, 12)])

# mx-7712 data
chunks_7712 = {
    1: 'YbX7BYW+wy4=', 2: '9GavfaSpmK4=', 3: 'G3TsgK+sBpQ=',
    4: 'IZK4YUrtJOc=', 5: 'ku9xZfRtPDU=', 6: 'iaun/feBnUk=',
    7: 'o3vlLB+RoKw=', 8: 'g4dDNi7qkhc='
}
data_7712 = b''.join([base64.b64decode(chunks_7712[i]) for i in range(1, 9)])

# master key from ping frames
mk_hex = "219e78cd2c242f1cf5df706aa1eb481a9db03ab6c680a925ec6bfc13d9ac6c42536b617e7e4c99de6d522aec7e77694c5630277302bb73c3d2e3973d58cede54"
master_key = bytes.fromhex(mk_hex)

key = b'asked_beacon_dar'

# Test 1: XOR mx-8841 with mx-7712 first, then decrypt
print("=== Test 1: XOR 8841 with 7712, then flawed CBC ===")
combined = bytearray(data_8841)
for i in range(min(len(data_8841), len(data_7712))):
    combined[i] ^= data_7712[i]
iv = bytes(combined[0:16])
c_0 = bytes(combined[16:32])
p = bytearray()
for i in range(16):
    p.append(combined[16+i] ^ key[i] ^ iv[i])
for i in range(32, len(combined)):
    p.append(combined[i] ^ key[(i-32)%16] ^ c_0[(i-32)%16])
print(f"  Result: {p}")

# Test 2: XOR mx-8841 with master_key first, then decrypt
print("\n=== Test 2: XOR 8841 with master_key, then flawed CBC ===")
combined2 = bytearray(data_8841)
for i in range(len(data_8841)):
    combined2[i] ^= master_key[i % len(master_key)]
iv2 = bytes(combined2[0:16])
c_02 = bytes(combined2[16:32])
p2 = bytearray()
for i in range(16):
    p2.append(combined2[16+i] ^ key[i] ^ iv2[i])
for i in range(32, len(combined2)):
    p2.append(combined2[i] ^ key[(i-32)%16] ^ c_02[(i-32)%16])
print(f"  Result: {p2}")

# Test 3: What if xor-v1 means just key XOR (no CBC)?
# And the key is master_key XOR asked_beacon_dar (repeated)?
print("\n=== Test 3: Derive key from master_key ===")
derived_key = bytearray(16)
for i in range(16):
    derived_key[i] = master_key[i] ^ key[i]
print(f"  Derived key: {bytes(derived_key).hex()}")

# Try with derived key in flawed CBC
p3 = bytearray()
iv3 = data_8841[0:16]
c_03 = data_8841[16:32]
for i in range(16):
    p3.append(data_8841[16+i] ^ derived_key[i] ^ iv3[i])
for i in range(32, len(data_8841)):
    p3.append(data_8841[i] ^ derived_key[(i-32)%16] ^ c_03[(i-32)%16])
print(f"  Result: {p3}")

# Test 4: What if key is just Sah3urBeaconKey! and the master_key modifies the ciphertext?
print("\n=== Test 4: XOR ciphertext with master_key, decrypt with Sah3urBeaconKey! ===")
combined4 = bytearray(data_8841)
for i in range(len(data_8841)):
    combined4[i] ^= master_key[i % len(master_key)]
k4 = b'Sah3urBeaconKey!'
iv4 = bytes(combined4[0:16])
c_04 = bytes(combined4[16:32])
p4 = bytearray()
for i in range(16):
    p4.append(combined4[16+i] ^ k4[i] ^ iv4[i])
for i in range(32, len(combined4)):
    p4.append(combined4[i] ^ k4[(i-32)%16] ^ c_04[(i-32)%16])
print(f"  Result: {p4}")

# Test 5: Standard CBC with Sah3urBeaconKey! and separate key derivation
print("\n=== Test 5: Standard CBC with Sah3urBeaconKey! ===")
k5 = b'Sah3urBeaconKey!'
p5 = bytearray()
for i in range(16, len(data_8841)):
    p5.append(data_8841[i] ^ k5[(i-16)%16] ^ data_8841[i-16])
print(f"  Result: {p5[:60]}")
# KPA for first 12 bytes
kpa5 = bytearray()
for i in range(12):
    kpa5.append(b'RAMADHANCTF{'[i] ^ data_8841[16+i] ^ data_8841[i])
print(f"  KPA key: {bytes(kpa5)}")

# Test 6: What if IV is NOT the first 16 bytes but something else?
# What if IV = 0? (no IV)
print("\n=== Test 6: Flawed CBC with zero IV ===")
p6 = bytearray()
for i in range(16):
    p6.append(data_8841[i] ^ key[i])
c_06 = data_8841[0:16]
for i in range(16, len(data_8841)):
    p6.append(data_8841[i] ^ key[(i-16)%16] ^ c_06[(i-16)%16])
print(f"  Result: {p6}")


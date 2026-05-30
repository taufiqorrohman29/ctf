import base64

chunks_8841 = {
    1: 'gQz+fh5UTKk=', 2: 'kBn1RC1vUoo=', 3: 'sj7YWj5Db4I=',
    4: 'si7cUQV4bJU=', 5: 'uhLAXjJpf7g=', 6: 'oCzeTz9DfpI=',
    7: 'sTjbYC9veYY=', 8: 'tzfsTzt/ZoI=', 9: 'pxLaVC9obIk=',
    10: 'jDnSVzZ1Ybg=', 11: 'i3TVDRZxcA=='
}
data = b''.join([base64.b64decode(chunks_8841[i]) for i in range(1, 12)])

mk_hex = "219e78cd2c242f1cf5df706aa1eb481a9db03ab6c680a925ec6bfc13d9ac6c42536b617e7e4c99de6d522aec7e77694c5630277302bb73c3d2e3973d58cede54"
master_key = bytes.fromhex(mk_hex)

# The plaintext from flawed CBC with asked_beacon_dar
pt = b'RAMADHANCTF{ws_mi_sahur_sampe_subuh_ustadz_packet_ikutan_tahlil_X9f2Lm}'

# XOR plaintext with master_key
pt2 = bytearray()
for i in range(len(pt)):
    pt2.append(pt[i] ^ master_key[i % len(master_key)])
print("Plaintext XOR master_key:", bytes(pt2))

# What if the flag is the XOR of the previous plaintext with master_key?
# Check if it's readable
try:
    print("As text:", pt2.decode('utf-8'))
except:
    pass

# Alternatively, what if the standard CBC plaintext needs to be XORed with master_key?
key_cbc = b'asked_beacon_dar'
pt_standard = bytearray()
for i in range(16, len(data)):
    pt_standard.append(data[i] ^ key_cbc[(i-16)%16] ^ data[i-16])

print(f"\nStandard CBC plaintext: {bytes(pt_standard)}")
pt_std_xor_mk = bytearray()
for i in range(len(pt_standard)):
    pt_std_xor_mk.append(pt_standard[i] ^ master_key[i % len(master_key)])
print(f"Standard CBC XOR master_key: {bytes(pt_std_xor_mk)}")

# What if we use Sah3urBeaconKey! as key with standard CBC then XOR with master_key?
key_sah = b'Sah3urBeaconKey!'
pt_sah = bytearray()
for i in range(16, len(data)):
    pt_sah.append(data[i] ^ key_sah[(i-16)%16] ^ data[i-16])

print(f"\nSah3ur standard CBC: {bytes(pt_sah)}")
pt_sah_xor = bytearray()
for i in range(len(pt_sah)):
    pt_sah_xor.append(pt_sah[i] ^ master_key[i % len(master_key)])
print(f"Sah3ur CBC XOR master_key: {bytes(pt_sah_xor)}")

# What if key is Sah3urBeaconKey! with FLAWED CBC?
pt_sah_f = bytearray()
iv = data[0:16]
c_0 = data[16:32]
for i in range(16):
    pt_sah_f.append(data[16+i] ^ key_sah[i] ^ iv[i])
for i in range(32, len(data)):
    pt_sah_f.append(data[i] ^ key_sah[(i-32)%16] ^ c_0[(i-32)%16])
print(f"\nSah3ur flawed CBC: {bytes(pt_sah_f)}")
pt_sah_f_xor = bytearray()
for i in range(len(pt_sah_f)):
    pt_sah_f_xor.append(pt_sah_f[i] ^ master_key[i % len(master_key)])
print(f"Sah3ur flawed CBC XOR master_key: {bytes(pt_sah_f_xor)}")

# OK different angle entirely: 
# What if we've been wrong and 'asked_beacon' isn't the key?
# What if 'asked_beacon' IS part of the plaintext, and we misidentified it as the key?
# In CBC mode: P_0 = C_0 ^ K ^ IV
# If P_0 starts with 'asked_beacon' and NOT 'RAMADHANCTF{':
# Then we should assume K starts with RAMADHANCTF{ ?!!!
# K = P_0 ^ C_0 ^ IV -> same equation just swap!
# Let me try key = 'RAMADHANCTF{' + suffix
key_ram = b'RAMADHANCTF{_dar'
pt_ram = bytearray()
for i in range(16, len(data)):
    pt_ram.append(data[i] ^ key_ram[(i-16)%16] ^ data[i-16])
print(f"\nKey=RAMADHANCTF{{_dar}} standard CBC: {bytes(pt_ram)}")

# Flawed CBC with RAMADHANCTF{ as key?!
pt_ram_f = bytearray()
for i in range(16):
    pt_ram_f.append(data[16+i] ^ key_ram[i] ^ iv[i])
for i in range(32, len(data)):
    pt_ram_f.append(data[i] ^ key_ram[(i-32)%16] ^ c_0[(i-32)%16])
print(f"Key=RAMADHANCTF{{_dar}} flawed CBC: {bytes(pt_ram_f)}")


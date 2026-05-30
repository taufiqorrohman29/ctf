import base64

chunks_8841 = {
    5: 'uhLAXjJpf7g=', 1: 'gQz+fh5UTKk=', 10: 'jDnSVzZ1Ybg=', 11: 'i3TVDRZxcA==',
    8: 'tzfsTzt/ZoI=', 9: 'pxLaVC9obIk=', 6: 'oCzeTz9DfpI=', 7: 'sTjbYC9veYY=',
    4: 'si7cUQV4bJU=', 2: 'kBn1RC1vUoo=', 3: 'sj7YWj5Db4I='
}
data_8841 = b''.join([base64.b64decode(chunks_8841[i]) for i in range(1, 12)])

p_0_suffix = b'lagi'
c_0_suffix = data_8841[28:32]
iv_suffix = data_8841[12:16]

k_suffix = bytearray()
for i in range(4):
    k_suffix.append(p_0_suffix[i] ^ c_0_suffix[i] ^ iv_suffix[i])

print("Calculated K[12:16]:", k_suffix)

# Let's test the full key!
full_key = b'asked_beacon' + k_suffix
print("Full Key:", full_key)

p = bytearray()
for i in range(16, len(data_8841)):
    p.append(data_8841[i] ^ full_key[(i-16)%16] ^ data_8841[i-16])

print("Full Decrypted Plaintext:", p)

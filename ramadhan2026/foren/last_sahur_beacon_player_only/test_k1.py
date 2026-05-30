import base64

chunks_8841 = {
    5: 'uhLAXjJpf7g=', 1: 'gQz+fh5UTKk=', 10: 'jDnSVzZ1Ybg=', 11: 'i3TVDRZxcA==',
    8: 'tzfsTzt/ZoI=', 9: 'pxLaVC9obIk=', 6: 'oCzeTz9DfpI=', 7: 'sTjbYC9veYY=',
    4: 'si7cUQV4bJU=', 2: 'kBn1RC1vUoo=', 3: 'sj7YWj5Db4I='
}
data_8841 = b''.join([base64.b64decode(chunks_8841[i]) for i in range(1, 12)])

c_1 = data_8841[32:44]
c_0 = data_8841[16:28]

p_1 = b'_sahur_sampe'
k_1 = bytearray()
for i in range(12):
    k_1.append(c_1[i] ^ p_1[i] ^ c_0[i])

print("K_1 (Block 2 key) first 12 bytes:", k_1)

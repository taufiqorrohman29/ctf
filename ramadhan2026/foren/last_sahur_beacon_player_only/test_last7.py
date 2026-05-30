import json
import base64

chunks_8841 = {
    5: 'uhLAXjJpf7g=', 1: 'gQz+fh5UTKk=', 10: 'jDnSVzZ1Ybg=', 11: 'i3TVDRZxcA==',
    8: 'tzfsTzt/ZoI=', 9: 'pxLaVC9obIk=', 6: 'oCzeTz9DfpI=', 7: 'sTjbYC9veYY=',
    4: 'si7cUQV4bJU=', 2: 'kBn1RC1vUoo=', 3: 'sj7YWj5Db4I='
}
data_8841 = b''.join([base64.b64decode(chunks_8841[i]) for i in range(1, 12)])

c_4 = data_8841[80:87]
c_0_7 = data_8841[16:23]
k_7 = b'asked_b'

p_4 = bytearray()
for i in range(7):
    p_4.append(c_4[i] ^ k_7[i] ^ c_0_7[i])

print(f"P_4 = {p_4}")

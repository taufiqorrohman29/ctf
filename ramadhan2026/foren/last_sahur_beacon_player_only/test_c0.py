import base64

chunks_8841 = {
    5: 'uhLAXjJpf7g=', 1: 'gQz+fh5UTKk=', 10: 'jDnSVzZ1Ybg=', 11: 'i3TVDRZxcA==',
    8: 'tzfsTzt/ZoI=', 9: 'pxLaVC9obIk=', 6: 'oCzeTz9DfpI=', 7: 'sTjbYC9veYY=',
    4: 'si7cUQV4bJU=', 2: 'kBn1RC1vUoo=', 3: 'sj7YWj5Db4I='
}
data_8841 = b''.join([base64.b64decode(chunks_8841[i]) for i in range(1, 12)])

k = b'asked_beacon'
iv = data_8841[0:16]
c_0 = data_8841[16:32]
c_1 = data_8841[32:48]
c_2 = data_8841[48:64]

p_2_guess1 = bytearray()
p_2_guess2 = bytearray()

for i in range(12):
    p_2_guess1.append(c_2[i] ^ k[i] ^ c_0[i])
    p_2_guess2.append(c_2[i] ^ k[i] ^ iv[i])

print("If C_n ^ K ^ C_0:", p_2_guess1)
print("If C_n ^ K ^ IV :", p_2_guess2)

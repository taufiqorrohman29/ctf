import json
import base64

chunks_8841 = {
    5: 'uhLAXjJpf7g=', 1: 'gQz+fh5UTKk=', 10: 'jDnSVzZ1Ybg=', 11: 'i3TVDRZxcA==',
    8: 'tzfsTzt/ZoI=', 9: 'pxLaVC9obIk=', 6: 'oCzeTz9DfpI=', 7: 'sTjbYC9veYY=',
    4: 'si7cUQV4bJU=', 2: 'kBn1RC1vUoo=', 3: 'sj7YWj5Db4I='
}
data_8841 = b''.join([base64.b64decode(chunks_8841[i]) for i in range(1, 12)])
iv_8841 = data_8841[0:16]
c_0_8841 = data_8841[16:32]

chunks_7712 = {
    8: 'g4dDNi7qkhc=', 7: 'o3vlLB+RoKw=', 6: 'iaun/feBnUk=', 5: 'ku9xZfRtPDU=',
    1: 'YbX7BYW+wy4=', 2: '9GavfaSpmK4=', 3: 'G3TsgK+sBpQ=', 4: 'IZK4YUrtJOc='
}
data_7712 = b''.join([base64.b64decode(chunks_7712[i]) for i in range(1, 9)])

k = b'asked_beacon_dar'

p1 = bytearray()
for i in range(16): p1.append(data_7712[i] ^ k[i] ^ iv_8841[i])

p2 = bytearray()
for i in range(16, len(data_7712)): p2.append(data_7712[i] ^ k[(i)%16] ^ c_0_8841[(i)%16])

print("Decrypted mx-7712 with 8841 IV/C_0:")
print(p1+p2)


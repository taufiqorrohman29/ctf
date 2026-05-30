import json
import base64
from itertools import cycle

chunks_8841 = {
    5: 'uhLAXjJpf7g=', 1: 'gQz+fh5UTKk=', 10: 'jDnSVzZ1Ybg=', 11: 'i3TVDRZxcA==',
    8: 'tzfsTzt/ZoI=', 9: 'pxLaVC9obIk=', 6: 'oCzeTz9DfpI=', 7: 'sTjbYC9veYY=',
    4: 'si7cUQV4bJU=', 2: 'kBn1RC1vUoo=', 3: 'sj7YWj5Db4I='
}
data_8841 = b''.join([base64.b64decode(chunks_8841[i]) for i in range(1, 12)])

k = b'asked_beaconKey!'
iv = data_8841[0:16]
c_0 = data_8841[16:32]

p = bytearray()
# Block 0 uses IV
for i in range(16):
    p.append(data_8841[16+i] ^ k[i] ^ iv[i])

# Blocks 1..n use C_0
for i in range(32, len(data_8841)):
    p.append(data_8841[i] ^ k[(i-32)%16] ^ c_0[(i-32)%16])

print("Decrypted bytes:", p)

try:
    print("Decrypted text:", p.decode('utf-8', errors='replace'))
except: pass


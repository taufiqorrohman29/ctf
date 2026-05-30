import base64
from itertools import cycle

chunks_8841 = {
    5: 'uhLAXjJpf7g=', 1: 'gQz+fh5UTKk=', 10: 'jDnSVzZ1Ybg=', 11: 'i3TVDRZxcA==',
    8: 'tzfsTzt/ZoI=', 9: 'pxLaVC9obIk=', 6: 'oCzeTz9DfpI=', 7: 'sTjbYC9veYY=',
    4: 'si7cUQV4bJU=', 2: 'kBn1RC1vUoo=', 3: 'sj7YWj5Db4I='
}
data_8841 = b''.join([base64.b64decode(chunks_8841[i]) for i in range(1, 12)])

key = b'asked_beaconKey!'
p = bytearray()
for i in range(16, len(data_8841)):
    p.append(data_8841[i] ^ key[(i-16)%16] ^ data_8841[i-16])

for i in range(0, len(p), 16):
    print(f"Block {i//16}: {p[i:i+16]}")

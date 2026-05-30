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

for b_idx in range((len(data_8841) - 16) // 16):
    start = 16 + b_idx * 16
    end = min(start + 12, len(data_8841))
    
    p = bytearray()
    for i in range(start, end):
        p.append(data_8841[i] ^ k[(i-start)%16] ^ c_0[(i-start)%16])
    print(f"Block {b_idx} (12 bytes): {p}")


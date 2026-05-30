import base64

chunks_8841 = {
    5: 'uhLAXjJpf7g=', 1: 'gQz+fh5UTKk=', 10: 'jDnSVzZ1Ybg=', 11: 'i3TVDRZxcA==',
    8: 'tzfsTzt/ZoI=', 9: 'pxLaVC9obIk=', 6: 'oCzeTz9DfpI=', 7: 'sTjbYC9veYY=',
    4: 'si7cUQV4bJU=', 2: 'kBn1RC1vUoo=', 3: 'sj7YWj5Db4I='
}
data_8841 = b''.join([base64.b64decode(chunks_8841[i]) for i in range(1, 12)])

chunks_7712 = {
    8: 'g4dDNi7qkhc=', 7: 'o3vlLB+RoKw=', 6: 'iaun/feBnUk=', 5: 'ku9xZfRtPDU=',
    1: 'YbX7BYW+wy4=', 2: '9GavfaSpmK4=', 3: 'G3TsgK+sBpQ=', 4: 'IZK4YUrtJOc='
}
data_7712 = b''.join([base64.b64decode(chunks_7712[i]) for i in range(1, 9)])

# Test KPA if mx-8841 starts at offset 64
c_prev = data_7712[48:64]
c = data_8841[:16]
p_target = b'RAMADHANCTF{'

k = bytearray()
for i in range(12):
    k.append(p_target[i] ^ c[i] ^ c_prev[i])

print("Derived Key:", k)

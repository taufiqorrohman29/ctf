import base64

chunks_8841 = {
    5: 'uhLAXjJpf7g=', 1: 'gQz+fh5UTKk=', 10: 'jDnSVzZ1Ybg=', 11: 'i3TVDRZxcA==',
    8: 'tzfsTzt/ZoI=', 9: 'pxLaVC9obIk=', 6: 'oCzeTz9DfpI=', 7: 'sTjbYC9veYY=',
    4: 'si7cUQV4bJU=', 2: 'kBn1RC1vUoo=', 3: 'sj7YWj5Db4I='
}
data_8841 = b''.join([base64.b64decode(chunks_8841[i]) for i in range(1, 12)])

guess = b'lagi'
k_suffix = bytearray()
for i in range(4):
    p = guess[i]
    c = data_8841[28 + i]
    c_prev = data_8841[12 + i]
    k_suffix.append(p ^ c ^ c_prev)

print('Key suffix:', k_suffix)
k = bytearray(b'asked_beacon') + k_suffix
p = bytearray()
for i in range(16, len(data_8841)):
    p.append(data_8841[i] ^ k[i%16] ^ data_8841[i-16])

print(f'Guess {guess}: -> {p[:48]}')

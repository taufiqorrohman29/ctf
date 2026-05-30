import base64

chunks_8841 = {
    5: 'uhLAXjJpf7g=', 1: 'gQz+fh5UTKk=', 10: 'jDnSVzZ1Ybg=', 11: 'i3TVDRZxcA==',
    8: 'tzfsTzt/ZoI=', 9: 'pxLaVC9obIk=', 6: 'oCzeTz9DfpI=', 7: 'sTjbYC9veYY=',
    4: 'si7cUQV4bJU=', 2: 'kBn1RC1vUoo=', 3: 'sj7YWj5Db4I='
}
data_8841 = b''.join([base64.b64decode(chunks_8841[i]) for i in range(1, 12)])

kb_keys = bytes.fromhex('219e78cd2c242f1cf5df706aa1eb481a9db03ab6c680a925ec6bfc13d9ac6c42536b617e7e4c99de6d522aec7e77694c5630277302bb73c3d2e3973d58cede54')
iv = b'Sah3urBeaconKey!'

p = bytearray()
prev_block = iv
for i in range(0, len(data_8841), 16):
    block = data_8841[i:i+16]
    block_key = kb_keys[i % 64 : (i % 64) + 16]
    for j in range(len(block)):
        p.append(block[j] ^ block_key[j] ^ prev_block[j])
    prev_block = block + bytes(16 - len(block))

print('CBC with 64-byte rotating key:', p)

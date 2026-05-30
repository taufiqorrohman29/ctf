import base64

chunks_8841 = {
    5: 'uhLAXjJpf7g=', 1: 'gQz+fh5UTKk=', 10: 'jDnSVzZ1Ybg=', 11: 'i3TVDRZxcA==',
    8: 'tzfsTzt/ZoI=', 9: 'pxLaVC9obIk=', 6: 'oCzeTz9DfpI=', 7: 'sTjbYC9veYY=',
    4: 'si7cUQV4bJU=', 2: 'kBn1RC1vUoo=', 3: 'sj7YWj5Db4I='
}
data_8841 = b''.join([base64.b64decode(chunks_8841[i]) for i in range(1, 12)])

p_flag = b'RAMADHANCTF{'
k_stream = [data_8841[i] ^ p_flag[i] for i in range(len(p_flag))]
print('Stream KPA at 0:', bytes(k_stream))

k_stream_16 = [data_8841[16+i] ^ p_flag[i] for i in range(len(p_flag))]
print('Stream KPA at 16:', bytes(k_stream_16))


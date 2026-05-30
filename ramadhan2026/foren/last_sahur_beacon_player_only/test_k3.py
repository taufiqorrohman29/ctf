import base64

chunks_8841 = {
    5: 'uhLAXjJpf7g=', 1: 'gQz+fh5UTKk=', 10: 'jDnSVzZ1Ybg=', 11: 'i3TVDRZxcA==',
    8: 'tzfsTzt/ZoI=', 9: 'pxLaVC9obIk=', 6: 'oCzeTz9DfpI=', 7: 'sTjbYC9veYY=',
    4: 'si7cUQV4bJU=', 2: 'kBn1RC1vUoo=', 3: 'sj7YWj5Db4I='
}
data_8841 = b''.join([base64.b64decode(chunks_8841[i]) for i in range(1, 12)])

c_3 = data_8841[48:64]
c_2 = data_8841[32:48]

# Calculate K_3 assuming p_3 starts with some common words
words = [b'subuh', b'pagi_', b'pagi', b'kenyang', b'sahur', b'buka_', b'imsak', b'nanti', b'besok', b'makan', b'tidur']

for word in words:
    k_guess = bytearray()
    for i in range(len(word)):
        k_guess.append(word[i] ^ c_3[i] ^ c_2[i])
    print(f"Guess '{word.decode()}': K_3 prefix = {k_guess}")

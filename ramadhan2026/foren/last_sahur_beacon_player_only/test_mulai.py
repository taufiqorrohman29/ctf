import base64

chunks_8841 = {
    5: 'uhLAXjJpf7g=', 1: 'gQz+fh5UTKk=', 10: 'jDnSVzZ1Ybg=', 11: 'i3TVDRZxcA==',
    8: 'tzfsTzt/ZoI=', 9: 'pxLaVC9obIk=', 6: 'oCzeTz9DfpI=', 7: 'sTjbYC9veYY=',
    4: 'si7cUQV4bJU=', 2: 'kBn1RC1vUoo=', 3: 'sj7YWj5Db4I='
}
data_8841 = b''.join([base64.b64decode(chunks_8841[i]) for i in range(1, 12)])

flag_guess = b'RAMADHANCTF{mulai_sahur_sampe_'
iv = b'Sah3urBeaconKey!'

k_guess = bytearray(16)
for i in range(16, min(16 + len(flag_guess), len(data_8841))):
    p = flag_guess[i-16]
    c = data_8841[i]
    c_prev = data_8841[i-16]
    
    k_byte = p ^ c ^ c_prev
    k_guess[i % 16] = k_byte

print('Extracted key:', k_guess)

p_full = bytearray()
for i in range(16, len(data_8841)):
    p_full.append(data_8841[i] ^ k_guess[i%16] ^ data_8841[i-16])

print('Full plaintext:', p_full)

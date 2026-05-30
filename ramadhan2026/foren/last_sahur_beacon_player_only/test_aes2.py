import base64
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

chunks_8841 = {
    5: 'uhLAXjJpf7g=', 1: 'gQz+fh5UTKk=', 10: 'jDnSVzZ1Ybg=', 11: 'i3TVDRZxcA==',
    8: 'tzfsTzt/ZoI=', 9: 'pxLaVC9obIk=', 6: 'oCzeTz9DfpI=', 7: 'sTjbYC9veYY=',
    4: 'si7cUQV4bJU=', 2: 'kBn1RC1vUoo=', 3: 'sj7YWj5Db4I='
}
data_8841 = b''.join([base64.b64decode(chunks_8841[i]) for i in range(1, 12)])

iv = data_8841[0:16]
key = b'Sah3urBeaconKey!'

cipher = Cipher(algorithms.AES(key), modes.ECB(), backend=default_backend())
encryptor = cipher.encryptor()
keystream_block = encryptor.update(iv) + encryptor.finalize()

print("AES(Key, IV) [The keystream for block 0]:", keystream_block)

p_target = b'RAMADHANCTF{'
actual_keystream = bytearray()
c_0 = data_8841[16:32]
for i in range(12):
    actual_keystream.append(p_target[i] ^ c_0[i])

print("Actual required keystream:", actual_keystream)

# Try OFB mode too
cipher_ofb = Cipher(algorithms.AES(key), modes.OFB(iv), backend=default_backend())
decryptor = cipher_ofb.decryptor()
print("OFB Decrypted:", decryptor.update(data_8841[16:]) + decryptor.finalize())

# Try CBC mode too just in case
cipher_cbc = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
decryptor = cipher_cbc.decryptor()
print("CBC Decrypted:", decryptor.update(data_8841[16:]) + decryptor.finalize())


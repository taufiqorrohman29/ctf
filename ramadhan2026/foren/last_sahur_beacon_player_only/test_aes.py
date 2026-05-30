import base64
from Crypto.Cipher import AES

chunks_8841 = {
    5: 'uhLAXjJpf7g=', 1: 'gQz+fh5UTKk=', 10: 'jDnSVzZ1Ybg=', 11: 'i3TVDRZxcA==',
    8: 'tzfsTzt/ZoI=', 9: 'pxLaVC9obIk=', 6: 'oCzeTz9DfpI=', 7: 'sTjbYC9veYY=',
    4: 'si7cUQV4bJU=', 2: 'kBn1RC1vUoo=', 3: 'sj7YWj5Db4I='
}
data_8841 = b''.join([base64.b64decode(chunks_8841[i]) for i in range(1, 12)])

iv = data_8841[0:16]
key = b'Sah3urBeaconKey!'

cipher = AES.new(key, AES.MODE_ECB)
keystream_block = cipher.encrypt(iv)

print("IV:", iv.hex())
print("AES(Key, IV) [The keystream for block 0]:", keystream_block)

# Check if it equals asked_beacon
p_target = b'RAMADHANCTF{'
actual_keystream = bytearray()
c_0 = data_8841[16:32] # This is the first ciphertext block after IV
for i in range(12):
    actual_keystream.append(p_target[i] ^ c_0[i])

print("Actual required keystream:", actual_keystream)

# Decrypt completely with CFB
cipher_cfb = AES.new(key, AES.MODE_CFB, iv=iv, segment_size=128)
decrypted = cipher_cfb.decrypt(data_8841[16:])
print("CFB Decrypted:", decrypted)

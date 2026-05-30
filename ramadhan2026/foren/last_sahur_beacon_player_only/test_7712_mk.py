import json
import base64

chunks_7712 = {
    8: 'g4dDNi7qkhc=', 7: 'o3vlLB+RoKw=', 6: 'iaun/feBnUk=', 5: 'ku9xZfRtPDU=',
    1: 'YbX7BYW+wy4=', 2: '9GavfaSpmK4=', 3: 'G3TsgK+sBpQ=', 4: 'IZK4YUrtJOc='
}
data_7712 = b''.join([base64.b64decode(chunks_7712[i]) for i in range(1, 9)])

mk_hex = "219e78cd2c242f1cf5df706af1f32a68c07e99741e17da9d92120db3fd90176b6d5f7566d8ba6aa4cc5fe4b1cda9841fca48c6913702a8db4d06a2fac5a4529d"
master_key = bytes.fromhex(mk_hex)

p = bytearray()
for i in range(len(data_7712)):
    p.append(data_7712[i] ^ master_key[i])

print("OTP Decrypted mx-7712:", p)

try:
    print("Text mx-7712:", p.decode('utf-8'))
except: pass

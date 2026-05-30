import json
import base64

chunks_7712 = {
    8: 'g4dDNi7qkhc=', 7: 'o3vlLB+RoKw=', 6: 'iaun/feBnUk=', 5: 'ku9xZfRtPDU=',
    1: 'YbX7BYW+wy4=', 2: '9GavfaSpmK4=', 3: 'G3TsgK+sBpQ=', 4: 'IZK4YUrtJOc='
}
data_7712 = b''.join([base64.b64decode(chunks_7712[i]) for i in range(1, 9)])

k = b'asked_beacon_dar'
iv = data_7712[0:16]
c_0 = data_7712[16:32]

p = bytearray()
for i in range(16):
    p.append(data_7712[16+i] ^ k[i] ^ iv[i])

for i in range(32, len(data_7712)):
    p.append(data_7712[i] ^ k[(i-32)%16] ^ c_0[(i-32)%16])

print("Decrypted mx-7712:", p)

try:
    print("Text mx-7712:", p.decode('utf-8'))
except: pass

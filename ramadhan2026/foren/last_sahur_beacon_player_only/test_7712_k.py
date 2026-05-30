import base64

chunks_7712 = {
    8: 'g4dDNi7qkhc=', 7: 'o3vlLB+RoKw=', 6: 'iaun/feBnUk=', 5: 'ku9xZfRtPDU=',
    1: 'YbX7BYW+wy4=', 2: '9GavfaSpmK4=', 3: 'G3TsgK+sBpQ=', 4: 'IZK4YUrtJOc='
}
data_7712 = b''.join([base64.b64decode(chunks_7712[i]) for i in range(1, 9)])

iv = data_7712[0:16]
c_0 = data_7712[16:32]
p_0 = b'RAMADHANCTF{'

k = bytearray()
for i in range(12):
    k.append(c_0[i] ^ p_0[i] ^ iv[i])

print("Derived K for mx-7712:", k)


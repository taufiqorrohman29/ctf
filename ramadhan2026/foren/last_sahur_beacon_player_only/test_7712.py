import base64

chunks_7712 = {
    8: 'g4dDNi7qkhc=', 7: 'o3vlLB+RoKw=', 6: 'iaun/feBnUk=', 5: 'ku9xZfRtPDU=',
    1: 'YbX7BYW+wy4=', 2: '9GavfaSpmK4=', 3: 'G3TsgK+sBpQ=', 4: 'IZK4YUrtJOc='
}
data_7712 = b''.join([base64.b64decode(chunks_7712[i]) for i in range(1, 9)])

k = b'asked_beacon' # First 12 bytes
p = bytearray()
c = data_7712[16:28]
c_prev = data_7712[0:12]
for i in range(12):
    p.append(c[i] ^ k[i] ^ c_prev[i])

print("mx-7712 first 12 bytes:", p)

# Also check block 2 to see if there's any repeating text
c2 = data_7712[32:44]
c_prev2 = data_7712[16:28]
p2 = bytearray()
for i in range(12):
    p2.append(c2[i] ^ k[i] ^ c_prev2[i])

print("mx-7712 second 12 bytes:", p2)

import json
import base64

chunks_8841 = {
    5: 'uhLAXjJpf7g=', 1: 'gQz+fh5UTKk=', 10: 'jDnSVzZ1Ybg=', 11: 'i3TVDRZxcA==',
    8: 'tzfsTzt/ZoI=', 9: 'pxLaVC9obIk=', 6: 'oCzeTz9DfpI=', 7: 'sTjbYC9veYY=',
    4: 'si7cUQV4bJU=', 2: 'kBn1RC1vUoo=', 3: 'sj7YWj5Db4I='
}
data_8841 = b''.join([base64.b64decode(chunks_8841[i]) for i in range(1, 12)])

p_0 = b'RAMADHANCTF{ws_m'
p_1 = b'essage_sahur_sam'
p_2 = b'pe_subuh_ustadz_'
p_3 = b'packet_ikutan_ta'
p_4 = b'hlil_A1b2C3}' # just a guess for the end

k_0 = bytearray()
for i in range(16):
    k_0.append(data_8841[16+i] ^ p_0[i] ^ data_8841[i])
print("K_0:", k_0)

k_1 = bytearray()
for i in range(16):
    k_1.append(data_8841[32+i] ^ p_1[i] ^ data_8841[16+i])
print("K_1:", k_1)

k_2 = bytearray()
for i in range(16):
    k_2.append(data_8841[48+i] ^ p_2[i] ^ data_8841[32+i])
print("K_2:", k_2)

k_3 = bytearray()
for i in range(16):
    k_3.append(data_8841[64+i] ^ p_3[i] ^ data_8841[48+i])
print("K_3:", k_3)

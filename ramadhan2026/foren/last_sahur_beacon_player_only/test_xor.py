import json

mk_hex = "219e78cd2c242f1cf5df706af1f32a68c07e99741e17da9d92120db3fd90176b6d5f7566d8ba6aa4cc5fe4b1cda9841fca48c6913702a8db4d06a2fac5a4529d"
master_key = bytes.fromhex(mk_hex)

x = bytearray(4)
for i in range(16):
    mask = master_key[i*4 : i*4+4]
    for j in range(4):
        x[j] ^= mask[j]

print("XOR of all Ping masks:", x)

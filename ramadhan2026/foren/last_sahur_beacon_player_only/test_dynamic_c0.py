import json
import base64

chunks_8841 = {
    5: 'uhLAXjJpf7g=', 1: 'gQz+fh5UTKk=', 10: 'jDnSVzZ1Ybg=', 11: 'i3TVDRZxcA==',
    8: 'tzfsTzt/ZoI=', 9: 'pxLaVC9obIk=', 6: 'oCzeTz9DfpI=', 7: 'sTjbYC9veYY=',
    4: 'si7cUQV4bJU=', 2: 'kBn1RC1vUoo=', 3: 'sj7YWj5Db4I='
}
data_8841 = b''.join([base64.b64decode(chunks_8841[i]) for i in range(1, 12)])

# Read the masks from sol.py's master_key hex
mk_hex = "219e78cd2c242f1cf5df706af1f32a68c07e99741e17da9d92120db3fd90176b6d5f7566d8ba6aa4cc5fe4b1cda9841fca48c6913702a8db4d06a2fac5a4529d"
master_key = bytes.fromhex(mk_hex)

base_k = b'asked_beacon'

p = bytearray()
c_0 = data_8841[16:32]

for b_idx in range((len(data_8841) - 16) // 16 + 1):
    start = 16 + b_idx * 16
    end = min(start + 16, len(data_8841))
    if start >= len(data_8841): break
    
    # K for this block is asked_beacon + mask[b_idx]
    mask = master_key[b_idx*4 : b_idx*4 + 4]
    k = base_k + mask
    
    for i in range(start, end):
        p.append(data_8841[i] ^ k[(i-start)%16] ^ c_0[(i-start)%16])

print("Decrypted bytes:", p)

try:
    print("Decrypted text:", p.decode('utf-8', errors='replace'))
except:
    pass


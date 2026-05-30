import base64

chunks_8841 = {
    5: 'uhLAXjJpf7g=', 1: 'gQz+fh5UTKk=', 10: 'jDnSVzZ1Ybg=', 11: 'i3TVDRZxcA==',
    8: 'tzfsTzt/ZoI=', 9: 'pxLaVC9obIk=', 6: 'oCzeTz9DfpI=', 7: 'sTjbYC9veYY=',
    4: 'si7cUQV4bJU=', 2: 'kBn1RC1vUoo=', 3: 'sj7YWj5Db4I='
}
data_8841 = b''.join([base64.b64decode(chunks_8841[i]) for i in range(1, 12)])

p_target = b'RAMADHANCTF{'
keys_to_test = [b'masked_beacon_ke', b'unmasked_beacon_', b'Sah3urBeaconKey!']

for key in keys_to_test:
    p = bytearray()
    for i in range(16, len(data_8841)):
        p.append(data_8841[i] ^ key[i%16] ^ data_8841[i-16])
    
    # slide P_TARGET across p and see if it matches
    for offset in range(len(p) - len(p_target)):
        match = True
        for j in range(len(p_target)):
            if p[offset+j] != p_target[j]:
                match = False
                break
        if match:
            print(f"FOUND MATCH for key {key} at offset {offset}")
            print("Full plaintext:", p)


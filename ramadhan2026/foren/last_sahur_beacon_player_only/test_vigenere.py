import base64

chunks_8841 = {
    5: 'uhLAXjJpf7g=', 1: 'gQz+fh5UTKk=', 10: 'jDnSVzZ1Ybg=', 11: 'i3TVDRZxcA==',
    8: 'tzfsTzt/ZoI=', 9: 'pxLaVC9obIk=', 6: 'oCzeTz9DfpI=', 7: 'sTjbYC9veYY=',
    4: 'si7cUQV4bJU=', 2: 'kBn1RC1vUoo=', 3: 'sj7YWj5Db4I='
}
data_8841 = b''.join([base64.b64decode(chunks_8841[i]) for i in range(1, 12)])

k = b'Sah3urBeaconKey!'
flag = b'RAMADHANCTF{'

print("Testing modular addition/subtraction...")

# C_i = (P_i + K_i + C_{i-16}) % 256 ?
# Try different relations for the first 12 chars of block 1
for i in range(12):
    c = data_8841[16+i]
    c_prev = data_8841[i]
    p = flag[i]
    key_char = k[i]
    
    # Let's print the equations
    print(f"Char {i}: c={c}, p={p}, c_prev={c_prev}, k={key_char}")
    print(f"  c ^ p ^ c_prev: {(c ^ p ^ c_prev):3} ({chr(c ^ p ^ c_prev) if 32 <= c ^ p ^ c_prev <= 126 else '?'})")
    print(f"  (c - p - c_prev) % 256: {(c - p - c_prev) % 256}")
    print(f"  (p - c - c_prev) % 256: {(p - c - c_prev) % 256}")
    print(f"  (p + c_prev - c) % 256: {(p + c_prev - c) % 256}")


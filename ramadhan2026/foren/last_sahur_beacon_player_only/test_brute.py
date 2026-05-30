import base64

chunks_8841 = {
    5: 'uhLAXjJpf7g=', 1: 'gQz+fh5UTKk=', 10: 'jDnSVzZ1Ybg=', 11: 'i3TVDRZxcA==',
    8: 'tzfsTzt/ZoI=', 9: 'pxLaVC9obIk=', 6: 'oCzeTz9DfpI=', 7: 'sTjbYC9veYY=',
    4: 'si7cUQV4bJU=', 2: 'kBn1RC1vUoo=', 3: 'sj7YWj5Db4I='
}
data_8841 = b''.join([base64.b64decode(chunks_8841[i]) for i in range(1, 12)])

iv = data_8841[0:16]
c_0 = data_8841[16:32]
blocks = []
blocks.append(data_8841[16:32]) # C_0
blocks.append(data_8841[32:48]) # C_1
blocks.append(data_8841[48:64]) # C_2
blocks.append(data_8841[64:80]) # C_3

def is_printable_and_reasonable(char):
    # A-Z, a-z, 0-9, _, }, {
    if 97 <= char <= 122: return True
    if 65 <= char <= 90: return True
    if 48 <= char <= 57: return True
    if char in [95, 125, 123]: return True # _, }, {
    return False

# For each of the 4 bytes (offset 12, 13, 14, 15)
k_suffix = bytearray()
for offset in range(12, 16):
    valid_keys = []
    for k_byte in range(256):
        # Check if this k_byte produces printable chars across all blocks
        valid = True
        chars = []
        for b_idx in range(4):
            if b_idx == 0:
                p_char = blocks[0][offset] ^ k_byte ^ iv[offset]
            else:
                p_char = blocks[b_idx][offset] ^ k_byte ^ c_0[offset]
            chars.append(chr(p_char))
            if not is_printable_and_reasonable(p_char):
                valid = False
                break
        if valid:
            valid_keys.append((k_byte, chars))
    print(f"Valid keys for offset {offset}:")
    for k, chars in valid_keys:
        print(f"  Key 0x{k:02x}: {chars}")


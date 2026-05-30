# First bytes of kb:00 to kb:15 masking keys
b1 = bytes.fromhex('21 2c f5 a1 9d c6 ec d9 53 7e 6d 7e 56 02 d2 58')
k_target = b'asked_beacon'

k1 = b'Sah3urBeaconKey!'

print("Testing XOR with first bytes:", bytes(a ^ b for a,b in zip(k1, b1)))

# Let's try combining the 4 bytes of each mask. Maybe XOR them together?
masks = [
    bytes.fromhex('219e78cd'),
    bytes.fromhex('2c242f1c'),
    bytes.fromhex('f5df706a'),
    bytes.fromhex('a1eb481a'),
    bytes.fromhex('9db03ab6'),
    bytes.fromhex('c680a925'),
    bytes.fromhex('ec6bfc13'),
    bytes.fromhex('d9ac6c42'),
    bytes.fromhex('536b617e'),
    bytes.fromhex('7e4c99de'),
    bytes.fromhex('6d522aec'),
    bytes.fromhex('7e77694c'),
    bytes.fromhex('56302773'),
    bytes.fromhex('02bb73c3'),
    bytes.fromhex('d2e3973d'),
    bytes.fromhex('58cede54')
]

xor_masks = bytes([m[0]^m[1]^m[2]^m[3] for m in masks])
print("Testing XORing 4 bytes of each mask:", bytes(a ^ b for a,b in zip(k1, xor_masks)))


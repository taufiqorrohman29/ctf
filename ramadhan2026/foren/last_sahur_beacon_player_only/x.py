import binascii

keys = [
"219e78cd",
"2c242f1c",
"f5df706a",
"a1eb481a",
"9db03ab6",
"c680a925",
"ec6bfc13",
"d9ac6c42",
"536b617e",
"7e4c99de",
"6d522aec",
"7e77694c",
"56302773",
"02bb73c3",
"d2e3973d",
"58cede54"
]

key = b''.join(bytes.fromhex(k) for k in keys)

print(len(key))
print(key)

import base64

# ciphertext chunks (mx-8841)
cipher_chunks = [
"gQz+fh5UTKk=",
"kBn1RC1vUoo=",
"sj7YWj5Db4I=",
"si7cUQV4bJU=",
"uhLAXjJpf7g=",
"oCzeTz9DfpI=",
"sTjbYC9veYY=",
"tzfsTzt/ZoI=",
"pxLaVC9obIk=",
"jDnSVzZ1Ybg=",
"i3TVDRZxcA=="
]

# key chunks (mx-7712)
key_chunks = [
"YbX7BYW+wy4=",
"9GavfaSpmK4=",
"G3TsgK+sBpQ=",
"IZK4YUrtJOc=",
"ku9xZfRtPDU=",
"iaun/f eBnUk=",
"o3vlLB+RoKw=",
"g4dDNi7qkhc="
]

cipher = b''.join(base64.b64decode(x) for x in cipher_chunks)
key    = b''.join(base64.b64decode(x) for x in key_chunks)

key = key[:len(cipher)]

plain = bytes(c ^ k for c,k in zip(cipher,key))

print(plain)

import re
import json
import base64
import string
from collections import defaultdict

data = r'''
{"sid":"ws-1337","type":"hello","agent":"syncd"}
{"type":"ack"}
{"sid":"ws-1337","type":"state","value":"ok"}
{"type":"ack"}
{"sid":"ws-1337","type":"ping","ts":1730475601}
{"type":"ack"}{"type":"pong"}{"type":"pong"}{"type":"pong"}{"type":"pong"}
{"sid":"mx-8841","idx":5,"tot":11,"alg":"xor-v1","enc":"uhLAXjJpf7g="}
{"sid":"mx-8841","idx":1,"tot":11,"alg":"xor-v1","enc":"gQz+fh5UTKk="}
{"sid":"mx-7712","idx":8,"tot":16,"alg":"xor-v1","enc":"g4dDNi7qkhc="}
{"sid":"mx-8841","idx":10,"tot":11,"alg":"xor-v1","enc":"jDnSVzZ1Ybg="}
{"type":"ok"}
{"sid":"mx-7712","idx":7,"tot":16,"alg":"xor-v1","enc":"o3vlLB+RoKw="}
{"type":"ok"}
{"sid":"mx-8841","idx":11,"tot":11,"alg":"xor-v1","enc":"i3TVDRZxcA=="}
{"type":"ok"}
{"sid":"mx-8841","idx":8,"tot":11,"alg":"xor-v1","enc":"tzfsTzt/ZoI="}
{"type":"ok"}
{"sid":"mx-8841","idx":9,"tot":11,"alg":"xor-v1","enc":"pxLaVC9obIk="}
{"sid":"mx-8841","idx":6,"tot":11,"alg":"xor-v1","enc":"oCzeTz9DfpI="}
{"sid":"mx-7712","idx":6,"tot":16,"alg":"xor-v1","enc":"iaun/feBnUk="}
{"sid":"mx-8841","idx":7,"tot":11,"alg":"xor-v1","enc":"sTjbYC9veYY="}
{"type":"ok"}
{"sid":"mx-8841","idx":4,"tot":11,"alg":"xor-v1","enc":"si7cUQV4bJU="}
{"sid":"mx-7712","idx":5,"tot":16,"alg":"xor-v1","enc":"ku9xZfRtPDU="}
{"sid":"mx-8841","idx":2,"tot":11,"alg":"xor-v1","enc":"kBn1RC1vUoo="}
{"sid":"mx-8841","idx":3,"tot":11,"alg":"xor-v1","enc":"sj7YWj5Db4I="}
{"sid":"mx-7712","idx":1,"tot":16,"alg":"xor-v1","enc":"YbX7BYW+wy4="}
{"sid":"mx-7712","idx":2,"tot":16,"alg":"xor-v1","enc":"9GavfaSpmK4="}
{"sid":"mx-7712","idx":3,"tot":16,"alg":"xor-v1","enc":"G3TsgK+sBpQ="}
{"sid":"mx-7712","idx":4,"tot":16,"alg":"xor-v1","enc":"IZK4YUrtJOc="}
'''

# ---------------------------
# parse JSON objects
# ---------------------------

objs = re.findall(r'\{.*?\}', data)

streams = defaultdict(dict)

for o in objs:
    try:
        j = json.loads(o)
    except:
        continue

    if "sid" in j and "enc" in j:
        streams[j["sid"]][j["idx"]] = base64.b64decode(j["enc"])


# ---------------------------
# rebuild ciphertext streams
# ---------------------------

ciphertexts = {}

for sid, frags in streams.items():
    ordered = [frags[i] for i in sorted(frags)]
    ciphertexts[sid] = b''.join(ordered)

print("Recovered ciphertext streams:")
for sid, c in ciphertexts.items():
    print(sid, len(c), "bytes")


# ---------------------------
# XOR helpers
# ---------------------------

def xor_single(data, k):
    return bytes([b ^ k for b in data])

def xor_repeat(data, key):
    out = []
    for i, b in enumerate(data):
        out.append(b ^ key[i % len(key)])
    return bytes(out)

def printable_ratio(bs):
    return sum(chr(b) in string.printable for b in bs) / len(bs)


# ---------------------------
# brute single byte XOR
# ---------------------------

print("\nTrying single-byte XOR...")

for sid, c in ciphertexts.items():
    for k in range(256):
        pt = xor_single(c, k)
        if printable_ratio(pt) > 0.9:
            print("\nSID:", sid)
            print("KEY:", hex(k))
            print(pt.decode(errors="ignore"))


# ---------------------------
# try common keys
# ---------------------------

print("\nTrying common keys...")

keys = [
    b"syncd",
    b"ws-1337",
    b"mx",
    b"xor",
]

for sid, c in ciphertexts.items():
    for k in keys:
        pt = xor_repeat(c, k)
        if printable_ratio(pt) > 0.8:
            print("\nSID:", sid)
            print("KEY:", k)
            print(pt.decode(errors="ignore"))

import base64, json, re
from hashlib import sha256
from Crypto.Cipher import AES, ChaCha20_Poly1305
from Crypto.Protocol.KDF import PBKDF2
from Crypto.Hash import SHA256
from Crypto.Util import Counter, Padding
from cryptography.fernet import Fernet

with open("data.txt", "r") as f:
    matches = re.findall(r'"([^"]*)"', f.read())
    payload = max(matches, key=len)


def rot47(data):
    return bytes(33 + ((v - 33 + 47) % 94) if 33 <= v <= 126 else v for v in data)


xor_key = b"matryoshka"


def xor(data):
    return bytes(v ^ xor_key[i % 10] for i, v in enumerate(data))


# dekripsi data awal
data = xor(rot47(base64.b85decode(payload)))

# aes cbc
obj = json.loads(data)
key = sha256(b"outer-cbc:" + bytes.fromhex(obj["salt"])).digest()
cipher = AES.new(key, AES.MODE_CBC, iv=bytes.fromhex(obj["iv"]))
data = Padding.unpad(cipher.decrypt(bytes.fromhex(obj["ct"])), 16)

# fernet
f_key = base64.urlsafe_b64encode(sha256(b"clockwork-doll").digest())
data = Fernet(f_key).decrypt(data)

# aes ctr
obj = json.loads(data)
key = sha256(b"middle-ctr:" + bytes.fromhex(obj["salt"])).digest()
ctr = Counter.new(64, prefix=bytes.fromhex(obj["nonce"]), initial_value=0)
data = AES.new(key, AES.MODE_CTR, counter=ctr).decrypt(bytes.fromhex(obj["ct"]))

# chacha
obj = json.loads(data)
key = sha256(b"inner-chacha:" + bytes.fromhex(obj["salt"])).digest()
cipher = ChaCha20_Poly1305.new(key=key, nonce=bytes.fromhex(obj["nonce"]))
data = cipher.decrypt_and_verify(bytes.fromhex(obj["ct"]), bytes.fromhex(obj["tag"]))


# gcm
obj = json.loads(data)
USERS = [
    "guest",
    "backup",
    "operator",
    "root",
    "admin",
]

SUFFIXES = [
    "",
    "1",
    "12",
    "123",
    "2024",
    "2025",
    "2026",
    "!",
    "@",
]

for u in USERS:
    for s in SUFFIXES:
        pw = u + s
        try:
            key = PBKDF2(
                pw.encode(),
                bytes.fromhex(obj["salt"]),
                dkLen=32,
                count=250000,
                hmac_hash_module=SHA256,
            )
            flag = AES.new(
                key, AES.MODE_GCM, nonce=bytes.fromhex(obj["nonce"])
            ).decrypt_and_verify(bytes.fromhex(obj["ct"]), bytes.fromhex(obj["tag"]))
            print(f"password : {pw}")
            print(f"flag : {flag.decode()}")
            exit()
        except:
            continue

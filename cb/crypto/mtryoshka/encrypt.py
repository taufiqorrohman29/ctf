#!/usr/bin/env python3
import base64
import json
import os
from hashlib import sha256
import re

from Crypto.Cipher import AES, ChaCha20_Poly1305
from Crypto.Protocol.KDF import PBKDF2
from Crypto.Hash import SHA256
from Crypto.Util import Counter
from Crypto.Util.Padding import pad, unpad
from cryptography.fernet import Fernet


XOR_KEY = b"matryoshka"
FERNET_SEED = b"clockwork-doll"
PBKDF2_ITERATIONS = 250000
PBKDF2_DKLEN = 32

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


def candidate_passwords():
    for user in USERS:
        for suffix in SUFFIXES:
            yield user + suffix


def rot47(data: bytes) -> bytes:
    out = bytearray()
    for value in data:
        if 33 <= value <= 126:
            out.append(33 + ((value - 33 + 47) % 94))
        else:
            out.append(value)
    return bytes(out)


def xor_repeating(data: bytes, key: bytes = XOR_KEY) -> bytes:
    return bytes(value ^ key[index % len(key)] for index, value in enumerate(data))


def derive_static_key(label: bytes, salt: bytes) -> bytes:
    return sha256(label + salt).digest()


def derive_password_key(
    password: str, salt: bytes, iterations: int = PBKDF2_ITERATIONS
) -> bytes:
    return PBKDF2(
        password.encode(),
        salt,
        dkLen=PBKDF2_DKLEN,
        count=iterations,
        hmac_hash_module=SHA256,
    )


def fernet_key() -> bytes:
    return base64.urlsafe_b64encode(sha256(FERNET_SEED).digest())


def aes_cbc_encrypt(
    plaintext: bytes, salt: bytes | None = None, iv: bytes | None = None
) -> dict:
    salt = salt or os.urandom(16)
    iv = iv or os.urandom(16)
    key = derive_static_key(b"outer-cbc:", salt)
    cipher = AES.new(key, AES.MODE_CBC, iv=iv)
    ct = cipher.encrypt(pad(plaintext, AES.block_size))
    return {
        "alg": "AES-CBC",
        "salt": salt.hex(),
        "iv": iv.hex(),
        "ct": ct.hex(),
    }


def aes_cbc_decrypt(obj: dict) -> bytes:
    salt = bytes.fromhex(obj["salt"])
    iv = bytes.fromhex(obj["iv"])
    ct = bytes.fromhex(obj["ct"])
    key = derive_static_key(b"outer-cbc:", salt)
    cipher = AES.new(key, AES.MODE_CBC, iv=iv)
    return unpad(cipher.decrypt(ct), AES.block_size)


def aes_ctr_encrypt(
    plaintext: bytes, salt: bytes | None = None, nonce: bytes | None = None
) -> dict:
    salt = salt or os.urandom(16)
    nonce = nonce or os.urandom(8)
    key = derive_static_key(b"middle-ctr:", salt)
    ctr = Counter.new(64, prefix=nonce, initial_value=0)
    cipher = AES.new(key, AES.MODE_CTR, counter=ctr)
    ct = cipher.encrypt(plaintext)
    return {
        "alg": "AES-CTR",
        "salt": salt.hex(),
        "nonce": nonce.hex(),
        "ct": ct.hex(),
    }


def aes_ctr_decrypt(obj: dict) -> bytes:
    salt = bytes.fromhex(obj["salt"])
    nonce = bytes.fromhex(obj["nonce"])
    ct = bytes.fromhex(obj["ct"])
    key = derive_static_key(b"middle-ctr:", salt)
    ctr = Counter.new(64, prefix=nonce, initial_value=0)
    cipher = AES.new(key, AES.MODE_CTR, counter=ctr)
    return cipher.decrypt(ct)


def chacha_encrypt(
    plaintext: bytes, salt: bytes | None = None, nonce: bytes | None = None
) -> dict:
    salt = salt or os.urandom(16)
    nonce = nonce or os.urandom(12)
    key = derive_static_key(b"inner-chacha:", salt)
    cipher = ChaCha20_Poly1305.new(key=key, nonce=nonce)
    ct, tag = cipher.encrypt_and_digest(plaintext)
    return {
        "alg": "ChaCha20-Poly1305",
        "salt": salt.hex(),
        "nonce": nonce.hex(),
        "tag": tag.hex(),
        "ct": ct.hex(),
    }


def chacha_decrypt(obj: dict) -> bytes:
    salt = bytes.fromhex(obj["salt"])
    nonce = bytes.fromhex(obj["nonce"])
    tag = bytes.fromhex(obj["tag"])
    ct = bytes.fromhex(obj["ct"])
    key = derive_static_key(b"inner-chacha:", salt)
    cipher = ChaCha20_Poly1305.new(key=key, nonce=nonce)
    return cipher.decrypt_and_verify(ct, tag)


def aes_gcm_password_encrypt(
    plaintext: bytes,
    password: str,
    salt: bytes | None = None,
    nonce: bytes | None = None,
    iterations: int = PBKDF2_ITERATIONS,
) -> dict:
    salt = salt or os.urandom(16)
    nonce = nonce or os.urandom(12)
    key = derive_password_key(password, salt, iterations)
    cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
    ct, tag = cipher.encrypt_and_digest(plaintext)
    return {
        "alg": "AES-GCM-PBKDF2",
        "kdf": "PBKDF2-HMAC-SHA256",
        "iterations": iterations,
        "salt": salt.hex(),
        "nonce": nonce.hex(),
        "tag": tag.hex(),
        "ct": ct.hex(),
    }


def aes_gcm_password_decrypt(obj: dict, password: str) -> bytes:
    salt = bytes.fromhex(obj["salt"])
    nonce = bytes.fromhex(obj["nonce"])
    tag = bytes.fromhex(obj["tag"])
    ct = bytes.fromhex(obj["ct"])
    key = derive_password_key(password, salt, int(obj["iterations"]))
    cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
    return cipher.decrypt_and_verify(ct, tag)


def fernet_encrypt(plaintext: bytes) -> bytes:
    return Fernet(fernet_key()).encrypt(plaintext)


def fernet_decrypt(token: bytes) -> bytes:
    return Fernet(fernet_key()).decrypt(token)


def json_dumps_bytes(obj: dict) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()


def json_loads_bytes(data: bytes) -> dict:
    return json.loads(data.decode())


def unwrap_until_password_layer(payload: str) -> dict:
    stage = base64.b85decode(payload.encode())
    stage = rot47(stage)
    stage = xor_repeating(stage)
    cbc_obj = json_loads_bytes(stage)
    stage = aes_cbc_decrypt(cbc_obj)
    stage = fernet_decrypt(stage)
    ctr_obj = json_loads_bytes(stage)
    stage = aes_ctr_decrypt(ctr_obj)
    chacha_obj = json_loads_bytes(stage)
    stage = chacha_decrypt(chacha_obj)
    final_obj = json_loads_bytes(stage)
    if final_obj.get("alg") != "AES-GCM-PBKDF2":
        raise ValueError("unexpected final layer")
    return final_obj


def wrap_flag(flag: bytes, password: str) -> str:
    final_obj = aes_gcm_password_encrypt(flag, password)
    stage = json_dumps_bytes(final_obj)
    chacha_obj = chacha_encrypt(stage)
    stage = json_dumps_bytes(chacha_obj)
    ctr_obj = aes_ctr_encrypt(stage)
    stage = json_dumps_bytes(ctr_obj)
    stage = fernet_encrypt(stage)
    cbc_obj = aes_cbc_encrypt(stage)
    stage = json_dumps_bytes(cbc_obj)
    stage = xor_repeating(stage)
    stage = rot47(stage)
    return base64.b85encode(stage).decode()


def main() -> None:
    with open("data.txt", "r") as f:
        matches = re.findall(r'"([^"]*)"', f.read())
        payload = max(matches, key=len)

    crack_enc_obj = unwrap_until_password_layer(payload)
    for password in candidate_passwords():
        try:
            plain_cand = aes_gcm_password_decrypt(crack_enc_obj, password)
            flag = plain_cand.decode()

            if flag.startswith("CW2026"):
                print(f"flag : {flag}")
                break

        except:
            continue


if __name__ == "__main__":
    main()

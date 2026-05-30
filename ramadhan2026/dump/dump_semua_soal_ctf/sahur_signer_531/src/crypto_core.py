#!/usr/bin/env python3
import hashlib
import secrets
from dataclasses import dataclass

from Crypto.Cipher import AES
from ecdsa.ecdsa import generator_secp256k1

G = generator_secp256k1
N = G.order()


def hash_to_int(message: bytes) -> int:
    return int.from_bytes(hashlib.sha256(message).digest(), "big") % N


def derive_private_key_from_seed(seed: str) -> int:
    digest = hashlib.sha256(seed.encode("utf-8")).digest()
    value = int.from_bytes(digest, "big") % N
    return value if value != 0 else 1


def derive_aes_key(private_key: int) -> bytes:
    material = private_key.to_bytes(32, "big") + b"|RAMADHANCTF|SAHUR|"
    return hashlib.sha256(material).digest()[:16]


@dataclass(frozen=True)
class EncryptedFlag:
    nonce: bytes
    ciphertext: bytes
    tag: bytes


class SahurSigner:
    def __init__(self, private_key: int):
        if not (1 <= private_key < N):
            raise ValueError("private key out of range")
        self.private_key = private_key

    @staticmethod
    def random_scalar() -> int:
        return secrets.randbelow(N - 1) + 1

    def sign_with_partial_nonce(self, message: bytes, tail_bits: int) -> dict:
        h = hash_to_int(message)
        while True:
            k = self.random_scalar()
            point = k * G
            r = point.x() % N
            if r == 0:
                continue
            s = (pow(k, -1, N) * (h + self.private_key * r)) % N
            if s == 0:
                continue
            hint = k >> tail_bits
            return {
                "msg": message.decode("utf-8"),
                "h": f"0x{h:x}",
                "r": f"0x{r:x}",
                "s": f"0x{s:x}",
                "hint": f"0x{hint:x}",
            }


def encrypt_flag(flag: str, private_key: int) -> EncryptedFlag:
    key = derive_aes_key(private_key)
    nonce = secrets.token_bytes(12)
    cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
    cipher.update(b"SahurSigner-v1")
    ciphertext, tag = cipher.encrypt_and_digest(flag.encode("utf-8"))
    return EncryptedFlag(nonce=nonce, ciphertext=ciphertext, tag=tag)

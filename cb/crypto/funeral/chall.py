#!/usr/bin/env python3
# Oracle Funeral
#
# The oracle is dead.
# The key is buried.
# The padding wrote its own eulogy.
#
# Flag format: CW2026{...}

from __future__ import annotations

import os
from math import gcd
from pathlib import Path

from Crypto.Cipher import AES
from Crypto.Hash import SHA256, SHAKE256
from Crypto.Util.number import bytes_to_long, getPrime, isPrime, long_to_bytes


FLAG = os.environ.get(
    "FLAG",
    "CW2026{FAKE_FLAG_FOR_LOCAL_TESTING}",
).encode()

E = 7
PRIME_BITS = 1280
UNKNOWN_BITS = 512
SECRET_BITS = 256
NOISE_BITS = 256
TRACE_COUNT = 9
B = 1 << UNKNOWN_BITS
PREFIX_MASK_DOMAIN = b"OracleFuneral|prefix-mask|CW2026|"
KEY_DOMAIN = b"|OracleFuneral|CW2026|dead-oracle|"


def i2h(n: int) -> str:
    return "0x" + format(n, "x")


def h2i(s: str) -> int:
    s = s.strip()
    return int(s, 16) if s.lower().startswith("0x") else int(s, 10)


def int_to_fixed_hex(n: int, byte_len: int) -> str:
    assert 0 <= n < (1 << (8 * byte_len))
    return "0x" + n.to_bytes(byte_len, "big").hex()


def shake_mask(grave_seed: bytes, byte_len: int) -> bytes:
    return SHAKE256.new(data=PREFIX_MASK_DOMAIN + grave_seed).read(byte_len)


def xor_bytes(a: bytes, b: bytes) -> bytes:
    assert len(a) == len(b)
    return bytes(x ^ y for x, y in zip(a, b))


def next_prime(n: int) -> int:
    if n <= 2:
        return 2
    cand = n if n & 1 else n + 1
    while not isPrime(cand):
        cand += 2
    return cand


def weird_prime(bits: int, salt: bytes) -> int:
    while True:
        base = getPrime(bits)
        h = SHA256.new(salt + long_to_bytes(base)).digest()
        off = bytes_to_long(h) & ((1 << 128) - 1)
        cand = next_prime(base + off)
        if cand.bit_length() == bits and isPrime(cand):
            return cand


def dead_oracle_encrypt(m: int, e: int, n: int) -> int:
    return pow(m, e, n)


def generate_prefix(n: int, B: int, buried_tail: int, prefix_bits: int) -> int:
    prefix_bytes = (prefix_bits + 7) // 8
    while True:
        tomb_prefix = bytes_to_long(os.urandom(prefix_bytes))
        tomb_prefix &= (1 << prefix_bits) - 1
        if tomb_prefix.bit_length() < prefix_bits - 16:
            continue
        if tomb_prefix * B + buried_tail < n:
            return tomb_prefix


def mask_prefix(tomb_prefix: int, grave_seed: bytes, prefix_bytes: int) -> int:
    epitaph_mask = shake_mask(grave_seed, prefix_bytes)
    prefix_raw = tomb_prefix.to_bytes(prefix_bytes, "big")
    masked_raw = xor_bytes(prefix_raw, epitaph_mask)
    masked_prefix = bytes_to_long(masked_raw)
    recovered = bytes_to_long(xor_bytes(masked_raw, epitaph_mask))
    assert recovered == tomb_prefix
    return masked_prefix


def build_trace(
    index: int,
    n: int,
    e: int,
    B: int,
    buried_tail: int,
    prefix_bits: int,
    prefix_bytes: int,
) -> dict[str, int | bytes]:
    grave_seed = os.urandom(16)
    tomb_prefix = generate_prefix(n, B, buried_tail, prefix_bits)
    masked_prefix = mask_prefix(tomb_prefix, grave_seed, prefix_bytes)
    m = tomb_prefix * B + buried_tail
    c = dead_oracle_encrypt(m, e, n)
    assert m < n
    assert pow(m, e, n) == c
    return {
        "index": index,
        "seed": grave_seed,
        "prefix": tomb_prefix,
        "masked_prefix": masked_prefix,
        "c": c,
    }


def generate_modulus() -> int:
    while True:
        # Multi-prime RSA makes direct attacks annoying.
        p = weird_prime(PRIME_BITS, b"p")
        q = weird_prime(PRIME_BITS, b"q")
        r = weird_prime(PRIME_BITS, b"r")
        if len({p, q, r}) != 3:
            continue
        phi = (p - 1) * (q - 1) * (r - 1)
        if gcd(E, phi) == 1:
            return p * q * r


def derive_key(secret: bytes) -> bytes:
    assert len(secret) == SECRET_BITS // 8
    return SHA256.new(secret + KEY_DOMAIN).digest()


def encrypt_flag(flag: bytes, secret: bytes) -> bytes:
    key = derive_key(secret)
    nonce = os.urandom(12)
    cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
    ciphertext, tag = cipher.encrypt_and_digest(flag)
    assert len(nonce) == 12
    assert len(tag) == 16
    return nonce + ciphertext + tag


def make_debug_block() -> tuple[int, int, int]:
    # Please do not factor the debug modulus; it is only a health check.
    debug_e = 65537
    while True:
        p = getPrime(768)
        q = getPrime(768)
        phi = (p - 1) * (q - 1)
        if gcd(debug_e, phi) == 1:
            debug_n = p * q
            break
    debug_payload = SHA256.new(b"OracleFuneral|debug|" + os.urandom(32)).digest()
    debug_c = pow(bytes_to_long(debug_payload), debug_e, debug_n)
    return debug_n, debug_e, debug_c


def render_output(n: int, traces: list[dict[str, int | bytes]], prefix_bytes: int) -> str:
    debug_n, debug_e, debug_c = make_debug_block()
    lines = [
        "# Oracle Funeral",
        "# The oracle is dead. Its traces are not.",
        "# Prefixes were masked before archival.",
        "# The tail was never printed.",
        "# The debug RSA block is unrelated to production encryption.",
        "# Low tails are too noisy to matter, allegedly.",
        f"n = {i2h(n)}",
        f"e = {E}",
        f"unknown_bits = {UNKNOWN_BITS}",
        f"noise_bits = {NOISE_BITS}",
        f"trace_count = {TRACE_COUNT}",
        f"prefix_bytes = {prefix_bytes}",
    ]
    for trace in traces:
        idx = int(trace["index"])
        seed = bytes(trace["seed"])
        masked_prefix = int(trace["masked_prefix"])
        c = int(trace["c"])
        lines.extend(
            [
                f"trace_{idx:02d}_seed = {seed.hex()}",
                f"trace_{idx:02d}_masked_prefix = {int_to_fixed_hex(masked_prefix, prefix_bytes)}",
                f"trace_{idx:02d}_c = {i2h(c)}",
            ]
        )
    lines.extend(
        [
            f"debug_rsa_n = {i2h(debug_n)}",
            f"debug_rsa_e = {debug_e}",
            f"debug_rsa_c = {i2h(debug_c)}",
            'comment = "leaking low bits is fine because the key is somewhere else"',
            "",
        ]
    )
    return "\n".join(lines)


def main() -> None:
    # The unknown tail is protected by 256 bits of noise.
    secret = os.urandom(SECRET_BITS // 8)
    noise = bytes_to_long(os.urandom(NOISE_BITS // 8))
    buried_tail = (bytes_to_long(secret) << NOISE_BITS) | noise
    assert len(secret) == 32
    assert 0 <= buried_tail < B

    n = generate_modulus()
    prefix_bits = n.bit_length() - UNKNOWN_BITS - 2
    prefix_bytes = (prefix_bits + 7) // 8

    # The oracle is dead, so these traces are harmless.
    funeral_records = [
        build_trace(i, n, E, B, buried_tail, prefix_bits, prefix_bytes)
        for i in range(TRACE_COUNT)
    ]

    output_txt = render_output(n, funeral_records, prefix_bytes)
    flag_enc = encrypt_flag(FLAG, secret)
    Path("output.txt").write_text(output_txt, encoding="utf-8")
    Path("flag.enc").write_bytes(flag_enc)
    print("[+] wrote output.txt")
    print("[+] wrote flag.enc")


if __name__ == "__main__":
    main()

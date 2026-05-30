#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import secrets
import string
from math import gcd
from pathlib import Path

from Crypto.Util.number import getPrime

PREFIX = "RAMADHANCTF{"
SUFFIX = "}"
DEFAULT_E = 3
DEFAULT_BITS = 640
DEFAULT_BODY_LEN = 20
ALPHABET = string.ascii_lowercase + string.digits + "_"


def iroot_floor(n: int, k: int) -> int:
    lo, hi = 0, 1
    while pow(hi, k) <= n:
        hi <<= 1
    while lo + 1 < hi:
        mid = (lo + hi) // 2
        if pow(mid, k) <= n:
            lo = mid
        else:
            hi = mid
    return lo


def random_body(length: int) -> str:
    return "".join(secrets.choice(ALPHABET) for _ in range(length))


def as_int(data: bytes) -> int:
    return int.from_bytes(data, "big")


def build_instance(bits: int, e: int, body: str) -> dict[str, int | str]:
    body_b = body.encode()
    prefix_b = PREFIX.encode()
    suffix_b = SUFFIX.encode()
    tail_b = body_b + suffix_b

    # Ensure gcd(e, phi) == 1 for valid RSA exponent.
    while True:
        p = getPrime(bits // 2)
        q = getPrime(bits // 2)
        if p == q:
            continue
        phi = (p - 1) * (q - 1)
        if gcd(e, phi) == 1:
            break

    n = p * q
    x = as_int(tail_b)
    m = (as_int(prefix_b) << (8 * len(tail_b))) + x
    c = pow(m, e, n)

    if pow(m, e) <= n:
        raise ValueError("Instance is too weak: m^e <= N enables direct integer-root attack")

    # Coppersmith condition target: x must be below roughly N^(1/e).
    x_bound = 1 << (8 * len(tail_b))
    root_bound = iroot_floor(n, e)
    if x_bound >= root_bound:
        raise ValueError(
            "Body too long for this modulus/exponent pair: 2^(8*body_len) must be < floor(N^(1/e))"
        )

    return {
        "n": n,
        "e": e,
        "c": c,
        "prefix": PREFIX,
        "suffix": SUFFIX,
        "unknown_length": len(tail_b),
        "flag": f"{PREFIX}{body}{SUFFIX}",
    }


def write_outputs(
    instance: dict[str, int | str], dist_path: Path, private_json_path: Path, private_flag_path: Path
) -> None:
    dist_path.parent.mkdir(parents=True, exist_ok=True)
    private_json_path.parent.mkdir(parents=True, exist_ok=True)
    private_flag_path.parent.mkdir(parents=True, exist_ok=True)

    dist_text = "\n".join(
        [
            "# Hilal Roots (distributed to players)",
            f"N = {instance['n']}",
            f"e = {instance['e']}",
            f"c = {instance['c']}",
            f"prefix = {instance['prefix']!r}",
            f"suffix = {instance['suffix']!r}",
            f"unknown_length = {instance['unknown_length']}",
            "",
            "# Model:",
            "# m = bytes_to_long(prefix || x)",
            "# where x is unknown bytes of length unknown_length.",
            "# Format guarantee: plaintext starts with prefix and ends with suffix.",
        ]
    )
    dist_path.write_text(dist_text, encoding="utf-8")

    private_json_path.write_text(json.dumps(instance, indent=2), encoding="utf-8")
    private_flag_path.write_text(f"{instance['flag']}\n", encoding="utf-8")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate Hilal Roots challenge instance")
    parser.add_argument("--bits", type=int, default=DEFAULT_BITS, help="RSA modulus size in bits")
    parser.add_argument("--e", type=int, default=DEFAULT_E, help="Public exponent")
    parser.add_argument(
        "--body-len", type=int, default=DEFAULT_BODY_LEN, help="Unknown bytes length inside RAMADHANCTF{...}"
    )
    parser.add_argument(
        "--flag-body",
        type=str,
        default=None,
        help="Optional fixed body content. Must match --body-len if provided.",
    )
    parser.add_argument("--output-dist", type=Path, default=Path("dist/chall.txt"))
    parser.add_argument("--output-private", type=Path, default=Path("private/instance.json"))
    parser.add_argument("--output-flag", type=Path, default=Path("private/flag.txt"))
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.flag_body is None:
        body = random_body(args.body_len)
    else:
        body = args.flag_body
        if len(body.encode()) != args.body_len:
            raise ValueError("Provided --flag-body length (bytes) must equal --body-len")

    instance = build_instance(args.bits, args.e, body)
    write_outputs(instance, args.output_dist, args.output_private, args.output_flag)

    print("[+] Instance generated")
    print(f"[+] dist: {args.output_dist}")
    print(f"[+] private json: {args.output_private}")
    print(f"[+] private flag: {args.output_flag}")
    print(f"[+] Flag: {instance['flag']}")


if __name__ == "__main__":
    main()

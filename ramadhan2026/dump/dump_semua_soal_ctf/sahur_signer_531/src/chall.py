#!/usr/bin/env python3
import json
import os
import secrets
import sys

from crypto_core import N, SahurSigner, derive_private_key_from_seed, encrypt_flag

DEFAULT_FLAG = "RAMADHANCTF{sahur_signer_nonce_bocor_lattice_jebol}"
DEFAULT_SEED = "ramadhanctf-sahur-signer-v1"


def read_int_env(name: str, default: int) -> int:
    value = os.getenv(name)
    if value is None:
        return default
    return int(value)


def load_private_key() -> int:
    direct = os.getenv("PRIVKEY_HEX")
    if direct:
        direct = direct.strip().lower()
        if direct.startswith("0x"):
            direct = direct[2:]
        value = int(direct, 16)
        if not (1 <= value < N):
            raise ValueError("PRIVKEY_HEX out of range")
        return value
    seed = os.getenv("INSTANCE_SEED", DEFAULT_SEED)
    return derive_private_key_from_seed(seed)


def prompt(text: str) -> str:
    sys.stdout.write(text)
    sys.stdout.flush()
    line = sys.stdin.readline()
    if not line:
        raise EOFError
    return line.strip()


def print_banner(enc_bundle, tail_bits: int, max_sign: int) -> None:
    print("=== Sahur Signer ===")
    print("nonce ECDSA kami bocor sebagian bit. Cukup buat orang yang rajin begadang.")
    print(f"enc_nonce = {enc_bundle.nonce.hex()}")
    print(f"enc_ct    = {enc_bundle.ciphertext.hex()}")
    print(f"enc_tag   = {enc_bundle.tag.hex()}")
    print(f"tail_bits = {tail_bits}")
    print(f"max_sign  = {max_sign}")
    print()


def parse_hex(value: str) -> int:
    value = value.strip().lower()
    if value.startswith("0x"):
        value = value[2:]
    return int(value, 16)


def main() -> None:
    flag = os.getenv("FLAG", DEFAULT_FLAG)
    tail_bits = read_int_env("TAIL_BITS", 40)
    max_sign = read_int_env("MAX_SIGN", 30)

    if tail_bits <= 0 or tail_bits >= 128:
        raise ValueError("TAIL_BITS must be in range 1..127")
    if max_sign < 1:
        raise ValueError("MAX_SIGN must be >= 1")

    private_key = load_private_key()
    signer = SahurSigner(private_key)
    enc_bundle = encrypt_flag(flag, private_key)

    print_banner(enc_bundle, tail_bits, max_sign)

    used = 0
    while True:
        print("1) get_signature")
        print("2) submit_private_key")
        print("3) quit")
        try:
            choice = prompt("> ")
        except EOFError:
            break

        if choice == "1":
            if used >= max_sign:
                print("limit reached")
                print()
                continue
            msg = f"sahur-voucher-{used + 1}-{secrets.token_hex(8)}".encode("utf-8")
            row = signer.sign_with_partial_nonce(msg, tail_bits)
            row["idx"] = used + 1
            print(json.dumps(row, separators=(",", ":")))
            print()
            used += 1
            continue

        if choice == "2":
            try:
                guess = parse_hex(prompt("d (hex): "))
            except Exception:
                print("invalid hex")
                print()
                continue

            if guess == private_key:
                print("valid private key")
                print(flag)
                print()
                break

            print("wrong private key")
            print()
            continue

        if choice == "3":
            print("bye")
            break

        print("invalid option")
        print()


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Hindari traceback detail ke peserta
        print("internal error")

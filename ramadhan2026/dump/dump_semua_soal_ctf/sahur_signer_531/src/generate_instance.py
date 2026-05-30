#!/usr/bin/env python3
import argparse
import secrets

from crypto_core import N, derive_private_key_from_seed


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate instance env for Sahur Signer")
    parser.add_argument("--seed", default=None, help="deterministic seed; if omitted, random")
    parser.add_argument("--flag", required=True)
    parser.add_argument("--tail-bits", type=int, default=40)
    parser.add_argument("--max-sign", type=int, default=30)
    parser.add_argument("--port", type=int, default=531)
    parser.add_argument("--out", default="private/instance.env")
    args = parser.parse_args()

    if args.seed:
        priv = derive_private_key_from_seed(args.seed)
    else:
        priv = secrets.randbelow(N - 1) + 1

    with open(args.out, "w", encoding="utf-8") as fp:
        fp.write(f"FLAG={args.flag}\n")
        fp.write(f"PRIVKEY_HEX={priv:064x}\n")
        fp.write(f"TAIL_BITS={args.tail_bits}\n")
        fp.write(f"MAX_SIGN={args.max_sign}\n")
        fp.write(f"PORT={args.port}\n")

    print(f"written {args.out}")


if __name__ == "__main__":
    main()

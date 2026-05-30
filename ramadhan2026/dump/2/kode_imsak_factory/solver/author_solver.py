#!/usr/bin/env python3
"""Author-side solver for generated Kode Imsak manifests."""

from __future__ import annotations

import argparse
import json
import pathlib
from typing import Dict, List


def ror8(value: int, count: int) -> int:
    count &= 7
    value &= 0xFF
    return ((value >> count) | (value << (8 - count))) & 0xFF


def invert_shuffle(stage: List[int], round_perm: List[int]) -> List[int]:
    recovered = [0] * len(stage)
    for out_idx, src_idx in enumerate(round_perm):
        recovered[src_idx] = stage[out_idx]
    return recovered


def invert_variant(mf: Dict[str, object]) -> str:
    stage = list(mf["target"])

    rounds = int(mf["rounds"])
    seed = int(mf["seed_base"]) & 0xFF
    mul_const = int(mf["mul_const"])
    round_delta = int(mf["round_delta"])
    rot_mod = int(mf["rot_mod"])
    rot_bias = int(mf["rot_bias"])

    enable_chain = bool(mf["enable_chain"])
    enable_round_shuffle = bool(mf["enable_round_shuffle"])

    key = mf["key"]
    add = mf["add"]
    round_perm = mf["round_perm"]
    perm = mf["perm"]

    n = int(mf["payload_length"])

    for round_idx in reversed(range(rounds)):
        if enable_round_shuffle:
            stage = invert_shuffle(stage, round_perm[round_idx])

        prev = (seed ^ 0xA7 ^ ((round_idx * 0x33) & 0xFF)) & 0xFF

        for i in range(n):
            y = stage[i]
            if enable_chain:
                x = y ^ prev
                prev = (prev + y + (i ^ (round_idx * 13))) & 0xFF
            else:
                x = y

            x = (x - add[round_idx][i]) & 0xFF
            rot = ((i + rot_bias + round_idx) % rot_mod) + 1
            x = ror8(x, rot)
            mix = key[round_idx][i] ^ ((seed + round_idx * round_delta + i * mul_const) & 0xFF)
            x ^= mix
            stage[i] = x

    payload = [0] * n
    for i in range(n):
        payload[perm[i]] = stage[i]

    payload_ascii = bytes(payload).decode("ascii")
    return f"{mf['prefix']}{payload_ascii}}}"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "manifests",
        nargs="+",
        type=pathlib.Path,
        help="Path(s) to manifest_*.json files",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    for path in args.manifests:
        manifest = json.loads(path.read_text(encoding="utf-8"))
        solved = invert_variant(manifest)
        expected = manifest.get("flag")

        print(f"[{manifest['variant']}] {solved}")
        if expected and solved != expected:
            print(f"  ! mismatch with expected flag: {expected}")
            return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Generate C headers/manifests for Kode Imsak reverse challenge variants."""

from __future__ import annotations

import argparse
import json
import pathlib
import random
import sys
import zlib
from typing import Dict, List, Tuple


def rol8(value: int, count: int) -> int:
    count &= 7
    value &= 0xFF
    return ((value << count) | (value >> (8 - count))) & 0xFF


def validate_flag(flag: str, prefix: str, payload_len: int) -> bytes:
    if not flag.startswith(prefix) or not flag.endswith("}"):
        raise ValueError(f"Flag must match format {prefix}...}}")

    payload = flag[len(prefix) : -1]
    if len(payload) != payload_len:
        raise ValueError(
            f"Payload length must be {payload_len}, got {len(payload)} ({payload!r})"
        )
    return payload.encode("ascii")


def format_u8_array(name: str, values: List[int], width: int = 12) -> str:
    lines = [f"static const uint8_t {name}[{len(values)}] = {{"]
    for idx in range(0, len(values), width):
        chunk = values[idx : idx + width]
        lines.append("    " + ", ".join(f"0x{v:02X}" for v in chunk) + ",")
    lines.append("};")
    return "\n".join(lines)


def format_u8_matrix(name: str, rows: List[List[int]], width: int = 12) -> str:
    if not rows:
        raise ValueError("rows cannot be empty")

    col_count = len(rows[0])
    lines = [f"static const uint8_t {name}[{len(rows)}][{col_count}] = {{"]
    for row in rows:
        lines.append("    {")
        for idx in range(0, len(row), width):
            chunk = row[idx : idx + width]
            lines.append("        " + ", ".join(f"0x{v:02X}" for v in chunk) + ",")
        lines.append("    },")
    lines.append("};")
    return "\n".join(lines)


def transform_payload(
    payload: bytes,
    perm: List[int],
    key: List[List[int]],
    add: List[List[int]],
    round_perm: List[List[int]],
    seed: int,
    mul_const: int,
    round_delta: int,
    rot_mod: int,
    rot_bias: int,
    enable_chain: bool,
    enable_round_shuffle: bool,
) -> List[int]:
    stage = [payload[perm[i]] for i in range(len(payload))]

    for r in range(len(key)):
        prev = (seed ^ 0xA7 ^ ((r * 0x33) & 0xFF)) & 0xFF
        for i in range(len(stage)):
            x = stage[i]
            mix = key[r][i] ^ ((seed + r * round_delta + i * mul_const) & 0xFF)
            x ^= mix
            x = rol8(x, ((i + rot_bias + r) % rot_mod) + 1)
            x = (x + add[r][i]) & 0xFF
            if enable_chain:
                x ^= prev
                prev = (prev + x + (i ^ (r * 13))) & 0xFF
            stage[i] = x

        if enable_round_shuffle:
            shuffled = [0] * len(stage)
            for i in range(len(stage)):
                shuffled[i] = stage[round_perm[r][i]]
            stage = shuffled

    return stage


def build_variant(
    variant_name: str,
    flag: str,
    prefix: str,
    payload_len: int,
    cfg: Dict[str, object],
) -> Tuple[str, Dict[str, object]]:
    payload = validate_flag(flag, prefix, payload_len)

    rng = random.Random(int(cfg["rng_seed"]))
    rounds = int(cfg["rounds"])
    seed_base = int(cfg["seed_base"]) & 0xFF

    perm = list(range(payload_len))
    rng.shuffle(perm)

    key: List[List[int]] = []
    add: List[List[int]] = []
    round_perm: List[List[int]] = []

    enable_round_shuffle = bool(cfg["enable_round_shuffle"])

    for _ in range(rounds):
        key.append([rng.randrange(0, 256) for _ in range(payload_len)])
        add.append([rng.randrange(1, 256) for _ in range(payload_len)])

        if enable_round_shuffle:
            rp = list(range(payload_len))
            rng.shuffle(rp)
            round_perm.append(rp)
        else:
            round_perm.append(list(range(payload_len)))

    target = transform_payload(
        payload=payload,
        perm=perm,
        key=key,
        add=add,
        round_perm=round_perm,
        seed=seed_base,
        mul_const=int(cfg["mul_const"]),
        round_delta=int(cfg["round_delta"]),
        rot_mod=int(cfg["rot_mod"]),
        rot_bias=int(cfg["rot_bias"]),
        enable_chain=bool(cfg["enable_chain"]),
        enable_round_shuffle=enable_round_shuffle,
    )

    crc = zlib.crc32(payload) & 0xFFFFFFFF
    crc_xor = rng.getrandbits(32)
    crc_expected = crc ^ crc_xor

    fake_target = [rng.randrange(0, 256) for _ in range(payload_len)]
    fake_add = [rng.randrange(1, 256) for _ in range(payload_len)]
    fake_crc_xor = rng.getrandbits(32)
    fake_crc_expected = rng.getrandbits(32)

    decoys = [
        "RAMADHANCTF{w4r_t4kj1l_n0_m3rcy}",
        "RAMADHANCTF{4l4rm_s4hur_5n00z3_3x}",
        "RAMADHANCTF{tarawih_b4ru_push_r4nk}",
    ]
    decoy_flag = decoys[rng.randrange(0, len(decoys))]

    macro_guard = f"KODE_IMSAK_GEN_{variant_name.upper()}_H"

    header_parts = [
        f"#ifndef {macro_guard}",
        f"#define {macro_guard}",
        "",
        "#include <stdbool.h>",
        "#include <stdint.h>",
        "",
        f"#define KODE_IMSAK_VARIANT \"{variant_name}\"",
        f"#define FLAG_PREFIX \"{prefix}\"",
        f"#define PREFIX_LEN {len(prefix)}",
        f"#define PAYLOAD_LEN {payload_len}",
        f"#define FLAG_LEN {len(flag)}",
        f"#define ROUNDS {rounds}",
        f"#define SEED_BASE 0x{seed_base:02X}",
        f"#define SEED_DEBUG_XOR 0x{int(cfg['seed_debug_xor']) & 0xFF:02X}",
        f"#define MUL_CONST {int(cfg['mul_const'])}",
        f"#define ROUND_DELTA {int(cfg['round_delta'])}",
        f"#define ROT_MOD {int(cfg['rot_mod'])}",
        f"#define ROT_BIAS {int(cfg['rot_bias'])}",
        f"#define ENABLE_CHAIN {1 if bool(cfg['enable_chain']) else 0}",
        f"#define ENABLE_ROUND_SHUFFLE {1 if enable_round_shuffle else 0}",
        f"#define ENABLE_ENV_CHECK {1 if bool(cfg['enable_env_check']) else 0}",
        f"#define ENV_SEED_XOR 0x{int(cfg['env_seed_xor']) & 0xFF:02X}",
        f"#define ENABLE_TIMING_GUARD {1 if bool(cfg['enable_timing_guard']) else 0}",
        f"#define TIMING_THRESHOLD_NS {int(cfg['timing_threshold_ns'])}ULL",
        f"#define TIMING_SEED_XOR 0x{int(cfg['timing_seed_xor']) & 0xFF:02X}",
        "",
        format_u8_array("kPerm", perm),
        "",
        format_u8_matrix("kKey", key),
        "",
        format_u8_matrix("kAdd", add),
        "",
        format_u8_matrix("kRoundPerm", round_perm),
        "",
        format_u8_array("kTarget", target),
        "",
        format_u8_array("kFakeTarget", fake_target),
        "",
        format_u8_array("kFakeAdd", fake_add),
        "",
        f"static const uint32_t kCrcXor = 0x{crc_xor:08X}u;",
        f"static const uint32_t kCrcExpected = 0x{crc_expected:08X}u;",
        f"static const uint32_t kFakeCrcXor = 0x{fake_crc_xor:08X}u;",
        f"static const uint32_t kFakeCrcExpected = 0x{fake_crc_expected:08X}u;",
        f"static const char kDecoyFlag[] = \"{decoy_flag}\";",
        "",
        f"#endif /* {macro_guard} */",
        "",
    ]

    manifest: Dict[str, object] = {
        "variant": variant_name,
        "flag": flag,
        "prefix": prefix,
        "payload": payload.decode("ascii"),
        "payload_length": payload_len,
        "flag_length": len(flag),
        "seed_base": seed_base,
        "seed_debug_xor": int(cfg["seed_debug_xor"]) & 0xFF,
        "mul_const": int(cfg["mul_const"]),
        "round_delta": int(cfg["round_delta"]),
        "rot_mod": int(cfg["rot_mod"]),
        "rot_bias": int(cfg["rot_bias"]),
        "rounds": rounds,
        "enable_chain": bool(cfg["enable_chain"]),
        "enable_round_shuffle": enable_round_shuffle,
        "enable_env_check": bool(cfg["enable_env_check"]),
        "env_seed_xor": int(cfg["env_seed_xor"]) & 0xFF,
        "enable_timing_guard": bool(cfg["enable_timing_guard"]),
        "timing_threshold_ns": int(cfg["timing_threshold_ns"]),
        "timing_seed_xor": int(cfg["timing_seed_xor"]) & 0xFF,
        "perm": perm,
        "key": key,
        "add": add,
        "round_perm": round_perm,
        "target": target,
        "crc_xor": crc_xor,
        "crc_expected": crc_expected,
        "fake_target": fake_target,
        "fake_add": fake_add,
        "fake_crc_xor": fake_crc_xor,
        "fake_crc_expected": fake_crc_expected,
        "decoy_flag": decoy_flag,
    }

    return "\n".join(header_parts), manifest


def load_config(path: pathlib.Path) -> Dict[str, object]:
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def write_text(path: pathlib.Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def write_json(path: pathlib.Path, content: Dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(content, indent=2) + "\n", encoding="utf-8")


def parse_args(argv: List[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True, type=pathlib.Path)
    parser.add_argument("--out-dir", type=pathlib.Path, default=pathlib.Path("build"))
    parser.add_argument("--variant", help="Generate one variant only")
    parser.add_argument("--all", action="store_true", help="Generate all variants")
    parser.add_argument("--flag", help="Override flag from config")
    return parser.parse_args(argv)


def main(argv: List[str]) -> int:
    args = parse_args(argv)
    cfg = load_config(args.config)

    if "variants" not in cfg:
        raise SystemExit("Invalid config: missing variants")

    variants: Dict[str, Dict[str, object]] = cfg["variants"]
    if args.all:
        selected = list(variants.keys())
    elif args.variant:
        if args.variant not in variants:
            raise SystemExit(f"Unknown variant: {args.variant}")
        selected = [args.variant]
    else:
        raise SystemExit("Use --all or --variant")

    flag = args.flag if args.flag else cfg["flag"]
    prefix = cfg.get("prefix", "RAMADHANCTF{")
    payload_len = int(cfg.get("payload_length", 24))

    args.out_dir.mkdir(parents=True, exist_ok=True)

    for variant in selected:
        header, manifest = build_variant(
            variant_name=variant,
            flag=flag,
            prefix=prefix,
            payload_len=payload_len,
            cfg=variants[variant],
        )

        write_text(args.out_dir / f"generated_{variant}.h", header)
        write_json(args.out_dir / f"manifest_{variant}.json", manifest)
        print(f"[+] Generated {variant}: {args.out_dir / f'generated_{variant}.h'}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

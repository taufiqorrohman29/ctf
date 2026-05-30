#!/usr/bin/env sage
from sage.all import Integer, PolynomialRing, Zmod
import sys
import ast


def parse_chall(path):
    data = {}
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            data[k.strip()] = ast.literal_eval(v.strip())

    required = ["N", "e", "c", "prefix", "suffix", "unknown_length"]
    for key in required:
        if key not in data:
            raise ValueError(f"Missing {key} in challenge file")
    return data


def int_from_bytes(b):
    return Integer(int.from_bytes(b, "big"))


def solve_instance(chall):
    N = Integer(chall["N"])
    e = Integer(chall["e"])
    c = Integer(chall["c"])
    prefix = chall["prefix"].encode()
    suffix = chall["suffix"].encode()
    unknown_length = int(chall["unknown_length"])

    prefix_i = int_from_bytes(prefix)
    suffix_i = int_from_bytes(suffix)
    body_length = unknown_length - len(suffix)
    if body_length <= 0:
        raise ValueError("unknown_length must be larger than suffix length")

    PR = PolynomialRing(Zmod(N), names=("x",))
    (x,) = PR._first_ngens(1)
    attempts = [
        {
            "m_expr": (prefix_i << (8 * unknown_length)) + (x << (8 * len(suffix))) + suffix_i,
            "X": Integer(1) << (8 * body_length),
            "kind": "body",
        },
        {
            "m_expr": (prefix_i << (8 * unknown_length)) + x,
            "X": Integer(1) << (8 * unknown_length),
            "kind": "tail",
        },
    ]

    for attempt in attempts:
        f = attempt["m_expr"] ** e - c
        lc_inv = f.leading_coefficient().inverse_of_unit()
        f_monic = (lc_inv * f).monic()

        root_sets = []
        root_sets.append(f_monic.small_roots(X=attempt["X"], beta=1.0, epsilon=1 / 20))
        if not root_sets[0]:
            root_sets.append(f_monic.small_roots(X=attempt["X"], beta=1.0))

        for roots in root_sets:
            for r in roots:
                root_i = Integer(r)
                if root_i < 0 or root_i >= attempt["X"]:
                    continue

                if attempt["kind"] == "body":
                    body_b = int(root_i).to_bytes(body_length, "big")
                    flag_b = prefix + body_b + suffix
                else:
                    tail_b = int(root_i).to_bytes(unknown_length, "big")
                    flag_b = prefix + tail_b
                    if not flag_b.endswith(suffix):
                        continue

                m_i = int_from_bytes(flag_b)
                if pow(m_i, int(e), int(N)) == int(c):
                    return flag_b.decode(errors="replace")

    raise RuntimeError("No valid flag reconstructed from small_roots attempts")


def main():
    chall_path = sys.argv[1] if len(sys.argv) > 1 else "dist/chall.txt"
    chall = parse_chall(chall_path)
    flag = solve_instance(chall)
    print(flag)


if __name__ == "__main__":
    main()

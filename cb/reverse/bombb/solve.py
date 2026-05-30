import re
from z3 import *

with open("decompile.txt", "r") as f:
    code = f.read()

offsets = re.findall(r"\*\(arg5\[-2\] \+ (.*?)\)", code)
max_idx = 0
for offs in offsets:
    val = int(offs, 16) if offs.startswith("0x") else int(offs)
    if val > max_idx:
        max_idx = val

flag_len = max_idx + 1

s = Solver()
flag = [Int(f"f_{i}") for i in range(flag_len)]
for f in flag:
    s.add(f >= 32, f <= 126)


def clean(expr):
    expr = expr.replace("\n", " ")
    # konstanta hex
    expr = re.sub(r"0x[0-9a-f]+", lambda m: str(int(m.group(0), 16)), expr)
    # ubah shift << n menjadi * 2^n
    expr = re.sub(r"<< ([0-9]+)", lambda m: f"* {2**int(m.group(1))}", expr)
    return expr


# Ambil semua konstrain dari if
matches = re.findall(r"if \((.*?) != (0x[0-9a-f]+|[0-9]+)\)", code, re.DOTALL)
for lhs, rhs in matches:
    if "rax_1382" in lhs:
        continue  # skip rax check
    try:
        # menyeimbangkan kurung *(arg5[-2] + X) dengan flag[X]
        processed_lhs = re.sub(
            r"\*\(arg5\[-2\] \+ (.*?)\)", r"flag[\1]", lhs.replace("\n", " ")
        )
        processed_lhs = processed_lhs.replace("*arg5[-2]", "flag[0]")
        processed_lhs = clean(processed_lhs)

        val_rhs = int(rhs, 16) if rhs.startswith("0x") else int(rhs)
        s.add(eval(processed_lhs, {"flag": flag}) == val_rhs)
    except:
        continue

# Handle int32_t dan rax
rax_match = re.findall(
    r"int32_t rax_[0-9a-f]+ = (.*?);\s*if \(rax_[0-9a-f]+ != (0x[0-9a-f]+|[0-9]+)\)",
    code,
    re.DOTALL,
)
for lhs, rhs in rax_match:
    try:
        lhs = re.sub(
            r"\*\(arg5\[-2\] \+ (.*?)\)",
            r"flag[\1]",
            rax_match.group(1).replace("\n", " "),
        )
        lhs = lhs.replace("*arg5[-2]", "flag[0]")
        lhs = clean(lhs)

        val_rhs = int(rhs, 16) if rhs.startswith("0x") else int(rhs)
        s.add(eval(processed_lhs, {"flag": flag}) == val_rhs)
    except:
        continue


if s.check() == sat:
    m = s.model()
    hasil = "".join(
        chr(m[flag[i]].as_long()) for i in range(flag_len) if m[flag[i]] is not None
    )
    print(f"Flag: {hasil}")
else:
    print("gagal")

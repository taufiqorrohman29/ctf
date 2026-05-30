#!/usr/bin/env sage -python
import argparse
import json
import re
import socket
import time
from collections import Counter

from fpylll import CVP, IntegerMatrix, LLL
from sage.all import Matrix, ZZ, gcd, inverse_mod

N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141


class RemoteIO:
    def __init__(self, host: str, port: int, timeout: float = 3):
        timeout = float(timeout)
        self.sock = socket.create_connection((host, port), timeout=timeout)
        self.sock.settimeout(timeout)
        self.buf = b""

    def sendline(self, data: bytes) -> None:
        self.sock.sendall(data + b"\n")

    def recvuntil(self, token: bytes, timeout: float = 3) -> bytes:
        timeout = float(timeout)
        end = time.time() + timeout
        while token not in self.buf:
            if time.time() > end:
                raise TimeoutError(f"recvuntil timeout waiting for {token!r}")
            chunk = self.sock.recv(4096)
            if not chunk:
                raise EOFError("connection closed")
            self.buf += chunk
        idx = self.buf.index(token) + len(token)
        out = self.buf[:idx]
        self.buf = self.buf[idx:]
        return out

    def recvrepeat(self, timeout: float = 1) -> bytes:
        timeout = float(timeout)
        end = time.time() + timeout
        chunks = [self.buf]
        self.buf = b""
        while time.time() < end:
            try:
                chunk = self.sock.recv(4096)
            except socket.timeout:
                break
            if not chunk:
                break
            chunks.append(chunk)
        return b"".join(chunks)

    def close(self) -> None:
        self.sock.close()


def parse_banner(blob: bytes) -> dict:
    text = blob.decode("utf-8", errors="ignore")

    def grab_int(name: str, default: int | None = None) -> int | None:
        m = re.search(rf"{name}\s*=\s*(\d+)", text)
        if not m:
            return default
        return int(m.group(1))

    def grab_hex(name: str) -> str | None:
        m = re.search(rf"{name}\s*=\s*([0-9a-fA-F]+)", text)
        if not m:
            return None
        return m.group(1)

    return {
        "tail_bits": grab_int("tail_bits"),
        "max_sign": grab_int("max_sign"),
        "enc_nonce": grab_hex("enc_nonce"),
        "enc_ct": grab_hex("enc_ct"),
        "enc_tag": grab_hex("enc_tag"),
        "raw": text,
    }


def fetch_signature(io) -> dict:
    io.sendline(b"1")
    blob = io.recvuntil(b"> ", timeout=3)
    m = re.search(rb"(\{[^\n]*\})", blob)
    if not m:
        raise RuntimeError(f"failed to parse signature blob: {blob!r}")
    row = json.loads(m.group(1).decode())
    return row


def recover_private_key(rows: list[dict], tail_bits: int) -> int:
    t_vals: list[int] = []
    u_vals: list[int] = []

    for row in rows:
        h = int(row["h"], 16)
        r = int(row["r"], 16)
        s = int(row["s"], 16)
        hint = int(row["hint"], 16)

        s_inv = int(inverse_mod(s, N))
        known = hint << tail_bits
        t = (r * s_inv) % N
        u = (known - (h * s_inv % N)) % N

        t_vals.append(int(t))
        u_vals.append(int(u))

    m = len(rows)

    # L = { n*q + d*t } as row-lattice, then CVP target = u
    gen = Matrix(ZZ, m + 1, m)
    for i in range(m):
        gen[i, i] = N
        gen[m, i] = t_vals[i]

    basis = gen.hermite_form(include_zero_rows=False)
    if basis.nrows() != m or basis.ncols() != m:
        raise RuntimeError("unexpected basis rank")

    im = IntegerMatrix(m, m)
    for i in range(m):
        for j in range(m):
            im[i, j] = int(basis[i, j])

    LLL.reduction(im)
    closest = list(CVP.closest_vector(im, u_vals))

    candidates = []
    for i in range(m):
        if gcd(t_vals[i], N) != 1:
            continue
        d = (closest[i] * int(inverse_mod(t_vals[i], N))) % N
        candidates.append(d)

    ranked = [d for d, _ in Counter(candidates).most_common()]

    for d in ranked:
        ok = True
        for row in rows:
            h = int(row["h"], 16)
            r = int(row["r"], 16)
            s = int(row["s"], 16)
            hint = int(row["hint"], 16)
            k = ((h + d * r) * int(inverse_mod(s, N))) % N
            if (k >> tail_bits) != hint:
                ok = False
                break
        if ok:
            return d

    raise RuntimeError("no valid private key candidate")


def submit_private_key(io, d: int) -> str:
    io.sendline(b"2")
    io.recvuntil(b"d (hex): ", timeout=2)
    io.sendline(f"{d:x}".encode())
    out = io.recvrepeat(1.0)
    return out.decode("utf-8", errors="ignore")


def main() -> None:
    parser = argparse.ArgumentParser(description="Sahur Signer intended solver")
    parser.add_argument("--host", required=True)
    parser.add_argument("--port", type=int, default=531)
    parser.add_argument("--count", type=int, default=26)
    parser.add_argument("--tail-bits", type=int, default=None)
    args = parser.parse_args()

    io = RemoteIO(args.host, args.port)
    first = io.recvuntil(b"> ", timeout=3)
    banner = parse_banner(first)

    tail_bits = args.tail_bits if args.tail_bits is not None else banner["tail_bits"]
    if tail_bits is None:
        raise RuntimeError("tail_bits not found in banner; pass --tail-bits manually")

    max_sign = banner["max_sign"] if banner["max_sign"] is not None else args.count
    need = min(args.count, max_sign)

    rows: list[dict] = []
    for _ in range(need):
        rows.append(fetch_signature(io))

    d = recover_private_key(rows, tail_bits)
    result = submit_private_key(io, d)

    print(f"recovered_d = 0x{d:x}")
    print(result.strip())

    io.close()


if __name__ == "__main__":
    main()

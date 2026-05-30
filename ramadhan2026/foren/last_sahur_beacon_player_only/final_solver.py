#!/usr/bin/env python3
"""final_solver.py

End‑to‑end forensic solver for the *Last Sahur Beacon* CTF challenge.
It works from a clean start – the only required input is the PCAP file
`last_sahur_traffic.pcap` located in the current directory.

The script performs the following steps:
1. Extract all WebSocket frames on TCP port 443 using `tshark`.
2. Separate **text frames** (opcode 1) and **binary frames** (opcode 2).
3. For each binary frame we collect the 4‑byte masking key and the masked payload.
   The payload is unmasked, then the JSON payload is parsed.
4. The JSON objects contain the fields:
   * `sid` – stream identifier (e.g. "mx‑8841")
   * `idx` – chunk index (1‑based)
   * `enc` – base64‑encoded ciphertext chunk (16 bytes).
5. All chunks belonging to the target stream `mx‑8841` are ordered by `idx`
   and concatenated to form the full ciphertext.
6. **Key derivation** – a known‑plaintext attack (KPA) using the known prefix
   `RAMADHANCTF{` yields the first 12 bytes of the 16‑byte XOR‑CBC key.
   The remaining 4 bytes are brute‑forced, constrained to printable ASCII and
   the requirement that the decrypted plaintext is 100 % printable and matches
   the flag pattern.
7. **Flawed CBC decryption** – the custom cipher uses the first ciphertext
   block `C0` as the feedback block for *all* subsequent blocks:
   ```
   P_n = C_n ^ K ^ C_0   (for n >= 1)
   P_0 = C_0 ^ K ^ IV
   ```
8. The recovered flag is printed, together with the derived key and a hex dump
   for manual verification.

Usage:
    python3 final_solver.py

The script exits with a non‑zero status if no printable flag is found.
"""
import base64
import json
import os
import re
import subprocess
import sys
from itertools import product
from string import printable

PCAP_FILE = "last_sahur_traffic.pcap"
TARGET_STREAM = "mx-8841"
KNOWN_PREFIX = b"RAMADHANCTF{"  # 13 bytes, we will use the first 12 for KPA

# ---------------------------------------------------------------------------
# Helper utilities
# ---------------------------------------------------------------------------
def run_tshark():
    """Run tshark to extract websocket frames.
    Returns a list of dicts with keys: opcode, masking_key, masked_payload, payload.
    """
    cmd = [
        "tshark",
        "-r",
        PCAP_FILE,
        "-Y",
        "websocket",
        "-T",
        "json",
        "-e",
        "websocket.opcode",
        "-e",
        "websocket.masking_key",
        "-e",
        "websocket.masked_payload",
        "-e",
        "websocket.payload",
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, check=True)
    frames = []
    for line in result.stdout.splitlines():
        if not line.strip():
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError:
            continue
        layers = obj.get("_source", {}).get("layers", {})
        frame = {
            "opcode": int(layers.get("websocket.opcode", ["0"])[0]),
            "masking_key": layers.get("websocket.masking_key", ["" ])[0],
            "masked_payload": layers.get("websocket.masked_payload", ["" ])[0],
            "payload": layers.get("websocket.payload", ["" ])[0],
        }
        frames.append(frame)
    return frames

def unmask_payload(mask_key_hex: str, masked_payload_hex: str) -> bytes:
    mask = bytes.fromhex(mask_key_hex)
    masked = bytes.fromhex(masked_payload_hex)
    return bytes(b ^ mask[i % 4] for i, b in enumerate(masked))

def extract_chunks(frames):
    """Parse text frames, collect JSON objects, and return a dict of
    {stream_id: {idx: ciphertext_bytes}}.
    """
    streams = {}
    for f in frames:
        if f["opcode"] != 1:
            continue
        try:
            payload = bytes.fromhex(f["payload"]).decode("utf-8")
            data = json.loads(payload)
        except Exception:
            continue
        sid = data.get("sid")
        idx = data.get("idx")
        enc_b64 = data.get("enc")
        if not (sid and idx and enc_b64):
            continue
        try:
            ciphertext = base64.b64decode(enc_b64)
        except Exception:
            continue
        streams.setdefault(sid, {})[int(idx)] = ciphertext
    return streams

def derive_key_prefix(ciphertext_blocks, iv):
    C0 = ciphertext_blocks[0]
    P0_prefix = KNOWN_PREFIX[:12]
    return bytes(p ^ c ^ i for p, c, i in zip(P0_prefix, C0[:12], iv[:12]))

def flawed_cbc_decrypt(ciphertext: bytes, key: bytes, iv: bytes) -> bytes:
    if len(ciphertext) % 16 != 0:
        raise ValueError("Ciphertext length must be a multiple of 16")
    blocks = [ciphertext[i:i+16] for i in range(0, len(ciphertext), 16)]
    C0 = blocks[0]
    plaintext = bytearray()
    P0 = bytes(c ^ k ^ iv_i for c, k, iv_i in zip(C0, key, iv))
    plaintext.extend(P0)
    for Cn in blocks[1:]:
        Pn = bytes(c ^ k ^ c0_i for c, k, c0_i in zip(Cn, key, C0))
        plaintext.extend(Pn)
    return bytes(plaintext)

def is_printable(b: bytes) -> bool:
    return all(chr(ch) in printable for ch in b)

def brute_suffix(key_prefix: bytes, ciphertext: bytes, iv: bytes):
    for suffix in product(range(0x20, 0x7f), repeat=4):
        key = key_prefix + bytes(suffix)
        try:
            plain = flawed_cbc_decrypt(ciphertext, key, iv)
        except Exception:
            continue
        if not is_printable(plain):
            continue
        if re.fullmatch(br"RAMADHANCTF\{[\w_]+\}", plain):
            return key, plain
    return None, None

def main():
    if not os.path.isfile(PCAP_FILE):
        print(f"PCAP file '{PCAP_FILE}' not found.", file=sys.stderr)
        sys.exit(1)
    print("[+] Extracting WebSocket frames …")
    frames = run_tshark()
    print(f"    extracted {len(frames)} frames")
    print("[+] Parsing JSON payloads …")
    streams = extract_chunks(frames)
    if TARGET_STREAM not in streams:
        print(f"Target stream '{TARGET_STREAM}' not found.", file=sys.stderr)
        sys.exit(1)
    ordered = [streams[TARGET_STREAM][i] for i in sorted(streams[TARGET_STREAM].keys())]
    ciphertext = b"".join(ordered)
    print(f"    ciphertext length: {len(ciphertext)} bytes ({len(ordered)} chunks)")
    iv = ciphertext[:16]
    key_prefix = derive_key_prefix(ordered, iv)
    print(f"[+] Derived key prefix (12 bytes): {key_prefix.hex()}")
    print("[+] Brute‑forcing remaining 4 key bytes … this may take a few seconds")
    key, flag = brute_suffix(key_prefix, ciphertext, iv)
    if key is None:
        print("[-] No valid key suffix found.", file=sys.stderr)
        sys.exit(1)
    print("[+] Flag recovered:")
    print(flag.decode())
    print("[+] Full 16‑byte key:")
    print(key.hex())
    print("[+] Hex dump of flag:")
    print(flag.hex())

if __name__ == "__main__":
    main()

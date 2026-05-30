#!/usr/bin/env python3
"""
Last Sahur Beacon — CTF Solver
"""

import struct
import json
import base64

# === Step 1: Ekstrak TCP payload client → server dari PCAP ===
import subprocess

result = subprocess.run(
    ["tshark", "-r", "last_sahur_traffic.pcap",
     "-Y", "tcp.stream == 40 and ip.src == 10.77.14.23",
     "-T", "fields", "-e", "tcp.payload"],
    capture_output=True, text=True
)

client_stream = b''
for line in result.stdout.strip().split('\n'):
    if line.strip():
        client_stream += bytes.fromhex(line.strip())

# === Step 2: Skip HTTP Upgrade header ===
idx = client_stream.find(b'\r\n\r\n')
if idx != -1:
    client_stream = client_stream[idx + 4:]

# === Step 3: Parse WebSocket frames ===
def parse_ws_frames(data):
    """Parse WebSocket frames, returns list of (opcode, masking_key, payload)"""
    frames = []
    offset = 0
    while offset + 2 <= len(data):
        b0, b1 = data[offset], data[offset + 1]
        opcode = b0 & 0x0F
        mask_bit = (b1 & 0x80) >> 7
        payload_len = b1 & 0x7F
        offset += 2

        if payload_len == 126:
            payload_len = struct.unpack('>H', data[offset:offset+2])[0]
            offset += 2
        elif payload_len == 127:
            payload_len = struct.unpack('>Q', data[offset:offset+8])[0]
            offset += 8

        masking_key = None
        if mask_bit:
            masking_key = data[offset:offset+4]
            offset += 4

        raw_payload = data[offset:offset+payload_len]
        offset += payload_len

        if masking_key:
            payload = bytes(raw_payload[i] ^ masking_key[i % 4]
                            for i in range(payload_len))
        else:
            payload = raw_payload

        frames.append((opcode, masking_key, payload))

    return frames

frames = parse_ws_frames(client_stream)

# === Step 4: Ekstrak keyblocks dari Ping frames (opcode 0x9) ===
ping_keys = {}
for opcode, masking_key, payload in frames:
    if opcode == 0x9:
        label = payload.decode()    # 'kb:sync', 'kb:00', ...
        if label.startswith('kb:') and label != 'kb:sync':
            key_idx = label[3:]     # '00', '01', ...
            ping_keys[key_idx] = masking_key

# === Step 5: Kumpulkan chunk data terenkripsi ===
mx_8841 = {}
for opcode, masking_key, payload in frames:
    if opcode == 0x2:
        data = json.loads(payload.decode())
        if data['sid'] == 'mx-8841':
            idx_val = int(data['idx'])
            mx_8841[idx_val] = base64.b64decode(data['enc'])

# === Step 6: Known-plaintext attack untuk temukan XOR key ===
ct = b''.join(mx_8841[i] for i in sorted(mx_8841.keys()))
print(f"ct: {ct}")
known = b'RAMADHANCTF{'
key_raw = bytes(ct[i] ^ known[i] for i in range(len(known)))
# key_raw = d34db33f5a1c0de7d34db33f → period = 8
key = key_raw[:8]   # d34db33f5a1c0de7

# === Step 7: Dekripsi ===
plaintext = bytes(ct[i] ^ key[i % 8] for i in range(len(ct)))
print(plaintext.decode())

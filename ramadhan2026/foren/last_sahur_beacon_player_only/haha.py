#!/usr/bin/env python3
"""
Last Sahur Beacon — CTF Solver (Modified with Base64 Dump)
"""

import struct
import json
import base64
import subprocess

print("[*] Step 1: Mengekstrak TCP payload client -> server dari PCAP...")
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

print("[*] Step 2: Melewati HTTP Upgrade header...")
idx = client_stream.find(b'\r\n\r\n')
if idx != -1:
    client_stream = client_stream[idx + 4:]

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
            payload = bytes(raw_payload[i] ^ masking_key[i % 4] for i in range(payload_len))
        else:
            payload = raw_payload

        frames.append((opcode, masking_key, payload))

    return frames

print("[*] Step 3: Mem-parsing WebSocket frames dan Unmasking...")
frames = parse_ws_frames(client_stream)

# Kumpulkan chunk data terenkripsi mx-8841
mx_8841 = {}
print("\n[>] Step 4: DUMP DATA BASE64 UNTUK mx-8841")
print("-" * 45)
for opcode, masking_key, payload in frames:
    if opcode == 0x2:
        try:
            data = json.loads(payload.decode())
            if data['sid'] == 'mx-8841':
                idx_val = int(data['idx'])
                enc_b64 = data['enc']
                
                # Menampilkan dump Base64 sesuai urutan frame yang ditangkap
                print(f"    [idx {idx_val:02d}/11] Base64: {enc_b64}")
                
                mx_8841[idx_val] = base64.b64decode(enc_b64)
        except Exception:
            pass
print("-" * 45)

# Known-plaintext attack untuk temukan XOR key
ct = b''.join(mx_8841[i] for i in sorted(mx_8841.keys()))
known = b'RAMADHANCTF{'

# XOR ciphertext dengan prefix flag yang kita tahu
key_raw = bytes(ct[i] ^ known[i] for i in range(len(known)))

print("\n[*] Step 5: Known-Plaintext Attack (KPA)")
print(f"    Tebakan Flag    : {known}")
print(f"    Hasil KPA (Hex) : {key_raw.hex()}")

# Mengambil 8 byte pertama karena polanya berulang (d3 4d b3 3f 5a 1c 0d e7)
key = key_raw[:8]
print(f"    Kunci Asli      : {key.hex()} (Panjang: {len(key)} bytes)")

# Dekripsi menggunakan kunci 8-byte
plaintext = bytes(ct[i] ^ key[i % 8] for i in range(len(ct)))

print("\n[+] MUNCUL FLAG ASLI:")
print("=" * 90)
print(plaintext.decode(errors='ignore'))
print("=" * 90)

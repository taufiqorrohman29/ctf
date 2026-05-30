#!/usr/bin/env python3
"""
Solver for 'Last Sahur Beacon' CTF challenge.
Parses WebSocket frames from raw TCP stream, extracts XOR key from
ping frame masking keys, and decrypts the exfiltrated data.
"""
import json
import base64
import subprocess
from itertools import cycle

PCAP = "last_sahur_traffic.pcap"

# Step 1: Extract the raw TCP stream
print("[*] Extracting raw TCP stream 40...")
result = subprocess.run(
    ["tshark", "-r", PCAP, "-qz", "follow,tcp,raw,40"],
    stdout=subprocess.PIPE, text=True, stderr=subprocess.DEVNULL
)

# Parse the follow output into client/server segments
lines = result.stdout.strip().split('\n')
raw_segments = []  # (direction, hex_data)  direction: 'c' = client, 's' = server

for line in lines:
    line = line.strip()
    if not line or line.startswith('=') or line.startswith('Follow') or line.startswith('Filter') or line.startswith('Node'):
        continue
    # Server lines are indented (start with spaces/tabs)
    if line[0] in ' \t':
        raw_segments.append(('s', line.strip()))
    else:
        raw_segments.append(('c', line.strip()))

print(f"[*] Found {len(raw_segments)} segments")

# Step 2: Parse WebSocket frames from each segment
# Skip first 2 segments (HTTP handshake)
ws_frames = []

def parse_ws_frame(data, direction):
    """Parse a single WebSocket frame from bytes, return (opcode, payload, mask_key, consumed)"""
    if len(data) < 2:
        return None
    
    fin = (data[0] >> 7) & 1
    opcode = data[0] & 0x0f
    masked = (data[1] >> 7) & 1
    length = data[1] & 0x7f
    
    offset = 2
    if length == 126:
        length = int.from_bytes(data[2:4], 'big')
        offset = 4
    elif length == 127:
        length = int.from_bytes(data[2:10], 'big')
        offset = 10
    
    mask_key = None
    if masked:
        mask_key = data[offset:offset+4]
        offset += 4
    
    payload_raw = data[offset:offset+length]
    
    if masked and mask_key:
        payload = bytes([payload_raw[i] ^ mask_key[i % 4] for i in range(len(payload_raw))])
    else:
        payload = payload_raw
    
    return (opcode, payload, mask_key, offset + length)

# Parse all WS segments
for direction, hex_data in raw_segments[2:]:  # Skip HTTP handshake
    try:
        data = bytes.fromhex(hex_data)
    except:
        continue
    
    pos = 0
    while pos < len(data):
        result = parse_ws_frame(data[pos:], direction)
        if result is None:
            break
        opcode, payload, mask_key, consumed = result
        ws_frames.append({
            'direction': direction,
            'opcode': opcode,
            'payload': payload,
            'mask_key': mask_key,
        })
        pos += consumed

# Step 3: Analyze the frames
print(f"\n[*] Total WebSocket frames: {len(ws_frames)}")

# Categorize
text_frames = [f for f in ws_frames if f['opcode'] == 1]
binary_frames = [f for f in ws_frames if f['opcode'] == 2]
ping_frames = [f for f in ws_frames if f['opcode'] == 9]
pong_frames = [f for f in ws_frames if f['opcode'] == 10]

print(f"    Text frames (opcode 1):   {len(text_frames)}")
print(f"    Binary frames (opcode 2): {len(binary_frames)}")
print(f"    Ping frames (opcode 9):   {len(ping_frames)}")
print(f"    Pong frames (opcode 10):  {len(pong_frames)}")

# Step 4: Show text frames (JSON control messages)
print("\n[*] Text frames (JSON messages):")
for f in text_frames:
    try:
        msg = f['payload'].decode('utf-8')
        d = f['direction']
        print(f"    [{d}] {msg}")
    except:
        print(f"    [{f['direction']}] {f['payload'].hex()}")

# Step 5: Extract masking keys from ping frames (kb:00 - kb:15)
print("\n[*] Ping frames (masking keys):")
kb_keys = {}
for f in ping_frames:
    payload_str = f['payload'].decode('utf-8', errors='ignore')
    mask_hex = f['mask_key'].hex() if f['mask_key'] else 'none'
    print(f"    payload={payload_str}, mask_key={mask_hex}")
    
    if payload_str.startswith('kb:') and payload_str != 'kb:sync':
        idx = int(payload_str.split(':')[1])
        kb_keys[idx] = f['mask_key']

# Build master key from kb:00 to kb:15
print(f"\n[*] Collected {len(kb_keys)} key blocks")
master_key = b''
for i in range(16):
    if i in kb_keys:
        master_key += kb_keys[i]
    else:
        print(f"    WARNING: Missing kb:{i:02d}")

print(f"[*] Master key ({len(master_key)} bytes): {master_key.hex()}")

# Step 6: Parse binary frames (encrypted data chunks)
print(f"\n[*] Binary frames ({len(binary_frames)} total):")
streams = {}
for f in binary_frames:
    try:
        json_str = f['payload'].decode('utf-8')
        data = json.loads(json_str)
        sid = data['sid']
        if sid not in streams:
            streams[sid] = {}
        streams[sid][data['idx']] = data
        # Don't print each one, just collect
    except Exception as e:
        print(f"    Error parsing: {e}, raw={f['payload'][:50].hex()}")

for sid, chunks in streams.items():
    print(f"    Stream {sid}: {len(chunks)} chunks (expected {list(chunks.values())[0]['tot']})")

# Step 7: Decrypt each stream
print("\n" + "="*60)
print("[*] DECRYPTING STREAMS")
print("="*60)

for sid, chunks in streams.items():
    tot = list(chunks.values())[0]['tot']
    print(f"\n[*] Stream: {sid} (total chunks: {tot})")
    
    # Sort by index and concatenate
    ordered = [chunks[i] for i in sorted(chunks.keys())]
    encrypted = b''.join([base64.b64decode(c['enc']) for c in ordered])
    print(f"    Encrypted data: {len(encrypted)} bytes")
    print(f"    Hex: {encrypted.hex()}")
    
    # Method 1: XOR with master key (from masking keys)
    decrypted_mk = bytes([b ^ k for b, k in zip(encrypted, cycle(master_key))])
    print(f"\n    [Method 1] XOR with master key ({len(master_key)} bytes):")
    print(f"    Hex: {decrypted_mk.hex()}")
    try:
        text = decrypted_mk.decode('utf-8', errors='replace')
        print(f"    Text: {text}")
    except:
        pass
    
    # Method 2: XOR with "Sah3urBeaconKey!"
    key2 = b"Sah3urBeaconKey!"
    decrypted_sk = bytes([b ^ k for b, k in zip(encrypted, cycle(key2))])
    print(f"\n    [Method 2] XOR with 'Sah3urBeaconKey!':")
    print(f"    Hex: {decrypted_sk.hex()}")
    try:
        text = decrypted_sk.decode('utf-8', errors='replace')
        print(f"    Text: {text}")
    except:
        pass

    # Save both results
    with open(f"dec_{sid}_masterkey.bin", "wb") as f:
        f.write(decrypted_mk)
    with open(f"dec_{sid}_sahurkey.bin", "wb") as f:
        f.write(decrypted_sk)

# Step 8: Also check if the WebSocket-Key itself is significant
ws_key_b64 = "U2FoM3VyQmVhY29uS2V5IQ=="
ws_key = base64.b64decode(ws_key_b64)
print(f"\n[*] Sec-WebSocket-Key decoded: {ws_key.decode()}")

# Step 9: Check if there's data hidden in the timing of ping frames
print("\n[*] Checking timing-based steganography in ping frames...")
# The timing differences between consecutive kb frames might encode data
# From the PCAP: frame times for kb:00 to kb:15
frame_times = [
    16.017410, 16.078410, 16.146410, 16.277410, 16.394410,
    16.455410, 16.516410, 16.661410, 16.736410, 16.846410,
    16.893410, 17.017410, 17.057410, 17.188410, 17.326410,
    17.415410
]

deltas = []
for i in range(1, len(frame_times)):
    delta = round((frame_times[i] - frame_times[i-1]) * 1000)  # ms
    deltas.append(delta)

print(f"    Inter-frame deltas (ms): {deltas}")

# Check if deltas encode characters or bits
# Try interpreting as ASCII offset
print(f"    As ASCII chars (delta values): {''.join(chr(d) if 32 <= d <= 126 else '?' for d in deltas)}")

# Check if they're multiples of some base
# Common: 61ms intervals (binary 0), 131ms (binary 1) etc
# Let's look at unique values
print(f"    Unique deltas: {sorted(set(deltas))}")

# Check binary encoding with threshold
threshold = 100  # ms
bits = ''.join(['1' if d >= threshold else '0' for d in deltas])
print(f"    Binary (threshold={threshold}ms): {bits}")
# Convert bits to bytes
if len(bits) % 8 != 0:
    bits_padded = bits.ljust((len(bits) + 7) // 8 * 8, '0')
else:
    bits_padded = bits
bytes_from_bits = bytes([int(bits_padded[i:i+8], 2) for i in range(0, len(bits_padded), 8)])
print(f"    As bytes: {bytes_from_bits.hex()} -> {bytes_from_bits.decode(errors='replace')}")

print("\n[*] Done!")

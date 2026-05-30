#!/usr/bin/env python3
"""
Complete solver for 'Last Sahur Beacon' CTF challenge.
Extracts ALL data from the PCAP using tshark, analyzes it, and decrypts.
"""
import json
import base64
import subprocess
import struct
from itertools import cycle

PCAP = "last_sahur_traffic.pcap"

###############################################################################
# STEP 1: Extract ALL HTTP JSON responses (the 70 JSON frames!)
###############################################################################
print("=" * 70)
print("[STEP 1] Extracting HTTP JSON data from PCAP")
print("=" * 70)

result = subprocess.run(
    ["tshark", "-r", PCAP, "-Y", "http.response", "-T", "fields",
     "-e", "frame.number", "-e", "http.request.uri", "-e", "http.content_type",
     "-e", "http.file_data"],
    stdout=subprocess.PIPE, text=True, stderr=subprocess.DEVNULL
)
print(f"HTTP responses found: {len(result.stdout.strip().split(chr(10)))}")

# Also try extracting HTTP request URIs 
result_req = subprocess.run(
    ["tshark", "-r", PCAP, "-Y", "http.request", "-T", "fields",
     "-e", "frame.number", "-e", "http.request.uri", "-e", "http.host"],
    stdout=subprocess.PIPE, text=True, stderr=subprocess.DEVNULL
)
print("\n[*] HTTP Requests:")
for line in result_req.stdout.strip().split('\n')[:20]:
    if line.strip():
        print(f"    {line.strip()}")

# Get HTTP response bodies
result_body = subprocess.run(
    ["tshark", "-r", PCAP, "-Y", "http.response && http.content_type contains json",
     "-T", "fields", "-e", "frame.number", "-e", "http.file_data"],
    stdout=subprocess.PIPE, text=True, stderr=subprocess.DEVNULL
)
print(f"\n[*] HTTP JSON response bodies: {len([l for l in result_body.stdout.strip().split(chr(10)) if l.strip()])}")
for line in result_body.stdout.strip().split('\n')[:5]:
    if line.strip():
        parts = line.strip().split('\t')
        if len(parts) >= 2:
            try:
                body = bytes.fromhex(parts[1].replace(':', '')).decode('utf-8', errors='replace')
                print(f"    Frame {parts[0]}: {body[:200]}")
            except:
                print(f"    Frame {parts[0]}: {parts[1][:100]}")

###############################################################################
# STEP 2: Extract WebSocket frames using raw TCP stream approach
###############################################################################
print("\n" + "=" * 70)
print("[STEP 2] Extracting WebSocket frames from TCP stream")
print("=" * 70)

result = subprocess.run(
    ["tshark", "-r", PCAP, "-qz", "follow,tcp,raw,40"],
    stdout=subprocess.PIPE, text=True, stderr=subprocess.DEVNULL
)

lines = result.stdout.strip().split('\n')
raw_segments = []

for line in lines:
    line_stripped = line.strip()
    if not line_stripped or line_stripped.startswith('=') or line_stripped.startswith('Follow') or line_stripped.startswith('Filter') or line_stripped.startswith('Node'):
        continue
    # Check original line for indentation (server = indented)
    if line[0] in ' \t':
        raw_segments.append(('server', line_stripped))
    else:
        raw_segments.append(('client', line_stripped))

print(f"[*] Raw TCP segments: {len(raw_segments)}")

# Show first segment to see HTTP handshake
for i, (d, h) in enumerate(raw_segments[:4]):
    try:
        txt = bytes.fromhex(h).decode('utf-8', errors='replace')
        print(f"    Segment {i} [{d}]: {txt[:200]}")
    except:
        print(f"    Segment {i} [{d}]: {h[:100]}...")

###############################################################################
# STEP 3: Parse WebSocket frames
###############################################################################
print("\n" + "=" * 70)
print("[STEP 3] Parsing WebSocket frames")
print("=" * 70)

def parse_ws_frame(data, direction):
    if len(data) < 2:
        return None
    fin = (data[0] >> 7) & 1
    rsv1 = (data[0] >> 6) & 1
    rsv2 = (data[0] >> 5) & 1
    rsv3 = (data[0] >> 4) & 1
    opcode = data[0] & 0x0f
    masked = (data[1] >> 7) & 1
    length = data[1] & 0x7f
    offset = 2
    if length == 126:
        if len(data) < 4: return None
        length = int.from_bytes(data[2:4], 'big')
        offset = 4
    elif length == 127:
        if len(data) < 10: return None
        length = int.from_bytes(data[2:10], 'big')
        offset = 10
    mask_key = None
    if masked:
        if len(data) < offset + 4: return None
        mask_key = data[offset:offset+4]
        offset += 4
    if len(data) < offset + length:
        return None
    payload_raw = data[offset:offset+length]
    if masked and mask_key:
        payload = bytes([payload_raw[i] ^ mask_key[i % 4] for i in range(len(payload_raw))])
    else:
        payload = payload_raw
    return {
        'fin': fin, 'rsv': (rsv1, rsv2, rsv3), 'opcode': opcode,
        'masked': masked, 'mask_key': mask_key,
        'payload': payload, 'payload_raw': payload_raw,
        'direction': direction, 'consumed': offset + length
    }

ws_frames = []
for direction, hex_data in raw_segments[2:]:  # Skip HTTP handshake
    try:
        data = bytes.fromhex(hex_data)
    except:
        continue
    pos = 0
    while pos < len(data):
        frame = parse_ws_frame(data[pos:], direction)
        if frame is None:
            break
        ws_frames.append(frame)
        pos += frame['consumed']

# Categorize
opcode_names = {1: 'Text', 2: 'Binary', 8: 'Close', 9: 'Ping', 10: 'Pong'}
print(f"[*] Total WebSocket frames: {len(ws_frames)}")
for op in sorted(set(f['opcode'] for f in ws_frames)):
    frames_of_type = [f for f in ws_frames if f['opcode'] == op]
    dirs = {d: len([f for f in frames_of_type if f['direction'] == d]) for d in ['client', 'server']}
    print(f"    Opcode {op} ({opcode_names.get(op, '?')}): {len(frames_of_type)} total (client={dirs['client']}, server={dirs['server']})")

###############################################################################
# STEP 4: Show ALL frames with direction
###############################################################################
print("\n" + "=" * 70)
print("[STEP 4] All WebSocket frames (direction + content)")
print("=" * 70)

for i, f in enumerate(ws_frames):
    d = f['direction']
    op = f['opcode']
    op_name = opcode_names.get(op, f'op{op}')
    mask_hex = f['mask_key'].hex() if f['mask_key'] else 'none'
    rsv = f['rsv']
    
    if op in [1, 9, 10]:  # Text/Ping/Pong
        try:
            txt = f['payload'].decode('utf-8', errors='replace')
        except:
            txt = f['payload'].hex()
        print(f"  [{i:2d}] [{d:6s}] {op_name:6s} mask={mask_hex} rsv={rsv} payload={txt}")
    elif op == 2:  # Binary
        try:
            txt = f['payload'].decode('utf-8', errors='replace')
            print(f"  [{i:2d}] [{d:6s}] {op_name:6s} mask={mask_hex} rsv={rsv} payload={txt}")
        except:
            print(f"  [{i:2d}] [{d:6s}] {op_name:6s} mask={mask_hex} rsv={rsv} hex={f['payload'].hex()[:60]}")
    else:
        print(f"  [{i:2d}] [{d:6s}] op={op} mask={mask_hex} rsv={rsv} hex={f['payload'].hex()[:60]}")

###############################################################################
# STEP 5: Extract encrypted streams and ping masking keys
###############################################################################
print("\n" + "=" * 70)
print("[STEP 5] Extracting encrypted data + Ping masking keys")
print("=" * 70)

streams = {}
kb_keys = {}

for f in ws_frames:
    if f['opcode'] == 2:  # Binary
        try:
            j = json.loads(f['payload'].decode('utf-8'))
            sid = j['sid']
            if sid not in streams:
                streams[sid] = {}
            streams[sid][j['idx']] = j
        except:
            pass
    elif f['opcode'] == 9:  # Ping
        try:
            p = f['payload'].decode('utf-8', errors='ignore')
            if p.startswith('kb:') and p != 'kb:sync':
                idx = int(p.split(':')[1])
                kb_keys[idx] = f['mask_key']
        except:
            pass

for sid, chunks in streams.items():
    tot = list(chunks.values())[0].get('tot', '?')
    indices = sorted(chunks.keys())
    print(f"  Stream {sid}: {len(chunks)} chunks (tot={tot}), indices={indices}")

print(f"\n  Ping masking keys: {len(kb_keys)}")
master_key = b''
for i in range(max(kb_keys.keys()) + 1):
    if i in kb_keys:
        master_key += kb_keys[i]
        print(f"    kb:{i:02d} -> {kb_keys[i].hex()}")
    else:
        print(f"    kb:{i:02d} -> MISSING!")

print(f"\n  Master key ({len(master_key)} bytes): {master_key.hex()}")

###############################################################################
# STEP 6: Assemble encrypted payloads
###############################################################################
print("\n" + "=" * 70)
print("[STEP 6] Assembling encrypted payloads")
print("=" * 70)

for sid, chunks in streams.items():
    ordered = [chunks[i] for i in sorted(chunks.keys())]
    encrypted = b''.join([base64.b64decode(c['enc']) for c in ordered])
    print(f"\n  Stream {sid}:")
    print(f"    Total bytes: {len(encrypted)}")
    print(f"    Hex: {encrypted.hex()}")
    
    # Show each chunk
    for c in ordered:
        dec = base64.b64decode(c['enc'])
        print(f"    idx={c['idx']:2d} enc={c['enc']:20s} -> hex={dec.hex()} ({len(dec)} bytes)")

###############################################################################
# STEP 7: Try ALL decryption approaches
###############################################################################
print("\n" + "=" * 70)
print("[STEP 7] Decryption attempts")
print("=" * 70)

# Get mx-8841 encrypted data
chunks_8841 = streams.get('mx-8841', {})
ordered_8841 = [chunks_8841[i] for i in sorted(chunks_8841.keys())]
data_8841 = b''.join([base64.b64decode(c['enc']) for c in ordered_8841])

iv = data_8841[0:16]
c_0 = data_8841[16:32]

print(f"\n  mx-8841: {len(data_8841)} bytes")
print(f"  IV  (data[0:16]):  {iv.hex()}")
print(f"  C_0 (data[16:32]): {c_0.hex()}")

# Derive key via KPA: K = RAMADHANCTF{ ^ C_0 ^ IV
known_pt = b'RAMADHANCTF{'
key_prefix = bytearray()
for i in range(12):
    key_prefix.append(known_pt[i] ^ c_0[i] ^ iv[i])
print(f"\n  KPA derived key prefix (12 bytes): {bytes(key_prefix)} ({key_prefix.hex()})")

# Method A: Custom CBC with C_{n-1} feedback (standard CBC)
print("\n--- Method A: Standard CBC (C_{n-1} feedback) ---")
for suffix in [b'Key!', b'_dar', b'_key', b'DvYv']:
    k = bytes(key_prefix) + suffix
    p = bytearray()
    for i in range(16, len(data_8841)):
        p.append(data_8841[i] ^ k[(i-16)%16] ^ data_8841[i-16])
    printable = sum(1 for b in p if 32 <= b <= 126)
    print(f"  Key='{k.decode(errors='replace')}': printable={printable}/{len(p)} -> {p[:40]}")

# Method B: Custom CBC with C_0 feedback (flawed CBC)
print("\n--- Method B: Flawed CBC (C_0 feedback, block 0 uses IV) ---")
for suffix in [b'Key!', b'_dar', b'_key', b'DvYv']:
    k = bytes(key_prefix) + suffix
    p = bytearray()
    # Block 0: uses IV
    for i in range(16):
        p.append(data_8841[16+i] ^ k[i] ^ iv[i])
    # Blocks 1+: always use C_0
    for i in range(32, len(data_8841)):
        p.append(data_8841[i] ^ k[(i-32)%16] ^ c_0[(i-32)%16])
    printable = sum(1 for b in p if 32 <= b <= 126)
    print(f"  Key='{k.decode(errors='replace')}': printable={printable}/{len(p)} -> {p}")

# Method C: Simple XOR stream cipher (repeating key)
print("\n--- Method C: Simple repeating XOR ---")
for key_name, k in [("Sah3urBeaconKey!", b"Sah3urBeaconKey!"), 
                      ("master_key[:16]", master_key[:16]),
                      ("asked_beacon_dar", bytes(key_prefix) + b'_dar')]:
    p = bytes([data_8841[i] ^ k[i % len(k)] for i in range(len(data_8841))])
    printable = sum(1 for b in p if 32 <= b <= 126)
    print(f"  Key='{key_name}': printable={printable}/{len(data_8841)} -> {p[:40]}")

# Method D: Flawed CBC with C_0 feedback + IV as C_0 (maybe they XOR everything with IV?)
print("\n--- Method D: All blocks use IV as feedback ---")
for suffix in [b'Key!', b'_dar', b'_key']:
    k = bytes(key_prefix) + suffix
    p = bytearray()
    for i in range(16, len(data_8841)):
        p.append(data_8841[i] ^ k[(i-16)%16] ^ iv[(i-16)%16])
    printable = sum(1 for b in p if 32 <= b <= 126)
    print(f"  Key='{k.decode(errors='replace')}': printable={printable}/{len(p)} -> {p[:40]}")

# Method E: Try using Sah3urBeaconKey! directly with CBC modes
print("\n--- Method E: Sah3urBeaconKey! with CBC modes ---")
k = b'Sah3urBeaconKey!'
# Standard CBC
p = bytearray()
for i in range(16, len(data_8841)):
    p.append(data_8841[i] ^ k[(i-16)%16] ^ data_8841[i-16])
printable = sum(1 for b in p if 32 <= b <= 126)
print(f"  Standard CBC: printable={printable}/{len(p)} -> {p[:60]}")

# Flawed CBC
p = bytearray()
for i in range(16):
    p.append(data_8841[16+i] ^ k[i] ^ iv[i])
for i in range(32, len(data_8841)):
    p.append(data_8841[i] ^ k[(i-32)%16] ^ c_0[(i-32)%16])
printable = sum(1 for b in p if 32 <= b <= 126)
print(f"  Flawed CBC (C_0 feedback): printable={printable}/{len(p)} -> {p[:60]}")

###############################################################################
# STEP 8: Check HTTP responses for hidden mx-7712 data
###############################################################################
print("\n" + "=" * 70)
print("[STEP 8] Checking HTTP JSON responses for hidden data")
print("=" * 70)

result_json = subprocess.run(
    ["tshark", "-r", PCAP, "-Y", "json", "-T", "fields",
     "-e", "frame.number", "-e", "json.value.string"],
    stdout=subprocess.PIPE, text=True, stderr=subprocess.DEVNULL
)

# Look for anything with mx-7712, enc, sid, etc.
for line in result_json.stdout.strip().split('\n'):
    parts = line.strip().split('\t')
    if len(parts) >= 2:
        values = parts[1]
        if any(kw in values.lower() for kw in ['mx-', 'enc', 'sid', 'beacon', 'key', 'flag', 'ramadhan']):
            print(f"    Frame {parts[0]}: {values[:200]}")

# Also dump sample of HTTP JSON bodies
result_http = subprocess.run(
    ["tshark", "-r", PCAP, "-Y", "http.response.code == 200", "-T", "fields",
     "-e", "frame.number", "-e", "text"],
    stdout=subprocess.PIPE, text=True, stderr=subprocess.DEVNULL
)
print(f"\n  HTTP 200 responses: {len([l for l in result_http.stdout.strip().split(chr(10)) if l.strip()])}")

###############################################################################
# STEP 9: Check UDP traffic 
###############################################################################
print("\n" + "=" * 70)
print("[STEP 9] Checking UDP traffic for hidden data")
print("=" * 70)

result_udp = subprocess.run(
    ["tshark", "-r", PCAP, "-Y", "udp", "-T", "fields",
     "-e", "frame.number", "-e", "udp.srcport", "-e", "udp.dstport", 
     "-e", "udp.length"],
    stdout=subprocess.PIPE, text=True, stderr=subprocess.DEVNULL
)

udp_lines = [l for l in result_udp.stdout.strip().split('\n') if l.strip()]
print(f"  Total UDP packets: {len(udp_lines)}")

# Count by port
port_counts = {}
for l in udp_lines:
    parts = l.strip().split('\t')
    if len(parts) >= 3:
        ports = f"{parts[1]}->{parts[2]}"
        port_counts[ports] = port_counts.get(ports, 0) + 1

for ports, count in sorted(port_counts.items(), key=lambda x: -x[1])[:10]:
    print(f"    {ports}: {count} packets")

print("\n[*] SOLVER COMPLETE")

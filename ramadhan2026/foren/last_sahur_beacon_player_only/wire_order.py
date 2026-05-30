import base64, json, subprocess

PCAP = "last_sahur_traffic.pcap"
result = subprocess.run(
    ["tshark", "-r", PCAP, "-qz", "follow,tcp,raw,40"],
    stdout=subprocess.PIPE, text=True, stderr=subprocess.DEVNULL
)
lines = result.stdout.strip().split('\n')
raw_segments = []
for line in lines:
    ls = line.strip()
    if not ls or ls.startswith('=') or ls.startswith('Follow') or ls.startswith('Filter') or ls.startswith('Node'):
        continue
    if line[0] in ' \t':
        raw_segments.append(('server', ls))
    else:
        raw_segments.append(('client', ls))

def parse_ws_frame(data, direction):
    if len(data) < 2: return None
    opcode = data[0] & 0x0f
    masked = (data[1] >> 7) & 1
    length = data[1] & 0x7f
    offset = 2
    if length == 126: length = int.from_bytes(data[2:4], 'big'); offset = 4
    elif length == 127: length = int.from_bytes(data[2:10], 'big'); offset = 10
    mask_key = None
    if masked: mask_key = data[offset:offset+4]; offset += 4
    if len(data) < offset + length: return None
    payload_raw = data[offset:offset+length]
    payload = bytes([payload_raw[i] ^ mask_key[i % 4] for i in range(len(payload_raw))]) if masked and mask_key else payload_raw
    return {'opcode': opcode, 'mask_key': mask_key, 'payload': payload, 'payload_raw': payload_raw, 'direction': direction, 'consumed': offset + length}

ws_frames = []
for direction, hex_data in raw_segments[2:]:
    try: data = bytes.fromhex(hex_data)
    except: continue
    pos = 0
    while pos < len(data):
        frame = parse_ws_frame(data[pos:], direction)
        if frame is None: break
        ws_frames.append(frame)
        pos += frame['consumed']

# Get ALL binary frame enc data in WIRE ORDER for mx-8841
wire_order_8841 = []
wire_order_7712 = []
for f in ws_frames:
    if f['opcode'] == 2:
        j = json.loads(f['payload'].decode('utf-8'))
        enc = base64.b64decode(j['enc'])
        if j['sid'] == 'mx-8841':
            wire_order_8841.append((j['idx'], enc))
        elif j['sid'] == 'mx-7712':
            wire_order_7712.append((j['idx'], enc))

print("mx-8841 wire order:")
for idx, enc in wire_order_8841:
    print(f"  idx={idx:2d} enc={enc.hex()}")

print("\nmx-7712 wire order:")
for idx, enc in wire_order_7712:
    print(f"  idx={idx:2d} enc={enc.hex()}")

# Assemble in wire order
data_wire = b''.join([enc for _, enc in wire_order_8841])
data_idx = b''.join([enc for _, enc in sorted(wire_order_8841, key=lambda x: x[0])])

print(f"\nWire order assembly: {data_wire.hex()}")
print(f"Idx order assembly:  {data_idx.hex()}")
print(f"Same? {data_wire == data_idx}")

# If different, try decryption on wire order
if data_wire != data_idx:
    key = b'asked_beacon_dar'
    iv = data_wire[0:16]
    c_0 = data_wire[16:32]
    
    # KPA
    kpa = bytearray()
    for i in range(12):
        kpa.append(b'RAMADHANCTF{'[i] ^ data_wire[16+i] ^ iv[i])
    print(f"KPA key (wire order): {bytes(kpa)}")
    
    # Flawed CBC
    p = bytearray()
    for i in range(16):
        p.append(data_wire[16+i] ^ key[i] ^ iv[i])
    for i in range(32, len(data_wire)):
        p.append(data_wire[i] ^ key[(i-32)%16] ^ c_0[(i-32)%16])
    print(f"Flawed CBC (wire order): {bytes(p)}")

# Also try: all chunks (mx-8841 + mx-7712) interleaved in wire order
print("\n\nAll chunks in wire order (interleaved):")
all_wire = []
for f in ws_frames:
    if f['opcode'] == 2:
        j = json.loads(f['payload'].decode('utf-8'))
        all_wire.append((j['sid'], j['idx'], base64.b64decode(j['enc'])))

for sid, idx, enc in all_wire:
    print(f"  {sid} idx={idx:2d} enc={enc.hex()}")

# Interleaved assembly
data_interleaved = b''.join([enc for _, _, enc in all_wire])
print(f"\nInterleaved hex: {data_interleaved.hex()}")
print(f"Length: {len(data_interleaved)}")

# KPA on interleaved
kpa2 = bytearray()
for i in range(12):
    kpa2.append(b'RAMADHANCTF{'[i] ^ data_interleaved[16+i] ^ data_interleaved[i])
print(f"KPA key (interleaved): {bytes(kpa2)}")


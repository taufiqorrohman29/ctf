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

# Focus on SERVER frames
print("ALL SERVER FRAMES (detailed):")
for i, f in enumerate(ws_frames):
    if f['direction'] == 'server':
        print(f"  [{i}] opcode={f['opcode']} payload_raw={f['payload_raw'].hex()} decoded={f['payload']}")

# What about timing-based data?
# Let me extract frame timestamps from tshark
print("\n\nFrame timestamps for the WebSocket stream:")
result2 = subprocess.run(
    ["tshark", "-r", PCAP, "-Y", "tcp.stream eq 40 && websocket", 
     "-T", "fields", "-e", "frame.number", "-e", "frame.time_relative",
     "-e", "websocket.opcode", "-e", "ip.src"],
    stdout=subprocess.PIPE, text=True, stderr=subprocess.DEVNULL
)
for line in result2.stdout.strip().split('\n'):
    if line.strip():
        print(f"  {line.strip()}")

# Also check: HTTP handshake details
print("\n\nHTTP Handshake:")
http_seg = raw_segments[0]
try:
    http_txt = bytes.fromhex(http_seg[1]).decode('utf-8', errors='replace')
    print(http_txt)
except:
    pass

http_seg = raw_segments[1]
try:
    http_txt = bytes.fromhex(http_seg[1]).decode('utf-8', errors='replace')
    print(http_txt)
except:
    pass


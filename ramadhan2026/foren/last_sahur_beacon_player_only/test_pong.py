import subprocess
import json

PCAP = "last_sahur_traffic.pcap"
result = subprocess.run(
    ["tshark", "-r", PCAP, "-qz", "follow,tcp,raw,40"],
    stdout=subprocess.PIPE, text=True, stderr=subprocess.DEVNULL
)

lines = result.stdout.strip().split('\n')
raw_segments = []

for line in lines:
    line = line.strip()
    if not line or line.startswith('=') or line.startswith('Follow') or line.startswith('Filter') or line.startswith('Node'):
        continue
    if line[0] in ' \t':
        raw_segments.append(('s', line.strip()))
    else:
        raw_segments.append(('c', line.strip()))

def parse_ws_frame(data, direction):
    if len(data) < 2: return None
    opcode = data[0] & 0x0f
    masked = (data[1] >> 7) & 1
    length = data[1] & 0x7f
    offset = 2
    if length == 126: offset = 4
    elif length == 127: offset = 10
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

for direction, hex_data in raw_segments[2:]:
    try: data = bytes.fromhex(hex_data)
    except: continue
    pos = 0
    while pos < len(data):
        res = parse_ws_frame(data[pos:], direction)
        if res is None: break
        opcode, payload, mask_key, consumed = res
        if opcode == 1:
            print(f"[{direction}] TEXT: {payload}")
        pos += consumed

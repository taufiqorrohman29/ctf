import subprocess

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
    fin = (data[0] >> 7) & 1
    rsv1 = (data[0] >> 6) & 1
    rsv2 = (data[0] >> 5) & 1
    rsv3 = (data[0] >> 4) & 1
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
    
    return (opcode, rsv1, rsv2, rsv3, offset + length)

rsv_bits = []
for direction, hex_data in raw_segments[2:]:
    try: data = bytes.fromhex(hex_data)
    except: continue
    
    pos = 0
    while pos < len(data):
        res = parse_ws_frame(data[pos:], direction)
        if res is None: break
        opcode, rsv1, rsv2, rsv3, consumed = res
        if rsv1 or rsv2 or rsv3:
            print(f"FOUND NON-ZERO RSV! Frame opcode {opcode}: RSV1={rsv1} RSV2={rsv2} RSV3={rsv3}")
        rsv_bits.append((rsv1, rsv2, rsv3))
        pos += consumed

print(f"Checked {len(rsv_bits)} frames for RSV bits.")

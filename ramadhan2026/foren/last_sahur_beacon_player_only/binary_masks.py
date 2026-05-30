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
    return {'opcode': opcode, 'mask_key': mask_key, 'payload': payload, 'direction': direction, 'consumed': offset + length}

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

# Get mx-8841 binary frames in idx order with their masking keys
mx8841_frames = []
for f in ws_frames:
    if f['opcode'] == 2:
        j = json.loads(f['payload'].decode('utf-8'))
        if j['sid'] == 'mx-8841':
            mx8841_frames.append((j['idx'], base64.b64decode(j['enc']), f['mask_key']))

mx8841_frames.sort(key=lambda x: x[0])

# Each enc chunk is 8 bytes, each mask is 4 bytes
# For each chunk, the mask key XORs with the enc data
# But what if the correct key for each chunk IS the binary frame's mask key?
print("=== Each mx-8841 chunk XOR'd with its OWN binary frame mask ===")
result = bytearray()
for idx, enc, mask in mx8841_frames:
    dec = bytes([enc[i] ^ mask[i % 4] for i in range(len(enc))])
    result.extend(dec)
    print(f"  idx={idx:2d} mask={mask.hex()} enc={enc.hex()} dec={dec.hex()} = {dec}")
print(f"\nFull: {bytes(result)}")

# What if the mask key of the mx-8841 binary frame XORed with Sah3urBeaconKey!
# is the actual key for each chunk?
print("\n=== Each chunk: enc XOR (mask XOR Sah3ur[0:4]) ===")
sah = b'Sah3urBeaconKey!'
result2 = bytearray()
for idx, enc, mask in mx8841_frames:
    combined_mask = bytes([mask[i] ^ sah[i] for i in range(4)])
    dec = bytes([enc[i] ^ combined_mask[i % 4] for i in range(len(enc))])
    result2.extend(dec)
print(f"Full: {bytes(result2)}")

# What if we XOR the concatenated enc with the CONCATENATED binary frame masks (in idx order)?
print("\n=== Enc XOR with concatenated binary masks (idx order) ===")
enc_concat = b''.join([enc for _, enc, _ in mx8841_frames])
mask_concat = b''.join([mask for _, _, mask in mx8841_frames])
p = bytes([enc_concat[i] ^ mask_concat[i % len(mask_concat)] for i in range(len(enc_concat))])
print(f"mask_concat ({len(mask_concat)} bytes): {mask_concat.hex()}")
print(f"Result: {p}")

# What if the REAL encrypted data is NOT the base64-decoded "enc" value,
# but rather the RAW BINARY PAYLOAD of the WebSocket frame?
# i.e., what if the JSON structure itself is the cover, and raw bytes are the payload?
print("\n=== Using raw WebSocket binary payload bytes directly ===")
raw_payloads = []
for f in ws_frames:
    if f['opcode'] == 2:
        j = json.loads(f['payload'].decode('utf-8'))
        if j['sid'] == 'mx-8841':
            raw_payloads.append((j['idx'], f['payload']))  # unmasked JSON bytes

raw_payloads.sort(key=lambda x: x[0])
# The entire unmasked payload is JSON text. Not useful.

# WHAT IF THE ACTUAL DATA IS IN THE RAW MASKED PAYLOAD?
# Before WebSocket unmasking!
# The raw bytes on the wire = JSON XOR mask_key
# What if those raw bytes ARE the ciphertext?


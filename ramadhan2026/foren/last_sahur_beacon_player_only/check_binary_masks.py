import json
import base64
import subprocess

PCAP = "last_sahur_traffic.pcap"

# Re-extract the WebSocket frames from TCP stream 40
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
    if line[0] in ' \t':
        raw_segments.append(('server', line_stripped))
    else:
        raw_segments.append(('client', line_stripped))

def parse_ws_frame(data, direction):
    if len(data) < 2: return None
    opcode = data[0] & 0x0f
    masked = (data[1] >> 7) & 1
    length = data[1] & 0x7f
    offset = 2
    if length == 126:
        length = int.from_bytes(data[2:4], 'big'); offset = 4
    elif length == 127:
        length = int.from_bytes(data[2:10], 'big'); offset = 10
    mask_key = None
    if masked:
        mask_key = data[offset:offset+4]; offset += 4
    if len(data) < offset + length: return None
    payload_raw = data[offset:offset+length]
    if masked and mask_key:
        payload = bytes([payload_raw[i] ^ mask_key[i % 4] for i in range(len(payload_raw))])
    else:
        payload = payload_raw
    return {'opcode': opcode, 'mask_key': mask_key, 'payload': payload, 
            'payload_raw': payload_raw, 'direction': direction, 'consumed': offset + length}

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

# Collect binary frames with their mask keys
print("Binary frame masking keys and raw/unmasked payloads:")
binary_data = {}
for f in ws_frames:
    if f['opcode'] == 2:
        try:
            j = json.loads(f['payload'].decode('utf-8'))
            sid = j['sid']
            idx = j['idx']
            mask_hex = f['mask_key'].hex() if f['mask_key'] else 'none'
            enc_data = base64.b64decode(j['enc'])
            raw_payload = f['payload_raw']
            
            print(f"  {sid} idx={idx:2d} mask={mask_hex} enc_hex={enc_data.hex()}")
            
            if sid not in binary_data:
                binary_data[sid] = {}
            binary_data[sid][idx] = {
                'enc': enc_data,
                'mask_key': f['mask_key'],
                'payload_raw': f['payload_raw']
            }
        except: pass

# Now let's also check: what if the WebSocket masking should NOT be applied to the enc data?
# i.e., what if the enc field was already masked by the WS masking key?
print("\n\nTesting: what if enc data needs to be XORed with binary frame masking key?")
for sid in ['mx-8841']:
    chunks = binary_data[sid]
    for idx in sorted(chunks.keys()):
        c = chunks[idx]
        enc = c['enc']
        mk = c['mask_key']
        if mk:
            modified = bytes([enc[i] ^ mk[i % 4] for i in range(len(enc))])
            print(f"  {sid} idx={idx:2d}: original={enc.hex()} masked={modified.hex()}")

# What about: concatenate the binary frame masking keys as additional key material?
print("\n\nBinary frame masking keys concatenated (mx-8841 ordered by idx):")
mk_concat = b''
for idx in sorted(binary_data['mx-8841'].keys()):
    mk_concat += binary_data['mx-8841'][idx]['mask_key']
print(f"  {mk_concat.hex()} ({len(mk_concat)} bytes)")

# Try XOR of binary frame mask keys with encrypted data
data_8841 = b''.join([binary_data['mx-8841'][i]['enc'] for i in sorted(binary_data['mx-8841'].keys())])
p = bytes([data_8841[i] ^ mk_concat[i % len(mk_concat)] for i in range(len(data_8841))])
print(f"  XOR result: {p}")


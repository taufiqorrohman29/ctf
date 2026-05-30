import base64, json, subprocess

PCAP = "last_sahur_traffic.pcap"

# Re-extract TCP stream 40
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

# Key insight: the challenge says "some opcodes are unusual"
# Let me look at WHAT is unusual about the opcodes
# In the binary frames, the JSON enc value is base64 encoded
# After unmasking + base64 decode, we get the enc bytes
# What if these enc bytes need to be XORed with the MASKING KEY of the frame itself?

print("Testing: XOR enc data with the binary frame's own masking key")
streams_raw = {}
for f in ws_frames:
    if f['opcode'] == 2:
        j = json.loads(f['payload'].decode('utf-8'))
        sid = j['sid']
        idx = j['idx']
        enc = base64.b64decode(j['enc'])
        mk = f['mask_key']
        
        # XOR enc with frame masking key
        modified = bytes([enc[i] ^ mk[i % 4] for i in range(len(enc))])
        
        if sid not in streams_raw:
            streams_raw[sid] = {}
        streams_raw[sid][idx] = {'enc_original': enc, 'enc_modified': modified, 'mask_key': mk}

# Assemble modified streams
for sid in ['mx-8841', 'mx-7712']:
    chunks = streams_raw[sid]
    original = b''.join([chunks[i]['enc_original'] for i in sorted(chunks.keys())])
    modified = b''.join([chunks[i]['enc_modified'] for i in sorted(chunks.keys())])
    
    print(f"\n{sid}:")
    print(f"  Original hex: {original.hex()}")
    print(f"  Modified hex: {modified.hex()}")
    
    # Try XOR-CBC with asked_beacon on modified data
    if sid == 'mx-8841':
        key = b'asked_beacon_dar'
        iv = modified[0:16]
        c_0 = modified[16:32]
        
        # Flawed CBC on modified
        p = bytearray()
        for i in range(16):
            p.append(modified[16+i] ^ key[i] ^ iv[i])
        for i in range(32, len(modified)):
            p.append(modified[i] ^ key[(i-32)%16] ^ c_0[(i-32)%16])
        print(f"  Flawed CBC (modified): {bytes(p)}")
        
        # KPA on modified
        kpa = bytearray()
        for i in range(12):
            kpa.append(b'RAMADHANCTF{'[i] ^ modified[16+i] ^ iv[i])
        print(f"  KPA key (modified): {bytes(kpa)}")
        
        # Standard CBC on modified
        p2 = bytearray()
        for i in range(16, len(modified)):
            p2.append(modified[i] ^ key[(i-16)%16] ^ modified[i-16])
        print(f"  Standard CBC (modified): {bytes(p2)[:60]}")

# Also test: what if we use the RAW (still masked) payload bytes?
# The JSON payload is masked by WebSocket. base64 decode happens AFTER unmasking.
# What if the challenge author forgot to account for masking?
print("\n\nTest: what if enc bytes should use the RAW payload (before unmasking)?")
# When the client sends: {"sid":"mx-8841","idx":1,"enc":"gQz+fh5UTKk="}
# This JSON is masked by the WS masking key
# After unmasking, we read the base64 value and decode it
# This is the standard approach. But what if the enc VALUE itself was also encoded differently?

# Let's check: in the raw (masked) payload, the base64 string chars are XORed with mask
# So the base64 CHARS are different in the raw frame
# What if we base64 decode those masked chars instead?
for f in ws_frames:
    if f['opcode'] == 2:
        # Raw payload is masked
        # The JSON in the raw payload is: masked_json
        raw_json = f['payload_raw']  # masked JSON
        unmasked_json = f['payload']  # unmasked JSON
        j = json.loads(unmasked_json.decode('utf-8'))
        if j['sid'] == 'mx-8841' and j['idx'] == 1:
            print(f"  Unmasked JSON: {unmasked_json}")
            print(f"  Raw (masked) JSON bytes: {raw_json.hex()}")
            # The enc field in the raw JSON would be garbled
            # This doesn't make sense - we can't base64 decode masked chars
            break


import json
import base64
import subprocess

PCAP = "last_sahur_traffic.pcap"

print("[*] Mengekstrak Stream 40...")
result = subprocess.run(
    ["tshark", "-r", PCAP, "-qz", "follow,tcp,raw,40"],
    stdout=subprocess.PIPE, text=True, stderr=subprocess.DEVNULL
)

lines = result.stdout.strip().split('\n')
raw_segments = [ls.strip() for ls in lines if ls.strip() and not ls.startswith(('=', 'Follow', 'Filter', 'Node'))]

def parse_ws_frame(data):
    if len(data) < 2: return None
    opcode = data[0] & 0x0f
    masked = (data[1] >> 7) & 1
    length = data[1] & 0x7f
    off = 2
    if length == 126: length = int.from_bytes(data[2:4], 'big'); off = 4
    elif length == 127: length = int.from_bytes(data[2:10], 'big'); off = 10
    mask_key = data[off:off+4] if masked else None
    if masked: off += 4
    if len(data) < off + length: return None
    raw = data[off:off+length]
    payload = bytes([raw[i] ^ mask_key[i % 4] for i in range(len(raw))]) if masked else raw
    return {'opcode': opcode, 'payload': payload, 'consumed': off + length}

streams = {'mx-7712': {}}
for hex_data in raw_segments[2:]:
    try: data = bytes.fromhex(hex_data)
    except: continue
    pos = 0
    while pos < len(data):
        f = parse_ws_frame(data[pos:])
        if f is None: break
        if f['opcode'] == 2:
            try:
                j = json.loads(f['payload'].decode('utf-8'))
                if j['sid'] == 'mx-7712': streams['mx-7712'][j['idx']] = j
            except: pass
        pos += f['consumed']

data_7712 = b''.join([base64.b64decode(streams['mx-7712'][i]['enc']) for i in sorted(streams['mx-7712'].keys())])

print(f"[*] Ukuran mx-7712: {len(data_7712)} bytes")

# KNOWN PLAINTEXT ATTACK PADA MX-7712
iv = data_7712[0:16]
c_0 = data_7712[16:32]

# Asumsi flag dimulai dengan RAMADHANCTF{ (12 karakter)
known_pt = b'RAMADHANCTF{'
key_prefix = bytes([known_pt[i] ^ c_0[i] ^ iv[i] for i in range(12)])

print(f"\n[*] AWALAN KUNCI UNTUK mx-7712 DITEMUKAN: {key_prefix}")

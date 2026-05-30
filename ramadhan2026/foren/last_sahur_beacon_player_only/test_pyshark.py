import pyshark
import json

cap = pyshark.FileCapture('last_sahur_traffic.pcap', display_filter='websocket')
chunks = []
for pkt in cap:
    try:
        if hasattr(pkt.websocket, 'payload'):
            payload = pkt.websocket.payload.replace(':', '')
            try:
                payload_raw = bytes.fromhex(payload)
                mask_key = bytes.fromhex(pkt.websocket.masking_key.replace(':', ''))
                payload_unmasked = bytes([payload_raw[i] ^ mask_key[i % 4] for i in range(len(payload_raw))])
                j = json.loads(payload_unmasked.decode('utf-8'))
                if j.get('sid') == 'mx-8841':
                    chunks.append(j)
            except:
                pass
    except Exception as e:
        pass

for c in chunks:
    print(c)

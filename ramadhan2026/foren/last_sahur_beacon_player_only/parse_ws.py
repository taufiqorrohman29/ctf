from scapy.all import rdpcap, TCP, Raw
import struct

pkts = rdpcap('last_sahur_traffic.pcap')

for pkt in pkts:
    if TCP in pkt and Raw in pkt:
        payload = bytes(pkt[Raw])
        # Is it a websocket frame?
        # A websocket frame from client to server is masked.
        # Format:
        # Byte 0: FIN (1 bit), RSV1-3 (3 bits), Opcode (4 bits)
        # Byte 1: MASK (1 bit), Payload len (7 bits)
        if len(payload) >= 2:
            fin = (payload[0] & 0x80) >> 7
            opcode = payload[0] & 0x0f
            mask = (payload[1] & 0x80) >> 7
            plen = payload[1] & 0x7f
            if 0 <= opcode <= 10:
                # heuristic to check if it's actually WS
                if (pkt[TCP].dport == 443 or pkt[TCP].sport == 443):
                    # But it's TLS encrypted!
                    pass


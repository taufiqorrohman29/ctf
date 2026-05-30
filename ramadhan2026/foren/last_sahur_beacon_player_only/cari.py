import subprocess
import json

def unmask(payload, mask):
    return bytes(b ^ mask[i % 4] for i, b in enumerate(payload))

def solve():
    # 1. Ambil semua TCP Stream ID yang ada di port 443
    print("[*] Mencari daftar stream di port 443...")
    cmd_streams = ["tshark", "-r", "last_sahur_traffic.pcap", "-Y", "tcp.port == 443", "-T", "fields", "-e", "tcp.stream"]
    streams = set(subprocess.check_output(cmd_streams).decode().splitlines())
    
    found_chunks = {}
    print(f"[*] Menemukan {len(streams)} potensi stream. Memulai pemindaian...")

    for sid in sorted(list(streams), key=int):
        try:
            # Ekstrak payload per stream
            cmd_payload = ["tshark", "-r", "last_sahur_traffic.pcap", "-Y", f"tcp.stream == {sid}", "-T", fields, "-e", "tcp.payload"]
            raw_hex = "".join(subprocess.check_output(cmd_payload).decode().splitlines())
            if not raw_hex: continue
            
            full_stream = bytes.fromhex(raw_hex)
            
            # Parser WebSocket sederhana (seperti sebelumnya)
            idx = 0
            while idx < len(full_stream) - 2:
                b0, b1 = full_stream[idx], full_stream[idx+1]
                has_mask = (b1 & 0x80) >> 7
                pay_len = b1 & 0x7f
                curr = idx + 2
                
                if pay_len == 126: pay_len = int.from_bytes(full_stream[curr:curr+2], 'big'); curr += 2
                elif pay_len == 127: pay_len = int.from_bytes(full_stream[curr:curr+8], 'big'); curr += 8
                
                mask_key = full_stream[curr:curr+4] if has_mask else None
                if has_mask: curr += 4
                
                if curr + pay_len > len(full_stream): break
                
                payload = full_stream[curr:curr+pay_len]
                if has_mask: payload = unmask(payload, mask_key)
                
                if b"mx-7712" in payload:
                    data = json.loads(payload.decode('utf-8', errors='ignore'))
                    c_idx = data['idx']
                    if c_idx not in found_chunks:
                        found_chunks[c_idx] = data['enc']
                        print(f"[+] Ditemukan: idx {c_idx} di Stream {sid}")
                
                idx = curr + pay_len
        except:
            continue

    print(f"\n[*] Selesai. Total unik: {len(found_chunks)}/16")
    for i in sorted(found_chunks.keys()):
        print(f'    "{found_chunks[i]}", # idx {i}')

if __name__ == "__main__":
    solve()

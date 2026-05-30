import subprocess
import json

PCAP = "last_sahur_traffic.pcap"

# Extract HTTP response bodies using tshark
# Use tcp.stream to match request/response
result = subprocess.run(
    ["tshark", "-r", PCAP, "-Y", "http.response", "-T", "fields",
     "-e", "frame.number",
     "-e", "http.response_for.uri",
     "-e", "http.file_data"],
    stdout=subprocess.PIPE, text=True, stderr=subprocess.DEVNULL
)

print("HTTP JSON Response Bodies:")
print("=" * 60)

for line in result.stdout.strip().split('\n'):
    parts = line.strip().split('\t')
    if len(parts) >= 3:
        frame_num = parts[0]
        uri = parts[1]
        data_hex = parts[2]
        try:
            body = bytes.fromhex(data_hex.replace(':', '')).decode('utf-8', errors='replace')
            j = json.loads(body)
            print(f"\nFrame {frame_num} ({uri}):")
            # Check if it has sid, enc, idx keys
            if any(k in str(j) for k in ['sid', 'enc', 'mx-', 'beacon']):
                print(f"  *** MATCH! {json.dumps(j)[:200]}")
            else:
                print(f"  Keys: {list(j.keys()) if isinstance(j, dict) else type(j).__name__}")
                print(f"  Preview: {json.dumps(j)[:150]}")
        except Exception as e:
            body_raw = bytes.fromhex(data_hex.replace(':', ''))
            print(f"\nFrame {frame_num} ({uri}): parse error: {e}")
            print(f"  Raw: {body_raw[:100]}")

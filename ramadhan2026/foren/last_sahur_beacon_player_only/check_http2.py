import subprocess
import json

PCAP = "last_sahur_traffic.pcap"

# Try extracting HTTP bodies by following each TCP stream
# First, let's see how many TCP streams have HTTP
result = subprocess.run(
    ["tshark", "-r", PCAP, "-Y", "http.request", "-T", "fields",
     "-e", "tcp.stream", "-e", "http.request.uri", "-e", "http.host"],
    stdout=subprocess.PIPE, text=True, stderr=subprocess.DEVNULL
)

streams = {}
for line in result.stdout.strip().split('\n'):
    parts = line.strip().split('\t')
    if len(parts) >= 3:
        stream_id = parts[0]
        uri = parts[1]
        host = parts[2]
        streams[stream_id] = (uri, host)

print(f"HTTP streams: {len(streams)}")

# For each stream, extract the response body
for stream_id, (uri, host) in sorted(streams.items(), key=lambda x: int(x[0]))[:5]:
    res = subprocess.run(
        ["tshark", "-r", PCAP, "-qz", f"follow,tcp,ascii,{stream_id}"],
        stdout=subprocess.PIPE, text=True, stderr=subprocess.DEVNULL
    )
    output = res.stdout
    # Find the response body (after double newline in HTTP response)
    if '\r\n\r\n' in output:
        # Find the last occurrence of the body
        parts_out = output.split('\r\n\r\n')
        for part in parts_out:
            clean = part.strip()
            if clean.startswith('{') or clean.startswith('['):
                try:
                    j = json.loads(clean.split('\n')[0].strip())
                    print(f"\nStream {stream_id} ({uri} @ {host}):")
                    print(f"  JSON: {json.dumps(j)[:200]}")
                    break
                except:
                    pass

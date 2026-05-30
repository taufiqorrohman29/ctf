import subprocess

PCAP = "last_sahur_traffic.pcap"

# Get UDP conversation details
result = subprocess.run(
    ["tshark", "-r", PCAP, "-Y", "udp && !dns && !ntp", "-T", "fields",
     "-e", "frame.number", "-e", "ip.src", "-e", "ip.dst", 
     "-e", "udp.srcport", "-e", "udp.dstport", "-e", "udp.length",
     "-e", "data.len"],
    stdout=subprocess.PIPE, text=True, stderr=subprocess.DEVNULL
)

lines = [l for l in result.stdout.strip().split('\n') if l.strip()]
print(f"Non-DNS/NTP UDP packets: {len(lines)}")

# Show first few
for l in lines[:10]:
    print(f"  {l.strip()}")

# Check specific port patterns
port_count = {}
for l in lines:
    parts = l.strip().split('\t')
    if len(parts) >= 5:
        key = f"{parts[1]}:{parts[3]} -> {parts[2]}:{parts[4]}"
        if key not in port_count:
            port_count[key] = 0
        port_count[key] += 1

print(f"\nUnique flows: {len(port_count)}")
for key, count in sorted(port_count.items(), key=lambda x: -x[1])[:15]:
    print(f"  {key}: {count} packets")

# Check if any UDP packets contain 'mx-' or other keywords
result2 = subprocess.run(
    ["tshark", "-r", PCAP, "-Y", "udp && data", "-T", "fields",
     "-e", "frame.number", "-e", "data.data", "-c", "5"],
    stdout=subprocess.PIPE, text=True, stderr=subprocess.DEVNULL
)
print(f"\nSample UDP data payloads:")
for l in result2.stdout.strip().split('\n')[:5]:
    parts = l.strip().split('\t')
    if len(parts) >= 2:
        try:
            raw = bytes.fromhex(parts[1].replace(':', ''))
            print(f"  Frame {parts[0]}: len={len(raw)} hex={raw[:50].hex()}")
            # Check if it starts with any known patterns
            if raw[:4] == b'\x89PNG' or raw[:2] == b'PK':
                print(f"    *** FILE SIGNATURE DETECTED!")
        except:
            pass


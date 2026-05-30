import subprocess
import json

PCAP = "last_sahur_traffic.pcap"

# Use tshark to export HTTP objects
result = subprocess.run(
    ["tshark", "-r", PCAP, "-qz", "follow,tcp,ascii,1"],
    stdout=subprocess.PIPE, text=True, stderr=subprocess.DEVNULL
)
# Print the raw contents of stream 1
print("=== STREAM 1 ===")
print(result.stdout[:1000])

# Try stream 2
result = subprocess.run(
    ["tshark", "-r", PCAP, "-qz", "follow,tcp,ascii,2"],
    stdout=subprocess.PIPE, text=True, stderr=subprocess.DEVNULL
)
print("\n=== STREAM 2 ===")
print(result.stdout[:1000])

# Check a few more streams for any that contain mx or hidden data
for stream in [0, 3, 10, 20, 30, 39]:
    result = subprocess.run(
        ["tshark", "-r", PCAP, "-qz", f"follow,tcp,ascii,{stream}"],
        stdout=subprocess.PIPE, text=True, stderr=subprocess.DEVNULL
    )
    text = result.stdout
    if 'mx-' in text or 'enc' in text or 'beacon' in text or 'sid' in text:
        print(f"\n=== STREAM {stream} - MATCH ===")
        print(text[:500])
    elif '{' in text:
        # Has JSON
        idx = text.find('{')
        print(f"\n=== STREAM {stream} ===")
        print(text[idx:idx+300])

import base64

# Ping frame timestamps from tshark output (kb:sync=frame 1300, kb:00=1301, etc.)
# kb:sync at 15.886410
# kb:00 at 16.017410
# kb:01 at 16.078410
# ...etc through kb:15 at 17.415410
times = [
    15.886410,  # kb:sync
    16.017410, 16.078410, 16.146410, 16.277410, 16.394410,
    16.455410, 16.516410, 16.661410, 16.736410, 16.846410,
    16.893410, 17.017410, 17.057410, 17.188410, 17.326410,
    17.415410
]

# Deltas from kb:sync to kb:00, kb:00 to kb:01, etc.
deltas_ms = []
for i in range(1, len(times)):
    delta_ms = round((times[i] - times[i-1]) * 1000)
    deltas_ms.append(delta_ms)

print(f"Deltas (ms): {deltas_ms}")
print(f"Count: {len(deltas_ms)} (= 16 from sync to kb:15)")

# Deltas from kb:00 only (15 deltas)
deltas_kb = deltas_ms[1:]  # skip sync->kb:00
print(f"KB deltas (excluding sync): {deltas_kb}")

# Try different encodings of deltas
# Method 1: Direct ASCII
print(f"\nDirect ASCII: {''.join(chr(d) if 32<=d<=126 else '?' for d in deltas_ms)}")

# Method 2: Modulo encoding (deltas mod some value)
for mod in [26, 36, 64, 128]:
    chars = [d % mod for d in deltas_ms]
    print(f"Deltas mod {mod}: {chars}")

# Method 3: Binary threshold
for threshold in [80, 90, 100, 110, 120]:
    bits = ''.join(['1' if d >= threshold else '0' for d in deltas_ms])
    print(f"Binary (thresh={threshold}): {bits}")
    # Group bits into 4-bit nibbles or 8-bit bytes
    if len(bits) >= 16:
        byte1 = int(bits[:8], 2)
        byte2 = int(bits[8:16], 2)
        print(f"  As 2 bytes: 0x{byte1:02x} 0x{byte2:02x} = '{chr(byte1)}{chr(byte2)}' (if printable)")

# Method 4: Binary encoding with TWO thresholds (ternary)
# Low = 0, Medium = 1, ignore
# Unique deltas: {40, 47, 61, 68, 75, 89, 110, 117, 124, 131, 138, 145}
print(f"\nUnique deltas: {sorted(set(deltas_ms))}")

# What if deltas encode the key?  
# Key suffix is 4 bytes. We have 16 deltas.
# 16 deltas -> 4 bytes = 4 deltas per byte

# Method 5: Sum groups of 4 deltas
for start in [0, 1]:
    d = deltas_ms[start:]
    groups = []
    for i in range(0, 16, 4):
        if i+4 <= len(d):
            s = sum(d[i:i+4]) % 256
            groups.append(s)
    print(f"Sum(4 deltas) mod 256 (start={start}): {groups} = {''.join(chr(g) if 32<=g<=126 else '?' for g in groups)}")

# Method 6: XOR groups of 4 deltas  
for start in [0, 1]:
    d = deltas_ms[start:]
    groups = []
    for i in range(0, 16, 4):
        if i+4 <= len(d):
            x = d[i] ^ d[i+1] ^ d[i+2] ^ d[i+3]
            groups.append(x)
    print(f"XOR(4 deltas) (start={start}): {groups} = {''.join(chr(g) if 32<=g<=126 else '?' for g in groups)}")

# Method 7: Each delta is a key byte index or value
# deltas_ms = [131, 61, 68, 131, 117, 61, 61, 145, 75, 110, 47, 124, 40, 131, 138, 89]
# What if we interpret these as: sorted unique values map to specific chars?
# unique_sorted = [40, 47, 61, 68, 75, 89, 110, 117, 124, 131, 138, 145]
# 12 unique values -> could encode hex digits or base64 indices

# Method 8: Actually, what if each delta IS an ASCII code?
# 131 -> not printable directly, but 131-96 = 35 = '#'
# 61 = '=', 68 = 'D', 131-64 = 'C', 117 = 'u', 61 = '=', 145-96 = '1'
# Not clear pattern
# But if we subtract a base, like 32 or 64:
for base in [0, 32, 64, 96]:
    chars = [(d - base) % 256 for d in deltas_ms]
    s = ''.join(chr(c) if 32 <= c <= 126 else '?' for c in chars)
    print(f"Deltas - {base}: {chars} = '{s}'")

# What about multiplied or divided?
# deltas are in milliseconds. If we divide by some factor:
for div in [1, 2, 4, 5, 10]:
    chars = [d // div for d in deltas_ms]
    print(f"Deltas / {div}: {chars}")


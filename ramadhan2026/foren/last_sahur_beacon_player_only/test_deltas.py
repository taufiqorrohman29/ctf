import json

key1 = b'Sah3urBeaconKey!'
key2 = b'asked_beacon_dar'
deltas = [61, 68, 131, 117, 61, 61, 145, 75, 110, 47, 124, 40, 131, 138, 89]

print("Diffs:")
for i in range(16):
    print(f"[{i}]: {key1[i]} -> {key2[i]} (XOR: {key1[i] ^ key2[i]}) (Sub: {key1[i] - key2[i]}) (Add: {(key2[i] - key1[i]) % 256})")

print("\nDeltas:")
for i, d in enumerate(deltas):
    print(f"[{i}]: {d}")

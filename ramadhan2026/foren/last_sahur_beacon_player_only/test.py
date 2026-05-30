#!/usr/bin/env python3
import base64, binascii, hashlib, zlib, gzip
from itertools import product

# ---------- masukkan data yang sudah kamu miliki ----------
# key material (mx-7712) as bytes (hex or bytes)
key = bytes.fromhex(
"61b5fb0585bec32ef466af7da4a998ae1b74ec80afac06942192b8614aed24e7"
"92ef7165f46d3c3589aba7fdf7819d49a37be52c1f91a0ac838743362eea9217"
)
# ciphertext chunks (mx-8841) as ordered list of tuples (idx, base64string)
chunks = [
(1,"gQz+fh5UTKk="),
(2,"kBn1RC1vUoo="),
(3,"sj7YWj5Db4I="),
(4,"si7cUQV4bJU="),
(5,"uhLAXjJpf7g="),
(6,"oCzeTz9DfpI="),
(7,"sTjbYC9veYY="),
(8,"tzfsTzt/ZoI="),
(9,"pxLaVC9obIk="),
(10,"jDnSVzZ1Ybg="),
(11,"i3TVDRZxcA=="),
]

# ---------- helper functions ----------
def xor_bytes(data, keystream):
    return bytes([b ^ keystream[i % len(keystream)] for i, b in enumerate(data)])

def is_mostly_printable(b, threshold=0.8):
    if not b: return False
    printable = set(range(32, 127)) | {9,10,13}
    score = sum(c in printable for c in b) / len(b)
    return score >= threshold

def printable_ratio(b):
    if not b: return 0.0
    printable = set(range(32, 127)) | {9,10,13}
    return sum(c in printable for c in b) / len(b)

def try_decompress(b):
    try:
        return gzip.decompress(b)
    except Exception:
        pass
    try:
        return zlib.decompress(b)
    except Exception:
        pass
    return None

# ---------- produce raw chunk bytes ----------
chunks.sort()
chunk_bytes = [(idx, base64.b64decode(enc)) for idx, enc in chunks]
# total concatenated ciphertext (for methods that use entire concat)
concat_cipher = b''.join(cb for _, cb in chunk_bytes)

# ---------- variants to try ----------
results = []

def report_variant(name, out):
    pr = printable_ratio(out)
    found_flag = b"RAMADHANCTF{" in out
    decoded_b64 = None
    dec_compressed = None
    try:
        decoded_b64 = base64.b64decode(out)
    except Exception:
        decoded_b64 = None
    dec_compressed = try_decompress(out)
    results.append((name, pr, found_flag, out, decoded_b64, dec_compressed))

# Variant 1: global repeating key (already tried, but include)
report_variant("global_repeat_key", xor_bytes(concat_cipher, key))

# Variant 2: per-chunk XOR using key repeated across bytes (i.e., treat key as keystream, but applied chunk-wise)
out = b""
for i,(idx,cb) in enumerate(chunk_bytes):
    out += xor_bytes(cb, key)  # starting keystream offset 0 (same as global but chunk-by-chunk)
report_variant("chunkwise_same_keystream", out)

# Variant 3: per-chunk offset keyed by (idx-1)*4 (assume each chunk aligns to 4-byte key blocks)
out = b""
klen = len(key)
for idx, cb in chunk_bytes:
    start = ((idx-1) * 4) % klen
    # build slice keystream for chunk length (allow wrap)
    ks = bytearray()
    for i in range(len(cb)):
        ks.append(key[(start + i) % klen])
    out += bytes([cb[i] ^ ks[i] for i in range(len(cb))])
report_variant("chunk_offset_by_idx_times4", out)

# Variant 4: per-chunk use block key = key_block[(idx-1) % 16] where each block is 4 bytes, repeated across chunk
out = b""
blocks = [ key[i*4:(i+1)*4] for i in range(len(key)//4) ]
for idx, cb in chunk_bytes:
    blk = blocks[(idx-1) % len(blocks)]
    ks = (blk * ((len(cb)+len(blk)-1)//len(blk)))[:len(cb)]
    out += bytes([cb[i] ^ ks[i] for i in range(len(cb))])
report_variant("per_chunk_block_repeat_4byte", out)

# Variant 5: per-chunk start at block idx but reverse each block
out = b""
for idx, cb in chunk_bytes:
    blk = blocks[(idx-1) % len(blocks)][::-1]
    ks = (blk * ((len(cb)+len(blk)-1)//len(blk)))[:len(cb)]
    out += bytes([cb[i] ^ ks[i] for i in range(len(cb))])
report_variant("per_chunk_block_repeat_4byte_reversed", out)

# Variant 6: rotated key (all rotations) applied global (try a few rotations)
for r in range(0, len(key), 4):  # step 4 for speed
    krot = key[r:] + key[:r]
    report_variant(f"global_rot_{r}", xor_bytes(concat_cipher, krot))

# Variant 7: hashed key variations (md5, sha1, sha256) used as keystream (repeat/truncate)
for alg in ("md5","sha1","sha256"):
    h = getattr(hashlib,alg)(key).digest()
    ks = (h * ((len(concat_cipher)+len(h)-1)//len(h)))[:len(concat_cipher)]
    report_variant(f"hash_{alg}_as_keystream", bytes([concat_cipher[i] ^ ks[i] for i in range(len(concat_cipher))]))

# Variant 8: try per-chunk using hashed-blocks (hash each 4-byte block)
out = b""
for idx, cb in chunk_bytes:
    blk = blocks[(idx-1) % len(blocks)]
    h = hashlib.md5(blk).digest()
    ks = (h * ((len(cb)+len(h)-1)//len(h)))[:len(cb)]
    out += bytes([cb[i] ^ ks[i] for i in range(len(cb))])
report_variant("per_chunk_md5_block", out)

# Variant 9: crib-dragging like approach to attempt detect plaintext "RAMADHANCTF{"
# we'll try every position of concatenated ciphertext and derive key segment from XOR with expected plaintext fragment
needle = b"RAMADHANCTF{"
for pos in range(max(1, len(concat_cipher)-len(needle)+1)):
    # derive key segment that would produce needle at pos
    key_segment = bytes([concat_cipher[pos+i] ^ needle[i] for i in range(len(needle))])
    # attempt to build full keystream by repeating that segment aligned at pos (naive)
    ks = bytearray(len(concat_cipher))
    for i in range(len(ks)):
        if pos <= i < pos + len(key_segment):
            ks[i] = key_segment[i-pos]
        else:
            ks[i] = 0
    candidate = bytes([concat_cipher[i] ^ ks[i] for i in range(len(concat_cipher))])
    if b"RAMADHANCTF{" in candidate:
        report_variant(f"crib_at_{pos}", candidate)

# ---------- print best candidates ----------
print("=== results (name, printable_ratio, found_flag) ===")
for name, pr, found, out, b64out, deccompr in sorted(results, key=lambda x: (-x[1], x[2]), reverse=False):
    flag_mark = "YES" if found else ""
    print(f"- {name:30s} printable={pr:.3f} flag={flag_mark}")
    if pr > 0.6 or found:
        print("  sample:", out[:200])
        if b64out:
            print("  base64-decode sample:", b64out[:200])
        if deccompr:
            print("  decompressed sample:", deccompr[:200])
    # small separator
    #print()

# final note
print("\nDone. If none has high printable ratio or flag, next steps:")
print("- try nibble swap (swap high/low 4 bits) on key blocks")
print("- try bitwise NOT / xor with constant on key")
print("- brute force small transforms (reverse, rotate per-block, per-chunk permutation)")
print("- if still fail: produce frequency table per keystream position and run key recovery heuristics (cribdragging + printable constraint).")

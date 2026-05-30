#!/usr/bin/env python3
import json, base64, re, sys
from collections import defaultdict

WS_TXT = "ws.txt"   # file you uploaded

def try_hex_to_text(line):
    line = line.strip()
    if not line:
        return None, None
    # line should be hex (0-9a-f). if not, skip.
    # ensure even length
    h = re.sub(r'\s+','', line)
    if len(h) % 2 != 0:
        return None, None
    try:
        raw = bytes.fromhex(h)
    except Exception:
        return None, None
    try:
        txt = raw.decode('utf-8', errors='replace')
    except Exception:
        txt = None
    return raw, txt

def find_base64_in_text(txt):
    # crude: find strings that look like base64 (include + / =)
    # return a list of candidates
    if not txt:
        return []
    return re.findall(r'([A-Za-z0-9+/]{4,}={0,2})', txt)

def parse_json_safe(txt):
    try:
        return json.loads(txt)
    except Exception:
        return None

def collect_sessions(ws_txt_path):
    sessions = defaultdict(list)  # sid -> list of dicts (raw,json,txt)
    raw_lines = []
    with open(ws_txt_path, 'r', errors='ignore') as f:
        for ln in f:
            ln = ln.strip()
            if not ln:
                continue
            raw, txt = try_hex_to_text(ln)
            entry = {"hex_line": ln, "raw": raw, "txt": txt}
            # if decodes to JSON, parse
            if txt:
                j = parse_json_safe(txt)
                if j and isinstance(j, dict) and 'sid' in j:
                    # store parsed JSON
                    entry["json"] = j
                    sid = j.get("sid")
                    sessions[sid].append(entry)
                    continue
                # else maybe the txt contains 'kb:' or freeform text -> store under special
                # try to capture patterns like kb:xx or sid appears as substring
                # fallback: extract "sid":"..." via regex
                m_sid = re.search(r'"sid"\s*:\s*"([^"]+)"', txt)
                if m_sid:
                    sid = m_sid.group(1)
                    try:
                        j2 = json.loads(txt)  # try again
                        entry["json"] = j2
                    except:
                        entry["json"] = None
                    sessions[sid].append(entry)
                    continue
            # if not JSON with sid, keep in a "raw" bucket
            sessions["__raw__"].append(entry)
    return sessions

def extract_chunks_from_session(entries):
    # entries: list of parsed entries (with possible 'json')
    chunks = []
    tot = None
    algs = set()
    for e in entries:
        j = e.get("json")
        if j and isinstance(j, dict):
            if 'idx' in j and 'enc' in j:
                try:
                    idx = int(j.get("idx"))
                except:
                    idx = None
                enc = j.get("enc")
                chunks.append((idx, enc))
            if 'tot' in j:
                try:
                    tot = int(j.get("tot"))
                except:
                    pass
            if 'alg' in j:
                algs.add(j.get("alg"))
        else:
            # if json missing, maybe txt contains a base64 enc directly
            txt = e.get("txt") or ""
            b64s = find_base64_in_text(txt)
            for b in b64s:
                # best-effort: assume unknown idx -> append with idx None
                chunks.append((None, b))
    # filter out none enc
    chunks = [(idx,enc) for idx,enc in chunks if enc and isinstance(enc,str)]
    # deduplicate keeping first occurrence per idx if idx present
    seen_idx = set()
    filtered = []
    for idx,enc in sorted(chunks, key=lambda x: (x[0] if x[0] is not None else 9999, x[1])):
        if idx is None:
            filtered.append((idx,enc))
        else:
            if idx in seen_idx:
                continue
            seen_idx.add(idx)
            filtered.append((idx,enc))
    return filtered, tot, algs

def b64_to_bytes(s):
    try:
        return base64.b64decode(s)
    except Exception:
        # maybe urlsafe or missing padding
        try:
            s2 = s + '=' * ((4 - len(s)%4)%4)
            return base64.b64decode(s2)
        except Exception:
            return None

def assemble_and_decrypt(key_chunks, cipher_chunks):
    # key_chunks: list of (idx, enc) sorted by idx (idx may be None)
    # cipher_chunks: same
    # Convert to bytes arrays
    key_bytes = b''.join([b64_to_bytes(enc) or b'' for idx,enc in key_chunks])
    cipher_bytes = b''.join([b64_to_bytes(enc) or b'' for idx,enc in cipher_chunks])
    return key_bytes, cipher_bytes

def xor_bytes(a,b):
    return bytes([x ^ y for x,y in zip(a,b)])

def main():
    sessions = collect_sessions(WS_TXT)
    print("Found sessions:", list(sessions.keys())[:20])
    # summarize sessions with enc chunks
    summary = {}
    for sid, entries in sessions.items():
        chunks, tot, algs = extract_chunks_from_session(entries)
        summary[sid] = {"count_chunks": len(chunks), "tot": tot, "algs": list(algs), "chunks": chunks}
    print("\nSession summary (sid: count_chunks, tot, algs):")
    for sid,info in summary.items():
        print(f"- {sid:20s}: {info['count_chunks']:2d} chunks, tot={info['tot']}, algs={info['algs']}")
    # Heuristic: choose key session as one with largest tot (or tot==16) and cipher session tot==11 if present
    key_sid = None
    cipher_sid = None
    # prefer mx-7712 and mx-8841 if present
    if "mx-7712" in summary: key_sid = "mx-7712"
    if "mx-8841" in summary: cipher_sid = "mx-8841"
    if not key_sid:
        # choose session with largest tot
        cand = sorted([(sid,info['tot'] if info['tot'] else 0) for sid,info in summary.items()], key=lambda x: -x[1])
        if cand and cand[0][1] > 0:
            key_sid = cand[0][0]
    if not cipher_sid:
        # choose any other session with encs and tot>0 and not key_sid
        for sid,info in summary.items():
            if sid == key_sid: continue
            if info['count_chunks']>0:
                cipher_sid = sid
                break
    print("\nChosen key_sid:", key_sid, "cipher_sid:", cipher_sid)
    if not key_sid or not cipher_sid:
        print("Couldn't auto-select sessions. Inspect the session summary above and re-run with correct sids.")
        return
    key_chunks, key_tot, _ = extract_chunks_from_session(sessions[key_sid])
    cipher_chunks, cipher_tot, _ = extract_chunks_from_session(sessions[cipher_sid])
    print(f"\n{key_sid} -> {len(key_chunks)} chunks (tot={key_tot})")
    print(f"{cipher_sid} -> {len(cipher_chunks)} chunks (tot={cipher_tot})")
    # sort by idx if idx known, else keep order
    key_chunks_sorted = sorted([c for c in key_chunks if c[0] is not None], key=lambda x: x[0]) + [c for c in key_chunks if c[0] is None]
    cipher_chunks_sorted = sorted([c for c in cipher_chunks if c[0] is not None], key=lambda x: x[0]) + [c for c in cipher_chunks if c[0] is None]
    key_bytes, cipher_bytes = assemble_and_decrypt(key_chunks_sorted, cipher_chunks_sorted)
    print(f"\nkey_bytes: {len(key_bytes)} bytes, cipher_bytes: {len(cipher_bytes)} bytes")
    if len(key_bytes) < len(cipher_bytes):
        print("WARNING: key shorter than cipher. We'll decrypt partial length (you are missing key chunks).")
    use_len = min(len(key_bytes), len(cipher_bytes))
    plain = xor_bytes(cipher_bytes[:use_len], key_bytes[:use_len])
    print("\n-- Decrypted (raw bytes, first 512 bytes) --")
    print(plain[:512])
    print("\n-- Decrypted (utf-8 attempt) --")
    try:
        print(plain.decode('utf-8', errors='replace'))
    except:
        print(repr(plain[:512]))
    # search for flag
    if b"RAMADHANCTF{" in plain:
        start = plain.find(b"RAMADHANCTF{")
        end = plain.find(b"}", start)
        if end != -1:
            print("\n*** FLAG FOUND: ", plain[start:end+1].decode(errors='ignore'))
        else:
            print("\n*** FLAG LIKE FOUND at pos", start, "-- but closing brace not found in decrypted region.")
    else:
        print("\nNo clear RAMADHANCTF{ pattern found in decrypted region.")
        print("If key < cipher, get missing key chunks (tot likely 16).")
        print("You can also try nibble swap / NOT transformations on key. I can add that if needed.")
    # Also show hex of key and cipher for manual checks
    print("\n-- Key hex (first 128 bytes) --")
    print(key_bytes[:128].hex())
    print("\n-- Cipher hex (first 128 bytes) --")
    print(cipher_bytes[:128].hex())

if __name__ == "__main__":
    main()

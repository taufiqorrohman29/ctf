#!/usr/bin/env python3
"""
CTF Crypto Challenge - Zakat
Explorasi protocol dengan pwntools
"""

from pwn import *
import hashlib
import base64
import time

HOST = "178.128.24.96"
PORT = 835

context.log_level = 'DEBUG'  # ganti ke 'INFO' kalau terlalu noisy

def recv_all(r, timeout=2):
    """Terima semua output sampai timeout"""
    data = b""
    try:
        while True:
            chunk = r.recv(timeout=timeout)
            if not chunk:
                break
            data += chunk
    except EOFError:
        pass
    return data.decode(errors='replace')

def send_cmd(r, cmd, timeout=2):
    """Kirim command dan terima response"""
    log.info(f">>> {cmd}")
    r.sendline(cmd.encode())
    time.sleep(0.3)
    resp = r.recvline(timeout=timeout).decode(errors='replace').strip()
    log.info(f"<<< {resp}")
    return resp


# ─────────────────────────────────────────────
# FASE 1: Eksplorasi command setelah AUTH
# ─────────────────────────────────────────────
def explore_commands():
    """Coba berbagai command setelah AUTH guest:guest"""
    
    candidates = [
        "HELP",
        "LIST",
        "CHUNK",
        "NEXT",
        "GET",
        "GET 0",
        "FETCH",
        "STATUS",
        "INFO",
        "READ",
        "DATA",
        "START",
        "BEGIN",
        "CHUNKS",
        "PART",
        "PIECE",
        "ZAKAT",
    ]
    
    results = {}
    
    for cmd in candidates:
        try:
            r = remote(HOST, PORT)
            
            # Baca banner awal kalau ada
            banner = r.recvline(timeout=2).decode(errors='replace').strip()
            if ">>" not in banner:
                log.info(f"Banner: {banner}")
                r.recvuntil(b">>", timeout=2)
            
            # AUTH dulu
            resp_auth = send_cmd(r, "AUTH guest:guest")
            if "OK" not in resp_auth:
                log.warning(f"AUTH failed: {resp_auth}")
                r.close()
                continue
            
            # Coba command kandidat
            resp = send_cmd(r, cmd)
            results[cmd] = resp
            
            # Kalau response bukan ERR, coba baca lebih lanjut
            if "ERR" not in resp:
                extra = recv_all(r, timeout=1)
                if extra.strip():
                    results[cmd] += " | EXTRA: " + extra.strip()
                    log.success(f"🎯 INTERESTING! {cmd} -> {resp} | {extra.strip()}")
            
            r.close()
            time.sleep(0.5)
            
        except Exception as e:
            results[cmd] = f"EXCEPTION: {e}"
            log.error(f"Error on {cmd}: {e}")
    
    log.info("\n=== HASIL EKSPLORASI ===")
    for cmd, resp in results.items():
        marker = "✅" if "ERR" not in resp else "❌"
        print(f"{marker} {cmd:15} -> {resp}")
    
    return results


# ─────────────────────────────────────────────
# FASE 2: Collect chunks kalau sudah tau command
# ─────────────────────────────────────────────
def collect_chunks(chunk_cmd="NEXT", max_chunks=50):
    """
    Setelah tau command-nya, kumpulkan semua base64 chunks.
    Ubah chunk_cmd sesuai hasil eksplorasi.
    """
    r = remote(HOST, PORT)
    
    # Baca sampai prompt >>
    r.recvuntil(b">>", timeout=3)
    
    # AUTH
    resp = send_cmd(r, "AUTH guest:guest")
    assert "OK" in resp, f"AUTH failed: {resp}"
    
    chunks = []
    
    for i in range(max_chunks):
        resp = send_cmd(r, chunk_cmd)
        
        # Kalau ERR atau END, stop
        if "ERR" in resp or "END" in resp or "DONE" in resp or "EOF" in resp:
            log.info(f"Selesai di chunk ke-{i}: {resp}")
            break
        
        # Coba parse sebagai base64
        try:
            # Ambil bagian base64-nya (mungkin ada prefix seperti "CHUNK <data>")
            parts = resp.split()
            for part in parts:
                # Coba decode base64
                decoded = base64.b64decode(part + "==")  # padding tolerant
                chunks.append(part)
                log.success(f"Chunk {i}: {part[:40]}...")
                break
        except Exception:
            # Mungkin formatnya berbeda
            log.warning(f"Chunk {i} bukan base64 biasa: {resp}")
            chunks.append(resp)
    
    r.close()
    
    if not chunks:
        log.error("Tidak ada chunk yang terkumpul!")
        return None
    
    log.info(f"\nTotal chunks: {len(chunks)}")
    return chunks


# ─────────────────────────────────────────────
# FASE 3: Hitung SHA256 dan submit
# ─────────────────────────────────────────────
def submit_hash(chunks, submit_cmd="VERIFY", chunk_cmd="NEXT"):
    """Gabung semua chunk, hitung SHA256, submit ke server"""
    
    # Gabung semua chunk base64
    combined_b64 = "".join(chunks)
    log.info(f"Combined base64 ({len(combined_b64)} chars): {combined_b64[:80]}...")
    
    # Decode base64
    try:
        raw_data = base64.b64decode(combined_b64 + "==")
    except Exception as e:
        log.error(f"Gagal decode base64: {e}")
        # Coba decode tiap chunk lalu gabung
        raw_data = b"".join(base64.b64decode(c + "==") for c in chunks)
    
    log.info(f"Raw data ({len(raw_data)} bytes): {raw_data[:40].hex()}...")
    
    # Hitung SHA256
    sha256_hash = hashlib.sha256(raw_data).hexdigest()
    log.success(f"SHA256: {sha256_hash}")
    
    # Submit ke server (fresh connection)
    r = remote(HOST, PORT)
    r.recvuntil(b">>", timeout=3)
    
    resp = send_cmd(r, "AUTH guest:guest")
    assert "OK" in resp
    
    # Re-collect chunks dulu (server mungkin stateful)
    for _ in range(len(chunks)):
        send_cmd(r, chunk_cmd)
    
    # Submit hash
    # Coba beberapa format submit
    for fmt in [sha256_hash, f"HASH {sha256_hash}", f"VERIFY {sha256_hash}", f"SUBMIT {sha256_hash}"]:
        resp = send_cmd(r, fmt)
        if "ERR" not in resp:
            log.success(f"🚩 BERHASIL! Response: {resp}")
            # Baca sisa output (mungkin ada flag)
            extra = recv_all(r, timeout=2)
            if extra:
                log.success(f"Extra output: {extra}")
            break
        log.warning(f"Format {fmt[:20]}... -> {resp}")
    
    r.close()
    return sha256_hash


# ─────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────
if __name__ == "__main__":
    import sys
    
    mode = sys.argv[1] if len(sys.argv) > 1 else "explore"
    
    if mode == "explore":
        print("\n[MODE: EKSPLORASI COMMAND]\n")
        explore_commands()
    
    elif mode == "collect":
        # Ganti "NEXT" dengan command yang ditemukan di fase explore
        CHUNK_CMD = sys.argv[2] if len(sys.argv) > 2 else "NEXT"
        print(f"\n[MODE: COLLECT CHUNKS dengan '{CHUNK_CMD}']\n")
        chunks = collect_chunks(chunk_cmd=CHUNK_CMD)
        if chunks:
            print("\nChunks terkumpul:")
            for i, c in enumerate(chunks):
                print(f"  [{i}] {c}")
    
    elif mode == "solve":
        # Full auto solve - ganti command sesuai hasil eksplorasi
        CHUNK_CMD = sys.argv[2] if len(sys.argv) > 2 else "NEXT"
        print(f"\n[MODE: FULL SOLVE dengan chunk_cmd='{CHUNK_CMD}']\n")
        chunks = collect_chunks(chunk_cmd=CHUNK_CMD)
        if chunks:
            submit_hash(chunks, chunk_cmd=CHUNK_CMD)
    
    else:
        print("Usage:")
        print("  python3 explore_zakat.py explore          # cari command yang valid")
        print("  python3 explore_zakat.py collect NEXT     # kumpulkan chunks")
        print("  python3 explore_zakat.py solve NEXT       # full auto solve")

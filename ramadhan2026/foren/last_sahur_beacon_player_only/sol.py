import subprocess
import json
import base64

print("[*] Step 1: Mengekstrak data mx-8841 langsung dari PCAP...")

# Memanggil TShark untuk langsung mengambil payload JSON yang sudah di-unmask
cmd = "tshark -r last_sahur_traffic.pcap -Y 'websocket.payload contains \"mx-8841\"' -T fields -e websocket.payload"
try:
    raw_output = subprocess.check_output(cmd, shell=True).decode().strip().split('\n')
except Exception as e:
    print(f"[!] Gagal menjalankan TShark: {e}")
    exit(1)

chunks = {}
for line in raw_output:
    if not line: continue
    try:
        # Ubah hex output dari TShark menjadi string JSON
        json_str = bytes.fromhex(line).decode('utf-8')
        data = json.loads(json_str)
        
        # Simpan berdasarkan urutan 'idx'
        chunks[int(data['idx'])] = base64.b64decode(data['enc'])
    except:
        pass

# Gabungkan semua chunk yang didapat menjadi satu ciphertext utuh
ciphertext = b''.join(chunks[i] for i in sorted(chunks.keys()))
print(f"[+] Berhasil menyusun {len(chunks)} chunk ciphertext ({len(ciphertext)} bytes).")

print("\n[*] Step 2: Melakukan Known-Plaintext Attack (KPA)...")
# Kita tahu flag selalu diawali dengan format ini
known_prefix = b"RAMADHANCTF{"

# XOR-kan 12 byte pertama ciphertext dengan prefix untuk mendapatkan Raw Key
key_raw = bytes(ciphertext[i] ^ known_prefix[i] for i in range(len(known_prefix)))

# Karena pola berulang, kita ambil 8 byte pertamanya saja
KEY = key_raw[:8]
print(f"[+] Kunci Otomatis Ditemukan: {KEY.hex()}")

print("\n[*] Step 3: Mendekripsi Simple XOR...")
# XOR-kan seluruh ciphertext dengan kunci 8-byte secara melingkar
plaintext = bytes(ciphertext[i] ^ KEY[i % len(KEY)] for i in range(len(ciphertext)))

print("\n================ FLAG ASLI ================")
print(plaintext.decode(errors='ignore'))
print("===========================================\n")

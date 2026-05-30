#!/usr/bin/env python3
import re
import base64

def main():
    try:
        with open("last_sahur_traffic.pcap", "rb") as f:
            raw_pcap = f.read()
    except FileNotFoundError:
        print("[!] File last_sahur_traffic.pcap tidak ditemukan!")
        return

    print("[*] Mem-bypass TShark: Ekstrak JSON langsung dari raw bytes PCAP...")
    
    # Ekstrak semua chunk mx-7712 menggunakan Regex
    chunks_7712 = {}
    matches = re.findall(br'{"sid":"mx-7712","idx":(\d+),"tot":16,"alg":"xor-v1","enc":"([^"]+)"}', raw_pcap)
    
    for idx_b, enc_b in matches:
        idx = int(idx_b)
        chunks_7712[idx] = base64.b64decode(enc_b)
        
    print(f"[*] Berhasil menyelamatkan {len(chunks_7712)}/16 chunks mx-7712!")

    # ALIGNMENT ABSOLUT: Pastikan setiap chunk berada di posisi byte yang benar
    # Jika ada chunk yang hilang, posisinya akan tetap dipertahankan (diisi nol) agar blok tidak bergeser
    data_7712 = bytearray(128)
    for idx, chunk in chunks_7712.items():
        start = (idx - 1) * 8
        data_7712[start:start+len(chunk)] = chunk

    # Kunci yang sudah terbukti benar secara matematis
    key = b"asked_beacon_dar"
    
    # Vektor inisialisasi algoritma
    iv = data_7712[0:16]
    c_0 = data_7712[16:32]

    # Eksekusi dekripsi
    plaintext = bytearray()
    for i in range(16):
        plaintext.append(data_7712[16+i] ^ key[i] ^ iv[i])
    for i in range(32, len(data_7712)):
        plaintext.append(data_7712[i] ^ key[(i-32) % 16] ^ c_0[(i-32) % 16])

    print("\n[+] HASIL DEKRIPSI FINAL mx-7712:")
    
    # Cek apakah ini file ZIP/PNG
    header = plaintext[:4].hex().upper()
    if header.startswith("504B"):
        print("    -> Ditemukan File ZIP! Menyimpan ke flag_asli.zip...")
        with open("flag_asli.zip", "wb") as f: f.write(plaintext)
    elif header.startswith("89504E47"):
        print("    -> Ditemukan File PNG! Menyimpan ke flag_asli.png...")
        with open("flag_asli.png", "wb") as f: f.write(plaintext)
    else:
        # Jika teks biasa
        print(plaintext.decode('ascii', errors='ignore'))

if __name__ == "__main__":
    main()

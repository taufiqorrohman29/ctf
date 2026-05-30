# Invoice Trail: The Quiet Leak

**Category:** Digital Forensics / Network Forensics / PCAP Analysis / Malware Traffic Analysis / DNS Exfiltration  
**Difficulty:** Medium  
**Attachment:** `invoice_trail.pcapng`  
**Flag format:** `CW2026{...}`

## Narasi

Tim SOC PT Cakrawala Wahana Digital menerima alert anomali dari workstation divisi Finance. Aktivitas awal terlihat seperti akses invoice vendor biasa, tetapi beberapa menit kemudian muncul komunikasi periodik ke domain eksternal dan query DNS yang tidak wajar.

Tugas peserta adalah menganalisis `invoice_trail.pcapng`, menelusuri alur phishing invoice dari awal hingga akhir, menemukan artefak yang bocor, memahami beaconing ke C2, lalu merekonstruksi data DNS exfiltration untuk mendapatkan final flag.

Catatan: soal 1 sampai 14 tidak memakai wrapper `CW2026{...}`. Hanya soal 15 yang menghasilkan final flag.

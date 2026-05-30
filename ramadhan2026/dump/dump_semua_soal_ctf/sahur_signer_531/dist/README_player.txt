Sahur Signer (Crypto - Medium)

Akses challenge:
  nc <host> 531

Service menyediakan:
- banyak signature ECDSA
- bocoran parsial nonce di field `hint`
- paket encrypted flag (nonce/ct/tag)

Tujuan:
- recover private key ECDSA server
- submit private key ke menu service

Catatan:
- jumlah signature per koneksi dibatasi (`max_sign`)
- format private key saat submit: hex (boleh dengan/tanpa prefix 0x)

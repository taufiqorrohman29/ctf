from pwn import *

# Load binary
elf = ELF('./kode_imsak')

# Ambil data langsung menggunakan offset/symbol
# Offset biasanya diambil dari 3 digit terakhir alamat di IDA (misal 0x...120)
target_data = elf.read(0x2120, 24) # Baca 24 byte di offset 0x2120
const_data = elf.read(0x2100, 24)  # Baca 24 byte di offset 0x2100

print(f"Target (g_402120): {target_data.hex()}")
print(f"Const (g_402100): {const_data.hex()}")

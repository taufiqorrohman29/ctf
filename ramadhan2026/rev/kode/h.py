from pwn import *

elf = ELF('./kode_imsak')

# Offset diambil dari hasil 'disas' kamu tadi
target_hard = elf.read(0x2140, 24)
shuffle_init = elf.read(0x2210, 24)
# Jalur hard punya 2 ronde (local_190 = 0 dan 1)
# Maka kita ambil data yang lebih panjang untuk array transformasinya
s_box_pos = elf.read(0x2160, 48)  # v32
xor_mask = elf.read(0x21e0, 48)   # v33
add_const = elf.read(0x21a0, 48)  # v34

print(f"TARGET_HARD = '{target_hard.hex()}'")
print(f"SHUFFLE_INIT = '{shuffle_init.hex()}'")
print(f"S_BOX_POS = '{s_box_pos.hex()}'")
print(f"XOR_MASK = '{xor_mask.hex()}'")
print(f"ADD_CONST = '{add_const.hex()}'")

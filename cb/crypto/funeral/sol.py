import re
from math import comb, gcd
from Crypto.Hash import SHA256, SHAKE256
from Crypto.Cipher import AES
from Crypto.Util.number import bytes_to_long, long_to_bytes


def solve():
    txt = open("output.txt").read()
    n = int(re.search(r"n = 0x([0-9a-f]+)", txt).group(1), 16)
    B = 1 << int(re.search(r"unknown_bits = (\d+)", txt).group(1))
    p_bytes = int(re.search(r"prefix_bytes = (\d+)", txt).group(1))

    traces = []
    for i in range(9):
        seed = bytes.fromhex(
            re.search(f"trace_{i:02d}_seed = ([0-9a-f]+)", txt).group(1)
        )
        masked = int(
            re.search(f"trace_{i:02d}_masked_prefix = 0x([0-9a-f]+)", txt).group(1), 16
        )
        c = int(re.search(f"trace_{i:02d}_c = 0x([0-9a-f]+)", txt).group(1), 16)

        # Buat ulang mask
        mask = SHAKE256.new(b"OracleFuneral|prefix-mask|CW2026|" + seed).read(p_bytes)
        prefix = bytes_to_long(
            bytes(a ^ b for a, b in zip(masked.to_bytes(p_bytes, "big"), mask))
        )
        traces.append((prefix, c))

    #bentuk matrix
    matrix = []
    for p, c in traces:
        A = (p * B) % n
        # Baris matriks
        row = [(comb(7, j) * pow(A, 7 - j, n)) % n for j in range(1, 8)]
        # Kolom terakhir
        row.append((pow(A, 7, n) - c) % n)
        matrix.append(row)

    #eliminasi gauss modular
    rows, cols = len(matrix), len(matrix[0])
    pivot = 0
    for j in range(cols - 1):
        if pivot >= rows:
            break

        # cari baris yang valid (bisa dicari inversnya) lalu tukar ke posisi pivot
        for i in range(pivot, rows):
            if gcd(matrix[i][j], n) == 1:
                matrix[pivot], matrix[i] = matrix[i], matrix[pivot]
                break

        # jadikan koefisien pivot menjadi 1 
        inv = pow(matrix[pivot][j], -1, n)
        for k in range(j, cols):
            matrix[pivot][k] = (matrix[pivot][k] * inv) % n

        # nol-kan nilai di kolom yang sama pada baris lain
        for i in range(rows):
            if i != pivot:
                factor = matrix[i][j]
                for k in range(j, cols):
                    matrix[i][k] = (matrix[i][k] - factor * matrix[pivot][k]) % n
        pivot += 1

    # Hasil variabel x^1
    buried_tail = (-matrix[0][-1]) % n

    #dekripsi aes gcm
    secret_bytes = long_to_bytes(buried_tail >> 256, 32)
    key = SHA256.new(secret_bytes + b"|OracleFuneral|CW2026|dead-oracle|").digest()

    enc = open("flag.enc", "rb").read()
    flag = AES.new(key, AES.MODE_GCM, nonce=enc[:12]).decrypt_and_verify(
        enc[12:-16], enc[-16:]
    )
    print("flag:", flag.decode())


if __name__ == "__main__":
    solve()

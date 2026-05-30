kA = [0x13, 0x37, 0xC0, 0xDE]
kB = [0x42, 0x99, 0xAB]
KEY = kA + kB
ORDER = [
    25,
    14,
    27,
    4,
    28,
    2,
    15,
    26,
    5,
    16,
    3,
    12,
    21,
    10,
    23,
    0,
    13,
    24,
    11,
    22,
    1,
    29,
    31,
    8,
    17,
    6,
    19,
    30,
    9,
    20,
    7,
    18,
]
EXPECT = [
    182,
    117,
    178,
    34,
    63,
    164,
    197,
    227,
    104,
    248,
    213,
    241,
    207,
    8,
    58,
    130,
    73,
    210,
    235,
    95,
    83,
    134,
    227,
    84,
    25,
    240,
    123,
    70,
    175,
    122,
    148,
    220,
]


def rotr3(x):
    return ((x >> 3) | (x << 5)) & 0xFF


transformed = [0] * 32
for i in range(len(ORDER)):
    transformed[ORDER[i]] = EXPECT[i]

flagBytes = []

for i in range(32):
    v = rotr3(transformed[i])
    v = (v - (i * 7)) % 256
    if v < 0:
        v += 256
    v = v ^ KEY[i % len(KEY)]
    flagBytes.append(chr(v))

print("hasil : ")
print("".join(flagBytes))

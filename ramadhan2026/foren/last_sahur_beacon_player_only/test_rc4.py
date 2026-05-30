def rc4_key_stream(key, length):
    print(f"Key used: {key}")
    S = list(range(256))
    j = 0
    for i in range(256):
        j = (j + S[i] + key[i % len(key)]) % 256
        S[i], S[j] = S[j], S[i]
    
    i = 0
    j = 0
    stream = bytearray()
    for _ in range(length):
        i = (i + 1) % 256
        j = (j + S[i]) % 256
        S[i], S[j] = S[j], S[i]
        stream.append(S[(S[i] + S[j]) % 256])
    return stream

print('RC4 stream for Sah3urBeaconKey!:', rc4_key_stream(b'Sah3urBeaconKey!', 16))

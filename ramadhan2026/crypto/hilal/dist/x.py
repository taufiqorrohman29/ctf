from Crypto.Util.number import long_to_bytes

N = int(input("N: "))
e = int(input("e: "))
c = int(input("c: "))

def nth_root(x, n):
    low, high = 0, x
    while low <= high:
        mid = (low + high) // 2
        if mid**n == x:
            return mid
        elif mid**n < x:
            low = mid + 1
        else:
            high = mid - 1
    return low

for i in range(4000):
    m = nth_root(i * N + c, e)
    if pow(m, e, N) == c:
        try:
            flag = long_to_bytes(m).decode('utf-8')
            if 'pico' in flag or '{' in flag:  # Deteksi pola flag umum
                print(f"Flag : {flag}")
                break
        except:
            continue
else:
    print("Flag tidak ditemukan dalam rentang 0-3999")

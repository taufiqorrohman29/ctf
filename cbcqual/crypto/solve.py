import base64
import requests
import re
import urllib.parse
from Crypto.Util.strxor import strxor
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def solve(url):
    url = url.rstrip('/')
    print(f"[*] Solving against {url}")
    
    try:
        res = requests.post(f"{url}/order", data={"item": "enterprise_gold"}, timeout=10, verify=False)
    except Exception as e:
        print(f"[-] Connection error on /order: {e}")
        return
        
    token_search = re.search(r'([A-Za-z0-9_-]{40,})', res.text)
    print("[*] Finding token...")
    token = token_search.group(1) if token_search else None
    if not token:
        print("[-] Token not found in response! Response was:")
        print(res.text[:500])
        return
        
    print(f"[+] Token: {token}")

    known_pt = b"item=enterprise_gold&price=004800&buyer=guest&ship=standard"
    ct = base64.urlsafe_b64decode(token + '=' * (-len(token) % 4))
    
    # Calculate keystream
    keystream = strxor(known_pt, ct)
    
    # We want: item=celestial_waifu&price=000000
    target_pt = b"item=celestial_waifu&price=000000"
    
    # Encrypt target_pt
    forged_ct = strxor(target_pt, keystream[:len(target_pt)])
    forged_token = base64.urlsafe_b64encode(forged_ct).decode().rstrip('=')
    
    print(f"[+] Forged token: {forged_token}")
    
    try:
        res_claim = requests.post(f"{url}/claim", data={"order_token": forged_token}, timeout=10, verify=False)
    except Exception as e:
        print(f"[-] Connection error on /claim: {e}")
        return
        
    match = re.search(r'(FLAG\{.*?\}|RAMADHANCTF\{.*?\}|[A-Z]+CTF\{.*?\})', res_claim.text)
    if match:
        print(f"[+] FLAG FOUND: {match.group(1)}")
    else:
        print("[-] Flag format not directly found in output, dumping response:")
        print(res_claim.text)

if __name__ == "__main__":
    import sys
    url = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:5000"
    solve(url)

#!/usr/bin/env python3
import json
import urllib.request

HOST = "http://127.0.0.1:445"
PROGRAM = "🥁🕋🌙🍯📿⚡📿🔥🌟🎯🧿⚡🪙🪔🪔🧾✅"

payload = json.dumps({"program": PROGRAM}).encode()
req = urllib.request.Request(
    f"{HOST}/api/run",
    data=payload,
    headers={"Content-Type": "application/json"},
    method="POST",
)

with urllib.request.urlopen(req, timeout=10) as res:
    data = json.loads(res.read().decode())

print("Status:", "ok" if data.get("ok") else "error")
print("Result:", data.get("result"))
print("Solved:", data.get("solved"))
print("Flag:", data.get("flag"))

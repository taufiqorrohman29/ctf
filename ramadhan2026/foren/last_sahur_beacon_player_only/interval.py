# save as analyze_ws.py
import csv, math, sys
from collections import Counter
import numpy as np

def entropy(b):
    if not b: return 0.0
    c = Counter(b)
    p = np.array(list(c.values()))/len(b)
    return -np.sum(p * np.log2(p))

times=[]
payloads=[]
with open('ws_stream40.csv','r') as f:
    for line in f:
        cols=line.strip().split('\t')
        if len(cols) < 6: continue
        t = float(cols[1])
        times.append(t)
        # websocket.payload is last column; if hex string, convert:
        payload_hex = cols[-1]
        try:
            payload = bytes.fromhex(payload_hex)
        except:
            payload = payload_hex.encode(errors='ignore')
        payloads.append(payload)

# intervals
intervals = np.diff(np.array(times))
print("n_packets:", len(times))
print("mean_interval:", np.mean(intervals) if len(intervals)>0 else None)
print("std_interval :", np.std(intervals) if len(intervals)>0 else None)

# FFT
if len(intervals) > 4:
    fft = np.fft.rfft(intervals - np.mean(intervals))
    freqs = np.fft.rfftfreq(len(intervals), d=np.mean(intervals))
    mag = np.abs(fft)
    peak_idx = np.argmax(mag[1:]) + 1
    print("dominant_freq (Hz):", freqs[peak_idx])
    print("dominant_period (s):", 1.0 / freqs[peak_idx] if freqs[peak_idx] > 0 else None)
else:
    print("Not enough intervals for FFT")

# payload entropy per packet
ents = [entropy(p) for p in payloads]
print("mean_payload_entropy:", np.mean(ents))
print("std_payload_entropy :", np.std(ents))
# peek some low-entropy / high-entropy payloads
low_idx = np.argsort(ents)[:5]
high_idx = np.argsort(ents)[-5:]
print("low entropy sample indices:", low_idx.tolist())
print("high entropy sample indices:", high_idx.tolist())

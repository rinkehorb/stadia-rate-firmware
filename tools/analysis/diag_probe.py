#!/usr/bin/env python3
"""Capture diagonal frames: report frames where both stick offsets are large.

Usage: python diag_probe.py [seconds]
Push the stick to diagonals during the window; frames with |ox|>=100 and
|oy|>=100 are printed to confirm the square envelope keeps both axes large.
"""
import hid
import sys
import time

VID, PID = 0x18D1, 0x9400
CENTER = 128
seconds = int(sys.argv[1]) if len(sys.argv) > 1 else 15

devs = [d for d in hid.enumerate(VID, PID)]
h = hid.device()
for d in devs:
    try:
        h.open_path(d["path"])
        break
    except Exception as e:
        print("open fail", e)
else:
    sys.exit("cannot open")
h.set_nonblocking(1)

frames = []
t0 = time.perf_counter_ns()
end = t0 + seconds * 1_000_000_000
print(f"listening {seconds}s ... push diagonals")
while True:
    r = h.read(64)
    if r and len(r) >= 8 and r[0] == 3:
        lx, ly, rx, ry = r[4] - CENTER, r[5] - CENTER, r[6] - CENTER, r[7] - CENTER
        frames.append((lx, ly, rx, ry))
    if time.perf_counter_ns() >= end:
        break
h.close()

def report(name, ax, ay):
    pairs = list(zip(ax, ay))
    diag = [(x, y) for x, y in pairs if abs(x) >= 100 and abs(y) >= 100]
    if diag:
        worst = min(diag, key=lambda p: min(abs(p[0]), abs(p[1])))
        best = max(diag, key=lambda p: min(abs(p[0]), abs(p[1])))
        print(f"{name}: diagonal frames={len(diag)}  worst={worst}  best={best}")
    top = sorted(pairs, key=lambda p: min(abs(p[0]), abs(p[1])), reverse=True)[:5]
    print(f"{name}: top by min|off| = {top}")

lx = [f[0] for f in frames]
ly = [f[1] for f in frames]
rx = [f[2] for f in frames]
ry = [f[3] for f in frames]
report("L", lx, ly)
report("R", rx, ry)
print(f"total frames={len(frames)}")

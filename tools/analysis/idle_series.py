#!/usr/bin/env python3
"""Idle capture with the full per-axis histogram and a time series."""
import statistics
import sys
import time
from collections import Counter

import hid

VID, PID = 0x18d1, 0x9400
AXES = {4: "LX", 5: "LY", 6: "RX", 7: "RY"}
CENTER = 128
DURATION = float(sys.argv[1]) if len(sys.argv) > 1 else 25

devs = [d for d in hid.enumerate(VID, PID) if d["usage_page"] == 0x01]
if not devs:
    sys.exit("no gamepad")
h = hid.device()
h.open_path(devs[0]["path"])
h.set_nonblocking(0)

counts = {o: Counter() for o in AXES}
series = []
t0 = time.perf_counter()
while time.perf_counter() - t0 < DURATION:
    r = h.read(64, 200)
    if not r or len(r) < 10:
        continue
    t = time.perf_counter() - t0
    for o in AXES:
        counts[o][r[o] - CENTER] += 1
    series.append((t, r[4] - CENTER, r[5] - CENTER, r[6] - CENTER, r[7] - CENTER))
h.close()

with open("idle_series.csv", "w", encoding="utf-8") as f:
    f.write("t,LX,LY,RX,RY\n")
    for row in series:
        f.write(f"{row[0]:.4f},{row[1]},{row[2]},{row[3]},{row[4]}\n")

print(f"samples={len(series)} window={DURATION}s")
for o, name in AXES.items():
    c = counts[o]
    vals = list(c.elements())
    top = c.most_common(8)
    print(f"\n{name}: distinct={len(c)} min={min(vals):+d} max={max(vals):+d} "
          f"median={statistics.median(vals):+.1f} mean={statistics.mean(vals):+.2f} "
          f"stdev={statistics.pstdev(vals):.2f}")
    print(f"   top bins: {top}")

print("\nLX / LY over time (every 1.0 s)")
nxt = 0.0
for t, lx, ly, rx, ry in series:
    if t >= nxt:
        print(f"  t={t:5.2f}  LX={lx:+4d}  LY={ly:+4d}  RX={rx:+4d}  RY={ry:+4d}")
        nxt += 1.0

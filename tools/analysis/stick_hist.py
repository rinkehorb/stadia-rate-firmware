#!/usr/bin/env python3
"""Histogram + time series of the raw stick bytes, to separate 'slow motion'
values from 'fast transit' values."""
import sys
import time
from collections import Counter

import hid

VID, PID = 0x18d1, 0x9400
AXES = {4: "LX", 5: "LY", 6: "RX", 7: "RY"}
TRIG = {8: "LT", 9: "RT"}
CENTER = 128
IDLE = int(sys.argv[1]) if len(sys.argv) > 1 else 5
MOVE = int(sys.argv[2]) if len(sys.argv) > 2 else 25
OUT = sys.argv[3] if len(sys.argv) > 3 else "stick_hist.txt"

devs = [d for d in hid.enumerate(VID, PID) if d["usage_page"] == 0x01]
if not devs:
    sys.exit("no gamepad; wake it first")
h = hid.device()
h.open_path(devs[0]["path"])
h.set_nonblocking(0)

idle_counts = {o: Counter() for o in AXES}
move_counts = {o: Counter() for o in AXES}
series = []
lines = []


def emit(s=""):
    print(s)
    lines.append(s)


def run(seconds, counts, keep_series=False):
    t0 = time.perf_counter()
    while time.perf_counter() - t0 < seconds:
        r = h.read(64, 200)
        if not r or len(r) < 10:
            continue
        for o in AXES:
            counts[o][r[o] - CENTER] += 1
        if keep_series:
            series.append((round(time.perf_counter() - t0, 4),
                           r[4] - CENTER, r[5] - CENTER, r[6] - CENTER, r[7] - CENTER))


emit(f"[A] idle {IDLE}s")
run(IDLE, idle_counts)
emit("[B] move")
run(MOVE, move_counts, keep_series=True)

emit("\n===== idle distribution (count per offset) =====")
for o, name in AXES.items():
    items = sorted(idle_counts[o].items())
    emit(f"{name}: {items[:12]}{' ...' if len(items) > 12 else ''}")
    emit(f"     distinct={len(items)} total={sum(idle_counts[o].values())}")

emit("\n===== move distribution, |offset| <= 40 =====")
for o, name in AXES.items():
    c = move_counts[o]
    row = " ".join(f"{k:+d}:{c[k]}" for k in range(-40, 41) if c[k])
    emit(f"{name}: {row}")
    emit(f"     distinct={len(c)} total={sum(c.values())}")

h.close()

with open("stick_series.csv", "w", encoding="utf-8") as f:
    f.write("t,LX,LY,RX,RY\n")
    for row in series:
        f.write(",".join(str(v) for v in row) + "\n")

with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")
print(f"\nwritten {OUT} and stick_series.csv ({len(series)} rows)")

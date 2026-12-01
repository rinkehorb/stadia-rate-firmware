#!/usr/bin/env python3
"""Long capture that survives unplug/replug.

Collects the four stick bytes plus both triggers, re-opening the device whenever
it disappears. Writes a summary (min/max/near-centre offsets) to a text file.
"""
import sys
import time
from collections import Counter

import hid

VID, PID = 0x18d1, 0x9400
AXES = {4: "LX", 5: "LY", 6: "RX", 7: "RY"}
TRIG = {8: "LT", 9: "RT"}
CENTER = 128
DURATION = int(sys.argv[1]) if len(sys.argv) > 1 else 120
OUT = sys.argv[2] if len(sys.argv) > 2 else "stick_capture.txt"

offs = Counter()
per_axis_min = {o: 255 for o in AXES}
per_axis_max = {o: 0 for o in AXES}
trig_min = {o: 255 for o in TRIG}
trig_max = {o: 0 for o in TRIG}
samples = 0
reopens = 0
printed_gap = False


def open_dev():
    devs = [d for d in hid.enumerate(VID, PID) if d["usage_page"] == 0x01]
    if not devs:
        return None
    try:
        h = hid.device()
        h.open_path(devs[0]["path"])
        h.set_nonblocking(0)
        return h
    except Exception:
        return None


h = open_dev()
t0 = time.time()
last = time.time()
while time.time() - t0 < DURATION:
    if h is None:
        h = open_dev()
        if h:
            reopens += 1
        else:
            time.sleep(0.5)
            continue
    try:
        r = h.read(64, 200)
    except Exception:
        try:
            h.close()
        except Exception:
            pass
        h = None
        continue
    if r and len(r) >= 10:
        samples += 1
        last = time.time()
        for o in AXES:
            v = r[o]
            per_axis_min[o] = min(per_axis_min[o], v)
            per_axis_max[o] = max(per_axis_max[o], v)
            offs[v - CENTER] += 1
        for o in TRIG:
            trig_min[o] = min(trig_min[o], r[o])
            trig_max[o] = max(trig_max[o], r[o])
    elif time.time() - last > 1.5 and not printed_gap:
        # device silent: drop the handle and try to re-open
        printed_gap = True
        try:
            h.close()
        except Exception:
            pass
        h = None

if h:
    try:
        h.close()
    except Exception:
        pass

lines = []
lines.append(f"samples={samples} reopens={reopens} duration={DURATION}s")
if samples == 0:
    lines.append("NO REPORTS AT ALL")
else:
    for o, name in AXES.items():
        lo = per_axis_min[o] - CENTER
        hi = per_axis_max[o] - CENTER
        near = sorted({abs(k) for k in offs if k != 0})[:8]
        lines.append(f"{name}: min={per_axis_min[o]} max={per_axis_max[o]} off={lo:+d}..{hi:+d} nearest|off|={near}")
    for o, name in TRIG.items():
        lines.append(f"{name}: min={trig_min[o]} max={trig_max[o]}")
    near_all = sorted({k for k in offs if k != 0})
    small = [k for k in near_all if abs(k) <= 20]
    lines.append(f"offsets seen (|<=20|): {small}")

text = "\n".join(lines)
print(text)
with open(OUT, "w", encoding="utf-8") as f:
    f.write(text + "\n")

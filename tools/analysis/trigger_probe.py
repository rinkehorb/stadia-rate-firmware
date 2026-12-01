#!/usr/bin/env python3
"""Capture LT/RT raw trigger travel over time.

Report layout (id 3): hid[8]=LT, hid[9]=RT, unsigned 0..255.

Usage:
    python trigger_probe.py [seconds] [out.csv]

Procedure: hold still at start (baseline), then slowly squeeze each trigger
to the floor and release, repeat 2-3 times per trigger.
"""
import csv
import sys
import time

import hid

VID, PID = 0x18d1, 0x9400
LT, RT = 8, 9
SECONDS = int(sys.argv[1]) if len(sys.argv) > 1 else 25
OUT = sys.argv[2] if len(sys.argv) > 2 else "trigger_series.csv"

devs = [d for d in hid.enumerate(VID, PID) if d["usage_page"] == 0x01]
if not devs:
    sys.exit("controller not found")
h = hid.device()
h.open_path(devs[0]["path"])
h.set_nonblocking(0)

rows = []
t0 = time.perf_counter()
print(f"capturing {SECONDS}s ...")
while time.perf_counter() - t0 < SECONDS:
    r = h.read(64, 200)
    if r and len(r) >= 10:
        rows.append((time.perf_counter() - t0, r[LT], r[RT]))
h.close()

if not rows:
    sys.exit("no reports")

lt = [x[1] for x in rows]
rt = [x[2] for x in rows]

with open(OUT, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["t", "LT", "RT"])
    w.writerows(rows)


def summarize(name, vals):
    base_n = max(1, len(vals) // 10)
    base = sorted(vals[:base_n])[base_n // 2]
    vmin, vmax = min(vals), max(vals)
    # first index reaching 255
    sat = next((i for i, v in enumerate(vals) if v >= 255), None)
    after_sat = 0
    if sat is not None:
        after_sat = sum(1 for v in vals[sat:] if v >= 255)
    # distinct values in ascending order
    distinct = sorted(set(vals))
    print(f"\n=== {name} ===")
    print(f"  samples={len(vals)} baseline(median first 10%)={base}")
    print(f"  min={vmin} max={vmax}")
    print(f"  distinct values ({len(distinct)}): {distinct}")
    if sat is not None:
        print(f"  first >=255 at sample {sat} (t={rows[sat][0]:.2f}s); "
              f"saturated samples after that: {after_sat}")
    else:
        print("  never reached 255")


summarize("LT", lt)
summarize("RT", rt)
print(f"\nwrote {OUT} ({len(rows)} rows)")

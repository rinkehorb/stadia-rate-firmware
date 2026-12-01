#!/usr/bin/env python3
"""Clean test: idle rest value, then a very slow ramp.

Waits for the link to start streaming, records an untouched idle window, then a
slow ramp, and reports where the value first leaves centre plus how linear the
ramp is.
"""
import statistics
import sys
import time

import hid

VID, PID = 0x18d1, 0x9400
CENTER = 128
AXIS = 4  # left X
IDLE = float(sys.argv[1]) if len(sys.argv) > 1 else 8
RAMP = float(sys.argv[2]) if len(sys.argv) > 2 else 20

h = None
print("waiting for reports ...")
for _ in range(60):
    devs = [d for d in hid.enumerate(VID, PID) if d["usage_page"] == 0x01]
    if devs:
        try:
            h = hid.device()
            h.open_path(devs[0]["path"])
            h.set_nonblocking(0)
            if h.read(64, 300):
                print("link is streaming")
                break
            h.close()
            h = None
        except Exception:
            h = None
    time.sleep(0.5)
if h is None:
    sys.exit("no reports; wake the pad first")

idle_vals = []
print(f"[A] idle {IDLE}s - hands off")
t0 = time.perf_counter()
while time.perf_counter() - t0 < IDLE:
    r = h.read(64, 200)
    if r and len(r) >= 10:
        idle_vals.append(r[AXIS] - CENTER)

print(f"[B] ramp {RAMP}s")
ramp = []
t0 = time.perf_counter()
while time.perf_counter() - t0 < RAMP:
    r = h.read(64, 200)
    if r and len(r) >= 10:
        ramp.append((time.perf_counter() - t0, r[AXIS] - CENTER))
h.close()

with open("ramp_series.csv", "w", encoding="utf-8") as f:
    f.write("t,LX\n")
    for t, v in ramp:
        f.write(f"{t:.4f},{v}\n")

print("\n===== idle =====")
if idle_vals:
    print(f"samples={len(idle_vals)} distinct={sorted(set(idle_vals))}")
    print(f"min={min(idle_vals):+d} max={max(idle_vals):+d} "
          f"median={statistics.median(idle_vals):+.1f} "
          f"stdev={statistics.pstdev(idle_vals):.2f}")
else:
    print("no idle samples")

print("\n===== ramp profile =====")
if len(ramp) > 10:
    dts = [ramp[i][0] - ramp[i - 1][0] for i in range(1, len(ramp))]
    med = statistics.median(dts)
    print(f"samples={len(ramp)} median dt={med * 1000:.3f} ms -> {1 / med:.0f} Hz")
    first = next((i for i, (_, v) in enumerate(ramp) if v != 0), None)
    if first is not None:
        print(f"first non-zero offset {ramp[first][1]:+d} at t={ramp[first][0]:.3f}s")
    # sample the trajectory every 0.5 s
    print("t(s) -> LX offset")
    step = 0.5
    nxt = 0.0
    for t, v in ramp:
        if t >= nxt:
            print(f"  {t:5.2f}  {v:+4d}")
            nxt += step
else:
    print(f"only {len(ramp)} samples")

#!/usr/bin/env python3
"""Non-blocking tight-loop HID timestamp capture for accurate interval stats.

The blocking hidapi read does not return on this controller's interface, so we
poll in a tight non-blocking loop and stamp every report as it arrives.

Usage: python hid_rate_nb.py [seconds] [vid] [pid]
"""
import hid
import statistics
import sys
import time

VID = int(sys.argv[2], 16) if len(sys.argv) > 2 else 0x18D1
PID = int(sys.argv[3], 16) if len(sys.argv) > 3 else 0x9400
seconds = int(sys.argv[1]) if len(sys.argv) > 1 else 10

devs = [d for d in hid.enumerate(VID, PID)]
if not devs:
    print(f"no {VID:#06x}:{PID:#06x}")
    sys.exit(1)
for d in devs:
    print(f"dev if={d['interface_number']} usage={d['usage_page']:#04x}/{d['usage']:#04x} "
          f"name={d.get('product_string')!r}")

h = hid.device()
for d in devs:
    try:
        h.open_path(d["path"])
        print(f"opened if={d['interface_number']}")
        break
    except Exception as e:
        print("open fail", e)
else:
    sys.exit("cannot open")

h.set_nonblocking(1)

ts = []
start = time.perf_counter_ns()
end = start + seconds * 1_000_000_000
print(f"\nlistening {seconds}s ...")
while True:
    r = h.read(64)
    if r:
        ts.append(time.perf_counter_ns())
    if time.perf_counter_ns() >= end:
        break
h.close()

if len(ts) < 2:
    print(f"\nonly {len(ts)} reports")
    sys.exit(0)

dts = [(ts[i] - ts[i - 1]) / 1_000_000 for i in range(1, len(ts))]
span = (ts[-1] - ts[0]) / 1_000_000_000
hz = len(ts) / span
print("\n===== result =====")
print(f"reports: {len(ts)}  span: {span:.2f}s  avg rate: {hz:.1f} Hz")
print(f"interval(ms) median: {statistics.median(dts):.3f}  mean: {statistics.mean(dts):.3f}  "
      f"min: {min(dts):.3f}  max: {max(dts):.3f}")
ds = sorted(dts)
print(f"p95 interval: {ds[int(len(ds) * 0.95)]:.3f} ms")
mad = statistics.median([abs(d - statistics.median(dts)) for d in dts])
print(f"jitter MAD: {mad:.3f} ms")
buckets = {"<=0.5": 0, "0.5-1.5": 0, "1.5-3": 0, "3-6": 0, "6-10": 0, ">10": 0}
for d in dts:
    if d <= 0.5:
        buckets["<=0.5"] += 1
    elif d <= 1.5:
        buckets["0.5-1.5"] += 1
    elif d <= 3:
        buckets["1.5-3"] += 1
    elif d <= 6:
        buckets["3-6"] += 1
    elif d <= 10:
        buckets["6-10"] += 1
    else:
        buckets[">10"] += 1
print("interval dist(ms):", buckets)

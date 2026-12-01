#!/usr/bin/env python3
import hid, time, sys

vid, pid = 0x18d1, 0x9400
devs = [d for d in hid.enumerate(vid, pid)]
h = hid.device()
for d in devs:
    try:
        h.open_path(d["path"]); print("opened if", d["interface_number"]); break
    except Exception as e:
        print("open fail", e)
else:
    sys.exit("cannot open")

h.set_nonblocking(1)
end = time.time() + 10
n = 0
t0 = None
last = None
while time.time() < end:
    try:
        r = h.read(64)
    except Exception as e:
        print("read err", e); break
    if r:
        now = time.perf_counter_ns()
        if t0 is None: t0 = now
        last = now; n += 1
        if n <= 5:
            print(f"  #{n} len={len(r)} head={list(r[:8])}")
    else:
        time.sleep(0.001)
print(f"reports={n} span={(last-t0)/1e9 if t0 else 0:.2f}s")
h.close()

"""Reconstruct the stick path from the captured series: report rate, dwell
segments and the size of the first jump out of each resting position."""
import statistics
import sys
from pathlib import Path

rows = []
p = Path(sys.argv[1] if len(sys.argv) > 1 else "stick_series.csv")
for line in p.read_text(encoding="utf-8").splitlines()[1:]:
    t, lx, ly, rx, ry = line.split(",")
    rows.append((float(t), int(lx), int(ly), int(rx), int(ry)))

print(f"rows={len(rows)}")

dts = [rows[i][0] - rows[i - 1][0] for i in range(1, len(rows))]
if dts:
    med = statistics.median(dts)
    print(f"median dt = {med * 1000:.3f} ms  ->  {1 / med:.1f} Hz" if med else "median dt = 0")
    print(f"dt min {min(dts) * 1000:.3f} max {max(dts) * 1000:.3f} ms")

# dwell segments on (LX, LY)
segs = []
cur = None
start = rows[0][0] if rows else 0
for r in rows:
    key = (r[1], r[2])
    if cur is None or key != cur[0]:
        if cur is not None:
            segs.append((cur[0], start, r[0] - start, cur[1]))
        cur = (key, 1)
        start = r[0]
    else:
        cur = (key, cur[1] + 1)
if cur is not None and rows:
    segs.append((cur[0], start, rows[-1][0] - start, cur[1]))

segs.sort(key=lambda s: -s[2])
print("\nlongest dwell segments on (LX,LY)  offset, duration, count")
for key, t0, dur, cnt in segs[:15]:
    print(f"  LX={key[0]:+4d} LY={key[1]:+4d}   t={t0:6.2f}s dur={dur * 1000:7.1f}ms  samples={cnt}")

# first transitions out of the resting cluster
print("\nLX value transitions (value -> next value: count)")
trans = {}
for i in range(1, len(rows)):
    a, b = rows[i - 1][1], rows[i][1]
    if a != b:
        trans[(a, b)] = trans.get((a, b), 0) + 1
near = {k: v for k, v in trans.items() if abs(k[0]) <= 20 and abs(k[1]) <= 20}
for k in sorted(near, key=lambda k: -near[k])[:20]:
    print(f"  {k[0]:+4d} -> {k[1]:+4d} : {near[k]}")

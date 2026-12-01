#!/usr/bin/env python3
"""量化 Stadia 摇杆原始字节：静置噪声 + 全程扫描的偏移直方图。

原厂报告(id=3)：[4]LX [5]LY [6]RX [7]RY，1..255，中点128；[8]LT [9]RT。
输出同时写一份到 stick_probe_result.txt，便于离线分析。
"""
import hid
import sys
import time
from collections import Counter

VID, PID = 0x18d1, 0x9400
STILL = int(sys.argv[1]) if len(sys.argv) > 1 else 4
ACTIVE = int(sys.argv[2]) if len(sys.argv) > 2 else 40
OUT = sys.argv[3] if len(sys.argv) > 3 else "stick_probe_result.txt"

AXES = {4: "LX", 5: "LY", 6: "RX", 7: "RY"}
TRIG = {8: "LT", 9: "RT"}
CENTER = 128

devs = [d for d in hid.enumerate(VID, PID) if d["usage_page"] == 0x01]
if not devs:
    sys.exit("no 18d1:9400 gamepad")
h = hid.device()
h.open_path(devs[0]["path"])
h.set_nonblocking(0)

lines = []


def emit(s=""):
    print(s)
    lines.append(s)


class Stat:
    def __init__(self):
        self.min = 255
        self.max = 0
        self.off = Counter()
        self.n = 0

    def feed(self, v, centered=True):
        self.min = min(self.min, v)
        self.max = max(self.max, v)
        self.n += 1
        if centered:
            self.off[v - CENTER] += 1


def capture(seconds, st):
    end = time.perf_counter() + seconds
    while time.perf_counter() < end:
        r = h.read(64, 200)
        if r and len(r) >= 10:
            for off in st:
                st[off].feed(r[off])


def dump(st, title):
    emit(f"\n===== {title} =====")
    emit(f"{'axis':5}{'min':>5}{'max':>5}{'lo':>6}{'hi':>6}{'samples':>9}   nearest nonzero offsets")
    for off, name in AXES.items():
        s = st[off]
        if not s.n:
            emit(f"{name:5}(none)")
            continue
        nz = sorted(o for o in s.off if o != 0)
        near = nz[:6] if nz else []
        emit(f"{name:5}{s.min:>5}{s.max:>5}{s.min-CENTER:>6}{s.max-CENTER:>6}{s.n:>9}   {near}")
    for off, name in TRIG.items():
        s = st[off]
        if not s.n:
            continue
        emit(f"{name:5}{s.min:>5}{s.max:>5}{'':>6}{'':>6}{s.n:>9}   (trigger, raw)")


def gaps(st):
    emit("\n===== 中心空洞（偏移 1..40 是否真的出现过） =====")
    for off, name in AXES.items():
        s = st[off]
        if not s.n:
            continue
        present = sorted(o for o in s.off if 0 < abs(o) <= 40)
        # 合并正负
        near = sorted({abs(o) for o in present})
        missing = [k for k in range(1, 41) if k not in near]
        emit(f"{name}: 观测到的 |偏移| 最小6个 = {near[:6]}")
        emit(f"{name}: 1..40 中未出现的 |偏移| = {missing}")


st_still = {off: Stat() for off in list(AXES) + list(TRIG)}
emit(f"[A] still {STILL}s")
capture(STILL, st_still)
dump(st_still, "静置稳态")
gaps(st_still)

emit(f"\n[B] active sweep {ACTIVE}s")
st_act = {off: Stat() for off in list(AXES) + list(TRIG)}
capture(ACTIVE, st_act)
dump(st_act, "扫描全程")
gaps(st_act)

h.close()
with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(lines))
print(f"\nwritten {OUT}")

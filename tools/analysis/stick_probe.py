#!/usr/bin/env python3
"""量化 Stadia 手柄摇杆/扳机的原始字节分布，用于定固件层死区阈值。

原厂报告(id=3)布局（来自上游 stadia_xinput.c）：
    [4] LX  [5] LY  [6] RX  [7] RY   8-bit，范围 1..255，中点 128
    [8] LT  [9] RT                   8-bit 无符号，0=松开 255=扣满

用法:
    python stick_probe.py [静止秒数] [活动秒数] [vid] [pid]

阶段 A：手柄静置不动，记录各轴稳态值与噪声漂移范围。
阶段 B：按提示缓慢把左/右摇杆推到各方向最大、再扣满扳机，记录
        每轴 min/max、离开中点的最小非零偏移（起步阈值）。
"""
import hid
import sys
import time

VID = int(sys.argv[3], 16) if len(sys.argv) > 3 else 0x18d1
PID = int(sys.argv[4], 16) if len(sys.argv) > 4 else 0x9400
STILL = int(sys.argv[1]) if len(sys.argv) > 1 else 3
ACTIVE = int(sys.argv[2]) if len(sys.argv) > 2 else 15

AXES = {4: "LX", 5: "LY", 6: "RX", 7: "RY"}
TRIG = {8: "LT", 9: "RT"}
CENTER = 128

devs = [d for d in hid.enumerate(VID, PID) if d["usage_page"] == 0x01]
if not devs:
    print(f"未找到 {VID:#06x}:{PID:#06x} HID 手柄")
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
h.set_nonblocking(0)


def new_stats():
    return {off: {"min": 255, "max": 0, "vals": set(), "first_off": None,
                  "n": 0, "noncenter": 0} for off in list(AXES) + list(TRIG)}


def feed(st, r):
    for off in st:
        v = r[off]
        s = st[off]
        s["min"] = min(s["min"], v)
        s["max"] = max(s["max"], v)
        s["vals"].add(v)
        s["n"] += 1
        if off in AXES:
            o = v - CENTER
            if o != 0:
                s["noncenter"] += 1
                if s["first_off"] is None or abs(o) < abs(s["first_off"]):
                    s["first_off"] = o


def report(st, label):
    print(f"\n===== {label} =====")
    print(f"{'轴':4} {'min':>4} {'max':>4} {'偏移范围':>10} {'非中点占比':>10} {'最小非零偏移':>12}  取值数")
    for off, name in {**AXES, **TRIG}.items():
        s = st[off]
        if s["n"] == 0:
            print(f"{name:4} (无数据)")
            continue
        lo, hi = s["min"] - CENTER, s["max"] - CENTER
        spread = f"{lo:+d}..{hi:+d}"
        nz = f"{s['noncenter'] / s['n'] * 100:.1f}%" if off in AXES else "-"
        fo = f"{s['first_off']:+d}" if s["first_off"] is not None else "-"
        print(f"{name:4} {s['min']:>4} {s['max']:>4} {spread:>10} {nz:>10} {fo:>12}  {len(s['vals'])}")


# 阶段 A：静置
print(f"\n[阶段 A] 静置 {STILL}s，别碰摇杆/扳机 ...")
still = new_stats()
end = time.perf_counter() + STILL
while time.perf_counter() < end:
    r = h.read(64, 200)
    if r:
        feed(still, r)
report(still, "静置稳态（噪声 / 是否恒为中点）")

# 阶段 B：活动
print(f"\n[阶段 B] 接下来 {ACTIVE}s：缓慢把左/右摇杆推到上/下/左/右/对角最大，再扣满两个扳机。")
time.sleep(1)
active = new_stats()
end = time.perf_counter() + ACTIVE
while time.perf_counter() < end:
    r = h.read(64, 200)
    if r:
        feed(active, r)
report(active, "活动扫描（满程极值 / 起步阈值）")

h.close()
print("\n说明：偏移范围以中点 128 为 0；最小非零偏移即离开中点后最早出现的幅值，")
print("可作为原厂物理/软件死区下限的参考。")

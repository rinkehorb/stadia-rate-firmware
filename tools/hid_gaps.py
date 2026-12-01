#!/usr/bin/env python3
"""诊断报告到达的停顿：列出所有大于阈值的间隔及其发生时刻，判断是否周期性。

用法: python hid_gaps.py [秒数] [阈值ms]
"""
import ctypes
import hid
import sys
import time

# 抬高进程优先级并拉高系统定时器精度，排除主机调度造成的采样停顿
try:
    k32 = ctypes.WinDLL("kernel32")
    k32.SetPriorityClass(k32.GetCurrentProcess(), 0x00000080)  # HIGH_PRIORITY_CLASS
    k32.timeBeginPeriod(1)
except Exception as e:
    print(f"（提优先级失败: {e}）")

VID, PID = 0x18d1, 0x9400
seconds = int(sys.argv[1]) if len(sys.argv) > 1 else 20
thresh = float(sys.argv[2]) if len(sys.argv) > 2 else 5.0

devs = list(hid.enumerate(VID, PID))
if not devs:
    sys.exit("未找到设备")
h = hid.device()
h.open_path(devs[0]["path"])
h.set_nonblocking(0)

ts = []
start = time.perf_counter_ns()
end = start + seconds * 1_000_000_000
print(f"监听 {seconds}s，阈值 {thresh}ms ...")
while True:
    r = h.read(64, 100)
    if r:
        ts.append(time.perf_counter_ns())
    if time.perf_counter_ns() >= end:
        break
h.close()

if len(ts) < 2:
    sys.exit("报告太少")

t0 = ts[0]
span = (ts[-1] - t0) / 1e9
print(f"\n总数 {len(ts)}  跨度 {span:.2f}s  平均 {len(ts)/span:.1f} Hz")

print(f"\n大于 {thresh}ms 的停顿：")
gaps = []
prev = ts[0]
for t in ts[1:]:
    d = (t - prev) / 1e6
    if d > thresh:
        at = (prev - t0) / 1e6
        gaps.append((at, d))
        print(f"  发生在 {at:9.1f} ms 处，停顿 {d:7.2f} ms")
    prev = t

print(f"\n停顿总数 {len(gaps)}")
if len(gaps) >= 2:
    ats = [g[0] for g in gaps]
    diffs = [ats[i] - ats[i-1] for i in range(1, len(ats))]
    import statistics
    print(f"停顿发生间隔: 中位 {statistics.median(diffs):.1f} ms  "
          f"均值 {statistics.mean(diffs):.1f} ms  "
          f"min {min(diffs):.1f}  max {max(diffs):.1f}")
    lost = sum(g[1] - 1.0 for g in gaps)
    print(f"停顿累计损失约 {lost:.0f} ms，占总时长 {lost/(span*1000)*100:.2f}%")
    normal = len(ts) - len(gaps)
    normal_span = span * 1000 - sum(g[1] for g in gaps)
    print(f"扣掉停顿后的稳态速率: {normal / (normal_span/1000):.1f} Hz")

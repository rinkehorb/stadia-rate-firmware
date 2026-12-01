#!/usr/bin/env python3
import struct, os, glob

base = r"E:\work\doubao work\stadia\Stadia-Xbox-Firmware\StadiaController-main\stadiatool\data"
prod = open(os.path.join(base, "bruce_pvt_a_prod_signed.bin"), "rb").read()

target = 337784  # 当前手柄读到的 bruce build
le = struct.pack("<I", target)
print(f"version {target} = LE bytes {le.hex()}")
idx = 0
hits = []
while True:
    i = prod.find(le, idx)
    if i < 0: break
    hits.append(i); idx = i+1
print("occurrences in prod_signed:", [hex(h) for h in hits])

# 也扫一下常见相邻版本号区间，看版本字段大概长什么样
for v in [320480, 337784, 330000, 340000]:
    b = struct.pack("<I", v)
    i = prod.find(b)
    print(f"  ver {v}: {hex(i) if i>=0 else 'not found'}")

# 原厂 report map 段 0xDE59E 起，dump 前 96 字节看 usage page
seg = prod[0xDE59E:0xDE59E+96]
print("\nprod map segment @0xDE59E:", seg.hex())
# 找 Audio usage page 0x09? 实际音频 HID page；打印出现的 usage page 首字节
print("\n0x0c(Consumer)/0x09(Button)/0x01(GD) 出现位置扫描")

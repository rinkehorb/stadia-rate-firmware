#!/usr/bin/env python3
import sys, hashlib
from pathlib import Path

prod = Path(sys.argv[1]).read_bytes()
rate = Path(sys.argv[2]).read_bytes()
assert len(prod) == len(rate) == 1050984

diff = [i for i,(a,b) in enumerate(zip(prod,rate)) if a!=b]
print(f"differing bytes: {len(diff)}")

# group contiguous
blocks=[]
if diff:
    s=p=diff[0]
    for i in diff[1:]:
        if i==p+1: p=i; continue
        blocks.append((s,p)); s=p=i
    blocks.append((s,p))
for s,e in blocks:
    print(f"  0x{s:06X}..0x{e:06X} ({e-s+1} B)")

# must-keep-stock regions (disguise / untouched hooks)
checks = {
    "PnP cache 0x60081574": 0x60081574-0x60040000,
    "report ref 0x6012639B": 0x6012639B-0x60040000,
    "Xbox PnP 0x60126561": 0x60126561-0x60040000,
    "series map 0x6011E59E": 0x6011E59E-0x60040000,
    "ble_send hook 0x6004C1D8": 0x6004C1D8-0x60040000,
    "usb_receive hook 0x60058C0C": 0x60058C0C-0x60040000,
    "ble_receive hook 0x6008144C": 0x6008144C-0x60040000,
    "ble tail 0x600DF4F0": 0x600DF4F0-0x60040000,
}
print("\n--- must stay stock ---")
for name,off in checks.items():
    same = prod[off:off+4] == rate[off:off+4]
    print(f"  {'OK ' if same else 'DIFF'} {name}")

print("\nprod  sha", hashlib.sha256(prod).hexdigest()[:16])
print("rate  sha", hashlib.sha256(rate).hexdigest()[:16])

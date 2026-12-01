#!/usr/bin/env python3
import sys, struct
from pathlib import Path

b = Path(sys.argv[1]).read_bytes()
FLASH_BASE = 0x60040000
tables = {
    "80B ": (0x6011E45A, 80),
    "40B ": (0x6011E4AA, 40),
    "204B": (0x6011E4D2, 204),
    "287B": (0x6011E59E, 287),
}
data = {}
for k,(a,n) in tables.items():
    data[k] = b[a-FLASH_BASE:a-FLASH_BASE+n]

def walk(tag, blob):
    p=0; print(f"\n--- {tag} len={len(blob)}")
    while p < len(blob):
        ln=blob[p]; typ=blob[p+1]
        if ln==0: break
        if typ==4:
            print(f"  +{p:3d} IF  bNum={blob[p+2]} alt={blob[p+3]} bEP={blob[p+4]} class=0x{blob[p+5]:02x}")
        elif typ==5:
            print(f"  +{p:3d} EP  0x{blob[p+2]:02x} attr=0x{blob[p+3]:02x} mps={blob[p+4]|blob[p+5]<<8} iv={blob[p+6]}")
        else:
            print(f"  +{p:3d} type=0x{typ:02x} len={ln}")
        p+=ln

for k,blob in data.items():
    walk(k, blob)

# diff 204 vs 287
a=data["204B"]; c=data["287B"]
print("\n--- 204B vs 287B byte diff (common prefix)")
for i in range(min(len(a),len(c))):
    if a[i]!=c[i]:
        print(f"  off {i}: 204=0x{a[i]:02x} 287=0x{c[i]:02x}")

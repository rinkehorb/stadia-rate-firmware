#!/usr/bin/env python3
import sys
from pathlib import Path
b = Path(sys.argv[1]).read_bytes()
FLASH = 0x60040000

def walk(addr, label):
    blob = b[addr-FLASH:addr-FLASH+0x200]
    total = blob[2] | (blob[3] << 8)
    i = 0
    print(f"\n== {label} @{addr:#x} wTotalLength={total}")
    while i < total:
        ln, typ = blob[i], blob[i+1]
        if ln == 0: break
        if typ == 5:
            print(f"   EP 0x{blob[i+2]:02x} attr=0x{blob[i+3]:02x} "
                  f"mps={blob[i+4]|(blob[i+5]<<8)} iv={blob[i+6]} (iv@{i+6})")
        i += ln

walk(0x6011E45A, "80B")
walk(0x6011E4D2, "204B")
walk(0x6011E59E, "287B")

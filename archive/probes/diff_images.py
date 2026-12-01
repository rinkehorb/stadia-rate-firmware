#!/usr/bin/env python3
"""List contiguous diff blocks between prod and vibfix / xbox."""
from pathlib import Path
import hashlib

DATA = Path(r"E:\work\doubao work\stadia\Stadia-Xbox-Firmware\StadiaController-main\stadiatool\data")
prod = (DATA / "bruce_pvt_a_prod_signed.bin").read_bytes()
vib  = (DATA / "bruce_pvt_stadia_vibration_fix.EXPERIMENTAL-INVALID-SIGNATURE.bin").read_bytes()
xb   = (DATA / "bruce_pvt_xbox.EXPERIMENTAL-INVALID-SIGNATURE.bin").read_bytes()

def blocks(a, b, label):
    diff = [i for i,(x,y) in enumerate(zip(a,b)) if x!=y]
    print(f"=== {label}: {len(diff)} bytes differ")
    if not diff: return
    start=prev=diff[0]
    for i in diff[1:]:
        if i==prev+1: prev=i; continue
        print(f"  0x{start:06X}..0x{prev:06X}  ({prev-start+1} B)")
        start=prev=i
    print(f"  0x{start:06X}..0x{prev:06X}  ({prev-start+1} B)")

blocks(prod, vib, "vibfix vs prod")
blocks(prod, xb,  "xbox  vs prod")

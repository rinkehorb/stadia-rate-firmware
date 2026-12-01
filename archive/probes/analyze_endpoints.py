#!/usr/bin/env python3
"""Scan stock / vibfix / xbox images for USB endpoint descriptors (type 0x05)."""
import hashlib
from pathlib import Path

DATA = Path(r"E:\work\doubao work\stadia\Stadia-Xbox-Firmware\StadiaController-main\stadiatool\data")
FLASH_BASE = 0x60040000

files = {
    "prod":  DATA / "bruce_pvt_a_prod_signed.bin",
    "vibfix": DATA / "bruce_pvt_stadia_vibration_fix.EXPERIMENTAL-INVALID-SIGNATURE.bin",
    "xbox":  DATA / "bruce_pvt_xbox.EXPERIMENTAL-INVALID-SIGNATURE.bin",
}

def endpoint_descriptors(img: bytes):
    out = []
    i = 0
    while i < len(img) - 6:
        bLength, bType = img[i], img[i+1]
        if bLength == 7 and bType == 0x05:
            addr = img[i+2]; attr = img[i+3]
            mps = img[i+4] | (img[i+5] << 8)
            interval = img[i+6]
            out.append((i, FLASH_BASE + i, addr, attr, mps, interval))
        i += 1
    return out

for tag, p in files.items():
    img = p.read_bytes()
    print(f"=== {tag}  sha256={hashlib.sha256(img).hexdigest()[:16]}  len={len(img)}")
    for off, addr, ep, attr, mps, iv in endpoint_descriptors(img):
        print(f"  off=0x{off:06X} addr=0x{addr:08X} ep=0x{ep:02X} attr=0x{attr:02X} mps={mps:3d} bInterval={iv}")

#!/usr/bin/env python3
"""Parse USB config descriptor chains in prod image: walk bLength and list endpoints."""
from pathlib import Path

DATA = Path(r"E:\work\doubao work\stadia\Stadia-Xbox-Firmware\StadiaController-main\stadiatool\data")
b = (DATA / "bruce_pvt_a_prod_signed.bin").read_bytes()
FLASH_BASE = 0x60040000

# find every config header (bLength=9, type=2) in descriptor region
region_s = 0x6011E400 - FLASH_BASE
region_e = 0x6011E800 - FLASH_BASE
for off in range(region_s, region_e):
    if b[off] == 9 and b[off+1] == 2:
        addr = FLASH_BASE + off
        total = b[off+2] | (b[off+3] << 8)
        nint = b[off+4]
        print(f"\n=== config @ {addr:08x}  wTotalLength={total}  numInterfaces={nint}")
        p = off
        end = off + total
        i = 0
        while p < end and p < len(b):
            ln = b[p]; typ = b[p+1]
            if ln == 0: break
            if typ == 4:  # interface
                print(f"  {FLASH_BASE+p:08x} IF  bNum={b[p+2]} bAlt={b[p+3]} bEP={b[p+4]} class=0x{b[p+5]:02x}")
            elif typ == 5:  # endpoint
                ep = b[p+2]; attr = b[p+3]; mps = b[p+4] | (b[p+5]<<8); iv = b[p+6]
                print(f"  {FLASH_BASE+p:08x} EP  ep=0x{ep:02x} attr=0x{attr:02x} mps={mps} bInterval={iv}  (interval byte @ {FLASH_BASE+p+6:08x})")
            elif typ == 2:
                pass
            else:
                print(f"  {FLASH_BASE+p:08x} desc type=0x{typ:02x} len={ln}")
            p += ln
            i += 1

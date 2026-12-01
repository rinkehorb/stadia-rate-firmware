#!/usr/bin/env python3
"""Find references to the four stock config descriptor tables in prod image."""
import struct
from pathlib import Path

DATA = Path(r"E:\work\doubao work\stadia\Stadia-Xbox-Firmware\StadiaController-main\stadiatool\data")
b = (DATA / "bruce_pvt_a_prod_signed.bin").read_bytes()
FLASH_BASE = 0x60040000

tables = [0x6011E45A, 0x6011E4AA, 0x6011E4D2, 0x6011E59E]

for t in tables:
    needle = struct.pack("<I", t)
    refs = []
    start = 0
    while True:
        i = b.find(needle, start)
        if i < 0: break
        refs.append(FLASH_BASE + i)
        start = i + 1
    print(f"table {t:08x}: referenced at {[f'{r:08x}' for r in refs]}")

# Also search for low-half Thumb-adjacent addresses (literal may hold addr|1)
print("\n--- thumb-bit variants ---")
for t in tables:
    for v in (t, t|1):
        needle = struct.pack("<I", v)
        i = b.find(needle)
        if i >= 0:
            print(f"  {t:08x} -> word {v:08x} at {FLASH_BASE+i:08x}")

#!/usr/bin/env python3
import struct, sys
from pathlib import Path
img = Path(sys.argv[1]).read_bytes()
FLASH = 0x60040000
TARGETS = {0x60076588, 0x60076438}

def decode(pc, hw16, hw2):
    # BL: 0xF000; B: 0xE000
    if (hw16 & 0xF800) == 0xF000:
        imm10 = hw16 & 0x3FF; imm11 = hw2 & 0x7FF
        sign = (hw16 >> 10) & 1
        off = (imm10 << 12) | (imm11 << 1)
        if sign: off -= 1 << 25
        return (pc + 4) + off * 2
    if (hw16 & 0xF800) == 0xE000:
        imm11 = hw16 & 0x7FF
        sign = (hw16 >> 10) & 1
        off = imm11
        if sign: off -= 1 << 11
        return (pc + 4) + off * 2
    return None

hits = []
for off in range(0, len(img)-4, 2):
    hw16 = img[off] | img[off+1] << 8
    hw2 = img[off+2] | img[off+3] << 8
    pc = FLASH + off
    t = decode(pc, hw16, hw2)
    if t is not None and (t & ~1) in TARGETS:
        kind = "BL" if (hw16 & 0xF800) == 0xF000 else "B"
        hits.append((pc, kind, t & ~1))

for pc, kind, t in hits:
    print(f"  {pc:#x}  {kind}  -> {t:#x}")
print("total", len(hits))

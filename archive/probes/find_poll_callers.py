#!/usr/bin/env python3
import sys, struct
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB
from pathlib import Path

img = Path(sys.argv[1]).read_bytes()
FLASH = 0x60040000
TARGETS = {0x60076588, 0x60076438}
md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)

calls = []
for off in range(0, len(img)-4, 2):
    hw16 = img[off] | img[off+1] << 8
    if (hw16 & 0xF800) != 0xF000:
        continue
    hw2 = img[off+2] | img[off+3] << 8
    imm10 = hw16 & 0x3FF
    imm11 = hw2 & 0x7FF
    sign = (hw16 >> 10) & 1
    off25 = (imm10 << 12) | (imm11 << 1)
    if sign:
        off25 -= 1 << 25
    target = ((FLASH + off + 4) + off25 * 2) & ~1
    if target in TARGETS:
        calls.append((FLASH + off, target))

print("callers:", [(hex(a), hex(t)) for a, t in calls])
for c, t in calls:
    code = img[c-16-FLASH:c+12-FLASH]
    print(f"\n===== caller @ {c:#x} -> {t:#x} =====")
    for i in md.disasm(code, c-16):
        mark = "  <== BL" if i.address == c else ""
        print(f"  {i.address:#x}  {i.mnemonic:10} {i.op_str}{mark}")

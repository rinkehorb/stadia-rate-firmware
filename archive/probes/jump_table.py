#!/usr/bin/env python3
import sys, struct
from pathlib import Path

b = Path(sys.argv[1]).read_bytes()
FLASH_BASE = 0x60040000
FN = 0x60060D54
# tbh at 0x60060d66, PC base = align(0x60060d66+4,4)
pc = (0x60060D66 + 4) & ~3
print(f"tbh table base {pc:08x}")
names = {0x0b:"DEVICE",0x0c:"CONFIG",0x0f:"HID_REPORT",0x11:"BOS",0x13:"VENDOR"}
for event in range(0, 0x13):
    idx = event - 1
    if idx < 0: continue
    off = pc + idx*2
    half = struct.unpack_from("<H", b, off-FLASH_BASE)[0]
    target = pc + half*2
    tag = names.get(event, "")
    print(f"  event 0x{event:02x} ({tag:11s}) -> {target:08x}  (half=0x{half:04x})")

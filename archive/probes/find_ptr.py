#!/usr/bin/env python3
import struct, sys
from pathlib import Path
img = Path(sys.argv[1]).read_bytes()
FLASH = 0x60040000
for name, val in (("input_task", 0x200108a8), ("role_struct", 0x2000a2a8), ("target_struct", 0x20003064)):
    needle = struct.pack("<I", val)
    offs = []
    s = 0
    while True:
        i = img.find(needle, s)
        if i < 0: break
        offs.append(hex(FLASH + i)); s = i + 1
    print(name, [hex(val)], offs)

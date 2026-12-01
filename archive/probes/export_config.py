#!/usr/bin/env python3
"""Export the active 80-byte stock config descriptor as a C array header."""
import sys
from pathlib import Path

b = Path(sys.argv[1]).read_bytes()
FLASH_BASE = 0x60040000
ADDR = 0x6011E45A
blob = b[ADDR-FLASH_BASE:ADDR-FLASH_BASE+80]
assert len(blob) == 80
assert blob[0] == 9 and blob[1] == 2 and blob[2] == 80

out = Path(sys.argv[2])
lines = ["// Auto-extracted active stock config descriptor (80 B) @ 0x6011E45A.",
         "// EP 0x83 bInterval @ offset 72, EP 0x03 bInterval @ offset 79 (both 6).",
         "#pragma once", "#include <stdint.h>", "",
         "static const uint8_t stock_config_80[80] = {"]
for i in range(0, 80, 16):
    chunk = ", ".join(f"0x{x:02x}" for x in blob[i:i+16])
    lines.append(f"    {chunk},")
lines.append("};")
out.write_text("\n".join(lines) + "\n")
print("wrote", out)
print("IN iv byte @72 =", hex(blob[72]), " OUT iv byte @79 =", hex(blob[79]))
assert blob[72] == 6 and blob[79] == 6

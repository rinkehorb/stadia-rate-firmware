#!/usr/bin/env python3
"""Export all three stock config descriptors that carry the HID interface."""
import sys
from pathlib import Path

b = Path(sys.argv[1]).read_bytes()
FLASH_BASE = 0x60040000
TABLES = [("stock_config_80", 0x6011E45A, 80),
          ("stock_config_204", 0x6011E4D2, 204),
          ("stock_config_287", 0x6011E59E, 287)]

out = Path(sys.argv[2])
lines = ["// Auto-extracted stock config descriptors from the PVT image.",
         "// HID EP 0x83 bInterval @72, EP 0x03 bInterval @79 on all three tables.",
         "#pragma once", "#include <stdint.h>", ""]
for name, addr, ln in TABLES:
    blob = b[addr-FLASH_BASE:addr-FLASH_BASE+ln]
    wlen = blob[2] | (blob[3] << 8)
    assert blob[0] == 9 and blob[1] == 2, (name, blob[:4])
    assert wlen == ln, (name, wlen, ln)
    lines.append(f"static const uint8_t {name}[{ln}] = {{")
    for i in range(0, ln, 16):
        lines.append("    " + ", ".join(f"0x{x:02x}" for x in blob[i:i+16]) + ",")
    lines.append("};\n")
out.write_text("\n".join(lines))
print("wrote", out)
for name, addr, ln in TABLES:
    blob = b[addr-FLASH_BASE:addr-FLASH_BASE+ln]
    print(f"  {name} @{addr:#x} len={ln} IN iv={blob[72]} OUT iv={blob[79]}")

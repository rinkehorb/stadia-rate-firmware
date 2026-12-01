#!/usr/bin/env python3
import struct, sys
from pathlib import Path

b = Path(sys.argv[1]).read_bytes()
FLASH_BASE = 0x60040000

def hx(addr, n):
    off=addr-FLASH_BASE
    for i in range(0,n,16):
        c=b[off+i:off+i+16]
        print(f"{addr+i:08x}  "+" ".join(f"{x:02x}" for x in c))

print("=== after tbh 0x60060d66 ===")
hx(0x60060d68, 0x40)
print("=== tail of function ===")
hx(0x60060ee0, 0x60)

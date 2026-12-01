#!/usr/bin/env python3
import sys, struct
from pathlib import Path
from capstone import *
b = Path(sys.argv[1]).read_bytes()
FLASH = 0x60040000
md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)

def disasm(addr, n, label=""):
    addr &= ~1
    code = b[addr-FLASH:addr-FLASH+n]
    print(f"\n===== {label} @ {addr:08x} =====")
    for ins in md.disasm(code, addr):
        print(f"  {ins.address:08x}  {ins.mnemonic:10s} {ins.op_str}")

disasm(0x60060d90, 0xC0, "CONFIG path")
# resolve literal pools referenced
for a in (0x60060dd8, 0x60060dce):
    pass

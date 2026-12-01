#!/usr/bin/env python3
import sys
from pathlib import Path
from capstone import *

b = Path(sys.argv[1]).read_bytes()
FLASH_BASE = 0x60040000
def disasm(addr, nbytes, label=""):
    addr &= ~1
    code=b[addr-FLASH_BASE:addr-FLASH_BASE+nbytes]
    md=Cs(CS_ARCH_ARM, CS_MODE_THUMB)
    print(f"\n===== {label} @ {addr:08x} =====")
    for i in md.disasm(code, addr):
        print(f"  {i.address:08x}  {i.mnemonic:10s} {i.op_str}")

disasm(0x60060EC2, 0x60, "event 0x0b DEVICE")
disasm(0x60060DCE, 0x30, "span-fill branch")

#!/usr/bin/env python3
import sys, struct
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB
from pathlib import Path

img = Path(sys.argv[1]).read_bytes()
FLASH = 0x60040000
md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)

def disasm(name, addr, n=60):
    off = addr - FLASH
    code = img[off:off+n*4]
    print(f"\n===== {name} @ {addr:#x} =====")
    for i in md.disasm(code, addr):
        print(f"  {i.address:#x}  {i.mnemonic:10} {i.op_str}")

disasm("before set_poll_period", 0x60076380, 70)
disasm("set_poll_period", 0x60076438)
disasm("stock_poll_period_thunk", 0x60076588)

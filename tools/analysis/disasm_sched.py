#!/usr/bin/env python3
import sys
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB
from pathlib import Path
img = Path(sys.argv[1]).read_bytes()
FLASH = 0x60040000
md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
def disasm(name, addr, n=70):
    code = img[addr-FLASH:addr-FLASH+n*4]
    print(f"\n===== {name} @ {addr:#x} =====")
    for i in md.disasm(code, addr):
        print(f"  {i.address:#x}  {i.mnemonic:10} {i.op_str}")
disasm("role ref 0x6005abe0", 0x6005abe0, 40)

#!/usr/bin/env python3
import sys
from pathlib import Path
from capstone import *

b = Path(sys.argv[1]).read_bytes()
FLASH_BASE = 0x60040000

def disasm(addr, nbytes, label=""):
    addr &= ~1
    off = addr - FLASH_BASE
    code = b[off:off+nbytes]
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
    print(f"\n===== {label} @ {addr:08x} =====")
    for ins in md.disasm(code, addr):
        print(f"  {ins.address:08x}  {ins.mnemonic:10s} {ins.op_str}")

disasm(0x60060D55, 0x180, "usb_device_event")
disasm(0x60061980, 0xB0, "config-table selector")

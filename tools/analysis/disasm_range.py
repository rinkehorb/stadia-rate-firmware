#!/usr/bin/env python3
"""Dump arbitrary address ranges from a firmware image as Thumb disassembly."""
import struct
import sys
from pathlib import Path

from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB

img = Path(sys.argv[1]).read_bytes()
FLASH = 0x60040000
md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
md.detail = False


def w(addr):
    return struct.unpack_from("<I", img, addr - FLASH)[0]


def disasm(name, addr, n=120):
    code = img[addr - FLASH: addr - FLASH + n * 2]
    print(f"\n===== {name} @ {addr:#x} =====")
    for i in md.disasm(code, addr):
        lit = ""
        if "pc" in i.op_str:
            try:
                pc = (i.address + 4) & ~3
                imm = i.op_str.split("#")[-1].rstrip("]")
                a = pc + int(imm, 0)
                lit = f"   ; [{a:#x}] = {w(a):#x}"
            except Exception:
                lit = ""
        print(f"  {i.address:#x}  {i.mnemonic:9} {i.op_str}{lit}")


cnt = int(sys.argv[2])
for spec in sys.argv[3:]:
    name, addr = spec.split("=")
    disasm(name, int(addr, 16), cnt)

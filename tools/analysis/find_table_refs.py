#!/usr/bin/env python3
"""Find code that loads each slot of the hook table at 0x6013D5A8."""
import struct
import sys
from pathlib import Path

from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB

img = Path(sys.argv[1]).read_bytes()
FLASH = 0x60040000
TABLE = 0x6013D5A8
NAMES = ["usb_send", "usb_receive", "usb_event", "ble_send", "ble_receive",
         "ble_report_map", "usb_init", "poll_period"]

md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)


def w(addr):
    return struct.unpack_from("<I", img, addr - FLASH)[0]


for k, name in enumerate(NAMES):
    slot = TABLE + 4 * k
    hits = []
    for off in range(0, len(img) - 4, 4):
        if struct.unpack_from("<I", img, off)[0] == slot:
            hits.append(FLASH + off)
    print(f"\n{name:14} slot {slot:#x}  literal refs: {len(hits)}")
    for lit in hits[:4]:
        # disassemble the 6 instructions before the literal, which is where
        # the PC-relative load usually sits
        start = lit - 24
        print(f"  literal @ {lit:#x}")
        for i in md.disasm(img[start - FLASH: lit - FLASH + 4], start):
            print(f"     {i.address:#x}  {i.mnemonic:8} {i.op_str}")

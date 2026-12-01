#!/usr/bin/env python3
import sys, struct
from pathlib import Path
from capstone import *

b = Path(sys.argv[1]).read_bytes()
FLASH_BASE = 0x60040000
PAYLOAD = 0x6013D5A8
off = PAYLOAD-FLASH_BASE
entries = struct.unpack_from("<8I", b, off)
names = ["usb_send","usb_receive","usb_event","ble_send","ble_receive",
         "ble_report_map","usb_init","poll_period"]
for n,e in zip(names, entries):
    print(f"  {n:16s} entry = 0x{e:08x}")

md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
for n in ("usb_event", "usb_init", "poll_period"):
    e = entries[names.index(n)] & ~1
    code = b[e-FLASH_BASE:e-FLASH_BASE+0x140]
    print(f"\n===== {n} @ {e:08x} =====")
    for ins in md.disasm(code, e):
        print(f"  {ins.address:08x}  {ins.mnemonic:10s} {ins.op_str}")

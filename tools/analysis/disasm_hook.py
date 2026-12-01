#!/usr/bin/env python3
import struct, sys
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB
from pathlib import Path
img = Path(sys.argv[1]).read_bytes()
FLASH = 0x60040000
PAY = 0x6013D5A8
entries = struct.unpack_from("<8I", img, PAY - FLASH)
names = ["usb_send","usb_receive","usb_event","ble_send","ble_receive",
         "ble_report_map","usb_init","poll_period"]
for n, e in zip(names, entries):
    print(f"  {n:16} {e:#x}")
poll = entries[7] & ~1
md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
code = img[poll-FLASH: poll-FLASH+96]
print(f"\n===== poll_period hook @ {poll:#x} =====")
for i in md.disasm(code, poll):
    print(f"  {i.address:#x}  {i.mnemonic:10} {i.op_str}")

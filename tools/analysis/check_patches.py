"""Verify the patch points of a built dead-zone image."""
import struct
import sys
from pathlib import Path

img = Path(sys.argv[1]).read_bytes()
FLASH = 0x60040000
PAYLOAD = 0x6013D5A8
NAMES = ["usb_send", "usb_receive", "usb_event", "ble_send", "ble_receive",
         "ble_report_map", "usb_init", "poll_period"]


def w(addr):
    return struct.unpack_from("<I", img, addr - FLASH)[0]


def in_payload(v):
    return PAYLOAD <= (v & ~1) < PAYLOAD + 0x840


print("== entry table ==")
for k, name in enumerate(NAMES):
    v = w(PAYLOAD + 4 * k)
    where = "payload" if in_payload(v) else ("stock" if 0x60000000 <= v < 0x60200000 else "?")
    print(f"  {name:14} {v:#010x}  {where}")

print("\n== redirected slots ==")
for addr, stock, label in ((0x6004C480, 0x600D0E17, "usb_send"),
                           (0x6004C1D8, 0x60081551, "ble_send"),
                           (0x600741C8, 0x60060D55, "usb_event")):
    v = w(addr)
    ok = in_payload(v) and v != stock
    print(f"  {label:10} @{addr:#x} -> {v:#010x}  {'OK' if ok else 'BAD'}")

print("\n== payload extent ==")
first_nonzero = None
last_nonzero = None
for off in range(PAYLOAD - FLASH, PAYLOAD - FLASH + 0x840):
    if img[off]:
        if first_nonzero is None:
            first_nonzero = off
        last_nonzero = off
if first_nonzero is None:
    print("  payload region empty!")
else:
    used = last_nonzero - first_nonzero + 1
    print(f"  first {FLASH + first_nonzero:#x} last {FLASH + last_nonzero:#x} used {used} B")
    print(f"  headroom {0x840 - used} B")

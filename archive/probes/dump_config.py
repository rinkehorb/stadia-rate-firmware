import sys
import usb.backend.libusb1, libusb_package, usb.core

backend = usb.backend.libusb1.get_backend(find_library=libusb_package.find_library)
dev = usb.core.find(backend=backend, idVendor=0x18d1, idProduct=0x9400)
assert dev, "9400 not found"

# GET_DESCRIPTOR Configuration (bRequest 6, type 2), wLength from wTotalLength
raw = dev.ctrl_transfer(0x80, 6, (2 << 8) | 0, 0, 512)
raw = bytes(raw)
print(f"raw config descriptor: {len(raw)} bytes")
print("hex:", raw.hex())

# walk descriptors, list endpoint intervals
i = 0
while i < len(raw):
    ln = raw[i]; typ = raw[i+1]
    if ln == 0: break
    if typ == 5:  # endpoint
        addr = raw[i+2]; attr = raw[i+3]; mps = raw[i+4] | (raw[i+5]<<8); iv = raw[i+6]
        print(f"  EP 0x{addr:02x} attr=0x{attr:02x} mps={mps} bInterval={iv}  @off {i} (iv@{i+6})")
    i += ln

# compare against image table if provided
if len(sys.argv) > 1:
    from pathlib import Path
    img = Path(sys.argv[1]).read_bytes()
    FLASH_BASE = 0x60040000
    for name, addr in (("80B",0x6011E45A),("204B",0x6011E4D2),("287B",0x6011E59E)):
        blob = img[addr-FLASH_BASE:addr-FLASH_BASE+len(raw)]
        match = blob == raw
        print(f"vs {name} @{addr:#x}: {'MATCH' if match else 'diff'}")

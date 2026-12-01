import sys, usb.backend.libusb1, libusb_package, usb.core
from pathlib import Path
backend = usb.backend.libusb1.get_backend(find_library=libusb_package.find_library)
dev = usb.core.find(backend=backend, idVendor=0x18d1, idProduct=0x9400)
raw = bytes(dev.ctrl_transfer(0x80, 6, (2 << 8) | 0, 0, 512))
img = Path(r"E:\work\doubao work\stadia\rate-firmware\bruce_pvt_rate_stadia.rate-a.bin").read_bytes()
FLASH = 0x60040000
stock = img[0x6011E59E-FLASH:0x6011E59E-FLASH+len(raw)]
diffs = [i for i in range(len(raw)) if raw[i] != stock[i]]
print("len", len(raw), "diff offsets:", [(i, stock[i], raw[i]) for i in diffs])

import sys
import usb.core
import usb.util
import usb.backend.libusb1
import libusb_package

backend = usb.backend.libusb1.get_backend(find_library=libusb_package.find_library)
VID, PID = 0x18d1, 0x9400

dev = usb.core.find(backend=backend, idVendor=VID, idProduct=PID)
if dev is None:
    print("DEVICE NOT FOUND 18d1:9400"); sys.exit(1)

print(f"bus {dev.bus} addr {dev.address}")
print(f"idVendor=0x{dev.idVendor:04x} idProduct=0x{dev.idProduct:04x}")
print(f"bcdUSB=0x{dev.bcdUSB:04x} bDeviceClass=0x{dev.bDeviceClass:02x} "
      f"bNumConfigurations={dev.bNumConfigurations}")

for cfg in dev:
    print(f"\n=== Config {cfg.bConfigurationValue} wTotalLength={cfg.wTotalLength} "
          f"bNumInterfaces={cfg.bNumInterfaces} attrs=0x{cfg.bmAttributes:02x} maxpower={cfg.bMaxPower}")
    for intf in cfg.interfaces():
        alt = intf
        print(f"  IF {alt.bInterfaceNumber} alt={alt.bAlternateSetting} "
              f"class=0x{alt.bInterfaceClass:02x} sub=0x{alt.bInterfaceSubClass:02x} "
              f"proto=0x{alt.bInterfaceProtocol:02x}")
        for ep in alt.endpoints():
                print(f"      EP 0x{ep.bEndpointAddress:02x} attr=0x{ep.bmAttributes:02x} "
                      f"mps={ep.wMaxPacketSize} bInterval={ep.bInterval}")

import usb.backend.libusb1, libusb_package, usb.core
backend = usb.backend.libusb1.get_backend(find_library=libusb_package.find_library)
devs = list(usb.core.find(find_all=True, backend=backend))
print(f"online USB devices: {len(devs)}")
for d in devs:
    print(f"  bus {d.bus} addr {d.address}  {d.idVendor:04x}:{d.idProduct:04x}  "
          f"cfg={d.bNumConfigurations}")

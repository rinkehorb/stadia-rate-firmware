import usb.backend.libusb1, libusb_package, usb.core, usb.util, struct, time
backend = usb.backend.libusb1.get_backend(find_library=libusb_package.find_library)
dev = usb.core.find(backend=backend, idVendor=0x1fc9, idProduct=0x0135)
if dev is None:
    print("NOT_FOUND"); raise SystemExit(1)
print("found", hex(dev.idVendor), hex(dev.idProduct))
dev.set_configuration()
cfg = dev.get_active_configuration()
for itf in cfg.interfaces():
    print("iface", itf.bInterfaceNumber, "class", hex(itf.bInterfaceClass), "ep:",
          [hex(e.bEndpointAddress) for e in itf.endpoints()])
try:
    usb.util.claim_interface(dev, 0)
    print("claim 0 OK")
except Exception as e:
    print("claim fail:", e)

# 排空 IN
try:
    while True:
        r = dev.read(0x81, 64, 200)
        print("drain:", r.hex())
except usb.core.USBTimeoutError:
    print("drain empty")

# READ_REGISTER 0x400D8260, format=4(bytes), count=4
report = struct.pack('>BHIBIIB', 1, 0x0101, 0x400D8260, 4, 4, 4, 0)
print("send cmd:", report.hex())
try:
    dev.write(0x01, report)
    print("write(ep0x01) OK")
except Exception as e:
    print("write interrupt OUT fail:", repr(e))
    try:
        dev.ctrl_transfer(usb.util.CTRL_TYPE_CLASS|usb.util.CTRL_RECIPIENT_INTERFACE,
                          0x09, 0x201, 0, report)
        print("ctrl SET_REPORT OK")
    except Exception as e2:
        print("ctrl fail:", repr(e2))

for i in range(3):
    try:
        r = dev.read(0x81, 1024, 1500)
        print(f"read[{i}] len={len(r)}:", bytes(r).hex())
    except usb.core.USBTimeoutError:
        print(f"read[{i}]: timeout")
    except Exception as e:
        print(f"read[{i}] err:", repr(e))
usb.util.dispose_resources(dev)

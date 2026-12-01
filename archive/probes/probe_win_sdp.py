import usb.backend.libusb1, libusb_package, usb.core, usb.util
backend = usb.backend.libusb1.get_backend(find_library=libusb_package.find_library)
dev = usb.core.find(backend=backend, idVendor=0x1fc9, idProduct=0x0135)
if dev is None:
    print("NOT_FOUND 1fc9:0135"); raise SystemExit(1)
print("found", hex(dev.idVendor), hex(dev.idProduct), "cfg=", dev.bNumConfigurations)
try:
    dev.set_configuration()
    print("set_configuration OK")
except usb.core.USBError as e:
    print("set_configuration FAIL:", e)
for cfg in dev:
    for itf in cfg.interfaces():
        print(f"  iface {itf.bInterfaceNumber} class={itf.bInterfaceClass:#x} sub={itf.bInterfaceSubClass:#x}")
        for ep in itf.endpoints():
            print(f"    ep {ep.bEndpointAddress:#04x} attr={ep.bmAttributes:#x} mps={ep.wMaxPacketSize} iv={ep.bInterval}")
# 尝试 detach 内核驱动（Windows 上一般无此概念，仅看报错）
for itf in range(dev.bNumConfigurations):
    try:
        if dev.is_kernel_driver_active(itf):
            print("kernel driver active on", itf)
    except Exception as e:
        print("is_kernel_driver_active:", e)
usb.util.dispose_resources(dev)

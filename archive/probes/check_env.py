import importlib.util, subprocess
for mod in ("usb", "libusb_package"):
    print(mod, "OK" if importlib.util.find_spec(mod) else "MISSING")
try:
    import usb
    print("pyusb version", usb.__version__)
except Exception as e:
    print("pyusb err", e)

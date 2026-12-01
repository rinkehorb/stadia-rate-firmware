#!/usr/bin/env python3
# 只读探测：flashloader 模式下回读 MCU ID 与 Flash vendor ID，验证链路。不擦写 Flash。
import sys, os, struct, usb.core
sys.path.insert(0, '/root/stadia/StadiaController-main/stadiatool')
os.chdir('/root/stadia/StadiaController-main/stadiatool')
import flashloader, utils

mcuTypes = {0x6C0000: '106XA0', 0x6C0001: '106XA1'}
flashTypes = {0x17C8: 'Giga-16m', 0x17EF: 'Winbond-16m'}

dev = usb.core.find(idVendor=0x15a2, idProduct=0x0073)
if dev is None:
    print('NOT_FOUND: 15a2:0073'); sys.exit(1)
print('Found:', hex(dev.idVendor), hex(dev.idProduct), dev.product)
for itf in range(dev[0].bNumInterfaces):
    try:
        if dev.is_kernel_driver_active(itf):
            dev.detach_kernel_driver(itf); print(f'detached iface {itf}')
    except Exception as e:
        print(f'detach iface {itf}: {e}')

fl = flashloader.Flashloader(dev)

mcu = fl.read32(0x400D8260)
print('MCU ID raw:', hex(mcu) if mcu is not None else None, '->', mcuTypes.get(mcu, 'UNKNOWN'))

# 复刻 detectFlashType：写 get_vendor_id FCB，配置内存，读 device ID（只读）
fcb = utils.get_data_file('flashloader_fcb_get_vendor_id.bin')
fl.write_memory(0x2000, fcb)
fl.configure_memory(9, 0x2000)

def flash_read32(offset, size):
    fl.set32(0x402A8000 + 0x80, 0x80000000)
    fl.set32(0x402A8000 + 0x14, 0x1e)
    fl.set32(0x402A8000 + 0xA0, offset)
    fl.set32(0x402A8000 + 0xB8, 1)
    fl.set32(0x402A8000 + 0xBC, 1)
    fl.set32(0x402A8000 + 0xA4, size & 0xffff)
    fl.set32(0x402A8000 + 0xB0, 1)
    return fl.read32(0x402A8100)

flash_type = flash_read32(0, 2)
print('Flash ID raw:', hex(flash_type) if flash_type is not None else None, '->', flashTypes.get(flash_type, 'UNKNOWN'))

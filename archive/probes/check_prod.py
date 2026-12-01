#!/usr/bin/env python3
import struct, os, hashlib
base = r"E:\work\doubao work\stadia\Stadia-Xbox-Firmware\StadiaController-main\stadiatool\data"
prod = open(os.path.join(base, "bruce_pvt_a_prod_signed.bin"), "rb").read()

# build info 区：bootable 时偏移 0x1000+0x400
for off in (0x400, 0x1400):
    hdr, unk0, size = struct.unpack_from("<III", prod, off)
    print(f"@0x{off:X} header=0x{hdr:08X} unk0=0x{unk0:08X} size={size}")
    # unk0 可能就是版本号
    print(f"   unk0 as version = {unk0}")

# 0x414 处 4 字节
print("dword @0x414 =", struct.unpack_from("<I", prod, 0x414)[0])
print("sha256:", hashlib.sha256(prod).hexdigest())

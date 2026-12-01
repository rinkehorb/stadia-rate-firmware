#!/usr/bin/env python3
import struct, sys
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB
from pathlib import Path
img = Path(sys.argv[1]).read_bytes()
FLASH = 0x60040000
md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)

def w(addr):
    return struct.unpack_from("<I", img, addr-FLASH)[0]

# dump literal pool words referenced near the two task factories
for a in (0x600763e0, 0x600763e4, 0x600763e8, 0x600763ec):
    print(f"  [{a:#x}] = {w(a):#x}")

def disasm(name, addr, n=40):
    code = img[addr-FLASH:addr-FLASH+n*4]
    print(f"\n===== {name} @ {addr:#x} =====")
    for i in md.disasm(code, addr):
        print(f"  {i.address:#x}  {i.mnemonic:10} {i.op_str}")

disasm("factory A", 0x600763b0)
disasm("factory C", 0x600765a4)

# dump vtable words if literal points into flash
for a in (0x600763e0, 0x600763e8):
    p = w(a)
    if FLASH <= p < FLASH+len(img):
        print(f"\nvtable @ {p:#x}:")
        for k in range(8):
            print(f"   +{k*4:#x}: {w(p+k*4):#x}")

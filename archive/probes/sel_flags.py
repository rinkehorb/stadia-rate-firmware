import struct, sys
from pathlib import Path
b = Path(sys.argv[1]).read_bytes()
FLASH_BASE = 0x60040000

# selector @ 0x600619e8: ldr r3,[pc,#0x4c]
pc = 0x600619ec
ptr = struct.unpack_from("<I", b, pc+0x4c-FLASH_BASE)[0]
print(f"selector global base = 0x{ptr:08x}")
for off in (0x4344, 0x4345):
    a = ptr+off
    if FLASH_BASE <= a < FLASH_BASE+len(b):
        v = b[a-FLASH_BASE]
        print(f"  flag [base+0x{off:x}] @ {a:08x} = 0x{v:02x}")
    else:
        print(f"  flag [base+0x{off:x}] @ {a:08x} (RAM, no flash image)")

import struct
import sys
from pathlib import Path

img = Path(sys.argv[1]).read_bytes()
F = 0x60040000
SLOTS = {
    0x6004C1D8: 0x60081551,
    0x6008144C: 0x600DF4C1,
    0x6004C480: 0x600D0E17,
    0x600741C8: 0x60060D55,
}
for a, exp in SLOTS.items():
    v = struct.unpack_from("<I", img, a - F)[0]
    state = "OK" if v == exp else "MISMATCH"
    print(f"{a:#x}: {v:#x}  expected {exp:#x}  {state}")

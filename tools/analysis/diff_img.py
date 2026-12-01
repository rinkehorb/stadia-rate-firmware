#!/usr/bin/env python3
import sys
from pathlib import Path
a = Path(sys.argv[1]).read_bytes()  # stock prod
b = Path(sys.argv[2]).read_bytes()  # patched
assert len(a) == len(b), (len(a), len(b))
FLASH = 0x60040000
diffs = [i for i in range(len(a)) if a[i] != b[i]]
# group contiguous
groups = []
for i in diffs:
    if groups and i - groups[-1][-1] <= 2:
        groups[-1].append(i)
    else:
        groups.append([i])
print(f"total diff bytes: {len(diffs)}")
for g in groups:
    lo, hi = FLASH + g[0], FLASH + g[-1]
    print(f"  {lo:#x} .. {hi:#x}  ({len(g)} B)")

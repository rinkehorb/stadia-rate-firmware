#!/usr/bin/env python3
import hashlib, sys, os

base = r"E:\work\doubao work\stadia\Stadia-Xbox-Firmware\StadiaController-main\stadiatool\data"
files = {
    "prod": "bruce_pvt_a_prod_signed.bin",
    "vibfix": "bruce_pvt_stadia_vibration_fix.EXPERIMENTAL-INVALID-SIGNATURE.bin",
    "xbox": "bruce_pvt_xbox.EXPERIMENTAL-INVALID-SIGNATURE.bin",
}

data = {}
for k, f in files.items():
    p = os.path.join(base, f)
    b = open(p, "rb").read()
    data[k] = b
    print(f"{k:8s} size={len(b)} sha256={hashlib.sha256(b).hexdigest()[:16]}")

def diff(a, b, label):
    ba, bb = data[a], data[b]
    assert len(ba) == len(bb), (len(ba), len(bb))
    offs = [i for i in range(len(ba)) if ba[i] != bb[i]]
    print(f"\n=== {label}: {len(offs)} bytes differ ===")
    # 聚合成区间
    ranges = []
    for o in offs:
        if ranges and o == ranges[-1][1] + 1:
            ranges[-1][1] = o
        else:
            ranges.append([o, o])
    for s, e in ranges:
        lo = ba[s:e+1].hex()
        hi = bb[s:e+1].hex()
        print(f"  0x{s:08X}-0x{e:08X} ({e-s+1:4d} B)  prod={lo}  ->  new={hi}")

diff("prod", "vibfix", "prod vs vibration-fix")
diff("prod", "xbox", "prod vs xbox")

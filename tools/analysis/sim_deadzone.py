"""Mirror the firmware's integer math to sanity-check the dead zone mapping."""
import math
import sys

RADIUS = int(sys.argv[1]) if len(sys.argv) > 1 else 15
FULL = 127
SPAN = FULL - RADIUS
CENTER = 128


def isqrt(value):
    remainder = 0
    root = 0
    for _ in range(16):
        root <<= 1
        remainder = (remainder << 2) | (value >> 30)
        value = (value << 2) & 0xFFFFFFFF
        if root < remainder:
            remainder -= root + 1
            root += 2
    return root >> 1


def apply_pair(ox, oy):
    r2 = ox * ox + oy * oy
    if r2 <= RADIUS * RADIUS:
        return 0, 0
    r = isqrt(r2)
    mapped = (r - RADIUS) * FULL // SPAN
    if mapped > FULL:
        mapped = FULL
    return ox * mapped // r, oy * mapped // r


print(f"radius={RADIUS} span={SPAN}")

print("\n=== along each axis, input offset -> output ===")
for ox in list(range(0, 30)) + [40, 60, 80, 100, 127]:
    x, y = apply_pair(ox, 0)
    print(f"  in {ox:+4d} -> out {x:+4d}")

print("\n=== first 20 non-zero outputs on a slow axis ramp ===")
seen = []
for ox in range(0, 40):
    x, _ = apply_pair(ox, 0)
    seen.append((ox, x))
print("  " + ", ".join(f"{a}->{b}" for a, b in seen))

print("\n=== diagonal and full deflection ===")
for r, label in ((127, "axis full"), (180, "diagonal full"), (40, "diagonal 40")):
    ox = round(r * math.cos(math.pi / 4))
    oy = round(r * math.sin(math.pi / 4))
    ox = min(ox, 127)
    oy = min(oy, 127)
    x, y = apply_pair(ox, oy)
    print(f"  {label:14} in ({ox:+4d},{oy:+4d}) -> out ({x:+4d},{y:+4d})")

print("\n=== monotonicity check on every radius, 16 directions ===")
bad = 0
for d in range(0, 360, 5):
    prev = -1
    ang = math.radians(d)
    for r in range(0, 190):
        ox = min(127, max(-127, round(r * math.cos(ang))))
        oy = min(127, max(-127, round(r * math.sin(ang))))
        x, y = apply_pair(ox, oy)
        mag = round(math.hypot(x, y))
        if mag < prev - 1:
            bad += 1
        prev = max(prev, mag)
print(f"  non-monotonic steps: {bad}")

print("\n=== dead zone width actually produced ===")
first = None
for ox in range(0, 128):
    x, _ = apply_pair(ox, 0)
    if x != 0:
        first = ox
        break
print(f"  first non-zero output at input {first:+d} (expected {RADIUS})")

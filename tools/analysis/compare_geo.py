"""Compare three stick geometries on the original square-ish envelope.

Input envelope model: raw sticks reach major axis = 127 in every direction
(a square-ish box, matching what the user saw on stock RATE-B).

  A  current firmware: radial deadzone + stretch to a 127 circle  -> rounds the corners off
  B  plain radial deadzone, no stretch                         -> keeps stock square, eats centre travel
  C  ikun-style square-boundary stretch                        -> keeps square, restores travel
"""
import math

DZ = 15
FULL = 127


def isqrt(v):
    rem = 0
    root = 0
    for _ in range(16):
        root <<= 1
        rem = (rem << 2) | (v >> 30)
        v = (v << 2) & 0xFFFFFFFF
        if root < rem:
            rem -= root + 1
            root += 2
    return root >> 1


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


def stock(ox, oy):
    return ox, oy


def planA(ox, oy):  # current: circle stretch
    r2 = ox * ox + oy * oy
    if r2 <= DZ * DZ:
        return 0, 0
    r = isqrt(r2)
    m = clamp((r - DZ) * FULL // (FULL - DZ), 0, FULL)
    return ox * m // r, oy * m // r


def planB(ox, oy):  # plain deadzone, no stretch
    if ox * ox + oy * oy <= DZ * DZ:
        return 0, 0
    return ox, oy


def planC(ox, oy):  # ikun square-boundary stretch
    ax, ay = abs(ox), abs(oy)
    major = max(ax, ay)
    if major == 0:
        return 0, 0
    r = isqrt(ax * ax + ay * ay)
    if r <= DZ:
        return 0, 0
    max_radius = r * FULL // major
    num = (r - DZ) * max_radius
    den = r * (max_radius - DZ)
    sx = ox * num // den
    sy = oy * num // den
    return clamp(sx, -FULL, FULL), clamp(sy, -FULL, FULL)


def boundary(deg):
    """Square-envelope raw point at major=127 for this angle."""
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    m = max(abs(c), abs(s))
    ox = round(127 * c / m)
    oy = round(127 * s / m)
    return ox, oy


print(f"{'dir':>4} {'raw(x,y)':>16} | {'A circle':>14} | {'B plain dz':>14} | {'C square stretch':>18}")
for deg in [0, 15, 30, 45, 60, 75, 90]:
    ox, oy = boundary(deg)
    a = planA(ox, oy)
    b = planB(ox, oy)
    c = planC(ox, oy)
    print(f"{deg:>4} ({ox:+4d},{oy:+4d}) | ({a[0]:+4d},{a[1]:+4d}) | ({b[0]:+4d},{b[1]:+4d}) | ({c[0]:+5d},{c[1]:+5d})")

print("\n=== axis ramp (pure +X), raw -> out ===")
print(" raw   A      B      C")
for x in [0, 10, 15, 16, 20, 30, 50, 80, 100, 127]:
    print(f"{x:>4} {str(planA(x,0)):>7} {str(planB(x,0)):>7} {str(planC(x,0)):>7}")

# envelope corner radius kept: max output radius over boundary
for name, fn in [("A", planA), ("B", planB), ("C", planC)]:
    rs = []
    for deg in range(0, 360, 5):
        ox, oy = boundary(deg)
        x, y = fn(ox, oy)
        rs.append(math.hypot(x, y))
    print(f"  {name}: boundary out-radius min={min(rs):.1f} max={max(rs):.1f}")

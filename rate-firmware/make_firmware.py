#!/usr/bin/env python3
"""One-shot Stadia controller firmware builder.

Takes the unmodified retail image and, from a small set of options, produces a
new firmware image. This tool only *builds* firmware; it never flashes anything
to a controller. How the resulting ``.bin`` is installed depends on the user's
own system and tooling, and is intentionally out of scope here.

Decision tree (interactive wizard)
----------------------------------
1) Block centre drift with a dead zone?
   no  -> none: passthrough, stock envelope and slope; only rate ladder + rumble fix.
   yes -> pick radius 0..20, then:
          a) Hard snap  -> B: plain dead zone, raw passes through, keeps stock square.
          b) Smooth ramp -> stretch to restore travel:
                 round  envelope -> A (corners rounded off)
                 square envelope -> C (square stretch, keeps diagonal)

Dead zone radius: 0..20 raw counts inside which the stick is treated as centred.
Ignored for mode ``none``. Use ``f<fraction>`` to convert a Web Gamepad axis
reading in [-1, 1]: count = round(|fraction| * 127).

Usage
-----
Interactive wizard:
    python3 make_firmware.py

Non-interactive:
    python3 make_firmware.py --mode B --radius 12
    python3 make_firmware.py --mode A --radius 15 --base path/to/retail.bin \
        --output dist/my.bin

Builder backend
---------------
``--builder auto`` (default) uses a local Python that can run the Zig toolchain
if present; otherwise it falls back to a WSL distro. The WSL fallback is only a
convenience for this development machine -- on a normal Linux/macOS box with
``ziglang`` installed, use the local backend and no WSL path is touched.
"""
from __future__ import annotations

import argparse
import hashlib
import subprocess
import sys
from pathlib import Path

# ----------------------------------------------------------------- layout
PROJECT_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = Path(__file__).resolve().parent / "src-dz"
DIST_DIR = Path(__file__).resolve().parent / "dist"

PRODUCTION_SHA256 = "466ddd2dbcd8d1a66e2826f25849a6e5e45d9bb7e696e3fe0d500af56a5507a3"
RETAIL_NAME = "bruce_pvt_a_prod_signed.bin"

# Candidate locations for the unmodified retail image, relative to project root.
BASE_CANDIDATES = [
    Path("rate-firmware") / "data" / RETAIL_NAME,
    Path("Stadia-Xbox-Firmware") / "StadiaController-main" / "stadiatool" / "data" / RETAIL_NAME,
    Path("StadiaRemote") / "firmware_lab" / "stadiatool_win" / "data" / RETAIL_NAME,
]

MODES = {
    "none": "passthrough, no stick processing",
    "B": "hard snap: plain dead zone, raw passes through, keeps stock square",
    "A": "smooth ramp: dead zone + round envelope stretch",
    "C": "smooth ramp: dead zone + square envelope stretch, keeps diagonal",
}

# Measured payload size (bytes) at radius 15 with zig 0.15.2 -Oz. Radius is a
# compile-time immediate, so size barely moves with radius. The payload hole is
# 0x840 (2112) bytes; anything above it is rejected by the linker/checks.
PAYLOAD_LIMIT = 0x840
KNOWN_PAYLOAD = {"none": 1343, "B": 1399, "A": 1527, "C": 1607}

# Dead zone radius range in raw counts. 127 is the full axial deflection; the
# upper bound leaves the stretch span (127 - radius) positive and safe.
RADIUS_MIN = 0
RADIUS_MAX = 20
DEFAULT_RADIUS = 15

WSL_DISTRO = "Ubuntu-24.04"
# Development-machine WSL paths; override with --wsl-src / --wsl-base if needed.
WSL_SRC_EXT = "/root/stadia/rate-firmware/src-dz"
WSL_BASE_DEFAULT = "/root/stadia/StadiaController-main/stadiatool/data/" + RETAIL_NAME
WSL_DATA_DIR = "/root/stadia/rate-firmware/data"


# ----------------------------------------------------------------- helpers
def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def find_retail(explicit: str | None) -> Path:
    if explicit:
        p = Path(explicit)
        if not p.is_file():
            raise SystemExit(f"base image not found: {p}")
        return p
    for rel in BASE_CANDIDATES:
        p = PROJECT_ROOT / rel
        if p.is_file():
            return p
    raise SystemExit(
        "retail image not found. Pass --base <path to bruce_pvt_a_prod_signed.bin>"
    )


def verify_retail(base: Path) -> None:
    digest = sha256_file(base)
    if digest != PRODUCTION_SHA256:
        raise SystemExit(
            f"base image SHA-256 mismatch:\n  got      {digest}\n  expected {PRODUCTION_SHA256}\n"
            "Refusing to build on top of a modified image."
        )


def win_to_wsl(path: Path) -> str:
    """Convert an absolute Windows path to its /mnt/<drive> WSL equivalent."""
    p = path.resolve()
    drive = p.drive.rstrip(":").lower()
    rest = p.as_posix().split("/", 1)[1] if p.as_posix().startswith(p.drive) else p.as_posix()
    return f"/mnt/{drive}/{rest}"


def build_local(base: Path, out: Path, mode: str, radius: int) -> subprocess.CompletedProcess:
    cmd = [sys.executable, "build.py", str(base), str(out),
           "--mode", mode, "--radius", str(radius)]
    return subprocess.run(cmd, cwd=SRC_DIR, check=False)


def have_local_toolchain() -> bool:
    try:
        r = subprocess.run([sys.executable, "-m", "ziglang", "version"],
                            capture_output=True, check=False)
        return r.returncode == 0
    except OSError:
        return False


def build_wsl(base: Path, out: Path, mode: str, radius: int,
              wsl_src: str, wsl_base: str, wsl_data: str) -> int:
    src_win = win_to_wsl(SRC_DIR)
    wsl_out = f"{wsl_data}/{out.name}"
    # Copy the editable sources into the ext4 WSL tree, then compile there.
    script = (
        "set -e\n"
        f'mkdir -p "{wsl_src}" "{wsl_data}"\n'
        f'cp -f "{src_win}"/*.c "{src_win}"/*.h "{src_win}"/*.ld "{src_win}"/*.py "{wsl_src}"/\n'
        f'cd "{wsl_src}"\n'
        f'python3 build.py "{wsl_base}" "{wsl_out}" --mode {mode} --radius {radius}\n'
        f'cp -f "{wsl_out}" "{win_to_wsl(out.parent)}/{out.name}"\n'
    )
    r = subprocess.run(["wsl", "-d", WSL_DISTRO, "--", "bash", "-lc", script])
    return r.returncode


# ----------------------------------------------------------------- interaction
def _ask_yes_no(prompt: str, default: bool) -> bool:
    default_txt = "Y/n" if default else "y/N"
    while True:
        ans = input(f"{prompt} [{default_txt}]: ").strip().lower()
        if not ans:
            return default
        if ans in ("y", "yes"):
            return True
        if ans in ("n", "no"):
            return False
        print("  please answer y or n")


def ask_radius() -> int:
    """Dead zone radius RADIUS_MIN..RADIUS_MAX.

    Accepts a raw count (e.g. ``13``), or ``f<fraction>`` where fraction is the
    Web Gamepad axis reading in [-1, 1]; the count is round(|fraction| * 127).
    """
    while True:
        raw = input(f"dead zone radius {RADIUS_MIN}..{RADIUS_MAX} (or f<web-axis>, e.g. f0.10) [default {DEFAULT_RADIUS}]: ").strip() or str(DEFAULT_RADIUS)
        try:
            if raw.lower().startswith("f"):
                frac = float(raw[1:])
                val = round(abs(frac) * 127)
            else:
                val = int(raw)
        except ValueError:
            print("  invalid number")
            continue
        if RADIUS_MIN <= val <= RADIUS_MAX:
            return val
        print(f"  must be {RADIUS_MIN}..{RADIUS_MAX} (or fraction that maps into {RADIUS_MIN}..{RADIUS_MAX})")


def ask_wizard() -> tuple[str, int]:
    # Step 1: block the centre drift at all?
    if not _ask_yes_no("Block the centre stick drift with a dead zone?", default=True):
        return "none", 0

    radius = ask_radius()

    # Step 2: outside the zone, hard snap or smooth ramp?
    print("\nOutside the dead zone, how should the stick respond?")
    print("  a) Hard snap - raw passes through unchanged, keeps the stock square slope")
    print("  b) Smooth ramp - restore the centre travel, then pick the envelope shape")
    pick = input("choice [a/b, default a]: ").strip().lower() or "a"
    if pick == "a":
        return "B", radius

    # Step 3 (smooth ramp only): round or square envelope.
    print("\nEnvelope shape after stretching:")
    print("  i) Round  - circle stretch, diagonal corners are rounded off  -> A")
    print("  ii) Square - square stretch, diagonal kept                      -> C")
    shape = input("envelope [i/ii, default i]: ").strip().lower() or "i"
    if shape == "ii":
        return "C", radius
    return "A", radius


def default_out(mode: str, radius: int) -> Path:
    tag = "none" if mode == "none" else f"{mode.lower()}-r{radius}"
    return DIST_DIR / f"bruce_pvt_{tag}_stadia.bin"


# ----------------------------------------------------------------- main
def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--base", help="unmodified retail image")
    parser.add_argument("--output", help="output firmware .bin")
    parser.add_argument("--mode", choices=sorted(MODES))
    parser.add_argument("--radius", type=int, choices=range(RADIUS_MIN, RADIUS_MAX + 1))
    parser.add_argument("--builder", choices=["auto", "local", "wsl"], default="auto")
    parser.add_argument("--wsl-src", default=WSL_SRC_EXT)
    parser.add_argument("--wsl-base", default=WSL_BASE_DEFAULT)
    parser.add_argument("--wsl-data", default=WSL_DATA_DIR)
    args = parser.parse_args()

    if args.mode:
        mode = args.mode
        radius = args.radius if args.radius is not None else (0 if mode == "none" else ask_radius())
    else:
        mode, radius = ask_wizard()
    if not RADIUS_MIN <= radius <= RADIUS_MAX:
        parser.error(f"radius must be {RADIUS_MIN}..{RADIUS_MAX}")

    base = find_retail(args.base)
    verify_retail(base)

    size = KNOWN_PAYLOAD.get(mode)
    if size is not None and size > PAYLOAD_LIMIT:
        raise SystemExit(
            f"mode {mode} needs ~{size} B payload, over the {PAYLOAD_LIMIT} B hole "
            f"by {size - PAYLOAD_LIMIT} B. It cannot be built with the current layout; "
            "the payload tables or code would have to be slimmed down first."
        )

    out = Path(args.output) if args.output else default_out(mode, radius)
    out.parent.mkdir(parents=True, exist_ok=True)

    print(f"\nbase    {base}")
    print(f"mode    {mode} ({MODES[mode]})")
    print(f"radius  {radius}")
    print(f"output  {out}\n")

    backend = args.builder
    if backend == "auto":
        backend = "local" if have_local_toolchain() else "wsl"
    print(f"builder {backend}")

    if backend == "local":
        r = build_local(base, out, mode, radius)
        rc = r.returncode
    else:
        rc = build_wsl(base, out, mode, radius, args.wsl_src, args.wsl_base, args.wsl_data)

    if rc != 0:
        raise SystemExit(f"build failed (exit {rc})")

    if not out.is_file():
        raise SystemExit(f"build reported success but output missing: {out}")

    print(f"\nbuilt   {out} ({out.stat().st_size} bytes)")
    print(f"sha256  {sha256_file(out)}")
    print("\nDone. This image is ready to flash with whatever toolchain the user prefers.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

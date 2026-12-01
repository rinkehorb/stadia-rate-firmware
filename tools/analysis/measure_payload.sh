#!/bin/bash
# Compile each stick mode and report the .payload size in bytes.
set -e
SRC=/root/stadia/rate-firmware/src-dz
cd "$SRC"
for m in 0 2 1 3; do
  python3 -m ziglang cc \
    -target thumb-freestanding-eabi -mcpu=cortex_m7 -Oz -ffreestanding \
    -fno-unwind-tables -fno-asynchronous-unwind-tables \
    -Wall -Wextra -Werror -nostdlib \
    -ffunction-sections -fdata-sections -Wl,--gc-sections \
    -Wl,-e,bruce_direct_usb_send -Wl,-T,"$SRC/bruce_direct.ld" -I"$SRC" \
    -DSTADIA_DZ_MODE=$m -DSTADIA_DZ_RADIUS=15 \
    stadia_rate.c stadia_dz.c bruce_direct.c -o /tmp/m$m.elf
  sz=$(readelf -S /tmp/m$m.elf | awk '/\.payload/{print strtonum("0x"$7)}')
  echo "MODE=$m payload=$sz"
done

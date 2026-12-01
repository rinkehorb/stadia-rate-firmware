#!/bin/bash
for d in /sys/bus/usb/devices/*/idVendor; do
  dev=$(dirname "$d")
  v=$(cat "$dev/idVendor" 2>/dev/null)
  p=$(cat "$dev/idProduct" 2>/dev/null)
  echo "$v:$p  $(basename "$dev")"
done

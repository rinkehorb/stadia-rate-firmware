#!/bin/bash
echo "=== usb devices ==="
lsusb 2>/dev/null || ls -R /dev/bus/usb 2>/dev/null
echo "=== hid enumerate ==="
/root/stadia/nxp-sdp-overrun/.venv/bin/python -c "import hid; print([(hex(d['vendor_id']),hex(d['product_id']),d['interface_number']) for d in hid.enumerate()])"

#!/usr/bin/env python3
import hid
for d in hid.enumerate():
    print(f"VID={d['vendor_id']:#06x} PID={d['product_id']:#06x} if={d['interface_number']} "
          f"usage={d['usage_page']:#04x}/{d['usage']:#04x} "
          f"name={d.get('product_string')!r}")

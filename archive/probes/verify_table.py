#!/usr/bin/env python3
import sys, hashlib
from pathlib import Path

prod = Path(sys.argv[1]).read_bytes()
rate = Path(sys.argv[2]).read_bytes()
FLASH_BASE = 0x60040000
TBL = 0x6011E45A
stock = prod[TBL-FLASH_BASE:TBL-FLASH_BASE+80]

# embedded copy must appear verbatim inside the payload region
PAYLOAD = 0x6013D5A8
p_off = PAYLOAD-FLASH_BASE
region = rate[p_off:p_off+0x840]
idx = region.find(stock)
print("stock table sha", hashlib.sha256(stock).hexdigest()[:16])
print("embedded copy in payload:", "FOUND @ payload+0x%x" % idx if idx >= 0 else "NOT FOUND")

# original stock table in the image must be untouched
print("original table untouched:", prod[TBL-FLASH_BASE:TBL-FLASH_BASE+80] ==
      rate[TBL-FLASH_BASE:TBL-FLASH_BASE+80])
print("IN iv @72 =", stock[72], " OUT iv @79 =", stock[79])

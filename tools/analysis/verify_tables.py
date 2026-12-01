#!/usr/bin/env python3
import sys
from pathlib import Path
prod = Path(sys.argv[1]).read_bytes()
rate = Path(sys.argv[2]).read_bytes()
FLASH = 0x60040000
PAYLOAD = 0x6013D5A8
region = rate[PAYLOAD-FLASH:PAYLOAD-FLASH+0x840]
for name, addr, ln in (("80B",0x6011E45A,80),("204B",0x6011E4D2,204),("287B",0x6011E59E,287)):
    stock = prod[addr-FLASH:addr-FLASH+ln]
    idx = region.find(stock)
    untouched = prod[addr-FLASH:addr-FLASH+ln] == rate[addr-FLASH:addr-FLASH+ln]
    print(f"  {name}: embedded={'FOUND@+0x%x'%idx if idx>=0 else 'NOT FOUND'}  original-untouched={untouched}  iv={stock[72]}/{stock[79]}")

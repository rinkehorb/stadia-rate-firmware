#!/bin/bash
/root/stadia/nxp-sdp-overrun/.venv/bin/python -c "
try:
    import hidraw as hid
except ModuleNotFoundError:
    import hid
from keystone import Ks
print('overrun deps OK')
"
/root/stadia/StadiaController-main/stadiatool/.venv/bin/python -c "import usb.core; print('stadiatool deps OK')"

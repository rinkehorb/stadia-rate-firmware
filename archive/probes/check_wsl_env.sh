#!/bin/bash
echo "=== overrun venv ==="
/root/stadia/nxp-sdp-overrun/.venv/bin/python -c "import hid, keystone; print('overrun deps OK')" 2>&1
echo "=== stadiatool venv ==="
/root/stadia/StadiaController-main/stadiatool/.venv/bin/python -c "import usb, hid; print('stadiatool deps OK')" 2>&1
echo "=== data files ==="
ls /root/stadia/StadiaController-main/stadiatool/data/ | grep -E 'RATE-A|prod|flashloader'

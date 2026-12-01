#!/bin/bash
cd /root/stadia/StadiaController-main/stadiatool
./.venv/bin/python -c "import usb, hid; print('stadiatool deps OK')"

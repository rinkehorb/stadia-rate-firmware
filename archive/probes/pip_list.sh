#!/bin/bash
echo "=== overrun venv ==="
/root/stadia/nxp-sdp-overrun/.venv/bin/pip list 2>&1
echo "=== stadiatool venv ==="
/root/stadia/StadiaController-main/stadiatool/.venv/bin/pip list 2>&1

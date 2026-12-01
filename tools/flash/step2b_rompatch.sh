#!/bin/bash
# 本 boot 临时开放 HAB（ROMC patch，不烧 eFuse）。eFuse FIELD_RETURN 此前已永久烧过。
STADIA_UPSTREAM=${STADIA_UPSTREAM:-$HOME/stadia}
cd "$STADIA_UPSTREAM/nxp-sdp-overrun"
./.venv/bin/python main.py

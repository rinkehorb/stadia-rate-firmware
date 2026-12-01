#!/bin/bash
# 步骤 2：永久解开签名校验（烧 FIELD_RETURN eFuse，不可逆）。stdin 喂入 REOPEN。
cd /root/stadia/nxp-sdp-overrun
echo REOPEN | ./.venv/bin/python main.py --permanent

#!/bin/bash
# 步骤 4：刷入只修震动的 vibfix 固件（保留原厂 Stadia 形态与有线耳机孔）
cd /root/stadia/StadiaController-main/stadiatool
./.venv/bin/python stadiatool.py flash_firmware data/bruce_pvt_stadia_vibration_fix.EXPERIMENTAL-INVALID-SIGNATURE.bin

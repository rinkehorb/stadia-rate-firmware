#!/bin/bash
# 刷回 vibfix 基线（仅震动修复，无回报率补丁），用于蓝牙频率对照。
STADIA_UPSTREAM=${STADIA_UPSTREAM:-$HOME/stadia}
cd "$STADIA_UPSTREAM/StadiaController-main/stadiatool"
./.venv/bin/python stadiatool.py flash_firmware data/bruce_pvt_stadia_vibration_fix.EXPERIMENTAL-INVALID-SIGNATURE.bin

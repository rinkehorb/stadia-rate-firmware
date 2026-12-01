#!/bin/bash
set -e
gw=$(ip route show default | awk '{print $3}')
export http_proxy="http://$gw:7890"
export https_proxy="http://$gw:7890"

# 复制仓库到 WSL home（避免 DrvFs 上 venv/符号链接问题）
mkdir -p ~/stadia
rm -rf ~/stadia/*
cp -r "/mnt/e/work/doubao work/stadia/Stadia-Xbox-Firmware/." ~/stadia/

# venv 1: 签名绕过工具 nxp-sdp-overrun
cd ~/stadia/nxp-sdp-overrun
python3 -m venv .venv
.venv/bin/pip install --upgrade pip
.venv/bin/pip install hidapi keystone-engine

# venv 2: 刷写工具 stadiatool
cd ~/stadia/StadiaController-main/stadiatool
python3 -m venv .venv
.venv/bin/pip install --upgrade pip
.venv/bin/pip install pyusb

echo "=== 验证 import ==="
~/stadia/nxp-sdp-overrun/.venv/bin/python -c "import hid, keystone; print('overrun deps OK')"
~/stadia/StadiaController-main/stadiatool/.venv/bin/python -c "import usb.core; print('stadiatool deps OK')"

echo "=== vhci 模块 ==="
modprobe vhci-hcd 2>/dev/null || true
lsmod | grep -i vhci || echo "vhci-hcd 未出现在 lsmod"
usbip version 2>/dev/null || usbip --version 2>/dev/null || true

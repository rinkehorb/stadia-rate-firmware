#!/bin/bash
set -e
gw=$(ip route show default | awk '{print $3}')
echo "gateway=$gw"

# apt 代理
cat > /etc/apt/apt.conf.d/95proxy <<EOF
Acquire::http::Proxy "http://$gw:7890";
Acquire::https::Proxy "http://$gw:7890";
EOF

export http_proxy="http://$gw:7890"
export https_proxy="http://$gw:7890"

apt-get update
DEBIAN_FRONTEND=noninteractive apt-get install -y \
  python3 python3-venv python3-pip build-essential pkg-config \
  libudev-dev libusb-1.0-0 libhidapi-dev usbutils \
  linux-tools-generic wget curl git

echo "=== usbip client ==="
which usbip || echo "no usbip in PATH"
ls /usr/lib/linux-tools/*/usbip 2>/dev/null || true
echo "=== versions ==="
python3 --version
git --version

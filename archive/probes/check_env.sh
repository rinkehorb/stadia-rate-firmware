#!/bin/bash
gw=$(ip route show default | awk '{print $3}')
echo "gateway=$gw"
echo "--- nameserver ---"
grep nameserver /etc/resolv.conf
echo "--- test proxy gw:7890 ---"
curl -s -o /dev/null -w "google via proxy: %{http_code}\n" -x http://$gw:7890 https://www.google.com --connect-timeout 10
echo "--- test direct archive.ubuntu.com ---"
curl -s -o /dev/null -w "ubuntu direct: %{http_code}\n" https://archive.ubuntu.com --connect-timeout 10

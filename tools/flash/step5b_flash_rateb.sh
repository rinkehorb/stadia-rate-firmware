#!/bin/bash
# 步骤 5b：flashloader 已加载（15a2:0073）后，刷入 RATE-B（蓝牙透传 125Hz，仅有线套档位）。
# 回滚用：把下面镜像换成 data/bruce_pvt_a_prod_signed.bin 即可。
STADIA_UPSTREAM=${STADIA_UPSTREAM:-$HOME/stadia}
cd "$STADIA_UPSTREAM/StadiaController-main/stadiatool"
./.venv/bin/python stadiatool.py flash_firmware data/bruce_pvt_rate_stadia_RATE-B.bin

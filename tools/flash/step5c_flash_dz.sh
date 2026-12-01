#!/bin/bash
# 步骤 5c：flashloader 已加载（15a2:0073）后，刷入 DZ（RATE-B + 摇杆死区，蓝牙同步处理）。
# 回滚用：把下面镜像换成 data/bruce_pvt_a_prod_signed.bin（原厂）或
#        data/bruce_pvt_rate_stadia_RATE-B.bin（仅回报率，无死区）。
STADIA_UPSTREAM=${STADIA_UPSTREAM:-$HOME/stadia}
cd "$STADIA_UPSTREAM/StadiaController-main/stadiatool"
./.venv/bin/python stadiatool.py flash_firmware data/bruce_pvt_dz_stadia.bin

#!/bin/bash
# 步骤 3：加载 flashloader，手柄重新枚举为 15a2:0073
STADIA_UPSTREAM=${STADIA_UPSTREAM:-$HOME/stadia}
cd "$STADIA_UPSTREAM/StadiaController-main/stadiatool"
./.venv/bin/python stadiatool.py flashloader

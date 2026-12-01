# Stadia 手柄：有线高回报率固件 RATE-B 与三条改造路线调研

Google Stadia 手柄（rev. A / PVT 可刷批次）的固件改造与选型研究。

核心产出是 **RATE-B**：一套保持原厂 Stadia HID 身份的回报率补丁固件。不改 VID/PID、不伪装 Xbox、蓝牙节奏原样不动，只在线缆侧提供 250 / 500 / 1000 Hz 三档，用 `Guide + 方向上/下` 热键切换并写入持久化。

实机数据（hidapi 直读报告时间戳）：

| 档位 | 平均回报率 | 中位间隔 | 稳态结论 |
|---|---|---|---|
| 250 Hz | 248.2 Hz | 3.999 ms | 精准 |
| 500 Hz | 493.8 Hz | 2.000 ms | 精准 |
| 1000 Hz | 946.7 Hz | 1.000 ms | 稳态精准，丢帧来自主机侧调度 |

蓝牙侧对照：RATE-B 124.6 Hz vs 原厂 vibfix 125.6 Hz，分布形态同构，**补丁对蓝牙零影响**。

在 RATE-B 之上还有一套**可配置摇杆变体**（`rate-firmware/src-dz/` + `make_firmware.py`）：编译期选 `none` / `A` / `B` / `C` 四种摇杆几何，死区半径 0–15 原始计数。有线 `usb_send` 与蓝牙 `ble_send` 两条链路都挂处理钩子，扳机 `[8][9]`、按键、HID 身份、音频描述符都不碰。构建工具是**决策树向导**（是否屏蔽中心 → 半径 → 硬跳变 B / 柔和拉伸 A 或 C），完整流程见 `rate-firmware/使用说明.md`。当前实机仍是**旧内嵌表版** `B`（纯径向死区、不拉伸，保原厂方形包络与斜率）；`A`（圆拉伸）为留档。**本分支 `dz-c-flash-table-ref` = 引用原厂表版**：三张原厂配置描述符表不再内嵌，改为直接引用 flash 地址（`0x6011E45A` / `0x6011E4D2` / `0x6011E59E`），payload 省 571 B。好处是 `C`（方形拉伸）从 2186 B（超 74 B）降到 1607 B、可构建；`none`/`B`/`A` 也一并降到 1343/1399/1527 B。**代价**：钩子要运行时从 flash 拷表到 RAM 再改 interval，这条路径尚未实机复核（重点看插耳机切 204/287 表时音频是否正常）；四份产物均未刷入实机。主分支保留已验证的内嵌表版，`C` 在主分支编不出。四种模式的几何取舍见 `docs/项目全景与选型对比.md` 12.6 节。

## 这是什么，不是什么

**是**：一份原创固件补丁（C 源码 + Python 构建脚本）、一套 HID 频率与停顿诊断工具，以及三条技术路线的完整对比调研（Bluetooth 固件路线、主机驱动路线、Wi-Fi 路线）。

**不是**：不是任何上游项目的 fork。本仓库**不含第三方源码、不含 Google 原厂固件镜像**。刷机所需的工具链与镜像请从下表的上游仓库自行获取。

## 仓库结构

```
├── README.md                        # 本文件
├── LICENSE                          # MIT（原创代码）
├── NOTICE.md                        # 上游项目、致谢与许可归属
├── docs/项目全景与选型对比.md        # 完整调研报告（三条路线谱系、对比、实测）
├── rate-firmware/
│   ├── README.md                    # 构建与刷写说明
│   ├── src/                         # RATE-B：bruce_direct.c/.ld、build.py、config_tables.h、stadia_rate.c/.h
│   ├── src-dz/                      # 可配置摇杆变体：stadia_dz.c/.h + build.py（--mode/--radius）
│   ├── make_firmware.py             # 一键构建：决策树向导或 --mode/--radius，只构建不刷机
│   ├── 使用说明.md                   # 向导流程、四方案对照、半径换算（中文）
│   ├── dist/                        # 构建产物（本分支为引用表版）：b-r15 / c-r15 / a-r15 / none
│   └── bruce_pvt_rate_stadia.rate-b.bin   # RATE-B 镜像留档
├── tools/                           # 探针与统计工具
│   ├── hid_rate.py / hid_gaps.py / probe_hid.py / hid_enum.py
│   ├── enumerate.py / list_usb.py / wsl_lsus.sh
│   ├── flash/                       # 刷机分步 shell（step2b / 3 / 5 / 5b / 5c）
│   └── analysis/                    # 反汇编核对 + 摇杆/扳机测量
└── archive/
    ├── 项目报告-原始长版备份.md       # 精简前的完整长版（含开发日志与逆向细节）
    └── probes/                      # 40 个一次性逆向探针，归档备查
```

## 快速开始

构建（需要原厂 PVT 镜像 + Python）：

```bash
pip install -r rate-firmware/src/requirements.txt
python rate-firmware/src/build.py bruce_pvt_a_prod_signed.bin out.bin
```

构建脚本会先断言输入镜像的 SHA-256 为 `466ddd2d…5507a3`（PVT 原厂），不是该镜像直接拒绝，避免在错误基线上打补丁。

要带摇杆死区，用 `make_firmware.py`（它同样校验原厂哈希，模式超限在编译前拦下）。不带参数就是决策树向导，逐条问：是否屏蔽中心 → 半径 → 出圈要硬跳变还是柔和拉伸：

```bash
python rate-firmware/make_firmware.py                          # 交互向导（按提示选）
python rate-firmware/make_firmware.py --mode B --radius 12     # 非交互
python rate-firmware/make_firmware.py --mode A --radius 15 --output dist/my.bin
```

半径填 0–15 计数，也可以填 `f0.10`：按网页 Gamepad 读数（−1～1）×127 换算，方便照着测试页读数定死区。产物落在 `rate-firmware/dist/`，命名 `bruce_pvt_<模式>-r<半径>_stadia.bin`。

测频率与停顿（手柄连上后）：

```bash
python tools/hid_rate.py 10        # 10 秒统计，双口径速率 + 间隔分桶
python tools/hid_gaps.py 10 8      # 停顿诊断：列出所有 >8ms 的间隙
```

刷机链路需要 WSL 里的上游工具链，把 `STADIA_UPSTREAM` 指向你的上游副本即可：

```bash
export STADIA_UPSTREAM=$HOME/stadia
bash tools/flash/step2b_rompatch.sh   # 依次执行各步骤，详见 rate-firmware/README.md
```

## 上游项目引用

以下项目是本研究的技术基础与对照对象，代码**不在本仓库内**，请从原地址获取：

| 项目 | 上游地址 | 在本研究中的角色 |
|---|---|---|
| ChristopherKlay/stadiacontroller | https://github.com/ChristopherKlay/stadiacontroller | 官方蓝牙模式切换网页工具的备份（刷官方签名固件） |
| GaryOderNichts/StadiaController | https://github.com/GaryOderNichts/StadiaController | 刷写工具链 `stadiatool` 与原厂镜像集合（MIT） |
| tchebb/nxp-sdp-overrun | https://github.com/tchebb/nxp-sdp-overrun | i.MX RT1060 SDP 溢出绕过 HAB 签名校验（GPL-3.0） |
| TommyLiu06/Stadia-Xbox-Firmware | https://github.com/TommyLiu06/Stadia-Xbox-Firmware | 固件 payload 注入思路的来源（仓库根目录无 LICENSE 文件） |
| aisk/WinStadia | https://github.com/aisk/WinStadia | UMDF HID 过滤驱动，StadiaLink 家族源头（GPLv3） |
| minysito/StadiaLink | https://github.com/minysito/StadiaLink | 驱动之上的 WPF 配置界面（GPL-3.0） |
| ikun3874/StadiaLink | https://github.com/ikun3874/StadiaLink | 中文界面 + 径向摇杆死区补偿分支 |
| Haochen2022/StadiaLink | https://github.com/Haochen2022/StadiaLink | INF 扩展至 Win10 2004+ 的分支 |
| szninjacat/StadiaLink-Rev | https://github.com/szninjacat/StadiaLink-Rev | Win11 23H2 蓝牙震动修复分支 |
| jkfran/stadiacast | https://github.com/jkfran/stadiacast | Wi-Fi 路线核心：本地服务器顶替已关停的云端（MIT） |
| nobodon1956/StadiaRemote | https://github.com/nobodon1956/StadiaRemote | 基于 stadiacast 的 Windows 一键套件 |

## 致谢与许可归属

- RATE-B 的注入手法（利用原厂镜像的 payload 空洞 + 8 项 hook 表：`usb_send` / `usb_receive` / `usb_event` / `ble_send` / `ble_receive` / `ble_report_map` / `usb_init` / `poll_period`）参考了 TommyLiu06/Stadia-Xbox-Firmware 的技术思路。**源码为本项目独立实现**，函数地址来自对官方 bruce 镜像的逆向，未复制该项目的代码；该上游仓库未声明许可，本仓库不再分发其任何内容。
- 刷机链路依赖 tchebb/nxp-sdp-overrun（GPL-3.0）与 GaryOderNichts/StadiaController 的 `stadiatool`（MIT）。本仓库只以脚本调用，不再分发，因此不构成对上述项目的再分发。
- 调研报告中对 StadiaLink 家族、stadiacast、StadiaRemote 的描述属事实性引用，版权归各作者所有。

## 许可

- `rate-firmware/`、`tools/`、`archive/` 下的原创代码：**MIT**，见 [LICENSE](LICENSE)。
- `docs/` 下的文档：**CC BY 4.0**。
- `rate-firmware/bruce_pvt_rate_stadia.rate-b.bin`：在原厂固件上打补丁得到的镜像，含 Google 原厂固件片段，**仅供个人研究与回滚使用，不得商业分发**。

## 免责声明

刷写会烧 `FIELD_RETURN` eFuse（**不可逆**），操作不当可致手柄无法启动；仅适用于 PVT 等可刷批次。补丁产物 HAB 签名失效，只能在已解锁的机器上运行。按本文档操作，风险自负。

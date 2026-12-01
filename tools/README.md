# tools — 探针与统计工具

用于测量手柄的实际输入回报率、诊断报告到达停顿、枚举 USB/HID 设备与端点。全部为独立脚本，不依赖本仓库外的手柄固件代码。

## 频率与停顿

| 脚本 | 用途 |
|---|---|
| `hid_rate.py [秒数] [vid] [pid]` | 阻塞读口径统计真实到达频率：双口径速率、间隔分桶、BLE 成批投递分析。默认 `18d1:9400` |
| `hid_rate_nb.py [秒数] [vid] [pid]` | 非阻塞紧循环打时间戳：本手柄的阻塞读不一定返回，用轮询口径统计间隔更准（C/r15 验收用的就是它） |
| `hid_gaps.py [秒数] [阈值ms]` | 停顿诊断：列出所有超过阈值的间隙、发生时刻、累计损失，并给出扣停顿后的稳态速率 |

`hid_rate.py` 用阻塞 read + 超时打时间戳，不做轮询 sleep——1 ms 级的间隔用轮询会被量化成轮询粒度，读数虚高。

## 枚举与探针

| 脚本 | 用途 |
|---|---|
| `hid_enum.py` | 列出全部 HID 设备：VID/PID、接口号、usage page、产品名 |
| `probe_hid.py` | 打开 `18d1:9400` 指定接口，打印报告描述符长度与原始字节 |
| `enumerate.py` | pyusb 枚举：配置、接口、端点、接口类 |
| `list_usb.py` | 列出当前所有在线 USB 设备 |
| `wsl_lsus.sh` | WSL 侧按 `/sys/bus/usb/devices` 列设备 |

## flash

刷机分步脚本，按顺序执行：`step2b_rompatch.sh` → `step3_flashloader.sh` → `step5b_flash_rateb.sh`（RATE-B）或 `step5c_flash_dz.sh`（DZ 摇杆变体）；回滚换 `step5_flash_ratea.sh` 的镜像为原厂。路径由环境变量控制：

```bash
export STADIA_UPSTREAM=$HOME/stadia     # 你的上游工具链副本根目录
```

脚本本身**不含**上游代码，只调用 `stadiatool` 与 `nxp-sdp-overrun`（见根 `NOTICE.md`）。签名绕过必须走 Linux hidraw，Windows HID 栈会拦掉 overrun 用的非法 report id。

## analysis — 静态核对与反汇编

对固件镜像做静态核对与反汇编，镜像路径由命令行传入：

| 脚本 | 用途 |
|---|---|
| `diff_img.py` | 逐字节比对两张镜像，按连续性归组差异块 |
| `verify_tables.py` | 核对 80B / 204B / 287B 三张配置描述符在补丁产物中是否原样保留 |
| `check_patches.py` | 校验死区镜像的各个补丁点是否落在预期位置 |
| `disasm_hook.py` / `find_table_refs.py` | 解析 payload 入口表 8 个钩子地址；找出加载各槽位的代码 |
| `disasm_sched.py` / `disasm_vt.py` / `disasm_range.py` | 反汇编调度、虚表、任意地址区间 |
| `find_callers2.py` | 扫描 Thumb BL 找出目标函数的所有调用点 |
| `check_slots.py` / `sel_flags.py` | 检查钩子槽位与选择器标志位 |
| `measure_payload.sh` | 对 `none`/`B`/`A`/`C` 四个模式各编译一次，`readelf` 报 `.payload` 实际字节数，用来盯 payload 余量 |

## analysis — 摇杆与扳机测量

采集原始字节、判定死区与行程，产物是 CSV/TXT 数据文件（同目录留档）：

| 脚本 | 用途 |
|---|---|
| `stick_probe.py` / `stick_probe2.py` | 量化摇杆原始字节分布：静置噪声与全程扫描偏差直方图 |
| `stick_ramp.py` | 干净测试：静置基准值，然后极慢速线性推到满程 |
| `stick_hist.py` | 原始字节直方图 + 时间序列，分离"手速慢"与"固件跳变" |
| `stick_capture_live.py` | 长时采集，能扛住拔插重连 |
| `idle_series.py` | 静置采集：逐轴直方图与时间序列 |
| `trigger_probe.py` | 采集 LT/RT 扳机原始行程随时间的变化 |
| `analyze_series.py` | 从采集序列重建摇杆轨迹：回报率、驻留时长、路径 |
| `sim_deadzone.py` | 用整数运算复刻固件死区映射，校验映射结果 |
| `compare_geo.py` | 在方形包络上对比三种摇杆几何 |
| `diag_probe.py [秒数]` | 对角帧探针：只打印两轴偏移都 ≥100 的帧，确认方形包络下对角不会被削 |
| `capture_c_idle.txt` / `capture_c_full.txt` | C/r15 实机验收的原始采集记录（静置 15 s、全行程 20 s） |

数据文件（`ramp_series.csv`、`trigger_series.csv`、`stick_*.txt` 等）是当时采集的原始结果，根目录另有一份 `ramp_series.csv`。依赖 `capstone`（反汇编用）。

## 依赖

```bash
pip install hidapi pyusb libusb-package capstone
```

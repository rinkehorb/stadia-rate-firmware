# tools — 探针与统计工具

用于测量手柄的实际输入回报率、诊断报告到达停顿、枚举 USB/HID 设备与端点。全部为独立脚本，不依赖本仓库外的手柄固件代码。

## 频率与停顿

| 脚本 | 用途 |
|---|---|
| `hid_rate.py [秒数] [vid] [pid]` | 阻塞读口径统计真实到达频率：双口径速率、间隔分桶、BLE 成批投递分析。默认 `18d1:9400` |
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

刷机分步脚本，按顺序执行：`step2b_rompatch.sh` → `step3_flashloader.sh` → `step5b_flash_rateb.sh`（回滚换 `step5_flash_ratea.sh` 的镜像为原厂）。路径由环境变量控制：

```bash
export STADIA_UPSTREAM=$HOME/stadia     # 你的上游工具链副本根目录
```

脚本本身**不含**上游代码，只调用 `stadiatool` 与 `nxp-sdp-overrun`（见根 `NOTICE.md`）。签名绕过必须走 Linux hidraw，Windows HID 栈会拦掉 overrun 用的非法 report id。

## analysis

对固件镜像做静态核对与反汇编，镜像路径由命令行传入：

| 脚本 | 用途 |
|---|---|
| `diff_img.py` | 逐字节比对两张镜像，按连续性归组差异块 |
| `verify_tables.py` | 核对 80B / 204B / 287B 三张配置描述符在补丁产物中是否原样保留 |
| `disasm_hook.py` | 解析 payload 入口表 8 个钩子地址并列出 |
| `disasm_sched.py` / `disasm_vt.py` | 反汇编调度与虚表相关函数 |
| `find_callers2.py` | 扫描 Thumb BL 找出目标函数的所有调用点 |

依赖 `capstone`（反汇编用）。

## 依赖

```bash
pip install hidapi pyusb libusb-package capstone
```

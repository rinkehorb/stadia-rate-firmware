# rate-firmware — RATE-B 与可配置摇杆变体（DZ）

在原厂 Stadia 固件上打补丁，只加有线回报率档位，不改变设备身份。

## 设计约束

- **保留原厂 Stadia HID 身份**：VID/PID 仍为 `18d1:9400`，不伪装 Xbox，不替换报告映射。
- **蓝牙零改动**：BLE 三钩子（`ble_send` / `ble_receive` / `ble_report_map`）全部填原厂地址，不挂钩，节奏由原厂 BLE 栈决定。
- **只改必要字节**：配置描述符里 EP `0x83` / `0x03` 的 `bInterval` 按档位重写；其余 USB 描述符、HID 报告表、音频接口原样保留。
- **签名区不动**：`0xFF000` 起 IVT / CSF / 签名字节必须与输入完全一致，构建脚本会断言。

## 构建

```bash
pip install -r src/requirements.txt        # 只有一个依赖：ziglang（当交叉编译器用）
python src/build.py bruce_pvt_a_prod_signed.bin out.bin
```

输入必须是官方 PVT 原厂镜像（SHA-256 `466ddd2dbcd8d1a66e2826f25849a6e5e45d9bb7e696e3fe0d500af56a5507a3`），否则直接报错退出。构建流程：

1. 校验原厂镜像哈希；
2. 在 `0xCB28C` 把属性字节 `0x0A` 改为 `0x0E`（HID 输出特征支持 Write Without Response，即震动修复），并断言只改了这 1 字节；
3. 用 Zig 交叉编译 Cortex-M7 payload，落到镜像空洞 `0x6013D5A8`（上限 `0x840`，写入前确认该区域为全零）；
4. 挪开 4 处零初始化范围，避免启动时把 payload 抹掉；
5. 重定向 4 个入口：`usb_send`、`usb_event`、`usb_init`、`poll_period`；其余 4 个钩子断言等于原厂地址；
6. 末尾断言签名区未变。

## 档位

| 档位 | `period_ms` | 高速 interval | 全速 interval | 震动反馈幅值 |
|---|---|---|---|---|
| 250 Hz | 4 | 6 | 4 | 96 |
| 500 Hz | 2 | 5 | 2 | 176 |
| 1000 Hz | 1 | 4 | 1 | 145 |

热键 `Guide(Stadia) + 方向上/下` 切档：改周期 → 写持久化 key `XusbRate` → stop/start USB 重枚举 → 双马达 90 ms 脉冲反馈。开机时 `usb_init` 读回上次档位。

## 摇杆变体（src-dz + make_firmware.py）

`src-dz/` 在 RATE-B 上叠加可选摇杆处理，编译期用 `STADIA_DZ_MODE` / `STADIA_DZ_RADIUS` 选择。有线 `usb_send` 与蓝牙 `ble_send` 都挂处理钩子；扳机 `[8][9]`、按键、HID 身份、音频描述符不动。

| 模式 | 几何行为 | payload (r15) | 状态 |
|---|---|---|---|
| `none` | 摇杆原样透传 | 1343 B | 可构建 |
| `B` | 纯径向死区、不拉伸，保原厂方形包络与斜率 | 1399 B | 可构建（本分支引用表版；实机仍是旧内嵌表版） |
| `A` | 径向死区 + 按 127 圆线性拉伸，对角被压成内切圆 | 1527 B | 可构建（留档） |
| `C` | ikun 式方形边界拉伸，保方形并补中心行程 | 1607 B | ✅ 可构建（主分支内嵌表版为 2186 B，超 74 B 编不出） |

构建（`make_firmware.py` 只产 `.bin`，不含刷机步骤）。不带参数即决策树向导：是否屏蔽中心 → 半径 → 硬跳变（B）或柔和拉伸（圆 A / 方 C）。完整中文流程见 [`使用说明.md`](使用说明.md)。

```bash
python make_firmware.py                        # 交互向导
python make_firmware.py --mode B --radius 12   # 非交互
python make_firmware.py --mode B --radius f0.10   # 按网页读数换算半径
```

产物落 `dist/`，命名 `bruce_pvt_<模式>-r<半径>_stadia.bin`。工具先校验原厂镜像 SHA-256，模式超限在编译前拦下；无工具链时回退 WSL。几何对照与 C 方案阻塞点分析见 `docs/项目全景与选型对比.md` 12.6 节。

## 产物

`bruce_pvt_rate_stadia.rate-b.bin`：RATE-B 镜像（仅回报率、无死区），SHA-256 `d464d3e0…`。
`dist/` 三个构建产物（r15 死区半径）：

| 文件 | 方案 | SHA-256 前 16 位 |
|---|---|---|
| `dist/bruce_pvt_b-r15_stadia.bin` | B（纯径向，不拉伸），分支引用表版，未刷入 | `26df6c765bdff96f` |
| `dist/bruce_pvt_c-r15_stadia.bin` | C（方形拉伸），分支引用表版，未刷入 | `93497a2967c5f0d8` |
| `dist/bruce_pvt_a-r15_stadia.bin` | A（径向+圆拉伸），分支引用表版，未刷入 | `03bbf654e384b458` |
| `dist/bruce_pvt_none_stadia.bin` | none（摇杆原样），分支引用表版，未刷入 | `1bb67e3512b2ac90` |

完整哈希与全部镜像（含上游原厂 / vibfix / xbox）见 `docs/项目全景与选型对比.md` 第十二节末尾的对照表。

刷写前须知：

- 产物 HAB 签名失效，只能在**已烧 `FIELD_RETURN` eFuse** 的机器上启动；
- 写入目标是 Application A（`0x60040000`）；
- 回滚同样走一遍刷写流程，镜像换成原厂 `bruce_pvt_a_prod_signed.bin`（同版本 337784）。

## 已知边界

- 回报率只作用于有线 USB，蓝牙保持原厂约 125 Hz。
- 1000 Hz 档稳态间隔精确 1.000 ms，但 1 ms 没有调度余量，主机侧停顿会被放大，实测均值 946.7 Hz；扣掉停顿约 975–981 Hz。
- 网页 WebHID 读数会虚高：BLE 报告成批到达，按短间隔判定会误算出 1000–2000 Hz。真实速率以「报告数 ÷ 时长」为准。

刷写步骤见仓库根 `tools/flash/`，刷机链路与排障细节见 `docs/项目全景与选型对比.md` 第十二节。

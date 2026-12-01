# rate-firmware — RATE-B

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

## 产物

`bruce_pvt_rate_stadia.rate-b.bin`：当前实机验证过的镜像，SHA-256 `d464d3e0…`（完整值见 `docs/项目全景与选型对比.md` 第十二节）。

刷写前须知：

- 产物 HAB 签名失效，只能在**已烧 `FIELD_RETURN` eFuse** 的机器上启动；
- 写入目标是 Application A（`0x60040000`）；
- 回滚同样走一遍刷写流程，镜像换成原厂 `bruce_pvt_a_prod_signed.bin`（同版本 337784）。

## 已知边界

- 回报率只作用于有线 USB，蓝牙保持原厂约 125 Hz。
- 1000 Hz 档稳态间隔精确 1.000 ms，但 1 ms 没有调度余量，主机侧停顿会被放大，实测均值 946.7 Hz；扣掉停顿约 975–981 Hz。
- 网页 WebHID 读数会虚高：BLE 报告成批到达，按短间隔判定会误算出 1000–2000 Hz。真实速率以「报告数 ÷ 时长」为准。

刷写步骤见仓库根 `tools/flash/`，刷机链路与排障细节见 `docs/项目全景与选型对比.md` 第十二节。

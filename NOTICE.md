# NOTICE — 第三方项目与许可归属

本仓库**不包含**任何第三方源代码或 Google 原厂固件镜像。以下项目仅作为技术基础、对照对象或运行时依赖被引用。

| 项目 | 地址 | 许可 | 与本仓库的关系 |
|---|---|---|---|
| TommyLiu06/Stadia-Xbox-Firmware | https://github.com/TommyLiu06/Stadia-Xbox-Firmware | 仓库根目录无 LICENSE 文件 | RATE-B 的 payload 注入思路参考其方法；代码为独立实现，未复制 |
| tchebb/nxp-sdp-overrun | https://github.com/tchebb/nxp-sdp-overrun | GPL-3.0 | 刷机步骤 2 调用其 HAB 绕过，仅脚本调用，不再分发 |
| GaryOderNichts/StadiaController | https://github.com/GaryOderNichts/StadiaController | MIT | 刷机使用其 `stadiatool` 与镜像集合，仅脚本调用，不再分发 |
| aisk/WinStadia | https://github.com/aisk/WinStadia | GPLv3 | 主机驱动路线的最上游，仅调研对照 |
| minysito/StadiaLink | https://github.com/minysito/StadiaLink | GPL-3.0 | 驱动配置界面，仅调研对照 |
| ikun3874/StadiaLink | https://github.com/ikun3874/StadiaLink | 见其仓库 | 中文 + 径向摇杆分支，仅调研对照 |
| Haochen2022/StadiaLink | https://github.com/Haochen2022/StadiaLink | 见其仓库 | Win10 适配分支，仅调研对照 |
| szninjacat/StadiaLink-Rev | https://github.com/szninjacat/StadiaLink-Rev | 见其仓库 | Win11 震动修复分支，仅调研对照 |
| jkfran/stadiacast | https://github.com/jkfran/stadiacast | MIT | Wi-Fi 路线核心，仅调研对照 |
| nobodon1956/StadiaRemote | https://github.com/nobodon1956/StadiaRemote | 见其仓库 | Windows 一键套件，仅调研对照 |
| ChristopherKlay/stadiacontroller | https://github.com/ChristopherKlay/stadiacontroller | 见其仓库 | 官方网页工具备份，仅作参考 |

## 关于固件镜像

`rate-firmware/bruce_pvt_rate_stadia.rate-b.bin` 是在 Google 官方 PVT 固件（`bruce_pvt_a_prod_signed.bin`，SHA-256 `466ddd2d…`）上，通过 1 字节震动属性修复 + payload 注入 + 端点间隔改写得到的派生镜像。

- 其中仍包含 Google 原厂固件的绝大部分内容，版权归 Google 所有。
- 该文件**不在 MIT 许可范围内**，仅限个人研究、验证与回滚使用，不得商业分发或再许可。
- 原厂镜像本体不在本仓库内，需自上游获取。

## 关于文档内容

`docs/项目全景与选型对比.md` 中对各上游项目的描述（版本号、改动点、许可、实测结论）为调研时的事实性引用，版权归各原作者。若描述有误，欢迎指正。

# pmca-gui-cn（中文分支）

本分支基于 [ma1co/Sony-PMCA-RE](https://github.com/ma1co/Sony-PMCA-RE)，在 `pmca-gui` 的基础上：

- 汉化全部界面
- 新增「闪光灯 E:91:01」页面（读取 / 复位 / 恢复原值）

## 来源说明

**E:91:01 的复位方法不是本项目发现的。**

它来自 [OpenMemories-Tweak issue #145](https://github.com/ma1co/OpenMemories-Tweak/issues/145) 的讨论：

- 属性 `0x000e0004` 由 **peppersass** 于 2017 年通过比对两块 MCU 的 `Backup.bin` 定位
- 工具基础是 **ma1co** 的 [Sony-PMCA-RE](https://github.com/ma1co/Sony-PMCA-RE) 与 [OpenMemories-Tweak](https://github.com/ma1co/OpenMemories-Tweak)
- 早期固件逆向来自 **nex-hack** 社区
- 后续机型（WX350、RX100M7 等）的差异由 issue 里的多位用户补充

本项目只是把这些命令行步骤封装进图形界面，并加了读前确认、原值备份、写后回读等保护。

完整出处与时间线见 [docs/E9101.md](docs/E9101.md)。

## 与上游的关系

这是上游的一个功能分支，`master` 保持与上游同步。改动只有：

| 文件 | 说明 |
| --- | --- |
| `pmca-gui-cn.py` | 新增的中文界面（含闪光灯页） |
| `pmca/commands/usb.py` | 设备枚举容错：跳过被占用/不可用的驱动 |
| `build/pmca-gui-cn-*.spec` | 打包配置 |
| `docs/` | 构建说明与 E:91:01 来源 |

其中 `usb.py` 的修改是纯 bugfix，与中文界面无关，欢迎上游单独合并。

## 构建

见 [docs/build.md](docs/build.md)。

## 使用要点

- 需要**管理员权限**（访问相机卷）
- 先点「读取当前值」：`01 00 00 00` 说明标志锁存，可复位；全 `00` 说明没有锁存，复位无意义
- 复位后相机会重启，建议插着电或电量充足

## 支持的机型

`updatershell/fdat` 里有 `.hdr` 的机型可免驱动：WX60/80/100/200/220/300/350/500、HX50/HX60/HX90/HX350/HX400、RX100M3–M5、RX10 系列等。

已实测：**DSC-WX300**（`01 00 00 00` → 复位 → `00 00 00 00 00 00 00 00`）。

较新机型（如 WX800）需要 service mode + Zadig 安装 libusb-win32 驱动。

## 许可

MIT，与原上游一致。上游版权归 ma1co（2015），本分支改动部分的版权声明见各文件头部。

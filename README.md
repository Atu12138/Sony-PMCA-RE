# pmca-gui-cn（中文分支）

> English: [README-en.md](README-en.md)　·　上游: [ma1co/Sony-PMCA-RE](https://github.com/ma1co/Sony-PMCA-RE)

本分支基于 [ma1co/Sony-PMCA-RE](https://github.com/ma1co/Sony-PMCA-RE)，在 `pmca-gui` 的基础上：

- 汉化全部界面
- 新增「闪光灯 E:91:01」页面（读取 / 复位 / 恢复原值）

## 下载

编译好的程序在 [Releases](https://github.com/Atu12138/Sony-PMCA-RE/releases)：

| 文件 | 说明 |
| --- | --- |
| `pmca-gui-cn-单文件.exe` | 单文件版，双击即用；启动稍慢（要先解压） |
| `pmca-gui-cn.zip` | 文件夹版，解压后运行 `pmca-gui-cn/pmca-gui-cn.exe`；启动快、误报少 |

两个版本功能完全一样。exe 未签名，Windows SmartScreen 提示时点「更多信息 → 仍要运行」。

## 界面截图

**闪光灯 E:91:01（本分支新增）**

<img src="docs/screenshots/05-e9101.png" width="440">

**原版四个页面（已汉化）**

| 相机信息 | 安装应用 |
| --- | --- |
| <img src="docs/screenshots/01-info.png" width="330"> | <img src="docs/screenshots/02-install.png" width="330"> |
| **参数调整** | **更新固件** |
| <img src="docs/screenshots/03-tweaks.png" width="330"> | <img src="docs/screenshots/04-firmware.png" width="330"> |

## 使用步骤

<p style="color:#c00000;font-size:19px;font-weight:bold;line-height:1.6">
前提：闪光灯组件本身必须是好的。
本工具只能清除「已经锁存的故障标志」，不会修复硬件。组件正常时，复位后闪光灯即可正常使用；如果复位后打开闪光灯、过一会儿又报 E:91:01，说明闪光灯组件确有故障（常见于升压/充电回路、电容、排线），需要维修——反复复位没有意义。
</p>

### 1. 连接相机

- 用**能传数据的 USB 线**（纯充电线不行），尽量插机箱后置接口
- 相机开机，停在普通拍照模式
- 如果相机询问 USB 连接方式，选「大容量存储 / Mass Storage」
- 关掉可能占用相机的程序：Imaging Edge、照片导入、网盘同步、Windows 照片

### 2. 以管理员身份运行

双击 `pmca-gui-cn.exe`，UAC 弹窗点「是」。

> 必须给管理员权限：程序要直接读写相机所在的磁盘卷，普通权限会报 `CreateFile 拒绝访问`。

### 3. 读取当前值

切到「闪光灯 E:91:01」标签页，点 **① 读取当前值**。

相机会重启一次进入调试模式，等它重新出现，日志里会出现：

```
当前 0x000e0004 = 00 00 00 00 01 00 00 00
```

结果判读：

| 读到的值 | 含义 | 该做什么 |
| --- | --- | --- |
| `00 00 00 00 01 00 00 00` | 故障标志已锁存 | 可以复位 |
| `00 00 00 00 00 00 00 00` | 没有锁存 | 复位无意义，问题在硬件检测 |

### 4. 执行复位

点 **② 一键复位**。程序会依次：

1. 把原值备份到程序目录的 `e9101-original.txt`
2. 写入 `00 00 00 00 00 00 00 00`
3. 同步到相机存储
4. 回读校验

日志出现下面两行就是成功：

```
已写入 00 00 00 00 00 00 00 00 并同步，相机会重启。
现在 0x000e0004 = 00 00 00 00 00 00 00 00
```

### 5. 验证

拔掉 USB，相机会回到正常模式。开机后：

- 屏幕不再显示 `E:91:01`
- 按闪光灯键能正常弹起、充电、闪光

如果复位后打开闪光灯、过一会儿又出现 E:91:01，说明闪光灯组件仍有真实故障（多数是升压/充电回路、电容或排线），需要维修，继续复位没有意义。

### 6. 回滚

需要恢复时点 **③ 恢复原值**，会把 `e9101-original.txt` 里的值写回相机。

## 常见问题

| 现象 | 处理 |
| --- | --- |
| `CreateFile 拒绝访问` | 没用管理员身份运行 |
| `No devices found` | 换 USB 口/线；关掉占用相机的软件 |
| `does not support custom firmware` | 该机型不在 fdat 列表，会自动转 service mode |
| `Only libusb drivers are supported` | 需要 Zadig 给相机装 libusb-win32 驱动 |
| `Senser adjust control error 129` | 较新机型的保护，需用相机自带 `bk.elf`（见 issue #145） |
| 卡在 `Writing firmware` 超过 4 分钟 | 拔线重来，换 USB 口 |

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

## 支持的机型

`updatershell/fdat` 里有 `.hdr` 的机型可免驱动：WX60/80/100/200/220/300/350/500、HX50/HX60/HX90/HX350/HX400、RX100M3–M5、RX10 系列等。

已实测：**DSC-WX300**、**DSC-HX50**（两台都读到 `01 00 00 00`，复位后回读 `00 00 00 00 00 00 00 00`）。

> **关于其它机型**：只有上面两台真正验证过 E:91:01 复位。
> 列表里的其它机型只能说明「相机进了 fdat 白名单、理论上可以走免驱动模式」，
> **没有实测过 E:91:01 能否消除**，请自行判断风险。
> WX800 这类较新机型还要走 service mode + Zadig 驱动，同样未实测。

较新机型（如 WX800）需要 service mode + Zadig 安装 libusb-win32 驱动。

## 许可

MIT，与原上游一致。上游版权归 ma1co（2015），本分支改动部分的版权声明见各文件头部。

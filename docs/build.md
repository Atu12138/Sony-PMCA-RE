# 构建说明

本项目是 [Sony-PMCA-RE](https://github.com/ma1co/Sony-PMCA-RE) 的衍生构建，所以构建时要在上游仓库里进行。

## 1. 准备上游源码

```bash
git clone https://github.com/ma1co/Sony-PMCA-RE
cd Sony-PMCA-RE
pip install -r requirements.txt
pip install pyinstaller
```

> Windows 上 `requirements.txt` 里的 `pywin32` 必须用 pip 正常安装，不能手动解包 wheel——它依赖 `.pth` 注册 `win32/` 搜索路径，否则打包后会缺 `win32file`。

## 2. 放入本项目文件

```bash
cp ../pmca-gui-cn/src/pmca-gui-cn.py .
```

上游 `pmca-gui.py` 里 `frozenversion` 是打包时由 `build.spec` 生成的，这里直接创建一个：

```bash
echo version = "cn-1.0" > frozenversion.py
```

## 3. 应用补丁

`patches/usb-listdevices.md` 里记录了 `pmca/commands/usb.py` 的改动，按说明改。

## 4. 打包

文件夹版（推荐，启动快、误报少）：

```bash
pyinstaller ../pmca-gui-cn/build/pmca-gui-cn-onedir.spec
```

单文件版：

```bash
pyinstaller ../pmca-gui-cn/build/pmca-gui-cn-onefile.spec
```

产物在 `dist/`。

## 5. 注意

- 两个 spec 都带了 `uac_admin=True`，因为访问相机卷需要管理员权限
- `libusb-1.0.dll` 如果系统里没有，需要自己放一份到仓库根目录，或在 spec 里改路径

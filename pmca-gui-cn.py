#!/usr/bin/env python3
"""A simple gui interface (Chinese build).

本文件基于 ma1co 的 Sony-PMCA-RE（pmca-gui.py），增加了中文界面与
「闪光灯 E:91:01」页面。

E:91:01 的复位方法并非本项目发现，来源见 docs/E9101.md：
  - 方法首发于 OpenMemories-Tweak issue #145，由 peppersass 定位到
    设置区属性 0x000e0004（报错时 00 00 00 00 01 00 00 00，清零即复位）
  - ma1co 提供了 OpenMemories-Tweak 与 Sony-PMCA-RE 两项工具
  - 早期固件逆向来自 nex-hack 社区

Sony-PMCA-RE: https://github.com/ma1co/Sony-PMCA-RE (MIT, Copyright (c) 2015 ma1co)
issue #145:    https://github.com/ma1co/OpenMemories-Tweak/issues/145
"""
import io
import json
import os
import sys
import traceback
import webbrowser

import config
from pmca.commands.usb import *
from pmca.platform.backend.senser import *
from pmca.platform.backend.usb import *
from pmca.platform.tweaks import *
from pmca.ui import *

if getattr(sys, 'frozen', False):
 from frozenversion import version
else:
 version = None

class PrintRedirector(object):
 """Redirect writes to a function"""
 def __init__(self, func, parent=None):
  self.func = func
  self.parent = parent
 def write(self, str):
  if self.parent:
   self.parent.write(str)
  self.func(str)
 def flush(self):
  self.parent.flush()


class AppLoadTask(BackgroundTask):
 def doBefore(self):
  self.ui.setAppList([])
  self.ui.appLoadButton.config(state=DISABLED)

 def do(self, arg):
  try:
   print('')
   return list(listApps().values())
  except Exception:
   print('应用列表加载失败：需要访问 GitHub，网络不通时忽略即可（不影响闪光灯功能）。')

 def doAfter(self, result):
  if result:
   self.ui.setAppList(result)
  self.ui.appLoadButton.config(state=NORMAL)


class InfoTask(BackgroundTask):
 """Task to run infoCommand()"""
 def doBefore(self):
  self.ui.infoButton.config(state=DISABLED)

 def do(self, arg):
  try:
   print('')
   infoCommand()
  except Exception:
   traceback.print_exc()

 def doAfter(self, result):
  self.ui.infoButton.config(state=NORMAL)


class InstallTask(BackgroundTask):
 """Task to run installCommand()"""
 def doBefore(self):
  self.ui.installButton.config(state=DISABLED)
  return self.ui.getMode(), self.ui.getSelectedApk(), self.ui.getSelectedApp()

 def do(self, args):
  (mode, apkFilename, app) = args
  try:
   print('')
   if mode == self.ui.MODE_APP and app:
    installCommand(appPackage=app.package)
   elif mode == self.ui.MODE_APK and apkFilename:
    with open(apkFilename, 'rb') as f:
     installCommand(apkFile=f)
   else:
    installCommand()
  except Exception:
   traceback.print_exc()

 def doAfter(self, result):
  self.ui.installButton.config(state=NORMAL)


class FirmwareUpdateTask(BackgroundTask):
 """Task to run firmwareUpdateCommand()"""
 def doBefore(self):
  self.ui.fwUpdateButton.config(state=DISABLED)
  return self.ui.getSelectedDat()

 def do(self, datFile):
  try:
   if datFile:
    print('')
    with open(datFile, 'rb') as f:
     firmwareUpdateCommand(f)
  except Exception:
   traceback.print_exc()

 def doAfter(self, result):
  self.ui.fwUpdateButton.config(state=NORMAL)


class StartPlatformShellTask(BackgroundTask):
 def doBefore(self):
  self.ui.startUpdaterShellButton.config(state=DISABLED)
  self.ui.startSenserShellButton.config(state=DISABLED)

 def do(self, arg):
  try:
   print('')
   self.start()
  except Exception:
   traceback.print_exc()

 def start(self):
  pass

 def launchShell(self, backend):
  backend.start()
  tweaks = TweakInterface(backend)

  if next(tweaks.getTweaks(), None):
   endFlag = threading.Event()
   root = self.ui.master
   root.run(lambda: root.after(0, lambda: TweakDialog(root, tweaks, endFlag)))
   endFlag.wait()
  else:
   print('No tweaks available')

  backend.stop()

 def doAfter(self, result):
  self.ui.startUpdaterShellButton.config(state=NORMAL)
  self.ui.startSenserShellButton.config(state=NORMAL)


class StartUpdaterShellTask(StartPlatformShellTask):
 """Task to run updaterShellCommand() and open TweakDialog"""
 def start(self):
  updaterShellCommand(complete=lambda dev: self.launchShell(UsbPlatformBackend(dev)))


class StartSenserShellTask(StartPlatformShellTask):
 """Task to run senserShellCommand() and open TweakDialog"""
 def start(self):
  senserShellCommand(complete=lambda dev: self.launchShell(SenserPlatformBackend(dev)))


class TweakApplyTask(BackgroundTask):
 """Task to run TweakInterface.apply()"""
 def doBefore(self):
  self.ui.setState(DISABLED)

 def do(self, arg):
  try:
   print('Applying tweaks...')
   self.ui.tweakInterface.apply()
  except Exception:
   traceback.print_exc()

 def doAfter(self, result):
  self.ui.setState(NORMAL)
  self.ui.cancel()


class MainUi(UiRoot):
 """Main window"""
 def __init__(self, title):
  UiRoot.__init__(self)

  self.title(title)
  self.geometry('450x500')
  self['menu'] = Menu(self)

  tabs = Notebook(self, padding=5)
  tabs.pack(fill=X)

  tabs.add(InfoFrame(self, padding=10), text='相机信息')
  tabs.add(InstallerFrame(self, padding=10), text='安装应用')
  tabs.add(UpdaterShellFrame(self, padding=10), text='参数调整')
  tabs.add(FirmwareFrame(self, padding=10), text='更新固件')
  tabs.add(FlashFrame(self, padding=10), text='闪光灯 E:91:01')

  docsLink = Label(self, text='相机兼容性列表', foreground='blue', cursor='hand2')
  docsLink.bind('<Button-1>', lambda e: webbrowser.open_new(config.docsUrl + '/devices.html'))
  docsLink.pack(pady=(0, 5))

  self.logText = ScrollingText(self)
  self.logText.text.configure(state=DISABLED)
  self.logText.pack(fill=BOTH, expand=True)

  self.redirectStreams()

 def log(self, msg):
  self.logText.text.configure(state=NORMAL)
  self.logText.text.insert(END, msg)
  self.logText.text.configure(state=DISABLED)
  self.logText.text.see(END)

 def redirectStreams(self):
  for stream in ['stdout', 'stderr']:
   setattr(sys, stream, PrintRedirector(lambda str: self.run(lambda: self.log(str)), getattr(sys, stream)))


class InfoFrame(UiFrame):
 def __init__(self, parent, **kwargs):
  UiFrame.__init__(self, parent, **kwargs)

  self.infoButton = Button(self, text='读取相机信息', command=InfoTask(self).run, padding=5)
  self.infoButton.pack(fill=X)


class InstallerFrame(UiFrame):
 MODE_APP = 0
 MODE_APK = 1

 def __init__(self, parent, **kwargs):
  UiFrame.__init__(self, parent, **kwargs)

  self.modeVar = IntVar(value=self.MODE_APP)

  appFrame = Labelframe(self, padding=5)
  appFrame['labelwidget'] = Radiobutton(appFrame, text='从应用列表选择', variable=self.modeVar, value=self.MODE_APP)
  appFrame.columnconfigure(0, weight=1)
  appFrame.pack(fill=X)

  self.appCombo = Combobox(appFrame, state='readonly')
  self.appCombo.bind('<<ComboboxSelected>>', lambda e: self.modeVar.set(self.MODE_APP))
  self.appCombo.grid(row=0, column=0, sticky=W+E)
  self.setAppList([])

  self.appLoadButton = Button(appFrame, text='刷新列表', command=AppLoadTask(self).run)
  self.appLoadButton.grid(row=0, column=1)

  appListLink = Label(appFrame, text='应用源', foreground='blue', cursor='hand2')
  appListLink.bind('<Button-1>', lambda e: webbrowser.open_new('https://github.com/' + config.githubAppListUser + '/' + config.githubAppListRepo))
  appListLink.grid(columnspan=2, sticky=W)

  apkFrame = Labelframe(self, padding=5)
  apkFrame['labelwidget'] = Radiobutton(apkFrame, text='选择 apk 文件', variable=self.modeVar, value=self.MODE_APK)
  apkFrame.columnconfigure(0, weight=1)
  apkFrame.pack(fill=X)

  self.apkFile = Entry(apkFrame)
  self.apkFile.grid(row=0, column=0, sticky=W+E)

  self.apkSelectButton = Button(apkFrame, text='打开 apk…', command=self.openApk)
  self.apkSelectButton.grid(row=0, column=1)

  self.installButton = Button(self, text='安装所选应用', command=InstallTask(self).run, padding=5)
  self.installButton.pack(fill=X, pady=(5, 0))

  # 不在启动时联网拉取应用列表，避免网络不通时刷一堆报错

 def getMode(self):
  return self.modeVar.get()

 def openApk(self):
  fn = askopenfilename(filetypes=[('APK 文件', '.apk'), ('所有文件', '.*')])
  if fn:
   self.apkFile.delete(0, END)
   self.apkFile.insert(0, fn)
   self.modeVar.set(self.MODE_APK)

 def getSelectedApk(self):
  return self.apkFile.get()

 def setAppList(self, apps):
  self.appList = apps
  self.appCombo['values'] = [''] + [app.name for app in apps]
  self.appCombo.current(0)

 def getSelectedApp(self):
  if self.appCombo.current() > 0:
   return self.appList[self.appCombo.current() - 1]


class FirmwareFrame(UiFrame):
 def __init__(self, parent, **kwargs):
  UiFrame.__init__(self, parent, **kwargs)

  datFrame = Labelframe(self, padding=5)
  datFrame['labelwidget'] = Label(datFrame, text='固件文件')
  datFrame.pack(fill=X)

  self.datFile = Entry(datFrame)
  self.datFile.pack(side=LEFT, fill=X, expand=True)

  self.datSelectButton = Button(datFrame, text='打开…', command=self.openDat)
  self.datSelectButton.pack()

  self.fwUpdateButton = Button(self, text='开始更新固件', command=FirmwareUpdateTask(self).run, padding=5)
  self.fwUpdateButton.pack(fill=X, pady=(5, 0))

 def openDat(self):
  fn = askopenfilename(filetypes=[('固件文件', '.dat'), ('所有文件', '.*')])
  if fn:
   self.datFile.delete(0, END)
   self.datFile.insert(0, fn)

 def getSelectedDat(self):
  return self.datFile.get()


class UpdaterShellFrame(UiFrame):
 def __init__(self, parent, **kwargs):
  UiFrame.__init__(self, parent, **kwargs)

  self.startUpdaterShellButton = Button(self, text='开始调整（免驱动模式）', command=StartUpdaterShellTask(self).run, padding=5)
  self.startUpdaterShellButton.pack(fill=X)

  self.startSenserShellButton = Button(self, text='开始调整（service 模式）', command=StartSenserShellTask(self).run, padding=5)
  self.startSenserShellButton.pack(fill=X, pady=(5, 0))


def _state_path():
 base = os.path.dirname(sys.executable) if getattr(sys, 'frozen', False) \
  else os.path.dirname(os.path.abspath(__file__))
 return os.path.join(base, 'e9101-original.txt')


class FlashTask(BackgroundTask):
 """读写 0x000e0004，清除 E:91:01 标志。"""

 def __init__(self, ui, action):
  BackgroundTask.__init__(self, ui)
  self.action = action

 def doBefore(self):
  self.ui.setBusy(True)
  return self.action

 def do(self, action):
  try:
   print('')
   print('--- 闪光灯 E:91:01 · %s ---' % {'read': '读取', 'reset': '复位', 'restore': '恢复'}.get(action, action))
   called = []

   def run_updater(dev):
    called.append(True)
    try:
     self.runBackend(UsbPlatformBackend(dev), action)
    except Exception:
     traceback.print_exc()

   def run_senser(dev):
    called.append(True)
    try:
     self.runBackend(SenserPlatformBackend(dev), action)
    except Exception:
     traceback.print_exc()

   try:
    updaterShellCommand(complete=run_updater)
   except Exception as e:
    print('免驱动模式出错: %s' % e)

   if not called:
    print('免驱动模式不可用，改用 service mode（需要 libusb 驱动）...')
    try:
     senserShellCommand(complete=run_senser)
    except Exception as e:
     print('service mode 出错: %s' % e)

   if not called:
    print('两种模式都没能进入调试 shell，请检查设备连接。')
  except Exception:
   traceback.print_exc()

 def doAfter(self, result):
  self.ui.setBusy(False)

 def runBackend(self, backend, action):
  backend.start()
  try:
   cur = self.readValue(backend)
   print('当前 0x000e0004 = %s' % cur)
   self.ui.run(lambda: self.ui.setValue(cur))

   path = _state_path()

   if action == 'read':
    pass
   elif action == 'restore':
    if not os.path.exists(path):
     print('找不到原值备份 e9101-original.txt。')
     return
    old = io.open(path, encoding='utf-8').read().strip()
    backend.writeBackup(0x000e0004, bytes(int(x, 16) for x in old.split()))
    backend.syncBackup()
    print('已写回原值: %s' % old)
   else:
    if cur == '00 00 00 00 00 00 00 00':
     print('已经是正常值，不需要修改。')
     return
    with io.open(path, 'w', encoding='utf-8') as f:
     f.write(cur)
    print('已备份原值到 e9101-original.txt')
    backend.writeBackup(0x000e0004, bytes(8))
    backend.syncBackup()
    print('已写入 00 00 00 00 00 00 00 00 并同步，相机会重启。')

   new = self.readValue(backend)
   print('现在 0x000e0004 = %s' % new)
   self.ui.run(lambda: self.ui.setValue(new))
  finally:
   backend.stop()

 def readValue(self, backend):
  return ' '.join('%02x' % b for b in backend.readBackup(0x000e0004))


class FlashFrame(UiFrame):
 def __init__(self, parent, **kwargs):
  UiFrame.__init__(self, parent, **kwargs)

  self.valueVar = StringVar(value='当前标志：--')
  Label(self, text='闪光灯故障标志 E:91:01（属性 0x000e0004）',
        font=('Microsoft YaHei UI', 10, 'bold')).pack(anchor=W)
  Label(self, text='正常值 00 00 00 00 00 00 00 00；报错时 00 00 00 00 01 00 00 00',
        foreground='gray').pack(anchor=W)
  Label(self, textvariable=self.valueVar, font=('Consolas', 10)).pack(anchor=W, pady=6)

  row = Frame(self)
  row.pack(fill=X, pady=4)
  self.readButton = Button(row, text='① 读取当前值', command=FlashTask(self, 'read').run, padding=5)
  self.readButton.pack(side=LEFT, fill=X, expand=True)
  self.resetButton = Button(row, text='② 一键复位', command=FlashTask(self, 'reset').run, padding=5)
  self.resetButton.pack(side=LEFT, fill=X, expand=True, padx=5)
  self.restoreButton = Button(row, text='③ 恢复原值', command=FlashTask(self, 'restore').run, padding=5)
  self.restoreButton.pack(side=LEFT, fill=X, expand=True)

  Label(self, text='提示：先「读取」确认能读到 01 00 00 00，再点「复位」。过程中相机会重启一次。',
        foreground='gray').pack(anchor=W, pady=(8, 0))

 def setValue(self, text):
  self.valueVar.set('当前标志：' + text)

 def setBusy(self, busy):
  st = DISABLED if busy else NORMAL
  for b in (self.readButton, self.resetButton, self.restoreButton):
   b.config(state=st)


class TweakDialog(UiDialog):
 def __init__(self, parent, tweakInterface, endFlag=None):
  self.tweakInterface = tweakInterface
  self.endFlag = endFlag
  UiDialog.__init__(self, parent, '参数调整')

 def body(self, top):
  tweakFrame = Labelframe(top, padding=5)
  tweakFrame['labelwidget'] = Label(tweakFrame, text='可调整项')
  tweakFrame.pack(fill=X)

  self.boxFrame = Frame(tweakFrame)
  self.boxFrame.pack(fill=BOTH, expand=True)

  self.applyButton = Button(top, text='应用', command=TweakApplyTask(self).run, padding=5)
  self.applyButton.pack(fill=X)

  self.updateStatus()

 def updateStatus(self):
  for child in self.boxFrame.winfo_children():
   child.destroy()
  for id, desc, status, value in self.tweakInterface.getTweaks():
   var = IntVar(value=status)
   c = Checkbutton(self.boxFrame, text=desc + '\n' + value, variable=var, command=lambda id=id, var=var: self.setTweak(id, var.get()))
   c.pack(fill=X)

 def setTweak(self, id, enabled):
  self.tweakInterface.setEnabled(id, enabled)
  self.updateStatus()

 def setState(self, state):
  for widget in self.boxFrame.winfo_children() + [self.applyButton]:
   widget.config(state=state)

 def cancel(self, event=None):
  UiDialog.cancel(self, event)
  if self.endFlag:
   self.endFlag.set()


def main():
 """Gui main"""
 ui = MainUi('OpenMemories 工具箱 · 中文版' + (' ' + version if version else ''))
 ui.mainloop()


if __name__ == '__main__':
 if '--checkimports' in sys.argv:
  import traceback as _tb
  try:
   from win32file import CreateFile
   from pmca.commands.usb import updaterShellCommand, senserShellCommand
   from pmca.usb.driver.windows import msc
   _r = 'OK win32file + usb commands + msc'
  except Exception:
   _r = 'FAIL' + chr(10) + _tb.format_exc()
  _base = os.path.dirname(sys.executable) if getattr(sys, 'frozen', False) else os.path.dirname(os.path.abspath(__file__))
  io.open(os.path.join(_base, 'check.txt'), 'w', encoding='utf-8').write(_r)
  sys.exit(0)
 main()

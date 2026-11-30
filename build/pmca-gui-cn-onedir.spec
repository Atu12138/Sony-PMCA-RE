# -*- mode: python -*-
# 生成文件夹版： pyinstaller build/pmca-gui-cn-onedir.spec
# 前提：本文件所在仓库的根目录放有 pmca-gui-cn.py（即上游 Sony-PMCA-RE 的根目录）
import sys

excludes = ['bz2', 'cffi', 'Crypto', 'doctest', 'ftplib', 'gmpy', 'gmpy2', 'lzma',
            'M2Crypto', 'numpy', 'plistlib', 'py_compile', 'tack',
            'tarfile', 'tracemalloc']
if sys.platform != 'win32':
    excludes.append('pmca.usb.driver.windows')
if sys.platform != 'darwin':
    excludes.append('pmca.usb.driver.osx')

a = Analysis(['pmca-gui-cn.py'], excludes=excludes,
             datas=[('certs/*', 'certs')],
             hiddenimports=['frozenversion', 'win32file', 'win32api', 'win32con',
                            'pywintypes', 'comtypes', 'comtypes.client', 'comtypes.automation'])
a.datas = [d for d in a.datas if not (d[0].startswith('certifi') and not d[0].endswith('cacert.pem'))]
a.datas += Tree('updatershell/fdat', 'updatershell/fdat')

# 如果系统里能找到 libusb-1.0.dll，一并打进去（service mode 需要）
import os
for cand in [r'C:\Windows\System32\libusb-1.0.dll', 'libusb-1.0.dll']:
    if os.path.exists(cand):
        a.datas += [('libusb-1.0.dll', cand, '.')]
        break

pyz = PYZ(a.pure, a.zipped_data)
exe = EXE(pyz, a.scripts, [], exclude_binaries=True,
          name='pmca-gui-cn', console=False, debug=False, uac_admin=True)
coll = COLLECT(exe, a.binaries, a.zipfiles, a.datas, name='pmca-gui-cn')

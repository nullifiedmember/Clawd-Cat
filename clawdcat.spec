# PyInstaller: одна сборка для Windows, macOS и Linux.
#   pyinstaller --noconfirm clawdcat.spec
# Windows / Linux -> dist/ClawdCat(.exe) одним файлом, macOS -> dist/Clawd Cat.app
import sys
from pathlib import Path

root = Path(SPECPATH)
src = root / "clawdcat"
mac = sys.platform == "darwin"
icon = str(src / "assets" / ("clawd_cat.ico" if sys.platform == "win32" else "icon.png"))

a = Analysis(
    [str(src / "clawd_cat.py")],
    pathex=[str(src)],
    datas=[(str(src / "assets"), "assets")],
    excludes=["tkinter", "numpy", "PIL", "PySide6.QtNetwork", "PySide6.QtQml", "PySide6.QtQuick",
              "PySide6.QtPdf", "PySide6.QtSql", "PySide6.QtTest", "PySide6.QtMultimedia"],
)
pyz = PYZ(a.pure)

if mac:
    exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name="ClawdCat", console=False,
              icon=icon, upx=False)
    coll = COLLECT(exe, a.binaries, a.datas, name="ClawdCat", upx=False)
    app = BUNDLE(coll, name="Clawd Cat.app", icon=icon, bundle_identifier="com.clawdcat.app",
                 info_plist={"LSUIElement": True,                 # без значка в Dock
                             "CFBundleShortVersionString": "1.0.0",
                             "NSHighResolutionCapable": True})
else:
    exe = EXE(pyz, a.scripts, a.binaries, a.datas, [], name="ClawdCat", console=False,
              icon=icon, upx=False,
              version=str(root / "version_info.txt") if sys.platform == "win32" else None)

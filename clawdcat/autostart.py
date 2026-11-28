# Галочка «Запуск с системой»: только для текущего пользователя
import os, plistlib, sys
from pathlib import Path

from paths import LINUX, MAC, WINDOWS

NAME = "ClawdCat"


def program():
    """Что запускать: собранную программу или python со скриптом."""
    if os.environ.get("APPIMAGE"):
        return [os.environ["APPIMAGE"]]
    if getattr(sys, "frozen", False):
        return [sys.executable]
    return [sys.executable, str(Path(sys.argv[0]).resolve())]


if WINDOWS:
    import winreg
    KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"

    def enabled():
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, KEY) as key:
                winreg.QueryValueEx(key, NAME)
            return True
        except OSError:
            return False

    def set_enabled(on):
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, KEY, 0, winreg.KEY_SET_VALUE) as key:
            if on:
                winreg.SetValueEx(key, NAME, 0, winreg.REG_SZ,
                                  " ".join(f'"{part}"' for part in program()))
            else:
                try:
                    winreg.DeleteValue(key, NAME)
                except FileNotFoundError:
                    pass

elif MAC:
    FILE = Path.home() / "Library" / "LaunchAgents" / "com.clawdcat.app.plist"

    def enabled():
        return FILE.exists()

    def set_enabled(on):
        if on:
            FILE.parent.mkdir(parents=True, exist_ok=True)
            FILE.write_bytes(plistlib.dumps({"Label": "com.clawdcat.app",
                                             "ProgramArguments": program(),
                                             "RunAtLoad": True}))
        elif FILE.exists():
            FILE.unlink()

else:
    FILE = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config") / "autostart" / "clawdcat.desktop"

    def enabled():
        return FILE.exists()

    def set_enabled(on):
        if on:
            FILE.parent.mkdir(parents=True, exist_ok=True)
            command = " ".join('"' + p.replace('"', '\\"') + '"' for p in program())
            FILE.write_text("[Desktop Entry]\nType=Application\nName=Clawd Cat\n"
                            f"Exec={command}\nX-GNOME-Autostart-enabled=true\n", encoding="utf-8")
        elif FILE.exists():
            FILE.unlink()

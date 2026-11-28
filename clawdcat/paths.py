# Где лежат файлы программы и настройки пользователя (Windows, macOS, Linux)
import os, sys, time
from pathlib import Path

WINDOWS = sys.platform == "win32"
MAC = sys.platform == "darwin"
LINUX = sys.platform.startswith("linux")

# в собранной программе вложенные файлы распаковываются во временную папку sys._MEIPASS
BUNDLE = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
ASSETS = BUNDLE / "assets"


def _data_dir():
    custom = os.environ.get("CLAWDCAT_DATA")
    if custom:
        return Path(custom)
    if WINDOWS:
        return Path(os.environ.get("APPDATA", Path.home())) / "ClawdCat"
    if MAC:
        return Path.home() / "Library" / "Application Support" / "ClawdCat"
    return Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config") / "ClawdCat"


DATA = _data_dir()
SETTINGS = DATA / "settings.json"
USER_SOUNDS = DATA / "sounds"          # свои meow.wav и purr.wav
CACHE = DATA / "cache"
LOG = DATA / "log.txt"


def log(text):
    try:
        DATA.mkdir(parents=True, exist_ok=True)
        mode = "w" if LOG.exists() and LOG.stat().st_size > 100_000 else "a"
        with open(LOG, mode, encoding="utf-8") as f:
            f.write(time.strftime("%Y-%m-%d %H:%M:%S ") + text + "\n")
    except OSError:
        pass

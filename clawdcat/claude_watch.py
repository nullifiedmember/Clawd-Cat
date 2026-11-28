# Подключение к Claude Code: только чтение его служебных файлов, никуда ничего не отправляется
import json, os, time
from pathlib import Path

from paths import WINDOWS

AGENT_FRESH = 120      # агент считается работающим, если писал недавно, сек


def claude_dir():
    """Служебная папка Claude Code: CLAUDE_CONFIG_DIR или ~/.claude."""
    custom = os.environ.get("CLAUDE_CONFIG_DIR")
    return Path(custom).expanduser() if custom else Path.home() / ".claude"


if WINDOWS:
    import ctypes
    from ctypes import wintypes

    _kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    _kernel.OpenProcess.restype = wintypes.HANDLE
    _kernel.OpenProcess.argtypes = (wintypes.DWORD, wintypes.BOOL, wintypes.DWORD)
    _kernel.GetExitCodeProcess.argtypes = (wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD))
    _kernel.CloseHandle.argtypes = (wintypes.HANDLE,)

    def alive(pid):
        handle = _kernel.OpenProcess(0x1000, False, int(pid))
        if not handle:
            return False
        code = wintypes.DWORD()
        _kernel.GetExitCodeProcess(handle, ctypes.byref(code))
        _kernel.CloseHandle(handle)
        return code.value == 259          # процесс ещё работает
else:
    def alive(pid):
        try:
            os.kill(int(pid), 0)          # сигнал 0 только проверяет, что процесс есть
        except ProcessLookupError:
            return False
        except PermissionError:
            return True                   # процесс есть, но чужой
        except (OSError, ValueError, OverflowError):
            return False
        return True


def sessions(root):
    out = []
    for f in (root / "sessions").glob("*.json"):
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
            if alive(data["pid"]):
                out.append(data)
        except (OSError, ValueError, KeyError, TypeError, OverflowError):
            pass                          # файл мог писаться прямо сейчас
    return out


def finished(path):
    """Агент закончил, если последняя запись в его журнале — конец ответа."""
    with open(path, "rb") as f:
        f.seek(0, 2)
        f.seek(max(0, f.tell() - 100_000))
        lines = f.read().decode("utf-8", "ignore").strip().splitlines()
    try:
        message = json.loads(lines[-1]).get("message") or {}
    except (ValueError, IndexError, AttributeError):
        return False
    return message.get("stop_reason") == "end_turn"


def agents(root, ids):
    count, now = 0, time.time()
    for sid in ids:
        if not sid:
            continue
        for f in (root / "projects").glob(f"*/{sid}/subagents/**/agent-*.jsonl"):
            try:
                if now - f.stat().st_mtime < AGENT_FRESH and not finished(f):
                    count += 1
            except OSError:
                pass
    return count


def snapshot():
    """(состояние, список сессий, число агентов). Состояние: connected / idle / missing."""
    root = claude_dir()
    if not root.is_dir():
        return "missing", [], 0
    found = sessions(root)
    if not found:
        return "idle", [], 0
    return "connected", found, agents(root, [s.get("sessionId") for s in found])

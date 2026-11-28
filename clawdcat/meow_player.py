# Мяуканье и мурчание: варианты и одна громкость на оба звука.
# Громкость меняется прямо в звуке: для каждой ступени готовится копия в папке cache.
# Играет: Windows — winsound, macOS — afplay, Linux — paplay / pw-play / aplay.
import array, random, shutil, subprocess, time, wave

from paths import ASSETS, CACHE, LINUX, MAC, USER_SOUNDS, WINDOWS, log

LEVELS = (20, 50, 80, 120, 180, 250, 350, 500, 700, 1000)   # 10 ступеней, из 1000

if WINDOWS:
    import winsound

_linux_player = None
_process = None


def gain(level):
    return LEVELS[max(1, min(10, level)) - 1] / 1000


def find(name):
    """Свой звук пользователя важнее встроенного. None — звука нет или он не подходит."""
    for path in (USER_SOUNDS / name, ASSETS / "sounds" / name):
        try:
            with wave.open(str(path)) as w:
                if w.getsampwidth() == 2:          # обычный 16-битный WAV
                    return path
            log(f"Need a 16-bit WAV: {path}")
        except (OSError, EOFError, wave.Error):
            pass
    return None


def prepare(path, level, speed=1000):
    """Копия звука нужной громкости и скорости. Возвращает (файл, длина в секундах)."""
    stat = path.stat()
    out = CACHE / f"{path.stem}_{max(1, min(10, level))}_{speed}_{stat.st_size}_{int(stat.st_mtime)}.wav"
    with wave.open(str(path)) as w:
        rate = w.getframerate() * speed // 1000    # быстрее — голос тоньше, медленнее — ниже
        channels, frames = w.getnchannels(), w.getnframes()
        raw = None if out.exists() else w.readframes(frames)
    if raw is not None:
        k = gain(level)
        samples = array.array("h", raw)
        quiet = array.array("h", [int(s * k) for s in samples])
        CACHE.mkdir(parents=True, exist_ok=True)
        with wave.open(str(out), "wb") as w:
            w.setnchannels(channels)
            w.setsampwidth(2)
            w.setframerate(rate)
            w.writeframes(quiet.tobytes())
    return out, frames / rate


def start(path):
    """Начать звук, остановив предыдущий. False — проиграть нечем."""
    global _process, _linux_player
    if WINDOWS:
        winsound.PlaySound(str(path), winsound.SND_FILENAME | winsound.SND_ASYNC)
        return True
    if _process and _process.poll() is None:
        _process.terminate()
    if MAC:
        command = ["afplay", str(path)]
    else:
        if _linux_player is None:
            _linux_player = next((p for p in ("paplay", "pw-play", "aplay") if shutil.which(p)), "")
            if not _linux_player:
                log("No sound player found (paplay, pw-play or aplay)")
        if not _linux_player:
            return False
        command = [_linux_player, str(path)] + (["-q"] if _linux_player == "aplay" else [])
    try:
        _process = subprocess.Popen(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True
    except OSError as e:
        log(f"sound: {e}")
        return False


class Meows:
    VARIANTS = (("normal", 1000, 1), ("kitten", 1350, 1), ("big", 750, 1),
                ("double", 1150, 2), ("random", 1000, 1))

    def __init__(self):
        self.purr_until = 0
        self.turn = 0                  # номер последнего звука, чтобы отменять повтор

    def purr(self, level):
        """Помурчать. Пока мурчит, заново не начинает — чтобы звук не обрывался."""
        path = find("purr.wav")
        if not path or time.time() < self.purr_until:
            return False
        try:
            ready, length = prepare(path, level)
        except (OSError, ValueError, wave.Error) as e:
            log(f"purr: {e}")
            return False
        self.turn += 1
        if start(ready):
            self.purr_until = time.time() + length
        return True

    def play(self, key, level, later):
        """Мяукнуть выбранным вариантом. later(мс, функция) — отложить повтор."""
        path = find("meow.wav")
        if not path:
            return False
        table = {v[0]: v for v in self.VARIANTS}
        chosen = table.get(key, self.VARIANTS[0])
        if chosen[0] == "random":
            chosen = random.choice(self.VARIANTS[:-1])
        _, speed, times = chosen
        try:
            ready, length = prepare(path, level, speed)
        except (OSError, ValueError, wave.Error) as e:
            log(f"meow: {e}")
            return False
        self.turn += 1
        turn = self.turn
        self.purr_until = 0            # мяуканье прерывает мурчание
        start(ready)
        for n in range(1, times):
            later(int(n * length * 1000), lambda: turn == self.turn and start(ready))
        return True

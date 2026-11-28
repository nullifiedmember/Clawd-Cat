# Clawd Cat — котик на рабочем столе, который показывает, чем занят Claude Code.
# Работает на Windows, macOS и Linux (Qt). Неофициальный фан-проект, не связан с Anthropic.
import json, os, sys, time

from paths import ASSETS, DATA, LINUX, MAC, SETTINGS, USER_SOUNDS, WINDOWS, log

if len(sys.argv) > 2 and sys.argv[1] == "--selftest" and "--real" not in sys.argv:
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")      # проверка без экрана

from PySide6.QtCore import QPoint, Qt, QTimer, QUrl
from PySide6.QtGui import QAction, QCursor, QDesktopServices, QGuiApplication, QIcon, QPainter, QPixmap
from PySide6.QtWidgets import QApplication, QMenu, QSystemTrayIcon, QWidget

import autostart, claude_watch
from lang import TEXT
from meow_player import Meows
from petting import Petting, draw_hearts
from pixel_bubble import bubble, draw_cells, text_cells
from pixel_menu import PixelMenu

VERSION = "1.0 beta"
SCALE = 2
MIN_TASK = 20                 # «Готово!» только если задача шла дольше, сек
KIT_STEP, MAX_KITS = 58, 5
CAT_W, CAT_H, KIT = 76 * SCALE, 68 * SCALE, 38 * SCALE
BUBBLE_H = 48
WIN_W = CAT_W + MAX_KITS * KIT_STEP + 24
WIN_H = BUBBLE_H + CAT_H
CAT_X = WIN_W - CAT_W
DEFAULTS = {"x": None, "y": None, "sound": True, "top": True, "visible": True,
            "volume": 3, "meow": "normal"}


def load_settings():
    cfg = dict(DEFAULTS)
    try:
        cfg.update(json.loads(SETTINGS.read_text(encoding="utf-8")))
    except (OSError, ValueError, TypeError):
        pass
    return cfg


def wayland():
    return QGuiApplication.platformName().startswith("wayland")


class Pet(QWidget):
    def __init__(self, test=False):
        super().__init__(None)
        self.test = test
        self.cfg = load_settings()
        self.setWindowTitle("Clawd Cat")
        self.setWindowIcon(QIcon(str(ASSETS / "icon.png")))
        self.apply_flags()
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        if MAC:
            self.setAttribute(Qt.WA_MacAlwaysShowToolWindow)
        self.setFixedSize(WIN_W, WIN_H)
        self.img = {}
        for f in sorted((ASSETS / "art").glob("*.png")):
            name, _ = f.stem.rsplit("_", 1)
            pix = QPixmap(str(f))
            self.img.setdefault(name, []).append(
                pix.scaled(pix.width() * SCALE, pix.height() * SCALE, Qt.IgnoreAspectRatio,
                           Qt.FastTransformation))
        self.meows = Meows()

        self.tick_n = 0
        self.busy_since = {}
        self.working = False
        self.claude = "idle"
        self.kits = 0
        self.open = self.busy = 0
        self.last_work = 0
        self.party_until = 0
        self.hover = False
        self.press = None
        self.dragged = False
        self.petting = Petting()
        self.mood = "sleep"

        self.menu = PixelMenu(self.menu_state, self.text, self.menu_action)
        self.save_timer = QTimer(self, singleShot=True, interval=500, timeout=self.save)
        self.tray = None
        if not test:
            self.make_tray()
        self.place()
        if self.cfg["visible"]:
            self.show()
        self.timers = [QTimer(self, interval=180, timeout=self.animate),
                       QTimer(self, interval=2000, timeout=self.watch)]
        for timer in self.timers:
            timer.start()
        self.watch()

    # ---------- окно ----------
    def apply_flags(self):
        flags = Qt.FramelessWindowHint | Qt.Tool | Qt.NoDropShadowWindowHint
        if self.cfg["top"]:
            flags |= Qt.WindowStaysOnTopHint
        self.setWindowFlags(flags)

    def place(self):
        x, y = self.cfg["x"], self.cfg["y"]
        ok = x is not None and y is not None and QGuiApplication.screenAt(
            QPoint(x + CAT_X + 60, y + BUBBLE_H + 60)) is not None
        if not ok:
            area = QGuiApplication.primaryScreen().availableGeometry()
            x, y = area.right() - WIN_W - 20, area.bottom() - WIN_H - 20
        if self.test:
            x, y = -10000, -10000
        self.move(x, y)

    def text(self):
        return TEXT["en"]

    def menu_state(self):
        return dict(self.cfg, claude=self.claude, autostart=autostart.enabled())

    def save(self):
        if self.test:
            return
        try:
            DATA.mkdir(parents=True, exist_ok=True)
            SETTINGS.write_text(json.dumps(self.cfg), encoding="utf-8")
        except OSError as e:
            log(f"settings: {e}")

    def set_visible(self, on):
        self.cfg["visible"] = on
        if on:
            self.place()
            self.show()
            self.raise_()
        else:
            self.hide()
        self.save()

    # ---------- значок у часов ----------
    def make_tray(self):
        if not QSystemTrayIcon.isSystemTrayAvailable():
            log("System tray is not available")
            if not self.cfg["visible"]:
                self.cfg["visible"] = True          # иначе котика будет не вернуть
            return
        self.tray = QSystemTrayIcon(QIcon(str(ASSETS / "tray.png")), self)
        self.tray.activated.connect(self.tray_click)
        if not WINDOWS:
            # на macOS и Linux щелчки по значку доходят ненадёжно, поэтому есть обычное меню
            self.native_menu = QMenu()
            self.tray.setContextMenu(self.native_menu)
            self.fill_native_menu()
        self.tray.show()

    def fill_native_menu(self):
        if not self.tray or WINDOWS:
            return
        text = self.text()
        self.native_menu.clear()
        for label, action in ((text["toggle"], lambda: self.set_visible(not self.cfg["visible"])),
                              (text["menu"], self.open_menu_near_cat),
                              (text["close"], self.quit)):
            item = QAction(label, self.native_menu)
            item.triggered.connect(action)
            self.native_menu.addAction(item)

    def tray_click(self, reason):
        if reason == QSystemTrayIcon.Trigger:
            self.menu.hide()
            self.set_visible(not self.cfg["visible"])
        elif reason == QSystemTrayIcon.Context and WINDOWS:
            self.menu.open_at(QCursor.pos())

    def open_menu_near_cat(self):
        if not self.cfg["visible"]:
            self.set_visible(True)
        self.menu.open_at(self.mapToGlobal(QPoint(CAT_X + 40, BUBBLE_H + 20)))

    def quit(self):
        if self.tray:
            self.tray.hide()
        QApplication.quit()

    # ---------- меню ----------
    def menu_action(self, key, value):
        if key == "close":
            self.quit()
        elif key == "test":
            if not self.cfg["visible"]:
                self.set_visible(True)
            self.celebrate()
        elif key == "visible":
            self.set_visible(value)
        elif key == "autostart":
            try:
                if not self.test:
                    autostart.set_enabled(value)
            except OSError as e:
                log(f"autostart: {e}")
        elif key == "folder":
            USER_SOUNDS.mkdir(parents=True, exist_ok=True)
            note = USER_SOUNDS / "README.txt"
            if not note.exists():
                note.write_text(
                    "Put your own meow.wav and purr.wav here (16-bit WAV), then restart Clawd Cat.\n",
                    encoding="utf-8")
            if not self.test:
                QDesktopServices.openUrl(QUrl.fromLocalFile(str(USER_SOUNDS)))
        else:
            self.cfg[key] = value
            if key == "top":
                self.apply_flags()
                if self.cfg["visible"]:
                    self.show()
            self.save()
            if key in ("volume", "meow", "sound"):      # сразу дать послушать
                self.meow()

    def meow(self):
        if self.cfg["sound"] and not self.test:
            self.meows.play(self.cfg["meow"], self.cfg["volume"],
                            lambda ms, fn: QTimer.singleShot(ms, fn))

    # ---------- мышка ----------
    def on_cat(self, pos):
        return pos.x() >= CAT_X and pos.y() >= BUBBLE_H

    def mousePressEvent(self, event):
        if event.button() == Qt.RightButton:
            self.menu.open_at(event.globalPosition().toPoint())
        elif event.button() == Qt.LeftButton:
            self.menu.hide()
            self.press = (event.globalPosition().toPoint(), event.position().toPoint(), self.pos())
            self.dragged = False

    def mouseMoveEvent(self, event):
        if not self.press or not event.buttons() & Qt.LeftButton:
            return
        start, _, origin = self.press
        shift = event.globalPosition().toPoint() - start
        if not self.dragged and shift.manhattanLength() < 6:
            return                                   # это ещё щелчок, а не перетаскивание
        if not self.dragged and wayland():
            self.dragged = True
            self.windowHandle().startSystemMove()    # на Wayland окно двигает сама система
            return
        self.dragged = True
        if not wayland():
            self.move(origin + shift)

    def mouseReleaseEvent(self, event):
        if event.button() != Qt.LeftButton or not self.press:
            return
        if not self.dragged and self.on_cat(self.press[1]):
            self.petting.touch(time.time())          # щелчок = погладить
            if self.cfg["sound"] and not self.test:
                self.meows.purr(self.cfg["volume"])
            self.update()
        self.press = None

    def moveEvent(self, event):
        if self.isVisible() and not self.test and self.pos().x() > -5000:
            self.cfg["x"], self.cfg["y"] = self.pos().x(), self.pos().y()
            self.save_timer.start()

    def enterEvent(self, event):
        self.hover = True

    def leaveEvent(self, event):
        self.hover = False

    # ---------- Claude ----------
    def celebrate(self):
        self.party_until = time.time() + 6
        self.meow()

    def update_state(self, sess, n_agents):
        now = time.time()
        done = False
        for s in sess:
            sid, st = s.get("sessionId"), s.get("status")
            changed = s.get("statusUpdatedAt", now * 1000) / 1000
            if st == "busy":
                self.busy_since.setdefault(sid, changed)
            elif st == "idle":
                start = self.busy_since.pop(sid, None)
                if start and changed - start >= MIN_TASK:
                    done = True
        self.open = len(sess)
        self.busy = sum(s.get("status") == "busy" for s in sess)
        self.kits = n_agents
        self.working = bool(self.busy or n_agents)
        if self.working:
            self.last_work = now
        if done:
            self.celebrate()

    def watch(self):
        try:
            self.claude, sess, n_agents = claude_watch.snapshot()
            self.update_state(sess, n_agents)
            if self.tray:
                self.tray.setToolTip(f"Clawd Cat — {self.text()[self.claude]}")
        except Exception as e:           # котик не должен падать из-за чужих файлов
            log(f"watch: {e!r}")

    # ---------- рисование ----------
    def animate(self):
        self.tick_n += 1
        if self.isVisible():
            self.update()

    def choose_mood(self, n, now):
        if now < self.party_until:
            return "happy", (n // 2) % 2
        if self.petting.active(now):
            return "pet", (n // 2) % 2
        if self.working:
            return "work", n % 4 if n % 24 < 22 else 5
        if now - self.last_work < 60:
            return "sit", (n // 4) % 4
        return "sleep", (n // 6) % 2

    def paintEvent(self, event):
        n, now = self.tick_n, time.time()
        text = self.text()
        mood, frame = self.choose_mood(n, now)
        self.mood = mood
        p = QPainter(self)
        p.drawPixmap(CAT_X, BUBBLE_H, self.img[mood][frame])
        for i in range(min(self.kits, MAX_KITS)):
            p.drawPixmap(CAT_X - KIT_STEP * (i + 1) - 8, WIN_H - KIT + 2,
                         self.img["kitten"][((n // 3) + i) % 2])
        head = CAT_X + 38 * SCALE                  # середина котика
        if self.kits > MAX_KITS:
            bubble(p, f"+{self.kits - MAX_KITS}", CAT_X - KIT_STEP * MAX_KITS + 40, WIN_H - 44, WIN_W)
        if mood == "sleep":
            for i in range(3):
                k = (n // 4 + i) % 3
                cells = {c: "#8f89a4" for c in text_cells("z")[0]}
                draw_cells(p, cells, CAT_X + 98 + k * 13, BUBBLE_H + 40 - k * 16, 2 + (k > 1))
        if mood == "happy":
            bubble(p, text["done"], head, BUBBLE_H + 38, WIN_W)
        elif mood == "pet":
            bubble(p, text["purr"], head, BUBBLE_H + 38, WIN_W)
            draw_hearts(p, self.petting.hearts(now), head, BUBBLE_H + 48)
        elif self.hover:
            words = (text["stats"].format(self.open, self.busy, self.kits)
                     if self.claude == "connected" else text[self.claude])
            bubble(p, words, head, BUBBLE_H + 38, WIN_W)
        p.end()


def selftest(report):
    """Проверка без звука. Пишет отчёт и картинки котика рядом с отчётом (в программе нет консоли)."""
    from pathlib import Path
    lines, ok = [], False
    say = lambda *a: lines.append(" ".join(str(x) for x in a))
    shots = Path(report).with_suffix("")
    try:
        app = QApplication.instance() or QApplication(sys.argv)
        say("Clawd Cat", VERSION, "| platform:", QGuiApplication.platformName(), "|", sys.platform)
        Pet.watch = lambda self: None
        p = Pet(test=True)
        p.cfg.update(DEFAULTS)
        p.show()
        now = time.time() * 1000

        def run(label, status, seconds_ago, n):
            p.update_state([{"sessionId": label[0], "status": status,
                             "statusUpdatedAt": now - seconds_ago * 1000}], n)
            image = p.grab()
            say(label, "->", p.mood, "| kittens:", p.kits, "| image:", image.width(), "x", image.height())
            return image

        run("a: idle", "idle", 0, 0)
        shots.mkdir(parents=True, exist_ok=True)
        run("a: working, 2 agents", "busy", 30, 2).save(str(shots / "work.png"))
        run("a: long task done", "idle", 0, 0).save(str(shots / "done.png"))
        p.party_until = p.last_work = 0
        run("b: short task running", "busy", 5, 0)
        run("b: short task done", "idle", 0, 0)
        p.party_until = p.last_work = 0
        p.press = (QPoint(0, 0), QPoint(CAT_X + 76, BUBBLE_H + 80), p.pos())
        p.dragged = False

        class Release:
            def button(self):
                return Qt.LeftButton
        p.mouseReleaseEvent(Release())
        p.hover = False
        p.grab().save(str(shots / "pet.png"))
        say("click ->", p.mood)
        p.menu.open_at(QPoint(0, 0), offscreen=True)
        p.menu.grab().save(str(shots / "menu.png"))
        say("menu rows:", len(p.menu.rows))
        p.menu.hide()
        p.menu.open_at(QPoint(0, 0), offscreen=True)
        for kind, key in (("radio", "kitten"), ("check", "visible")):
            n = next(i for i, row in enumerate(p.menu.rows) if row[0] == kind and row[1] == key)
            p.menu.click(20, p.menu.tops[n] + 5)
        say("after menu clicks: meow", p.cfg["meow"], "| visible", p.cfg["visible"])
        from meow_player import find, prepare
        path = find("meow.wav")
        say("meow found:", bool(path), "| copy prepared:", prepare(path, 3)[0].exists())
        state, sess, n_agents = claude_watch.snapshot()
        say("real Claude:", state, "| sessions", len(sess), "| agents", n_agents,
            "| folder", claude_watch.claude_dir())
        say("tray available:", QSystemTrayIcon.isSystemTrayAvailable())
        if QSystemTrayIcon.isSystemTrayAvailable():
            tray = QSystemTrayIcon(QIcon(str(ASSETS / "tray.png")))
            tray.show()
            app.processEvents()
            say("tray shown:", tray.isVisible())
            tray.hide()
        say("start at login enabled:", autostart.enabled())
        ok = True
    except Exception:
        import traceback
        say(traceback.format_exc())
    say("RESULT:", "all passed" if ok else "FAILED")
    with open(report, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    return 0 if ok else 1


def single_instance():
    """Не даёт запустить второго котика. Возвращает то, что надо держать до выхода, или None."""
    if WINDOWS:
        import ctypes
        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel.CreateMutexW.restype = ctypes.c_void_p
        handle = kernel.CreateMutexW(None, False, "Local\\ClawdCatApp")
        return None if ctypes.get_last_error() == 183 else handle
    import fcntl
    f = open(DATA / "clawdcat.lock", "w")
    try:
        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        f.close()
        return None
    return f


def main():
    if len(sys.argv) > 2 and sys.argv[1] == "--selftest":
        sys.exit(selftest(sys.argv[2]))
    app = QApplication(sys.argv)
    app.setApplicationName("Clawd Cat")
    app.setQuitOnLastWindowClosed(False)
    DATA.mkdir(parents=True, exist_ok=True)
    lock = single_instance()
    if lock is None:                               # котик уже запущен
        return
    try:
        pet = Pet()
        sys.exit(app.exec())
    except Exception:
        import traceback
        log(traceback.format_exc())
        raise


if __name__ == "__main__":
    main()

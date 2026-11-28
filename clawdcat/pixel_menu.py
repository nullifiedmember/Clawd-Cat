# Пиксельное меню котика: по правой кнопке на котике и на значке у часов (Qt)
from functools import lru_cache

from PySide6.QtCore import QPoint, Qt
from PySide6.QtGui import QGuiApplication, QPainter, QPixmap
from PySide6.QtWidgets import QWidget

from pixel_bubble import EDGE, FILL, INK, PIXEL, draw_cells, text_cells

HOVER, ORANGE, EMPTY, LINE = "#fbdcc4", "#da7757", "#e6d3c6", "#e0b9a4"
WIDTH, ROW = 110, 13             # в пиксельных клетках


def layout(state, text):
    """Строки меню сверху вниз: (вид, ключ, подпись). text — надписи выбранного языка."""
    rows = [("label", None, text[state["claude"]]),
            ("line", None, ""),
            ("check", "visible", text["visible"]),
            ("check", "sound", text["sound"]),
            ("label", None, f"{text['volume']}: {state['volume']}"),
            ("volume", "volume", ""),
            ("line", None, ""),
            ("label", None, text["which"])]
    rows += [("radio", key, text[key]) for key in ("normal", "kitten", "big", "double", "random")]
    rows += [("line", None, ""),
             ("check", "top", text["top"]),
             ("check", "autostart", text["autostart"])]
    rows += [("button", key, text[key]) for key in ("test", "folder", "close")]
    return rows


def row_boxes(rows):
    """Где начинается каждая строка и общая высота."""
    tops, y = [], 4
    for kind, _, _ in rows:
        tops.append(y)
        y += 5 if kind == "line" else ROW
    return tops, y + 4


@lru_cache(maxsize=4)
def frame_cells(height):
    """Фон и рамка меню. Это долго, поэтому считаются один раз."""
    shape = {(x, y) for x in range(WIDTH) for y in range(height)}
    for cx, sx in ((0, 1), (WIDTH - 1, -1)):
        for cy, sy in ((0, 1), (height - 1, -1)):
            shape -= {(cx, cy), (cx + sx, cy), (cx, cy + sy)}
    cells = {}
    for x, y in shape:
        border = any((x + dx, y + dy) not in shape for dx in (-1, 0, 1) for dy in (-1, 0, 1))
        cells[(x, y)] = EDGE if border else FILL
    return cells


def menu_cells(state, rows, hover):
    tops, height = row_boxes(rows)
    cells = dict(frame_cells(height))

    def box(x, y, w, h, color):
        for i in range(x, x + w):
            for j in range(y, y + h):
                cells[(i, j)] = color

    def text(x, y, line):
        for i, j in text_cells(line)[0]:
            cells[(x + i, y + j)] = INK

    for n, ((kind, key, label), y) in enumerate(zip(rows, tops)):
        if n == hover and kind in ("check", "radio", "button"):
            box(3, y, WIDTH - 6, ROW, HOVER)
        if kind == "line":
            box(6, y + 2, WIDTH - 12, 1, LINE)
        elif kind == "label":
            text(7, y + 2, label)
        elif kind in ("check", "radio"):
            on = state[key] if kind == "check" else state["meow"] == key
            box(7, y + 2, 7, 7, EDGE)
            box(8, y + 3, 5, 5, FILL)
            if kind == "radio":                      # круглая отметка
                for i, j in ((7, y + 2), (13, y + 2), (7, y + 8), (13, y + 8)):
                    cells[(i, j)] = cells.get((6, y + 5), FILL)
            if on:
                box(9, y + 4, 3, 3, ORANGE)
            text(18, y + 2, label)
        elif kind == "button":
            text(7, y + 2, label)
        elif kind == "volume":
            for bx, sign in ((7, "-"), (WIDTH - 18, "+")):
                box(bx, y, 11, 11, EDGE)
                box(bx + 1, y + 1, 9, 9, HOVER if n == hover else FILL)
                box(bx + 3, y + 5, 5, 1, INK)
                if sign == "+":
                    box(bx + 5, y + 3, 1, 5, INK)
            for i in range(10):                      # ступени растут вправо
                h = 3 + i * 8 // 10
                box(23 + i * 5, y + 11 - h, 4, h, ORANGE if i < state["volume"] else EMPTY)
    return cells, height


def volume_click(x, current):
    """Новая громкость по клику в клетке x строки громкости."""
    if x < 21:
        return max(1, current - 1)
    if x >= WIDTH - 20:
        return min(10, current + 1)
    return max(1, min(10, (x - 23) // 5 + 1))


class PixelMenu(QWidget):
    def __init__(self, state, text, on_action):
        """state() — словарь для галочек, text() — надписи; on_action(ключ, значение)."""
        super().__init__(None, Qt.Popup | Qt.FramelessWindowHint | Qt.NoDropShadowWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setMouseTracking(True)
        self.setCursor(Qt.PointingHandCursor)
        self.get_state, self.get_text, self.on_action = state, text, on_action
        self.hover = -1
        self.refresh()

    def refresh(self):
        self.state = self.get_state()
        self.rows = layout(self.state, self.get_text())
        self.tops, height = row_boxes(self.rows)
        self.setFixedSize(WIDTH * PIXEL, height * PIXEL)
        self.pictures = {}               # готовые картинки меню: подсвеченная строка -> QPixmap
        self.update()

    def open_at(self, point, offscreen=False):
        """Открыть так, чтобы правый нижний угол меню был у курсора, не выезжая за экран."""
        self.hover = -1
        self.refresh()
        w, h = self.width(), self.height()
        screen = QGuiApplication.screenAt(point) or QGuiApplication.primaryScreen()
        area = screen.availableGeometry()
        x = max(area.left(), min(point.x() - w, area.right() - w))
        y = max(area.top(), min(point.y() - h, area.bottom() - h))
        self.move(QPoint(-10000, -10000) if offscreen else QPoint(x, y))
        self.show()
        if not offscreen:
            self.raise_()
            self.activateWindow()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.drawPixmap(0, 0, self.picture())
        painter.end()

    def picture(self):
        ratio = self.devicePixelRatioF()
        key = (self.hover, ratio)
        if key not in self.pictures:
            image = QPixmap(round(self.width() * ratio), round(self.height() * ratio))
            image.setDevicePixelRatio(ratio)
            image.fill(Qt.transparent)
            painter = QPainter(image)
            draw_cells(painter, menu_cells(self.state, self.rows, self.hover)[0], 0, 0)
            painter.end()
            self.pictures[key] = image
        return self.pictures[key]

    def row_at(self, y):
        for n, ((kind, _, _), top) in enumerate(zip(self.rows, self.tops)):
            if top <= y < top + (5 if kind == "line" else ROW):
                return n
        return -1

    def mouseMoveEvent(self, event):
        n = self.row_at(int(event.position().y()) // PIXEL)
        if n != self.hover:
            self.hover = n
            self.update()

    def leaveEvent(self, event):
        self.hover = -1
        self.update()

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Escape:
            self.hide()

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            pos = event.position()
            self.click(int(pos.x()) // PIXEL, int(pos.y()) // PIXEL)

    def click(self, x, y):
        n = self.row_at(y)
        if n < 0:
            return
        kind, key, _ = self.rows[n]
        if kind == "check":
            self.on_action(key, not self.state[key])
        elif kind == "radio":
            self.on_action("meow", key)
        elif kind == "volume":
            self.on_action("volume", volume_click(x, self.state["volume"]))
        elif kind == "button":
            self.hide()
            self.on_action(key, None)
            return
        if self.isVisible():
            self.refresh()

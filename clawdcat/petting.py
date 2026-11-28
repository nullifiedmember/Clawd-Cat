# Поглаживание котика (щелчком) и летящие сердечки в стиле Clawd
from pixel_bubble import draw_cells

PURR = 3.5            # сколько секунд котик мурчит после поглаживания
CELL = 4              # клетка того же размера, что и у самого котика
ORANGE, PINK, EYE = "#da7757", "#eeaa96", "#141412"
# квадратное сердечко из крупных клеток, как у Clawd
HEART = (".##.##.", "#######", "#######", "#######", ".#####.", "..###..", "...#...")


class Petting:
    def __init__(self):
        self.until = self.start = 0

    def touch(self, now):
        if now >= self.until:
            self.start = now
        self.until = now + PURR

    def active(self, now):
        return now < self.until

    def hearts(self, now):
        """(сдвиг в сторону, насколько поднялось от 0 до 1, цвет) для каждого сердечка."""
        age = now - self.start
        out = []
        for i, side in enumerate((-64, 56, -50, 60)):
            t = age - i * 0.35
            if t >= 0:
                out.append((side, (t % 1.4) / 1.4, ORANGE if i < 2 else PINK))
        return out


def heart_cells(color):
    return {(i, j): (EYE if dot == "E" else color)
            for j, row in enumerate(HEART) for i, dot in enumerate(row) if dot != "."}


def draw_hearts(canvas, hearts, x, bottom):
    for side, up, color in hearts:
        top = int(bottom - len(HEART) * CELL - up * 56) // CELL * CELL   # шагают по клеткам
        draw_cells(canvas, heart_cells(color), x + side - 14, top, CELL)

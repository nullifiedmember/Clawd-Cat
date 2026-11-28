# Clawd Cat по картинке пользователя, клетка в клетку (картинка 512 px = сетка 32x32)
# -> art/*.png и preview.png. Прежние варианты: make_pet_v1.py/art_v1, make_pet_v2.py/art_v2
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ART = HERE / "art"
BODY = (218, 119, 87, 255)
PINK = (238, 170, 150, 255)
EYE = (20, 20, 18, 255)
WHISKER = (58, 55, 40, 255)
LID, LID_EDGE, BASE = (185, 180, 200, 255), (143, 137, 164, 255), (110, 104, 134, 255)
SCREEN = (38, 34, 48, 255)
CODE = ((238, 170, 150, 255), (150, 210, 160, 255), (150, 180, 235, 255))


class Pic:
    """Рисование в клетках исходной картинки. s — пикселей спрайта в клетке."""
    def __init__(self, w, h, s, ox, oy):
        self.img = Image.new("RGBA", (w, h))
        self.d = ImageDraw.Draw(self.img)
        self.s, self.ox, self.oy = s, ox, oy

    def box(self, x, y, w, h, color=BODY):
        x, y = self.ox + x * self.s, self.oy + y * self.s
        self.d.rectangle([x, y, x + w * self.s - 1, y + h * self.s - 1], fill=color)


def mirror(x, w):
    return 32 - x - w


def cat(p, dy=0, eyes="open", legs=True, arms="side", twitch=0):
    """dy — сдвиг в клетках вниз (минус — прыжок)."""
    # усы
    for x, y, w in ((2, 14 + twitch, 2), (4, 15, 4), (4, 17, 4), (2, 18 - twitch, 2)):
        for xx in (x, mirror(x, w)):
            p.box(xx, y + dy, w, 1, WHISKER)
    # уши
    for x, y, w in ((8, 8, 1), (8, 9, 2), (8, 10, 3), (8, 11, 4)):
        for xx in (x, mirror(x, w)):
            p.box(xx, y + dy, w, 1)
    for x, y, w, h in ((9, 10, 1, 2), (10, 11, 1, 1)):
        for xx in (x, mirror(x, w)):
            p.box(xx, y + dy, w, h, PINK)
    p.box(8, 12 + dy, 16, 10)                      # тело
    if legs:
        for x in (9, 11, 20, 22):
            p.box(x, 22 + dy, 1, 3)
    if arms in ("side", "up"):
        y = 19 if arms == "side" else 12
        for x in (6, 24):
            p.box(x, y + dy, 2, 2)
    for x in (11, 20):                             # глаза
        if eyes == "open":
            p.box(x, 14 + dy, 1, 2, EYE)
        elif eyes == "shut":
            p.box(x - .5, 15 + dy, 2, .5, EYE)
        else:                                      # радость ^ ^
            p.box(x, 14 + dy, 1, 1, EYE)
            p.box(x - 1, 15 + dy, 1, 1, EYE)
            p.box(x + 1, 15 + dy, 1, 1, EYE)
    p.box(15, 17 + dy, 2, 1, PINK)                 # носик


def big():
    return Pic(76, 68, 2, 6, 8)                    # пол на y=58


def sit(eyes="open", dy=0, arms="side", twitch=0):
    p = big()
    cat(p, dy, eyes, True, arms, twitch)
    return p.img


def sleep(frame):
    p = big()
    cat(p, 3 + frame * .5, "shut", legs=False)
    return p.img


def work(frame, eyes="open"):
    p = big()
    cat(p, frame % 2 * .5, eyes, legs=False, arms=None)
    p.box(10, 18.5, 12, 6, LID_EDGE)               # ноутбук экраном к нам
    p.box(10.5, 19, 11, 5, SCREEN)
    lines = ((0, 4, CODE[0]), (1, 6, CODE[1]), (1, 3, CODE[2]), (2, 5, CODE[0]),
             (0, 7, CODE[1]), (1, 4, CODE[2]))
    for row in range(4):                           # код ползёт вверх
        indent, width, color = lines[(row + frame) % len(lines)]
        p.box(11.5 + indent, 19.5 + row * 1.1, width, .5, color)
    p.box(8, 24.5, 16, 1, LID)                     # клавиатура
    p.box(8.5, 25.5, 15, .5, BASE)
    for x, up in ((6, frame % 2 == 0), (24, frame % 2 == 1)):   # лапки стучат по очереди
        p.box(x, 19 if up else 21, 2, 2)
    return p.img


def kitten(frame):
    p = Pic(38, 38, 1, 3, 6)
    cat(p, frame, legs=not frame)
    return p.img


FRAMES = {
    "sleep": [sleep(0), sleep(1)],
    "sit": [sit(), sit(twitch=.5), sit(), sit("shut")],
    "work": [work(0), work(1), work(2), work(3), work(4), work(5, "shut")],
    "happy": [sit("joy", arms="up"), sit("joy", -2, "up", .5)],
    "kitten": [kitten(0), kitten(1)],
    "pet": [sit("joy"), sit("joy", .5, twitch=.5)],   # гладят: жмурится
}

if __name__ == "__main__":
    ART.mkdir(exist_ok=True)
    for name, frames in FRAMES.items():
        for i, im in enumerate(frames):
            im.save(ART / f"{name}_{i}.png")
            box = im.getbbox()
            print(name, i, "отступы", box[0], box[1], im.width - box[2], im.height - box[3])
    shots = [FRAMES["sleep"][0], FRAMES["work"][0], FRAMES["work"][1], FRAMES["happy"][1],
             FRAMES["sit"][0], FRAMES["kitten"][0]]
    sheet = Image.new("RGBA", (76 * 3, 68 * 2))
    for i, s in enumerate(shots):
        sheet.alpha_composite(s, (i % 3 * 76, i // 3 * 68 + 68 - s.height))
    sheet.resize((sheet.width * 6, sheet.height * 6), Image.NEAREST).save(HERE / "preview.png")

"""Vẽ ảnh minh họa cho từng lựa chọn ở các bước hỏi: data/options/<mã>.png.

Đây là tranh minh họa kiểu phẳng, không phải ảnh chụp. Muốn dùng ảnh thật, chép ảnh
vào data/options/ với đúng tên mã (ví dụ vet_thoi.jpg); main.py ưu tiên .jpg/.png/.jpeg
có sẵn và chỉ dùng bản vẽ khi không thấy.
"""

import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent / "data" / "options"
W, H, S = 480, 360, 3  # kích thước xuất, hệ số vẽ siêu mẫu để khử răng cưa


# ----------------------------------------------------------------- tiện ích màu
def rgb(c):
    c = c.lstrip("#")
    return tuple(int(c[i : i + 2], 16) for i in (0, 2, 4))


def mix(a, b, t):
    ra, rb = rgb(a), rgb(b)
    return "#%02x%02x%02x" % tuple(round(ra[i] + (rb[i] - ra[i]) * t) for i in range(3))


def font(size):
    for path in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ):
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


# ----------------------------------------------------------------- bút vẽ
class Pen:
    def __init__(self, top, bottom):
        self.im = Image.new("RGBA", (W * S, H * S))
        d = ImageDraw.Draw(self.im)
        for y in range(H * S):
            d.line((0, y, W * S, y), fill=mix(top, bottom, y / (H * S - 1)))
        self.d = ImageDraw.Draw(self.im)

    @staticmethod
    def P(pts):
        return [(x * S, y * S) for x, y in pts]

    def poly(self, pts, fill=None, outline=None, w=1.5):
        if fill:
            self.d.polygon(self.P(pts), fill=fill)
        if outline:
            self.line(list(pts) + [pts[0]], outline, w)

    def line(self, pts, fill, w=2):
        pp = self.P(pts)
        self.d.line(pp, fill=fill, width=max(1, int(w * S)), joint="curve")
        if w >= 3:
            r = w * S / 2
            for x, y in (pp[0], pp[-1]):
                self.d.ellipse((x - r, y - r, x + r, y + r), fill=fill)

    def ell(self, cx, cy, rx, ry, fill=None, outline=None, w=1.5):
        self.d.ellipse(
            ((cx - rx) * S, (cy - ry) * S, (cx + rx) * S, (cy + ry) * S),
            fill=fill,
            outline=outline,
            width=int(w * S) if outline else 0,
        )

    def rrect(self, box, r, fill=None, outline=None, w=1.5):
        self.d.rounded_rectangle(
            [box[0] * S, box[1] * S, box[2] * S, box[3] * S],
            radius=r * S,
            fill=fill,
            outline=outline,
            width=int(w * S) if outline else 0,
        )

    def rect(self, box, fill):
        self.d.rectangle([box[0] * S, box[1] * S, box[2] * S, box[3] * S], fill=fill)

    def text(self, xy, s, fill, size):
        self.d.text((xy[0] * S, xy[1] * S), s, fill=fill, font=font(size * S), anchor="mm")

    def veil(self, fn):
        """Vẽ lớp mờ (sương, mưa): fn(draw, S) vẽ bằng màu RGBA."""
        layer = Image.new("RGBA", self.im.size, (0, 0, 0, 0))
        fn(ImageDraw.Draw(layer), S)
        self.im = Image.alpha_composite(self.im, layer)
        self.d = ImageDraw.Draw(self.im)

    def save(self, name):
        out = self.im.convert("RGB").resize((W, H), Image.LANCZOS)
        OUT.mkdir(parents=True, exist_ok=True)
        out.save(OUT / f"{name}.png", optimize=True)


# ----------------------------------------------------------------- hình học
def bez(p0, p1, p2, t):
    u = 1 - t
    return (
        u * u * p0[0] + 2 * u * t * p1[0] + t * t * p2[0],
        u * u * p0[1] + 2 * u * t * p1[1] + t * t * p2[1],
    )


def tang(p0, p1, p2, t):
    return (
        2 * (1 - t) * (p1[0] - p0[0]) + 2 * t * (p2[0] - p1[0]),
        2 * (1 - t) * (p1[1] - p0[1]) + 2 * t * (p2[1] - p1[1]),
    )


def spin(pts, cx, cy, ang):
    c, s = math.cos(ang), math.sin(ang)
    return [(cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c) for x, y in pts]


class Leaf:
    """Phiến lá: đường cong bậc hai + độ rộng thon dần về chóp."""

    def __init__(self, p0, p1, p2, w):
        self.p0, self.p1, self.p2, self.w = p0, p1, p2, w

    def half(self, t):
        return self.w / 2 * (1 - t**1.8) ** 0.8 * (0.45 + 0.55 * min(1, t * 6))

    def center(self, t):
        return bez(self.p0, self.p1, self.p2, t)

    def angle(self, t):
        tx, ty = tang(self.p0, self.p1, self.p2, t)
        return math.atan2(ty, tx)

    def pt(self, t, s):
        x, y = self.center(t)
        a = self.angle(t)
        h = self.half(t)
        return (x - math.sin(a) * s * h, y + math.cos(a) * s * h)

    def outline(self, t0=0.0, t1=1.0, n=48, jag=0.0):
        left, right = [], []
        for i in range(n + 1):
            t = t0 + (t1 - t0) * i / n
            sl = 1 - (jag if i % 2 else 0)
            sr = 1 - (jag if (i + 1) % 2 else 0)
            left.append(self.pt(t, -sl))
            right.append(self.pt(t, sr))
        return left + right[::-1]

    def draw(self, pen, fill, edge=None, midrib=None, veins=None, jag=0.0, w=1.6):
        pen.poly(self.outline(jag=jag), fill, edge or mix(fill, "#000000", 0.28), w)
        if veins:
            for s in (-0.62, -0.31, 0.31, 0.62):
                pen.line([self.pt(0.03 + 0.9 * i / 24, s) for i in range(25)], veins, 1.2)
        if midrib:
            pen.line([self.pt(0.02 + 0.92 * i / 24, 0) for i in range(25)], midrib, 2.4)

    def gradient(self, pen, c0, c1, steps=26, jag=0.0, edge=None, midrib=None):
        for i in range(steps):
            a, b = i / steps, (i + 1) / steps + 0.004
            pen.poly(self.outline(a, min(1, b), 4, jag), mix(c0, c1, (a + b) / 2))
        pen.line(self.outline()[:49], edge or mix(c0, "#000000", 0.3), 1.4)
        pen.line(self.outline()[49:], edge or mix(c0, "#000000", 0.3), 1.4)
        if midrib:
            pen.line([self.pt(0.02 + 0.92 * i / 24, 0) for i in range(25)], midrib, 2.2)


def rot_ell(pen, cx, cy, rx, ry, ang, fill, outline=None, w=1.2, n=28):
    pts = [(cx + rx * math.cos(2 * math.pi * i / n), cy + ry * math.sin(2 * math.pi * i / n)) for i in range(n)]
    pen.poly(spin(pts, cx, cy, ang), fill, outline, w)


def spindle(pen, cx, cy, length, wid, ang, fill, outline=None, w=2.5):
    up = [(length / 2 * t, wid / 2 * (1 - t * t) ** 0.85) for t in [i / 14 - 1 for i in range(29)]]
    lo = [(x, -y) for x, y in up[::-1]]
    pts = [(cx + x, cy + y) for x, y in up + lo]
    pen.poly(spin(pts, cx, cy, ang), fill, outline, w)


def ring(pen, cx, cy, rx, ry, col="#e2452b", w=5):
    n = 16
    for i in range(n):
        a0 = i * 360 / n
        pen.d.arc(
            ((cx - rx) * S, (cy - ry) * S, (cx + rx) * S, (cy + ry) * S),
            a0,
            a0 + 360 / n * 0.62,
            fill=col,
            width=int(w * S),
        )


# ----------------------------------------------------------------- màu chung
LEAF = "#7fb255"
LEAF_D = "#4f8a3a"
VEIN = "#6a9f46"
BROWN = "#7b3f22"
SKY = ("#dff0f7", "#f2f8ec")
CREAM = ("#f6f1de", "#e9e2c6")
MINT = ("#eef5e6", "#dcebd0")
STRAW = ("#f8f1d6", "#efe3b4")
WATER = "#a9cfdc"
MUD = "#7a5c3a"
STEM = "#8fbf62"


def big_leaf(pen, fill=LEAF, w=130, veins=True, tip=False):
    lf = Leaf((-170, 300), (230, 90), (455, 215), w) if tip else Leaf((-170, 290), (230, 120), (500, 190), w)
    lf.draw(pen, fill, mix(fill, "#000000", 0.3), midrib=mix(fill, "#ffffff", 0.35), veins=mix(fill, "#000000", 0.1) if veins else None)
    return lf


def tiller(pen, base, tip, bend, w, fill, midrib=True):
    mx, my = (base[0] + tip[0]) / 2, (base[1] + tip[1]) / 2
    ctrl = (mx + bend[0], my + bend[1])
    lf = Leaf(base, ctrl, tip, w)
    pen.poly(lf.outline(n=30), fill, mix(fill, "#000000", 0.28), 1.3)
    if midrib:
        pen.line([lf.pt(0.04 + 0.86 * i / 14, 0) for i in range(15)], mix(fill, "#ffffff", 0.4), 1.3)
    return lf


def clump(pen, base, n, height, spread, fill=LEAF, w=17, droop=0.75, seed=1, shade=True):
    rnd = random.Random(seed)
    for i in range(n):
        a = -spread + 2 * spread * i / max(1, n - 1)
        hh = height * (0.82 + 0.18 * rnd.random())
        tip = (base[0] + math.sin(a) * hh * droop, base[1] - math.cos(a) * hh * 0.92)
        bend = (math.sin(a) * hh * 0.22, -hh * 0.08)
        col = mix(fill, "#ffffff" if i % 2 else "#000000", 0.08) if shade else fill
        tiller(pen, base, tip, bend, w, col)


def field_bg(pen, water=True, y=262):
    pen.rect((0, y + 30, W, H), MUD)
    if water:
        pen.rect((0, y, W, y + 34), WATER)
        for x in range(10, W, 70):
            pen.line([(x, y + 12), (x + 34, y + 12)], "#d3e8ef", 2)
    else:
        pen.rect((0, y, W, H), MUD)


def panicle(pen, p0, p1, p2, fill_fn, n=14, size=(24, 11), stalk="#a8b45a", spread=0.95):
    pen.line([bez(p0, p1, p2, i / 20) for i in range(21)], stalk, 4)
    for i in range(n):
        t = 0.18 + 0.82 * i / (n - 1)
        x, y = bez(p0, p1, p2, t)
        tx, ty = tang(p0, p1, p2, t)
        a2 = math.atan2(ty, tx) + (spread if i % 2 == 0 else -spread)
        gx, gy = x + math.cos(a2) * size[0] * 0.55, y + math.sin(a2) * size[0] * 0.55
        pen.line([(x, y), (gx, gy)], stalk, 1.8)
        fill, edge = fill_fn(i)
        rot_ell(pen, gx + math.cos(a2) * size[0] * 0.32, gy + math.sin(a2) * size[0] * 0.32, size[0] / 2, size[1] / 2, a2, fill, edge, 1.2)


GOLD = lambda i: ("#e8c85a", "#a8842a")
GREEN_GRAIN = lambda i: ("#bcd26a", "#7f973a")


def culm(pen, x, y0, y1, w=10, fill=STEM):
    pen.line([(x, y0), (x, y1)], fill, w)


ICONS = {}


def icon(code, palette):
    def wrap(fn):
        def run():
            pen = Pen(*palette)
            fn(pen)
            pen.save(code)

        ICONS[code] = run
        return fn

    return wrap


# ===================================================================== GIAI ĐOẠN
@icon("stage_ma", SKY)
def _(p):
    field_bg(p)
    for i, x in enumerate((70, 150, 235, 320, 405)):
        for a in (-0.5, 0.0, 0.5):
            tiller(p, (x, 275), (x + math.sin(a) * 60, 275 - math.cos(a) * 80), (math.sin(a) * 10, -4), 9, "#8cc65a")


@icon("stage_de_nhanh", SKY)
def _(p):
    field_bg(p)
    clump(p, (240, 285), 9, 200, 1.15, seed=2)
    clump(p, (95, 285), 5, 110, 0.9, fill="#92c862", w=11, seed=3)
    clump(p, (385, 285), 5, 110, 0.9, fill="#92c862", w=11, seed=4)


@icon("stage_lam_dong", SKY)
def _(p):
    field_bg(p)
    clump(p, (240, 285), 8, 215, 1.0, seed=5)
    culm(p, 240, 285, 110, 20, "#7fb55a")
    p.ell(240, 170, 26, 62, "#a6d27a", "#5c8f3e", 2)
    p.line([(240, 120), (240, 220)], "#cfe9ae", 3)
    tiller(p, (240, 110), (262, 40), (14, -10), 14, "#6fae4a")
    tiller(p, (240, 150), (170, 70), (-10, 6), 14, "#79b552")


@icon("stage_tro", SKY)
def _(p):
    field_bg(p)
    clump(p, (240, 285), 6, 170, 0.9, seed=6, w=15)
    for x, hx, hy in ((200, -60, 70), (245, 0, 60), (290, 70, 80)):
        culm(p, x, 285, 120 if x != 245 else 90, 8)
        panicle(p, (x, 125 if x != 245 else 95), (x + hx * 0.2, 60), (x + hx, hy + 20), GREEN_GRAIN, n=11, size=(20, 9))


@icon("stage_chin", ("#fbf0cc", "#f3e0a0"))
def _(p):
    p.rect((0, 285, W, H), "#a98a4e")
    clump(p, (240, 295), 6, 120, 0.9, fill="#c6b259", w=13, seed=8)
    for x, hx in ((150, -70), (240, 10), (330, 80)):
        culm(p, x, 295, 120, 7, "#c9b45a")
        panicle(p, (x, 120), (x + hx * 0.3, 40), (x + hx, 170), GOLD, n=13, size=(24, 11), stalk="#c9a43a")


# ===================================================================== BỘ PHẬN
@icon("bo_phan_la", MINT)
def _(p):
    lf = big_leaf(p)
    ring(p, *lf.center(0.5), 105, 80)


@icon("bo_phan_be_la", MINT)
def _(p):
    culm(p, 240, 340, 40, 12, "#a9cf80")
    p.rrect((180, 130, 300, 320), 26, "#8cc65a", "#4f8a3a", 2.5)
    for x in (205, 225, 255, 275):
        p.line([(x, 150), (x, 305)], "#74b04a", 2)
    tiller(p, (210, 140), (70, 60), (-10, 20), 38, LEAF)
    tiller(p, (270, 140), (420, 70), (10, 20), 38, LEAF)
    ring(p, 240, 225, 85, 112)


@icon("bo_phan_co_bong", MINT)
def _(p):
    culm(p, 240, 345, 165, 10, "#a9cf80")
    tiller(p, (240, 300), (110, 220), (-20, 10), 30, LEAF)
    panicle(p, (240, 165), (300, 60), (350, 230), GREEN_GRAIN, n=12, size=(24, 11))
    ring(p, 240, 175, 40, 36)


@icon("bo_phan_hat", MINT)
def _(p):
    p.line([(80, 300), (240, 170), (400, 90)], "#a8b45a", 4)
    for i, (x, y, a) in enumerate(((120, 190, -0.9), (200, 120, -0.2), (290, 200, 0.6), (210, 250, 0.2), (340, 130, -0.5), (150, 270, -0.4))):
        rot_ell(p, x, y, 52, 24, a, "#e8c85a", "#a8842a", 2.5)
        p.line(list(spin([(x - 40, y), (x + 40, y)], x, y, a)), "#c9a53c", 2)
    ring(p, 240, 190, 200, 140)


@icon("bo_phan_goc", ("#eaf2e0", "#d9e6cc"))
def _(p):
    field_bg(p, y=190)
    for x in (200, 240, 280):
        culm(p, x, 200, 40, 12, "#8fc062")
    tiller(p, (240, 150), (100, 60), (-10, 10), 22, LEAF)
    tiller(p, (240, 150), (380, 60), (10, 10), 22, LEAF)
    for x in (190, 215, 240, 265, 290):
        p.line([(x, 250), (x - 10 + (x % 3) * 8, 330)], "#e8dcc0", 3)
    ring(p, 240, 215, 90, 62)


@icon("bo_phan_re", ("#ece5d4", "#d6c8aa"))
def _(p):
    p.rect((0, 130, W, H), "#7c5e3f")
    p.rect((0, 112, W, 136), WATER)
    culm(p, 240, 15, 132, 16, "#8fc062")
    tiller(p, (240, 90), (120, 25), (-12, 6), 18, LEAF)
    tiller(p, (240, 90), (360, 25), (12, 6), 18, LEAF)
    for x, a in ((210, -0.85), (225, -0.45), (240, -0.05), (255, 0.35), (270, 0.8)):
        end = (240 + math.sin(a) * 140, 136 + math.cos(a) * 180)
        pts = [bez((x, 132), (x + math.sin(a) * 36, 205), end, t / 12) for t in range(13)]
        p.line(pts, "#f2e8cf", 3.5)
    ring(p, 240, 232, 138, 96)


@icon("bo_phan_ca_cay", MINT)
def _(p):
    p.rect((0, 300, W, H), "#8a6f4a")
    clump(p, (110, 305), 6, 230, 0.55, fill="#b4d789", w=10, seed=9, shade=False)
    for i, a in enumerate((-0.9, -0.45, 0.0, 0.45, 0.9)):
        tip = (320 + math.sin(a) * 95, 305 - math.cos(a) * 85)
        tiller(p, (320, 305), tip, (math.sin(a) * 25, 22), 20, "#d9d46a")
    ring(p, 320, 245, 125, 85)


# ===================================================================== VẾT TRÊN LÁ
def halo(p, cx, cy, L, Wd, ang):
    spindle(p, cx, cy, L + 18, Wd + 18, ang, "#c9d96a")


@icon("vet_thoi", CREAM)
def _(p):
    lf = big_leaf(p)
    for t, s, L, Wd in ((0.3, -0.25, 105, 38), (0.52, 0.2, 130, 46), (0.74, -0.1, 90, 32)):
        cx, cy = lf.pt(t, s)
        a = lf.angle(t) + 0.12
        halo(p, cx, cy, L, Wd, a)
        spindle(p, cx, cy, L, Wd, a, "#d8d6c6", BROWN, 3)


@icon("tam_xam_trang", CREAM)
def _(p):
    p.rect((0, 0, W, H), LEAF)
    for s in (-100, -50, 50, 100):
        p.line([(0, 180 + s), (W, 180 + s * 0.8)], VEIN, 2)
    halo(p, 240, 180, 360, 150, -0.08)
    spindle(p, 240, 180, 340, 130, -0.08, "#9c5a36", None)
    spindle(p, 240, 180, 310, 104, -0.08, "#e9e7dc", None)
    rnd = random.Random(3)
    for _ in range(14):
        p.ell(240 + rnd.randint(-110, 110), 180 + rnd.randint(-22, 22), 3, 3, "#8d8a7c")


@icon("vien_nau_do", CREAM)
def _(p):
    p.rect((0, 0, W, H), LEAF)
    for s in (-100, -50, 50, 100):
        p.line([(0, 180 + s), (W, 180 + s * 0.8)], VEIN, 2)
    halo(p, 240, 180, 360, 150, -0.08)
    spindle(p, 240, 180, 340, 130, -0.08, "#8b3a24", None)
    spindle(p, 240, 180, 296, 96, -0.08, "#c8b88f", None)


@icon("vet_tron", CREAM)
def _(p):
    big_leaf(p)
    rnd = random.Random(7)
    for x, y in ((120, 200), (190, 165), (250, 175), (300, 150), (345, 195), (410, 175), (230, 215), (160, 235)):
        r = rnd.randint(11, 17)
        p.ell(x, y, r + 7, r + 5, "#c7d86a")
        p.ell(x, y, r, r - 3, "#c9a073", "#7b3f22", 2.5)
        p.ell(x, y, r * 0.35, r * 0.3, "#8a5a3a")


@icon("soc_gon_song", CREAM)
def _(p):
    lf = big_leaf(p)
    t0, t1, n = 0.18, 0.92, 40
    edge = [lf.pt(t0 + (t1 - t0) * i / n, 1.0) for i in range(n + 1)]
    wave = [lf.pt(t0 + (t1 - t0) * i / n, 0.45 + 0.13 * math.sin(i * 0.9)) for i in range(n + 1)]
    p.poly(edge + wave[::-1], "#e6d58a", "#c9b45a", 2)


@icon("trang_kho_mep", CREAM)
def _(p):
    lf = big_leaf(p, tip=True)
    tip = [lf.pt(0.68 + 0.32 * i / 12, s) for i, s in enumerate([-1] * 13)]
    n = 24
    top = [lf.pt(0.7 + 0.3 * i / n, -1) for i in range(n + 1)]
    bot = [lf.pt(0.7 + 0.3 * i / n, 1) for i in range(n + 1)]
    wavy = [lf.pt(0.7, -1 + 2 * j / 10 + 0.08 * ((-1) ** j)) for j in range(11)]
    p.poly(top + bot[::-1] + wavy, "#efe9cf", "#c9b88a", 2)
    edge = [lf.pt(0.3 + 0.42 * i / 30, 1.0) for i in range(31)]
    inner = [lf.pt(0.3 + 0.42 * i / 30, 0.55 + 0.12 * math.sin(i * 0.7)) for i in range(31)]
    p.poly(edge + inner[::-1], "#efe9cf", "#c9b88a", 2)


@icon("soc_giua_gan", CREAM)
def _(p):
    lf = big_leaf(p)
    for s in (-0.78, -0.47, -0.16, 0.16, 0.47, 0.78):
        for a, b in ((0.12, 0.34), (0.38, 0.62), (0.66, 0.86)):
            p.line([lf.pt(a + (b - a) * i / 6, s) for i in range(7)], "#c79a4a", 3.4)


@icon("trong_mo", CREAM)
def _(p):
    lf = big_leaf(p)
    for t, s, L in ((0.3, -0.3, 80), (0.52, 0.25, 110), (0.76, -0.05, 70)):
        cx, cy = lf.pt(t, s)
        a = lf.angle(t)
        rot_ell(p, cx, cy, L / 2, 20, a, "#3f8f5a", "#2f6d44", 2)
        rot_ell(p, cx, cy, L / 2 - 8, 11, a, "#5fb078", None)
        p.line(spin([(cx - L / 4, cy - 7), (cx + L / 6, cy - 7)], cx, cy, a), "#e8f7ee", 3)


@icon("gion_dich", CREAM)
def _(p):
    lf = big_leaf(p)
    n = 30
    edge = [lf.pt(0.2 + 0.7 * i / n, 1.0) for i in range(n + 1)]
    inner = [lf.pt(0.2 + 0.7 * i / n, 0.5 + 0.1 * math.sin(i)) for i in range(n + 1)]
    p.poly(edge + inner[::-1], "#e8dd8e", "#c9b45a", 2)
    for t, s, r in ((0.3, 0.7, 11), (0.42, 0.62, 14), (0.55, 0.75, 12), (0.66, 0.6, 15), (0.78, 0.7, 11), (0.5, 0.45, 9)):
        x, y = lf.pt(t, s)
        p.ell(x, y, r, r, "#e6a91f", "#b3790f", 2)
        p.ell(x - r * 0.3, y - r * 0.35, r * 0.3, r * 0.22, "#fff3c2")


def sheath_bg(p):
    p.rect((130, 0, 350, H), "#9ccd6e")
    for x in (160, 200, 240, 280, 320):
        p.line([(x, 0), (x, H)], "#86bb58", 2)
    p.rect((130, 0, 136, H), "#6aa240")
    p.rect((344, 0, 350, H), "#6aa240")


@icon("van_bau_duc", CREAM)
def _(p):
    sheath_bg(p)
    for cy in (90, 170, 250):
        p.ell(240, cy, 100, 52, "#c7d86a")
    for cy, dx in ((100, -18), (170, 14), (245, -8)):
        rot_ell(p, 240 + dx, cy, 92, 44, 0, "#b8cf9a", "#7b3f22", 3)
        rot_ell(p, 240 + dx, cy, 70, 28, 0, "#e3e0d1")
    for y in (60, 130, 205, 280):
        p.line([(140 + i * 12, y + 6 * math.sin(i * 0.8 + y)) for i in range(0, 17)], "#8a5a34", 3)


@icon("sat_mat_nuoc", ("#eaf2e0", "#d9e6cc"))
def _(p):
    p.rect((0, 220, W, 290), WATER)
    p.rect((0, 290, W, H), MUD)
    for x in range(10, W, 80):
        p.line([(x, 250), (x + 40, 250)], "#d3e8ef", 2)
    for x in (150, 240, 330):
        p.rrect((x - 36, 20, x + 36, 235), 18, "#92c964", "#5f9a3c", 2)
        for dx in (-16, 0, 16):
            p.line([(x + dx, 30), (x + dx, 225)], "#7db553", 1.6)
        rot_ell(p, x, 200, 34, 17, 0, "#c9a073", BROWN, 2.5)
        rot_ell(p, x, 200, 20, 8, 0, "#e3e0d1")
    p.line([(0, 222), (W, 222)], "#6fa9bb", 3)


@icon("vet_be_dong", CREAM)
def _(p):
    culm(p, 240, 360, 20, 12, "#a9cf80")
    p.ell(240, 190, 78, 140, "#a6d27a", "#5c8f3e", 3)
    for dx in (-40, -20, 20, 40):
        p.line([(240 + dx * 0.9, 80), (240 + dx * 0.9, 300)], "#8fc062", 1.6)
    halo(p, 240, 190, 150, 64, 0.85)
    spindle(p, 240, 190, 140, 52, 0.85, "#dcdacb", BROWN, 3.5)
    tiller(p, (240, 60), (330, 10), (10, -6), 20, "#6fae4a")


@icon("khong_co_vet", CREAM)
def _(p):
    big_leaf(p, w=150)
    p.ell(300, 160, 100, 100, "#cfe8aa", "#5a4a3a", 8)
    p.ell(300, 160, 88, 88, "#bfe08e")
    p.line([(300 - 60, 160 - 22), (300 + 60, 160 - 22)], "#a4cf72", 3)
    p.line([(300 - 60, 160 + 22), (300 + 60, 160 + 22)], "#a4cf72", 3)
    p.line([(372, 232), (440, 310)], "#5a4a3a", 16)


# ===================================================================== BÔNG VÀ HẠT
@icon("co_bong_thot", STRAW)
def _(p):
    culm(p, 200, 350, 170, 10, "#a9cf80")
    tiller(p, (200, 300), (80, 230), (-20, 6), 28, LEAF)
    p.line([(200, 175), (214, 150), (240, 130)], "#4a2a18", 14)
    p.ell(204, 168, 12, 7, "#2f1a0e")
    panicle(p, (240, 130), (330, 120), (330, 270), lambda i: ("#d9d0a0", "#9a8c58"), n=11, size=(22, 10))


@icon("bong_bac", STRAW)
def _(p):
    clump(p, (110, 350), 4, 150, 0.5, w=14, seed=10)
    clump(p, (370, 350), 4, 150, 0.5, w=14, seed=11)
    culm(p, 240, 350, 90, 8, "#c9d28a")
    panicle(p, (240, 250), (232, 140), (246, 40), lambda i: ("#f7f4ea", "#c6bfa0"), n=16, size=(26, 9), stalk="#c9d28a")


@icon("bong_nghen", STRAW)
def _(p):
    culm(p, 240, 360, 250, 12, "#a9cf80")
    p.ell(240, 190, 62, 112, "#a6d27a", "#5c8f3e", 3)
    p.line([(240, 100), (240, 280)], "#8fc062", 2)
    for dx in (-30, 30):
        p.line([(240 + dx, 120), (240 + dx, 270)], "#8fc062", 1.6)
    p.poly([(226, 90), (254, 90), (248, 112), (232, 112)], "#d9c35e", None)
    panicle(p, (240, 104), (238, 70), (244, 28), lambda i: ("#d8c75e", "#a8842a"), n=5, size=(18, 9))


@icon("hat_lem", STRAW)
def _(p):
    p.line([(60, 320), (240, 190), (420, 60)], "#a8b45a", 4)
    rnd = random.Random(5)
    for x, y, a in ((120, 170, -0.7), (210, 100, 0.2), (300, 190, 0.5), (200, 255, -0.2), (350, 120, -0.6), (150, 275, 0.4)):
        rot_ell(p, x, y, 52, 24, a, "#dcc468", "#8a6e2a", 2.5)
        for _ in range(7):
            ox, oy = rnd.randint(-34, 34), rnd.randint(-10, 10)
            rot_ell(p, x + ox, y + oy, rnd.randint(5, 10), rnd.randint(4, 7), a, "#3b2616", None)


@icon("hat_hoa_cuc", STRAW)
def _(p):
    panicle(p, (100, 330), (140, 120), (390, 80), GOLD, n=13, size=(24, 11), stalk="#c9a43a")
    for x, y, r, c in ((200, 165, 30, "#a3b83a"), (290, 125, 34, "#d6a02a"), (360, 98, 26, "#8fae34")):
        p.ell(x, y, r, r, c, mix(c, "#000000", 0.35), 2.5)
        for _ in range(14):
            a = random.random() * 6.28
            rr = random.random() * r * 0.7
            p.ell(x + rr * math.cos(a), y + rr * math.sin(a), 2.5, 2.5, mix(c, "#ffffff", 0.35))


@icon("khong_hai_bong", STRAW)
def _(p):
    clump(p, (110, 355), 4, 150, 0.5, w=14, seed=12)
    culm(p, 190, 355, 120, 8, "#a9cf80")
    panicle(p, (190, 125), (190, 20), (340, 150), GOLD, n=15, size=(26, 12), stalk="#b5b84e")


# ===================================================================== DÁNG CÂY VÀ RỄ
PLANT = ("#eaf3e3", "#d6e8c8")


@icon("lun", PLANT)
def _(p):
    p.rect((0, 300, W, H), "#8a6f4a")
    for x in (70, 170, 310, 410):
        clump(p, (x, 305), 5, 230, 0.5, w=14, seed=x)
    clump(p, (240, 305), 5, 80, 0.7, fill="#c8d66a", w=11, seed=5)
    p.line([(30, 70), (450, 70)], "#6a7f5a", 2)
    p.line([(240, 78), (240, 215)], "#e2452b", 3)
    p.poly([(240, 222), (230, 204), (250, 204)], "#e2452b")


@icon("la_vang_tu_chop", PLANT)
def _(p):
    lf = Leaf((-170, 300), (230, 90), (455, 215), 130)
    lf.gradient(p, "#6fae4a", "#f0b63a", edge="#9a7a20", midrib="#f6e08a")


@icon("la_xoe", PLANT)
def _(p):
    p.rect((0, 300, W, H), "#8a6f4a")
    for tip, bend in (((40, 215), (0, -60)), ((440, 215), (0, -60)), ((110, 150), (-20, -30)), ((370, 150), (20, -30))):
        tiller(p, (240, 305), tip, bend, 24, LEAF)
    tiller(p, (240, 305), (240, 90), (6, 0), 20, "#6fae4a")


@icon("la_xoan", PLANT)
def _(p):
    clump(p, (240, 340), 5, 200, 0.7, fill="#79b552", w=16, seed=14)
    pts = [(240 + 34 * math.sin(i * 0.55) * (1 - i / 60), 330 - i * 4.4) for i in range(60)]
    for i in range(len(pts) - 1):
        col = "#2f7a3a" if (i // 4) % 2 else "#5db061"
        p.line([pts[i], pts[i + 1]], col, 16 * (1 - i / 75))


@icon("la_xanh_dam", PLANT)
def _(p):
    lf = Leaf((-170, 290), (230, 110), (500, 190), 150)
    lf.draw(p, "#2b6a33", "#1b4a22", midrib="#58a05a")
    for s in (-0.7, -0.45, -0.2, 0.2, 0.45, 0.7):
        pts = [lf.pt(0.04 + 0.9 * i / 24, s) for i in range(25)]
        p.line([(x, y + 2) for x, y in pts], "#1b4a22", 4)
        p.line(pts, "#4d9250", 3)


@icon("mep_rang_cua", PLANT)
def _(p):
    lf = Leaf((-170, 290), (230, 120), (500, 190), 140)
    lf.draw(p, LEAF, LEAF_D, midrib="#a5d27a", veins=VEIN, jag=0.22)
    rnd = random.Random(2)
    for _ in range(5):
        t = 0.3 + rnd.random() * 0.55
        s = rnd.choice((-1, 1))
        x, y = lf.pt(t, s)
        p.ell(x, y, 6, 6, PLANT[0])


@icon("nhieu_choi", PLANT)
def _(p):
    p.rect((0, 300, W, H), "#8a6f4a")
    rnd = random.Random(4)
    for i in range(46):
        a = rnd.uniform(-1.2, 1.2)
        h = rnd.uniform(150, 250)
        tip = (240 + math.sin(a) * h * 0.8, 305 - math.cos(a) * h)
        tiller(p, (240 + rnd.randint(-30, 30), 305), tip, (math.sin(a) * 12, -6), 6, rnd.choice(("#8cc65a", "#78b552", "#a0d06e")), midrib=False)


@icon("ma_heo", ("#f1ede0", "#e2dac0"))
def _(p):
    p.rect((0, 290, W, H), "#a78d62")
    for x in (50, 150, 330, 430):
        p.line([(x, 292), (x + 20, 330), (x + 12, 352)], "#7a6038", 2)
    for i, x in enumerate((110, 190, 260, 330, 400)):
        for a in (-0.7, 0.0, 0.7):
            tip = (x + math.sin(a) * 95 + 40, 330 - i % 2 * 5)
            tiller(p, (x, 295), tip, (math.sin(a) * 20 + 15, -95), 11, "#b9a45a" if a else "#9a8a4a", midrib=False)


@icon("la_cuon", PLANT)
def _(p):
    for base, tip, bend in (((60, 340), (200, 60), (-70, 20)), ((200, 345), (330, 40), (-60, 10)), ((340, 345), (440, 90), (-40, 10))):
        lf = Leaf(base, ((base[0] + tip[0]) / 2 + bend[0], (base[1] + tip[1]) / 2 + bend[1]), tip, 34)
        pts = lf.outline(n=30)
        p.poly(pts, "#d6c27a", "#9a8440", 1.6)
        for i in range(1, 12):
            a, b = lf.pt(i / 12, -0.9), lf.pt(i / 12, 0.9)
            p.line([a, b], "#b59a50", 2)


@icon("cay_do", ("#f0eedb", "#e3dcb8"))
def _(p):
    p.rect((0, 300, W, H), "#8a6f4a")
    for i, x in enumerate((380, 340, 300, 260, 220)):
        base = (x, 305)
        p.line([bez(base, (x - 20, 220 - i * 6), (x - 150 - i * 15, 285 - i * 4), t / 20) for t in range(21)], "#bfa845", 6)
        px, py = x - 150 - i * 15, 285 - i * 4
        panicle(p, (px + 22, py - 4), (px - 20, py - 14), (px - 78, py + 4), GOLD, n=6, size=(20, 9), stalk="#c9a43a")
    clump(p, (60, 305), 4, 150, 0.4, w=12, seed=3, fill="#9ccf6a")


def split_stem(p, rot=True):
    p.rect((170, 15, 310, 345), "#f2ead2")
    p.rect((170, 15, 188, 345), "#8fc062")
    p.rect((292, 15, 310, 345), "#8fc062")
    for y in (130, 250):
        p.rect((170, y - 8, 310, y + 8), "#78b04e")
        p.line([(188, y), (292, y)], "#d8cfa6", 3)
    if rot:
        rnd = random.Random(8)
        for y0, y1 in ((150, 240), (265, 335)):
            for _ in range(7):
                x, y = rnd.randint(195, 285), rnd.randint(y0, y1)
                rot_ell(p, x, y, rnd.randint(14, 26), rnd.randint(8, 16), rnd.random() * 3, "#5a3a22", None)
            for _ in range(6):
                p.ell(rnd.randint(195, 285), rnd.randint(y0, y1), 4, 4, "#2a1810")


@icon("long_trong_thoi", PLANT)
def _(p):
    split_stem(p)


@icon("thay_sau_trong_than", PLANT)
def _(p):
    split_stem(p, rot=False)
    p.rect((190, 150, 290, 240), "#e6d9b3")
    for i in range(7):
        x = 200 + i * 14
        p.ell(x, 200 + 4 * math.sin(i), 15, 13, "#efe2b8" if i else "#a8743a", "#b09a64", 1.5)
    p.ell(263, 196, 3, 3, "#2a1810")
    rnd = random.Random(9)
    for _ in range(14):
        p.ell(rnd.randint(194, 286), rnd.randint(160, 238) if rnd.random() > 0.4 else rnd.randint(262, 335), 3, 3, "#6a4a2a")
    p.ell(244, 295, 20, 12, "#c7b078")
    for _ in range(9):
        p.ell(rnd.randint(205, 285), rnd.randint(270, 335), 3.5, 3.5, "#5a4028")


@icon("re_den", ("#e6dcc8", "#c9b894"))
def _(p):
    p.rect((0, 120, W, H), "#6b4d33")
    p.rect((0, 100, W, 130), WATER)
    for x in range(0, W, 14):
        p.ell(x + (x * 7) % 11, 150 + (x * 13) % 190, 3, 2, "#55391f")
    culm(p, 240, 20, 125, 14, "#8fc062")
    for x, a in ((205, -0.9), (222, -0.5), (240, -0.1), (255, 0.3), (270, 0.7), (284, 1.0)):
        end = (240 + math.sin(a) * 150, 130 + math.cos(a) * 190 * 0.95)
        pts = [bez((x, 128), (x + math.sin(a) * 40, 200), end, t / 12) for t in range(13)]
        p.line(pts, "#17110c", 4)
    for a in (-0.3, 0.45):
        end = (240 + math.sin(a) * 60, 270)
        p.line([bez((240, 130), (240, 190), end, t / 10) for t in range(11)], "#f3eee0", 3)


@icon("re_thoi_hoi", ("#dfe0d6", "#bfc4b4"))
def _(p):
    p.rect((0, 130, W, H), "#433629")
    p.rect((0, 105, W, 138), "#7a8668")
    culm(p, 240, 25, 132, 14, "#a9b868")
    for x, a in ((210, -0.75), (228, -0.35), (242, 0.05), (258, 0.42), (274, 0.8)):
        end = (240 + math.sin(a) * 115, 136 + math.cos(a) * 155)
        pts = [bez((x, 132), (x + math.sin(a) * 32, 200), end, t / 12) for t in range(13)]
        p.line(pts, "#1a1410", 5.5)
    for cx, cy, r in ((130, 190, 10), (335, 210, 12), (285, 275, 9), (165, 295, 8)):
        p.ell(cx, cy, r, r, "#889b86", "#d2e2cf", 1.8)
    for x0 in (140, 240, 340):
        pts = [(x0 + math.sin(t * 2.4) * 12, 95 - t * 28) for t in range(4)]
        p.line(pts, "#6f7d65", 2.5)


@icon("re_vang_phinh", ("#f0e2ce", "#dec3a0"))
def _(p):
    p.rect((0, 125, W, H), "#9b5c34")
    p.rect((0, 105, W, 132), "#c99658")
    culm(p, 240, 20, 130, 14, "#a6b55a")
    for x, a, L in ((212, -0.8, 105), (226, -0.4, 120), (240, 0.0, 125), (254, 0.4, 118), (268, 0.8, 100)):
        end = (240 + math.sin(a) * L, 130 + math.cos(a) * L)
        pts = [bez((x, 128), (x + math.sin(a) * 26, 175), end, t / 10) for t in range(11)]
        p.line(pts, "#c7852e", 4.5)
        p.ell(end[0], end[1], 8.5, 6.5, "#9e3f24", "#5c2112", 1.5)


@icon("la_do_tim", PLANT)
def _(p):
    lf = Leaf((-170, 300), (230, 90), (455, 215), 135)
    lf.gradient(p, "#6fae4a", "#8d3a5e", edge="#5a2038", midrib="#c58aa6")


@icon("chay_chop", PLANT)
def _(p):
    lf = Leaf((-170, 300), (230, 90), (455, 215), 135)
    lf.gradient(p, "#6fae4a", "#7fae4a", steps=10, edge="#4a7a30", midrib="#a5d27a")
    n = 24
    top = [lf.pt(0.7 + 0.3 * i / n, -1) for i in range(n + 1)]
    bot = [lf.pt(0.7 + 0.3 * i / n, 1) for i in range(n + 1)]
    wavy = [lf.pt(0.7, -1 + 2 * j / 10 + 0.1 * ((-1) ** j)) for j in range(11)]
    p.poly(top + bot[::-1] + wavy, "#d9c58a", "#8a6a30", 2)
    p.poly([lf.pt(0.82 + 0.18 * i / 14, s) for i in range(15) for s in (0.0,)] + [lf.pt(1, 0)], "#a47a3c", None)


@icon("vang_deu", ("#f4f0d2", "#e6e0b0"))
def _(p):
    p.rect((0, 295, W, H), "#8a6f4a")
    clump(p, (240, 305), 9, 220, 1.1, fill="#d9d86a", w=19, seed=6)
    clump(p, (90, 305), 4, 130, 0.7, fill="#d9d86a", w=12, seed=7)
    clump(p, (390, 305), 4, 130, 0.7, fill="#d9d86a", w=12, seed=8)


@icon("la_non_soc_trang", PLANT)
def _(p):
    lf = Leaf((-170, 295), (230, 110), (500, 180), 150)
    lf.draw(p, "#a7d776", "#6aa140", midrib="#d6efb2")
    for s in (-0.75, -0.42, -0.12, 0.2, 0.52, 0.8):
        p.line([lf.pt(0.08 + 0.84 * i / 24, s) for i in range(25)], "#f7fbef", 6)
    for s in (-0.58, -0.27, 0.34, 0.66):
        p.line([lf.pt(0.08 + 0.84 * i / 24, s) for i in range(25)], "#79b04c", 1.6)


# ===================================================================== RUỘNG VÀ THỜI TIẾT
FIELD = ("#e7eef0", "#d5e2e6")


@icon("ray_nau", ("#e6f1da", "#cfe3bc"))
def _(p):
    p.line([(240, 360), (240, 0)], "#8fc062", 38)
    p.line([(226, 360), (226, 0)], "#a9d47a", 5)

    def bug(cx, cy, s, a):
        pts = lambda L: spin(L, cx, cy, a)
        for dx in (-0.55, 0.0, 0.55):
            for sd in (-1, 1):
                p.line(pts([(cx + dx * 30 * s, cy + sd * 12 * s), (cx + dx * 34 * s, cy + sd * 34 * s), (cx + dx * 20 * s, cy + sd * 44 * s)]), "#5a3318", 3 * s)
        p.poly(pts([(cx - 22 * s, cy), (cx + 50 * s, cy - 14 * s), (cx + 50 * s, cy + 14 * s)]), "#e9dcb4", "#a58a52", 1.2)
        rot_ell(p, cx, cy, 36 * s, 16 * s, a, "#7a4a22", "#4a2a10", 1.5)
        p.ell(*spin([(cx - 36 * s, cy)], cx, cy, a)[0], 12 * s, 12 * s, "#5e3818", "#3a2010", 1.2)
        p.line(pts([(cx - 44 * s, cy - 6 * s), (cx - 62 * s, cy - 28 * s)]), "#3a2010", 2)
        p.line(pts([(cx - 44 * s, cy + 6 * s), (cx - 62 * s, cy + 28 * s)]), "#3a2010", 2)

    bug(300, 175, 1.5, -0.2)
    bug(170, 80, 0.8, 0.5)
    bug(175, 285, 0.9, -0.4)
    bug(325, 300, 0.7, 0.3)


@icon("mua_bao", ("#c9d3d9", "#a9b6bd"))
def _(p):
    for cx, cy, rx, ry, c in ((130, 90, 90, 48, "#6f7b84"), (240, 70, 110, 58, "#5d6870"), (350, 95, 95, 48, "#6f7b84"), (240, 105, 150, 36, "#7c8890")):
        p.ell(cx, cy, rx, ry, c)

    def rain(d, s):
        rnd = random.Random(1)
        for _ in range(55):
            x, y = rnd.randint(40, 440), rnd.randint(130, 330)
            d.line((x * s, y * s, (x - 14) * s, (y + 34) * s), fill=(60, 110, 160, 210), width=3 * s)

    p.veil(rain)
    p.rect((0, 320, W, H), "#6f5a3c")
    for x, hh in ((60, 70), (150, 80), (250, 75), (350, 80), (440, 70)):
        for a in (-0.5, 0, 0.5):
            tiller(p, (x, 325), (x - 70 - hh * 0.3 + a * 20, 330 - hh * 0.7), (-20, -hh * 0.4), 10, "#79b552", midrib=False)
    for y in (200, 240, 280):
        p.line([(80 + y % 40, y), (200, y - 8), (260, y)], "#eef3f5", 3)


@icon("am_suong", ("#dfe6ea", "#eef2f3"))
def _(p):
    p.ell(380, 70, 38, 38, "#f1ecd2")
    p.rect((0, 290, W, H), "#7f9a62")
    clump(p, (240, 300), 7, 170, 1.0, fill="#85b866", seed=3)
    clump(p, (80, 300), 4, 110, 0.7, fill="#85b866", w=12, seed=4)
    clump(p, (400, 300), 4, 110, 0.7, fill="#85b866", w=12, seed=5)

    def fog(d, s):
        for cy, a in ((120, 95), (190, 120), (250, 135)):
            for cx in (80, 240, 400):
                d.ellipse(((cx - 150) * s, (cy - 26) * s, (cx + 150) * s, (cy + 26) * s), fill=(255, 255, 255, a))

    p.veil(fog)
    for x, y in ((205, 240), (260, 215), (300, 255), (170, 270)):
        p.ell(x, y, 5, 7, "#d9f0fa", "#7fb4c9", 1.2)


@icon("thua_dam", ("#eaf2e0", "#d4e6c4"))
def _(p):
    p.rect((0, 300, W, H), "#8a6f4a")
    clump(p, (360, 310), 8, 230, 1.0, fill="#1f6a33", w=21, seed=2)
    p.poly([(60, 150), (200, 150), (214, 320), (46, 320)], "#f3ecd2", "#a89a6a", 3)
    p.poly([(60, 150), (200, 150), (194, 128), (66, 128)], "#e3d9b4", "#a89a6a", 3)
    p.rrect((78, 190, 182, 280), 12, "#2d7d3f")
    p.text((130, 236), "N", "#ffffff", 60)
    rnd = random.Random(2)
    for _ in range(26):
        x, y = rnd.randint(30, 230), rnd.randint(322, 350)
        p.ell(x, y, 3.5, 3.5, "#ffffff", "#c9c2a0", 1)


@icon("sa_day", ("#e6f1da", "#cfe3bc"))
def _(p):
    p.rect((0, 300, W, H), "#8a6f4a")
    rnd = random.Random(12)
    for row, (y, hh, c) in enumerate(((290, 130, "#9ccf6a"), (305, 160, "#86bb58"), (320, 200, "#6fae4a"))):
        for i in range(9):
            x = 30 + i * 52 + (row * 17) % 30
            clump(p, (x, y), 4, hh, 0.55, fill=c, w=13, seed=rnd.randint(0, 99))


@icon("ung", ("#e6eceb", "#cfd9d6"))
def _(p):
    p.rect((0, 190, W, 300), "#8c9a63")
    p.rect((0, 300, W, H), "#5f4a30")
    for x in range(0, W, 60):
        p.line([(x, 230), (x + 32, 230)], "#aab780", 2)
    rnd = random.Random(1)
    for _ in range(40):
        p.ell(rnd.randint(10, 470), rnd.randint(200, 295), rnd.randint(6, 14), 3.5, "#6f8a3a")
    for x in (80, 190, 300, 410):
        for a in (-0.4, 0.0, 0.4):
            tiller(p, (x, 215), (x + math.sin(a) * 50, 215 - math.cos(a) * 90), (math.sin(a) * 8, 0), 11, "#79b552")
    p.line([(0, 190), (W, 190)], "#6f8a4a", 3)
    for x in (60, 180, 320, 430):
        p.ell(x, 330, 4, 4, "#8ab8a0", "#c8e3d4", 1.5)


@icon("rom_chua_phan", ("#e7dfcb", "#c9b894"))
def _(p):
    p.rect((0, 110, W, H), "#5a3f28")
    p.rect((0, 95, W, 125), "#9a7e50")
    rnd = random.Random(6)
    for _ in range(18):
        x, y = rnd.randint(20, 460), rnd.randint(150, 340)
        a = rnd.uniform(-1.4, 1.4)
        L = rnd.randint(50, 110)
        dark = rnd.random() > 0.5
        p.line(spin([(x - L / 2, y), (x + L / 2, y)], x, y, a), "#5b4226" if dark else "#d8bf62", 8)
        p.line(spin([(x - L / 2, y - 1), (x + L / 2, y - 1)], x, y, a), "#3a2815" if dark else "#f0dc8a", 1.5)
    clump(p, (240, 112), 5, 80, 0.7, fill="#8cc65a", w=10, seed=7)
    for x, y in ((90, 140), (380, 160), (200, 300)):
        p.ell(x, y, 7, 7, "#9aa7a0", "#cfd9d4", 1.5)


@icon("dat_phen", ("#efe3d0", "#e1c9a8"))
def _(p):
    p.rect((0, 180, W, H), "#a8552e")
    for x, y, rx, ry in ((60, 330, 90, 22), (220, 345, 110, 18), (400, 325, 90, 24)):
        p.ell(x, y, rx, ry, "#c5703a")
    p.ell(240, 250, 190, 46, "#d7a35a", "#a8652a", 3)
    for x, y, rx, ry, c in ((160, 245, 60, 16, "#e8852a"), (280, 255, 70, 18, "#d9591f"), (350, 240, 40, 12, "#e8b64a")):
        p.ell(x, y, rx, ry, c)
    p.line([(130, 262), (230, 232), (320, 262), (360, 250)], "#b9c9c4", 3)
    p.line([(150, 276), (330, 276)], "#8fb0b4", 3)
    clump(p, (240, 180), 5, 70, 0.7, fill="#b5c860", w=9, seed=3)


@icon("dat_man", ("#f2f0e4", "#dcd6c0"))
def _(p):
    p.rect((0, 140, W, H), "#b9aa8a")
    rnd = random.Random(9)
    for y in range(150, 360, 50):
        for x in range(-20, W, 60):
            p.poly([(x + rnd.randint(0, 14), y), (x + 54, y + rnd.randint(-5, 5)), (x + 48, y + 44), (x + 6, y + 40)], "#cdbf9d", "#6f5f3f", 2)
    for _ in range(38):
        x, y = rnd.randint(10, 470), rnd.randint(150, 350)
        r = rnd.randint(5, 11)
        p.poly([(x - r, y), (x, y - r), (x + r, y), (x, y + r)], "#ffffff", "#a8a8a0", 1.2)
    p.ell(400, 60, 34, 34, "#f5d86a", "#d9b53a", 2)
    clump(p, (100, 150), 4, 60, 0.7, fill="#c8c46a", w=9, seed=4)


# ----------------------------------------------------------------- chạy
def main():
    from questions import STEPS

    codes = {code for step in STEPS for code, _ in step["options"]}
    missing = codes - set(ICONS)
    extra = set(ICONS) - codes
    if missing or extra:
        raise SystemExit(f"Thiếu: {sorted(missing)}  Thừa: {sorted(extra)}")
    for code in sorted(ICONS):
        ICONS[code]()
    print(f"Đã vẽ {len(ICONS)} ảnh vào {OUT}")


if __name__ == "__main__":
    main()

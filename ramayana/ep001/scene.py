"""Ramayana for Kids, Episode 1: The King's Wish.

Vertical Short (render at 1080x1920). At zoom 1 the frame shows 3840 x 6827 world px.
The board is one tall storybook page; the camera travels down it as the story moves forward:
  A  Ayodhya painting (P01) and the king          y ~ 0
  B  series title                                 y ~ 4200
  C  the three queens (a column of cards)        y ~ 7300-9900
  D  the fire ceremony and the golden bowl        y ~ 12000-16000
  E  birth of Rama (P02)                          y ~ 18300
  F  birth of the other three brothers (P03)      y ~ 24500
  G  four princes counter                         y ~ 29100
  H  lesson and next-episode cards                y ~ 33300 / 36800
"""
import math

import skia

from engine import BigText, Card, Counter, Film, Item, PenMark, Print, Route, paint, ramp

INK = (52, 34, 24)
RED = (178, 38, 30)
SAFFRON = (232, 128, 26)
GOLD = (236, 182, 52)
CREAM = (252, 246, 232)


def smooth(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


class Flame(Item):
    """A cheerful cartoon fire on two logs: three flickering tongues and a warm glow."""
    z = 20

    def __init__(self, x, y, size, t_in, t_out=None):
        super().__init__(t_in, t_out)
        self.x, self.y, self.size = x, y, size

    def bounds(self, res):
        s = self.size * 1.6
        return skia.Rect.MakeLTRB(self.x - s, self.y - s * 1.4, self.x + s, self.y + s)

    def tongue(self, c, cx, h, w, t, phase, rgb, a):
        tip = cx + w * 0.25 * math.sin(t * 6.1 + phase) + w * 0.1 * math.sin(t * 11.3 + phase)
        hh = h * (1 + 0.06 * math.sin(t * 8.7 + phase))
        p = skia.Path()
        p.moveTo(tip, -hh)
        p.cubicTo(cx + w * 0.3, -hh * 0.55, cx + w, -hh * 0.05, cx, hh * 0.28)
        p.cubicTo(cx - w, -hh * 0.05, cx - w * 0.3, -hh * 0.55, tip, -hh)
        c.drawPath(p, paint(rgb, a))

    def draw(self, c, res, t):
        u = smooth((t - self.t_in) / 0.7)
        a = min(1.0, (t - self.t_in) / 0.25) * self.fade(t)
        if a <= 0:
            return
        S = self.size
        c.save(); c.translate(self.x, self.y)
        c.drawCircle(0, -S * 0.35, S * 1.25, paint(GOLD, 0.35 * a, blur=S * 0.45))
        for rot in (-14, 14):
            c.save(); c.rotate(rot)
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-S * 0.85, S * 0.12, S * 1.7, S * 0.26), S * 0.13, S * 0.13),
                        paint((122, 70, 38), a))
            c.restore()
        c.scale(1, max(0.05, u))
        for cx, h, w, ph in ((-S * 0.42, S * 0.95, S * 0.34, 1.7), (S * 0.42, S * 1.0, S * 0.34, 4.1), (0, S * 1.45, S * 0.5, 0.0)):
            self.tongue(c, cx, h, w, t, ph, (214, 64, 30), a)
            self.tongue(c, cx, h * 0.74, w * 0.72, t, ph + 0.6, SAFFRON, a)
            self.tongue(c, cx, h * 0.46, w * 0.44, t, ph + 1.1, (255, 214, 92), a)
        c.restore()


class GoldenBowl(Item):
    """A golden bowl that rises out of the fire inside a ring of light, then floats gently."""
    z = 30

    def __init__(self, x, y0, y1, w, t_in, rise=1.4, t_out=None):
        super().__init__(t_in, t_out)
        self.x, self.y0, self.y1, self.w, self.rise = x, y0, y1, w, rise

    def bounds(self, res):
        r = self.w * 1.3
        return skia.Rect.MakeLTRB(self.x - r, min(self.y0, self.y1) - r, self.x + r, max(self.y0, self.y1) + r)

    def draw(self, c, res, t):
        k = smooth((t - self.t_in) / self.rise)
        a = min(1.0, (t - self.t_in) / 0.3) * self.fade(t)
        if a <= 0:
            return
        W = self.w
        y = self.y0 + (self.y1 - self.y0) * k + W * 0.03 * math.sin(t * 2.2)
        c.save(); c.translate(self.x, y)
        # light: soft halo and slowly turning rays
        c.drawCircle(0, 0, W * 0.95, paint((255, 226, 130), 0.55 * a, blur=W * 0.28))
        c.save(); c.rotate(t * 12)
        for i in range(12):
            c.rotate(30)
            c.drawRect(skia.Rect.MakeXYWH(W * 0.62, -W * 0.03, W * 0.38 * (0.7 + 0.3 * math.sin(t * 3 + i)), W * 0.06),
                       paint((255, 206, 90), 0.75 * a * k))
        c.restore()
        # the bowl: a deep gold half-round body, a lighter rim, a sweet white top of payasam
        body = skia.Path()
        body.moveTo(-W * 0.5, 0)
        body.cubicTo(-W * 0.48, W * 0.42, W * 0.48, W * 0.42, W * 0.5, 0)
        body.close()
        c.drawPath(body, paint((196, 140, 30), a))
        c.drawOval(skia.Rect.MakeXYWH(-W * 0.5, -W * 0.09, W, W * 0.18), paint((250, 214, 96), a))
        c.drawOval(skia.Rect.MakeXYWH(-W * 0.43, -W * 0.065, W * 0.86, W * 0.13), paint((255, 248, 226), a))
        c.drawRect(skia.Rect.MakeXYWH(-W * 0.14, W * 0.3, W * 0.28, W * 0.07), paint((196, 140, 30), a))
        c.drawCircle(-W * 0.22, W * 0.12, W * 0.05, paint((255, 240, 190), 0.8 * a))
        c.restore()


def build_film(doc):
    L, E, W = doc.L, doc.E, doc.W
    film = Film(doc.duration, fps=30, look="paper")
    film.look["vignette"] = 0.22
    film.look["dim"] = (150, 140, 128)      # the spotlight dims towards warm grey, gently
    clean = dict(shadow=False, grunge=False)

    # A  Ayodhya ------------------------------------------------------------------------------
    pw = 3500
    p01 = film.add(Print("P01", 0, 0, pw, rot=-0.8, t_in=0.0, pin=False))
    king = doc.on(p01, 0.60, 0.25)
    crowd = doc.on(p01, 0.80, 0.72)
    film.add(BigText("AYODHYA", 0, -1650, 560, W(1, "Ayodhya") - 0.15, rgb=INK, bar=GOLD, t_out=L(3) - 0.2, hit=0.5, **clean))
    film.add(PenMark("ellipse", king[0], king[1], 1400, 1250, t_in=W(3, "Dasharatha") - 0.2, dur=0.6, width=44, rgb=RED, t_out=L(4)))
    film.add(BigText("KING DASHARATHA", 0, -1650, 400, W(3, "Dasharatha") - 0.1, rgb=INK, bar=GOLD, type_on=0.5, t_out=L(5), **clean))

    # B  series title -------------------------------------------------------------------------
    film.add(BigText("RAMAYANA", 0, 4050, 980, W(4, "Ramayana") - 0.25, rgb=RED, hit=0.9, **clean))
    film.add(BigText("EPISODE 1 · THE KING'S WISH", 0, 4650, 250, W(4, "Ramayana") + 0.35, rgb=INK, type_on=0.6, **clean))

    # C  the three queens ---------------------------------------------------------------------
    QX, QW, QH = 0, 3400, 1050
    QYS = (7300, 8600, 9900)
    queens = ("KAUSALYA", "KAIKEYI", "SUMITRA")
    for i, (name, y) in enumerate(zip(queens, QYS)):
        film.add(Card(QX, y, QW, QH, W(5, "three") - 0.1 + 0.28 * i, title="QUEEN " + name, accent=SAFFRON, title_size=270))

    # D  the fire ceremony and the golden bowl ------------------------------------------------
    FY = 14700
    film.add(BigText("THE GREAT YAJNA", 0, 12000, 420, W(6, "fire") - 0.1, rgb=INK, bar=GOLD, type_on=0.5, **clean))
    film.add(Flame(0, FY, 900, W(6, "fire") - 0.2))
    bowl = (0, 13050)
    film.add(GoldenBowl(0, FY - 300, bowl[1], 1150, W(7, "rose") - 0.1, rise=1.6))
    film.add(BigText("PAYASAM", 0, 15950, 480, W(8, "magical") + 0.45, rgb=RED, hit=0.6, t_out=L(10), **clean))
    for i, y in enumerate(QYS):
        film.add(Route((bowl[0] + 450, bowl[1] - 350), (QW / 2 + 120, y), t_in=W(9, "shared") + 0.05 + 0.15 * i, dur=0.9,
                       bend=-0.35, width=46, rgb=SAFFRON))

    # E  birth of Rama ------------------------------------------------------------------------
    p02 = film.add(Print("P02", 0, 18300, 2500, rot=0.9, t_in=L(10) - 0.3, pin=False))
    film.add(BigText("RAMA", 0, 20950, 620, W(11, "Rama") - 0.1, rgb=INK, bar=GOLD, hit=0.6, **clean))

    # F  birth of the other three brothers ----------------------------------------------------
    film.add(BigText("BHARATA", 0, 22350, 520, W(12, "Bharata") - 0.1, rgb=INK, bar=GOLD, hit=0.5, **clean))
    p03 = film.add(Print("P03", 0, 24500, 3400, rot=-0.7, t_in=L(12) - 0.2, pin=False))
    film.add(BigText("LAKSHMANA · SHATRUGHNA", 0, 26650, 330, W(13, "Lakshmana") - 0.1, rgb=INK, bar=GOLD, type_on=0.8, **clean))

    # G  four princes -------------------------------------------------------------------------
    film.add(Counter(0, 29100, 1700, 4, W(14, "Four") - 0.1, dur=0.8, caption="LITTLE PRINCES", rgb=RED))

    # H  lesson and next episode --------------------------------------------------------------
    film.add(Card(0, 33300, 3300, 2300, L(17) - 0.1, accent=SAFFRON))
    film.add(BigText("TODAY'S LESSON", 0, 32800, 300, L(17) + 0.1, rgb=INK, **clean))
    film.add(BigText("BE PATIENT", 0, 33850, 620, W(17, "patient") - 0.15, rgb=RED, hit=0.6, **clean))
    film.add(BigText("NEXT: EPISODE 2", 0, 36800, 460, W(18, "Find") - 0.15, rgb=INK, bar=GOLD, hit=0.5, **clean))
    film.add(BigText("THE FOUR PRINCES GROW UP", 0, 37450, 250, W(18, "Find") + 0.3, rgb=INK, type_on=0.6, **clean))

    # camera ----------------------------------------------------------------------------------
    film.shot(0.0, 0, -500, 1.0, rot=-0.4, radius=5000, strength=0.12)
    film.shot(E(1), 0, -450, 1.04, rot=0.2, radius=5000, strength=0.12)
    film.shot(W(2, "happy") - 0.3, crowd[0] - 500, crowd[1] - 900, 1.25, rot=0.5)
    film.shot(E(2), crowd[0] - 600, crowd[1] - 1000, 1.2)
    film.shot(L(3) + 0.35, king[0] - 300, king[1] - 500, 1.1, rot=-0.4)
    film.shot(E(3) + 0.3, king[0] - 350, king[1] - 550, 1.05)
    film.shot(L(4) + 0.4, 0, 4300, 0.98, rot=0.3)
    film.shot(E(4) + 0.6, 0, 4350, 0.94)
    film.shot(L(5) + 0.4, 0, 8600, 0.9, rot=-0.3)
    film.shot(E(5), 0, 8650, 0.88)
    film.shot(L(6) + 0.4, 0, 13600, 0.78, rot=0.3)
    film.shot(E(6), 0, 13700, 0.74)
    film.shot(W(7, "golden"), 0, 13500, 0.86, rot=-0.3)
    film.shot(E(8), 0, 14300, 0.8)
    film.shot(W(9, "shared") + 0.4, 0, 11000, 0.5, radius=8000, strength=0.15)
    film.shot(E(9) + 0.2, 0, 10900, 0.48, radius=8000, strength=0.15)
    film.shot(L(10) + 0.4, 0, 18600, 0.92, rot=0.4)
    film.shot(E(10), 0, 18700, 0.88)
    film.shot(W(11, "Rama") + 0.3, 0, 19500, 0.86)
    film.shot(L(12) + 0.4, 0, 23700, 0.92, rot=-0.3)
    film.shot(W(13, "Lakshmana") + 0.2, 0, 25200, 0.9, rot=0.2)
    film.shot(E(13), 0, 25300, 0.88)
    film.shot(L(14) + 0.3, 0, 28800, 0.95)
    film.shot(E(14) + 0.2, 0, 28850, 0.92)
    film.shot(L(15) + 0.5, crowd[0] - 500, crowd[1] - 300, 1.1, rot=0.4)
    film.shot(E(15), crowd[0] - 700, crowd[1] - 400, 1.0)
    film.shot(L(16) + 0.9, 0, 16500, 0.19, radius=40000, strength=0.05)
    film.shot(E(16) + 0.2, 0, 16800, 0.18, radius=40000, strength=0.05)
    film.shot(L(17) + 0.4, 0, 33300, 0.95)
    film.shot(E(17), 0, 33350, 0.92)
    film.shot(L(18) + 0.5, 0, 36900, 0.95, rot=-0.2)
    film.shot(film.duration, 0, 37000, 0.9)
    return film

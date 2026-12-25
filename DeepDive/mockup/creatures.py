"""The eleven creatures of the Deep dive face, drawn from shapes on the pixel grid (one art pixel = 3 x 3 px)."""
import math
import sys

from PIL import Image

from pixels import *

CORAL = [h(c) for c in ('3A0F2A', '6E1B3A', 'A82F45', 'DE5147', 'FF8357', 'FFC08A')]
VIOLET = [h(c) for c in ('150F3A', '2B1F70', '4A37B0', '7A5CEB', 'B08CFF', 'E8D4FF')]
SLATE = [h(c) for c in ('0C1A26', '14303F', '1F4C5C', '34727C', '5CA39E', 'A6D8C4')]
GREEN = [h(c) for c in ('0D2A1E', '1B4A2C', '34753A', '65A344', 'A5CC5A', 'E3EC94')]
PINK = [h(c) for c in ('3C2036', '6D3C58', 'A8627E', 'DC95A4', 'F6C4C4', 'FFE9E2')]
W, K, CY, Y = (255, 255, 255), (8, 6, 16), h('63F2E4'), h('FFE27A')

def ell(x, y, cx, cy, rx, ry, a=0):
    dx, dy = x - cx, y - cy
    c, s = math.cos(a), math.sin(a)
    return ((dx * c + dy * s) / rx) ** 2 + ((-dx * s + dy * c) / ry) ** 2

def ball(im, cx, cy, rx, ry, pal, a=0, lift=0, lx=-.45, ly=-.6, keep=None):
    for y in range(int(cy - max(rx, ry)) - 1, int(cy + max(rx, ry)) + 2):
        for x in range(int(cx - max(rx, ry)) - 1, int(cx + max(rx, ry)) + 2):
            d = ell(x, y, cx, cy, rx, ry, a)
            if d <= 1 and (keep is None or keep(x, y)):
                nx, ny = (x - cx) / max(rx, 1), (y - cy) / max(ry, 1)
                v = .52 + lift - .42 * (nx * -lx + ny * -ly) - .25 * d
                ramp(im, x, y, v, pal)

def line(im, pts, w, pal, v=.5):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
        for i in range(n + 1):
            x, y = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n
            for a in range(int(w)):
                for b in range(int(w)):
                    ramp(im, round(x) + a, round(y) + b, v + .12 * (a - b), pal)

def octopus(im, X, Y0):
    """a dumbo octopus, 66 x 52"""
    # ear fins
    for s in (-1, 1):
        ball(im, X + s * 24, Y0 + 12, 11, 5.4, CORAL, a=s * -.55, lift=-.02)
        for k in range(3):
            line(im, [(X + s * (18 + 3 * k), Y0 + 14 - k), (X + s * (24 + 3 * k), Y0 + 10 - 2 * k)], 1, CORAL, .25)
    # arms with their web
    for x in range(-23, 24):
        top = 24
        k = (x + 23) / 46 * 6
        bot = 45 + 5 * abs(math.sin(math.pi * k)) - (x / 23) ** 2 * 7
        for y in range(top, int(bot) + 1):
            half = 13 + 11 * min(1, (y - top) / 14) ** .8
            if abs(x) > half:
                continue
            f = abs(math.sin(math.pi * k))
            v = .62 - .3 * (y - top) / 26 - .28 * (1 - f) - .12 * x / 23
            ramp(im, X + x, Y0 + y, v, CORAL)
    # the head
    ball(im, X, Y0 + 17, 17.5, 16.5, CORAL, lift=.1)
    for s, d in ((-1, 0), (1, 0)):                       # eyes
        for y in range(-4, 5):
            for x in range(-3, 4):
                if (x / 3.4) ** 2 + (y / 4.4) ** 2 <= 1:
                    put(im, X + s * 9 + x, Y0 + 23 + y, K)
        put(im, X + s * 9 - 1, Y0 + 21, W); put(im, X + s * 9, Y0 + 21, W); put(im, X + s * 9 - 1, Y0 + 22, W)
        put(im, X + s * 9 + 1, Y0 + 25, h('8A3A5A'))
        for x in (0, 1, 3):
            put(im, X + s * (13 + x) - (s < 0), Y0 + 29 - x % 2, h('FFB3A0'))
    for x in range(-2, 3):                              # mouth line
        put(im, X + x, Y0 + 29 + (abs(x) < 2), h('6E1B3A'))
    for x, y in ((-7, 6), (-3, 4), (-8, 9), (6, 8), (10, 13), (2, 9)):
        put(im, X + x, Y0 + y, CORAL[5])
    for k in range(6):                                  # lights at the arm tips
        x = -23 + 46 * (k + .5) / 6
        y = 45 + 5 - (x / 23) ** 2 * 7
        put(im, X + round(x), Y0 + int(y) + 1, CY)
        for j in (1, 2):
            put(im, X + round(x), Y0 + int(y) - 3 * j, h('FFC08A'))

def jelly(im, X, Y0):
    ph = 0
    for i, x0 in enumerate(range(-15, 16, 5)):
        pts = [(X + x0 * .9 + 2.6 * math.sin(k / 3.2 + i), Y0 + 20 + k) for k in range(0, 27 - abs(x0) // 2 + 4 * (i % 2), 2)]
        line(im, pts, 1 + (i % 3 == 1), VIOLET, .62 - .02 * i)
        put(im, round(pts[-1][0]), round(pts[-1][1]) + 1, CY)
    ball(im, X, Y0 + 19, 21, 18, VIOLET, lift=.06, keep=lambda x, y: y <= Y0 + 20 + 1.6 * math.sin((x - X) * .9))
    for k in range(-3, 4):
        for y in range(5, 18):
            x = X + k * 5.6 * math.sin(math.pi / 2 * min(1, y / 14))
            if y % 3:
                put(im, round(x), Y0 + y, VIOLET[4] if k <= 0 else VIOLET[3])
    for x in range(-18, 19, 4):
        put(im, X + x, Y0 + 19, CY); put(im, X + x + 1, Y0 + 19, h('C6FFF6'))

def angler(im, X, Y0):
    ball(im, X + 25, Y0 + 27, 8, 9, SLATE, lift=-.12)                          # tail
    for k in range(-2, 3):
        line(im, [(X + 20, Y0 + 27 + k), (X + 31, Y0 + 27 + 4 * k)], 1, SLATE, .55)
    ball(im, X + 4, Y0 + 10, 10, 6, SLATE, a=-.4, lift=-.1)                    # back fin
    ball(im, X, Y0 + 27, 22, 17, SLATE, lift=.04)
    # the mouth
    for y in range(-9, 12):
        for x in range(-24, -3):
            d = ell(x, y, -20, 3, 16, 7.5)
            if d <= 1 and ell(x, y, 0, 0, 22, 17) <= 1.02:
                put(im, X + x, Y0 + 27 + y, K)
    for i, x in enumerate(range(-20, -5, 3)):
        for k in range(4 - i % 2):
            y = 3 - 7.5 * math.sqrt(max(0, 1 - ((x + 20) / 16) ** 2))
            put(im, X + x, Y0 + 27 + round(y) + k, W)
            y = 3 + 7.5 * math.sqrt(max(0, 1 - ((x + 1 + 20) / 16) ** 2))
            put(im, X + x + 1, Y0 + 27 + round(y) - k, W)
    for y in range(-3, 4):
        for x in range(-3, 4):
            if x * x + y * y <= 11:
                put(im, X - 5 + x, Y0 + 18 + y, W if x * x + y * y > 5 else K)
    put(im, X - 6, Y0 + 17, W)
    ball(im, X + 9, Y0 + 32, 7, 4, SLATE, a=.5, lift=.2)
    line(im, [(X - 4, Y0 + 11), (X - 9, Y0 + 3), (X - 17, Y0 + 0), (X - 24, Y0 + 4), (X - 26, Y0 + 8)], 1, SLATE, .8)
    for y in range(-5, 6):
        for x in range(-5, 6):
            d = math.hypot(x, y)
            c = W if d < 1.6 else Y if d < 2.9 else None
            if c is None and d < 5.3 and (x + y) % 2 == 0:
                c = h('A8772A') if d < 4.3 else h('5A3C16')
            if c:
                put(im, X - 26 + x, Y0 + 11 + y, c)

def turtle(im, X, Y0):
    ball(im, X - 13, Y0 + 40, 5, 13, GREEN, a=1.0, lift=.1)
    ball(im, X + 20, Y0 + 38, 3, 8, GREEN, a=-.9, lift=.05)
    ball(im, X - 16, Y0 + 12, 4, 11, GREEN, a=-.9, lift=-.12)
    ball(im, X - 27, Y0 + 21, 8, 6.5, GREEN, lift=.16)
    ball(im, X, Y0 + 25, 22, 15, [h(c) for c in ('24140C', '4A2A14', '7D4A1E', 'B5752E', 'E0A84E', 'F8DC92')], lift=.02)
    seeds = [(-15, 0), (-5, -7), (-5, 7), (4, 0), (14, -6), (14, 6), (-13, -12), (-13, 12), (4, -14), (4, 14), (22, 0), (-24, 0)]
    for y in range(-13, 14):                            # shell plates: the seams between the nearest centres
        for x in range(-21, 22):
            if ell(x, y, 0, 0, 20, 13) <= 1:
                near = lambda u, v: min(range(12), key=lambda i: (u - seeds[i][0]) ** 2 + 1.5 * (v - seeds[i][1]) ** 2)
                if near(x, y) != near(x + 1, y) or near(x, y) != near(x, y + 1):
                    put(im, X + x, Y0 + 25 + y, h('4A2A14') if y < 5 else h('24140C'))
    for x, y in ((-31, 20), (-31, 19), (-30, 20), (-30, 19)):
        put(im, X + x, Y0 + y, K)
    put(im, X - 31, Y0 + 19, W)
    for x in range(-34, -29):
        put(im, X + x, Y0 + 24, GREEN[0])

def snail(im, X, Y0):
    for k in range(48):
        t = k / 47
        r = 9.5 * (1 - t) ** 1.1 + .4
        fin = 3 * (t > .1) * min(1, (1 - t) * 6)
        cy = Y0 + 25 + 3.5 * math.sin(t * 5)
        for y in range(-14, 15):
            if abs(y) <= r + fin:
                body = abs(y) <= r
                ramp(im, X - 14 + k, round(cy) + y, (.62 - .35 * y / r - .15 * t) if body else .18 + .1 * (k % 3 == 0), PINK)
    ball(im, X - 17, Y0 + 26, 14, 11, PINK, lift=.12)
    ball(im, X - 10, Y0 + 34, 8, 4, PINK, a=.5, lift=-.05)
    for x, y in ((0, 0), (1, 0), (0, 1), (1, 1)):
        put(im, X - 25 + x, Y0 + 22 + y, K)
    put(im, X - 25, Y0 + 22, W)
    for x in range(-29, -23):
        put(im, X + x, Y0 + 29 + (x > -27), PINK[1])

INDIGO = [h(c) for c in ('0E1030', '1D2360', '323E96', '5266CC', '86A0F0', 'C8D8FF')]
SAND = [h(c) for c in ('2A2018', '54402C', '8A6C46', 'BC9A66', 'E2C890', 'FFF0C4')]
ROSE = [h(c) for c in ('4A1C34', '84344E', 'C45A70', 'EE8C94', 'FFBCB4', 'FFE6DA')]
RED = [h(c) for c in ('300810', '6A1018', 'AC2022', 'E2402E', 'FF7848', 'FFC088')]
ICE = [h(c) for c in ('1C2A34', '3E5664', '6E8C98', 'A6C2C8', 'D6E8E8', 'FFFFFF')]
PLUM = [h(c) for c in ('26103A', '4C2068', '7E389C', 'B45CC8', 'DE94E4', 'FFD4FA')]

def gulper(im, X, Y0):
    """a gulper eel: a huge net of a mouth, a whip of a tail with a light at its end"""
    pts = []
    for k in range(120):                                # the tail, a long curl
        t = k / 119
        pts.append((X - 2 + 34 * t - 5 * math.sin(t * 3.1), Y0 + 20 + 17 * math.sin(t * 4.6) + 6 * t))
    for i, (x, y) in enumerate(pts):
        r = 6.5 * (1 - i / 119) ** 1.3 + .6
        for v in range(-7, 8):
            if abs(v) <= r:
                ramp(im, round(x), round(y) + v, .56 - .34 * v / r - .1 * i / 119, INDIGO)
    # the upper jaw and head, then the pouch below
    for x in range(-32, 5):
        t = (x + 32) / 36
        top = 15 - 5 * math.sin(t * math.pi * .8) + 9 * max(0, t - .7) ** 1.5 * 6
        jaw = 19 - 1.5 * t
        bag = 21 + 25 * math.sin(math.pi * min(1, t * .98 + .02)) ** .7 * (1 - .25 * t) + 7 * max(0, t - .7) * 3
        for y in range(0, 53):
            if top <= y <= jaw:
                ramp(im, X + x, Y0 + y, .75 - .5 * (y - top) / (jaw - top + 1), INDIGO)
            elif jaw < y <= bag:
                rim = bag - y < 4 or t > .86
                if y < jaw + 7 * (1 - t) + 3 and not rim:
                    put(im, X + x, Y0 + y, K)
                else:
                    ramp(im, X + x, Y0 + y, .5 - .3 * (y - jaw) / (bag - jaw + 1) + (.16 if x % 6 == 0 else 0), INDIGO)
    for x in range(-29, 0, 4):
        put(im, X + x, Y0 + 20, W)
    for x, y in ((-27, 14), (-26, 14), (-27, 15), (-26, 15)):
        put(im, X + x, Y0 + y, W)
    put(im, X - 27, Y0 + 15, K)
    x, y = round(pts[-1][0]), round(pts[-1][1])
    for a, b, c in ((0, 0, 'FFFFFF'), (1, 0, 'FF8AD0'), (-1, 0, 'FF8AD0'), (0, 1, 'FF8AD0'), (0, -1, 'FF8AD0'), (1, 1, '8A2A6A'),
                    (-1, -1, '8A2A6A'), (1, -1, '8A2A6A'), (-1, 1, '8A2A6A')):
        put(im, x + a, y + b, h(c))

def tripod(im, X, Y0):
    """a tripodfish, standing on its three long fins"""
    for x0, x1 in ((-14, -25), (-8, -13), (25, 32)):
        line(im, [(X + x0, Y0 + 24), (X + (x0 + x1) / 2 - 1, Y0 + 36), (X + x1, Y0 + 50)], 1, SAND, .85)
    for i in range(4):                                  # feelers held forward over the head
        line(im, [(X - 13, Y0 + 14), (X - 20 - 2 * i, Y0 + 6 - i), (X - 32 + 3 * i, Y0 + 5 - i)], 1, SAND, .7 - .1 * i)
    for k in range(-3, 4):                              # the tail
        line(im, [(X + 22, Y0 + 19), (X + 33 - abs(k), Y0 + 19 + 3 * k)], 1, SAND, .4 + .08 * k)
    for k in range(9):                                  # the back fin
        line(im, [(X - 3 + k, Y0 + 13), (X + 2 + k, Y0 + 3 + k // 2)], 1, SAND, .3 + .2 * (k % 2))
    ball(im, X, Y0 + 19, 27, 7, SAND, lift=.08, ly=-.9, lx=-.2)
    for x in range(-14, 22, 4):
        for y in (17, 21):
            put(im, X + x + (y == 21) * 2, Y0 + y, SAND[1])
    for x, y in ((0, 0), (1, 0), (0, 1), (1, 1)):
        put(im, X - 20 + x, Y0 + 16 + y, K)
    put(im, X - 20, Y0 + 16, W)
    for x in range(-26, -18):
        put(im, X + x, Y0 + 21, SAND[1])

def seapig(im, X, Y0):
    """a sea pig: a plump sea cucumber on tube feet"""
    for i, x in enumerate((-20, -9, 3, 14)):            # the feet of the far side, then the near side
        ball(im, X + x + 5, Y0 + 40, 3, 6, ROSE, lift=-.22)
    for i, x in enumerate((-20, -9, 3, 14)):
        ball(im, X + x, Y0 + 42, 3.6, 8, ROSE, lift=.02)
    for s, x, l in ((-1, -13, 15), (-1, -5, 17), (1, 10, 14), (1, 17, 12)):   # feelers on the back
        line(im, [(X + x, Y0 + 20), (X + x + s * 3, Y0 + 20 - l * .6), (X + x + s * 8, Y0 + 20 - l)], 2, ROSE, .62)
    ball(im, X, Y0 + 28, 27, 13, ROSE, lift=.1)
    for x, y in ((-12, 22), (-4, 20), (5, 21), (13, 23), (-8, 26), (2, 25), (11, 28), (-16, 27), (18, 28)):
        put(im, X + x, Y0 + y, ROSE[5]); put(im, X + x + 1, Y0 + y, ROSE[4])
    for i in range(6):                                  # the ring of feeding arms
        a = math.radians(100 + 32 * i)
        ball(im, X - 24 + 5 * math.cos(a), Y0 + 32 + 5 * math.sin(a), 2.4, 2.4, ROSE, lift=.25)
    for y in range(-2, 3):
        for x in range(-2, 3):
            if x * x + y * y < 6:
                put(im, X - 25 + x, Y0 + 32 + y, ROSE[0])

def prawn(im, X, Y0, pal, big=1.0, horn=True):
    """a shrimp or, without its horn, an amphipod: a curved row of plates, legs and long feelers"""
    n = 9
    seg = []
    for i in range(n):
        a = math.radians(-160 + (150 if horn else 205) * i / (n - 1))
        rx, ry = (24, 17) if horn else (17, 15)
        seg.append((X + 1 + rx * math.cos(a), Y0 + (31 if horn else 27) + ry * math.sin(a), 8.6 - .62 * i if horn else 8 - .5 * i, a))
    hx, hy = seg[0][0], seg[0][1]
    for k in range(3 if horn else 2):                   # feelers
        line(im, [(hx - 5, hy - 1 + k), (hx - 7 - k, hy - 14 + 3 * k), (X + 8 - 12 * k, Y0 + 1 + 3 * k)] if horn else
             [(hx - 4, hy - 2 + k), (hx - 9, hy - 9 + 5 * k), (hx - 14 + 2 * k, hy - 16 + 8 * k)], 1, pal, .8 - .15 * k)
    for i, (x, y, r, a) in enumerate(seg):              # legs hang under the body
        if i < 7:
            for s in (0, 1):
                l = (15 - i) if horn else 13
                line(im, [(x + 3 * s, y + r * .5), (x - 3 + 4 * s, y + r * .5 + l * .5), (x - 6 + 4 * s + i * .6, y + r * .4 + l)], 1, pal, .5 - .16 * s)
    x, y, r, a = seg[-1]                                # the tail fan
    for k in range(-2, 3):
        b = a + math.pi / 2 + k * .36
        ball(im, x + 6 * math.cos(b), y + 6 * math.sin(b), 6, 2, pal, a=b, lift=-.05 + .06 * k)
    for i in range(n - 1, -1, -1):
        x, y, r, a = seg[i]
        ball(im, x, y, r * .8 + 1, r, pal, a=a + math.pi, lift=.08)
        for t in range(-6, 7):                          # the edge of each plate
            u = t / 6 * r * .9
            put(im, round(x + u * math.cos(a) - 2.5 * math.sin(a) * -1 * 0), round(y + u * math.sin(a)), pal[1] if i % 1 == 0 and t < 5 and i else pal[4] if i else pal[3])
    if horn:
        line(im, [(hx - 4, hy - 5), (hx - 14, hy - 9)], 2, pal, .7)
        ball(im, hx + 1, hy, 10, 8, pal, a=-.25, lift=.12)
    else:
        ball(im, hx - 1, hy + 1, 7, 7, pal, lift=.12)
    ex, ey = round(hx - 5), round(hy - 2)
    for x in range(-1, 2):
        for y in range(-1, 2):
            put(im, ex + x, ey + y, K if horn else h('FF5A4A'))
    put(im, ex - 1, ey - 1, W)

def shrimp(im, X, Y0):
    prawn(im, X, Y0, RED)

def amphipod(im, X, Y0):
    prawn(im, X + 2, Y0, ICE, horn=False)

def cucumber(im, X, Y0):
    """a sea cucumber on the sea floor, the deepest picture"""
    for x in range(-38, 39):                            # the floor
        y0 = 45 + round(1.5 * math.sin(x / 6) + math.sin(x / 2.3))
        for y in range(y0, 53):                         # its edges break up into the black
            if (52 - y) / 9 + 1.6 * (1 - (abs(x) / 39) ** 2) > .55 + BAYER[y % 4][x % 4] / 16:
                ramp(im, X + x, Y0 + y, .5 - .09 * (y - y0) - (abs(x) / 38) ** 4 * .3, SAND)
    for x, r in ((-32, 2), (27, 3), (33, 2)):
        ball(im, X + x, Y0 + 45, r + 1, r, ICE, lift=-.2)
    for i in range(7):                                  # feeding arms, each with a light
        a = math.radians(115 + 24 * i)
        x, y = X - 22 + 11 * math.cos(a), Y0 + 32 + 11 * math.sin(a)
        line(im, [(X - 20, Y0 + 32), (x, y)], 1, PLUM, .75)
        put(im, round(x), round(y), CY); put(im, round(x) - 1, round(y), h('C6FFF6'))
    ball(im, X + 3, Y0 + 32, 26, 13, PLUM, lift=.04)
    for r, y0 in ((0, 24), (1, 31), (2, 38)):           # soft spikes in rows
        for x in range(-16 + 3 * r, 26 - r, 7):
            if ell(x, y0, 3, 32, 25, 12) < 1:
                ball(im, X + x, Y0 + y0 - 1, 2, 3, PLUM, lift=.25)
                put(im, X + x, Y0 + y0 - 4, PLUM[5])

# depth in metres where each one appears (one step is one metre), its name, how to draw it
CREATURES = [(0, 'TURTLE', turtle), (1000, 'JELLYFISH', jelly), (2000, 'ANGLERFISH', angler), (3000, 'GULPER EEL', gulper),
             (4000, 'TRIPODFISH', tripod), (5000, 'SEA PIG', seapig), (6000, 'OCTOPUS', octopus), (7000, 'SHRIMP', shrimp),
             (8000, 'SNAILFISH', snail), (9000, 'AMPHIPOD', amphipod), (10000, 'SEA CUCUMBER', cucumber)]
CW, CH = 80, 53                                         # each one's picture, in art pixels

if __name__ == '__main__':                              # a look at all of them
    im = Image.new('RGB', (CW * 4, CH * 3))
    for i, (_, _, f) in enumerate(CREATURES):
        f(im, 40 + CW * (i % 4), CH * (i // 4))
    im.resize((im.width * 4, im.height * 4), 0).save(sys.argv[1])

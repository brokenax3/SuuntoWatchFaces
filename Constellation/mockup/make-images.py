"""Draws every image of the Constellation face (white on transparent, 4 alpha levels for alpha2bit) and writes them
next to wf.html. Needs Python 3 and Pillow. Don't edit the PNGs by hand: change pixels.py or this script.

  python make-images.py

Everything sits on one grid of 3 x 3 px 'big pixels'. The fonts, stars and signs are the text art in pixels.py. The
zodiac figures come from data/zodiac.json: real star positions, magnitudes and colours (B-V) from the d3-celestial
star atlas data (BSD licence, Hipparcos positions), projected north up with east to the left, as the sky looks."""
import json
import math
import os
import random

from PIL import Image

import pixels as px

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

# All sizes in big pixels; times P gives the watch's pixels. build-wf.py takes its cell sizes from here.
P = 3
FIG_W, FIG_H, FIG_M = 94, 64, 5         # figure window and the margin that keeps the stars inside it
STAR = 11                               # star cell
POLE = 15                               # pole star cell
SPARK = 5                               # background star cell
SIGN = 9                                # zodiac sign cell
TXT_W, TXT_H = 6, 7                     # 5 x 7 letters, 1 apart
BIG_W, BIG_H = 18, 24                   # 16 x 24 digits, 2 apart
SKY, SKY_N = 26, 16                     # Milky Way tile and how many
FIGS_PER_IMAGE = 3                      # the build takes at most 16 images for a display

ZODIAC = ['Aqr', 'Psc', 'Ari', 'Tau', 'Gem', 'Cnc', 'Leo', 'Vir', 'Lib', 'Sco', 'Sgr', 'Cap']
LEVEL = {' ': 0, '.': 85, '+': 170, 'o': 255, '#': 255}


class Grid:
    def __init__(self, w, h):
        self.im = Image.new('L', (w, h), 0)
        self.p = self.im.load()
        self.w, self.h = w, h

    def put(self, x, y, v):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.p[x, y] = max(self.p[x, y], v)

    def save(self, name):
        a = self.im.resize((self.w * P, self.h * P), Image.NEAREST)
        out = Image.new('RGBA', a.size, (255, 255, 255, 0))
        out.putalpha(a)
        out.save(os.path.join(ROOT, name), optimize=True)
        print('wrote %-10s %4d x %3d' % (name, a.width, a.height))


# ---------- the zodiac figures ----------
def figure(z):
    """The figure on the grid: ([(x, y, size 0-3, colour 0 blue-white / 1 yellow-white / 2 orange)], [(i, j)] links)."""
    data = json.load(open(os.path.join(HERE, 'data', 'zodiac.json')))[z]
    key = lambda p: '%.4f,%.4f' % tuple(p)
    pts, links = {}, []
    for seg in data['lines']:
        for p in seg:
            pts.setdefault(key(p), p)
        links += [(key(a), key(b)) for a, b in zip(seg, seg[1:])]
    v = [0.0] * 3
    for ra, de in pts.values():
        r, d = math.radians(ra), math.radians(de)
        v[0] += math.cos(d) * math.cos(r); v[1] += math.cos(d) * math.sin(r); v[2] += math.sin(d)
    ra0, de0 = math.atan2(v[1], v[0]), math.atan2(v[2], math.hypot(v[0], v[1]))
    xy = {}
    for k, (ra, de) in pts.items():
        r, d = math.radians(ra), math.radians(de)
        xy[k] = (-math.cos(d) * math.sin(r - ra0),
                 -(math.cos(de0) * math.sin(d) - math.sin(de0) * math.cos(d) * math.cos(r - ra0)))
    xs, ys = [p[0] for p in xy.values()], [p[1] for p in xy.values()]
    w, h = FIG_W - 1 - 2 * FIG_M, FIG_H - 1 - 2 * FIG_M
    sc = min(w / (max(xs) - min(xs)), h / (max(ys) - min(ys)))
    ox = FIG_M + (w - (max(xs) - min(xs)) * sc) / 2 - min(xs) * sc
    oy = FIG_M + (h - (max(ys) - min(ys)) * sc) / 2 - min(ys) * sc
    names = list(pts)
    stars = []
    for k in names:
        mag, bv = data['mag'][k], data['bv'][k]
        size = 3 if mag < 2.2 else 2 if mag < 3.2 else 1 if mag < 4.2 else 0
        stars.append([int(round(xy[k][0] * sc + ox)), int(round(xy[k][1] * sc + oy)), size,
                      0 if bv < 0.4 else 1 if bv < 1.1 else 2])
    # the brightest star of a faint constellation still gets the big sprite
    best = min(range(len(names)), key=lambda i: data['mag'][names[i]])
    stars[best][2] = 3
    # a crowded figure (Pisces, Sagittarius): smaller stars, so the shape still reads
    if len(stars) > 18:
        for i, s in enumerate(stars):
            if i != best:
                s[2] = max(0, s[2] - 1)
    # stars too close for their rays: shrink the fainter one
    for i, a in enumerate(stars):
        for j, b in enumerate(stars):
            if i != j and a[2] <= b[2] and a[2] > 0 and max(abs(a[0] - b[0]), abs(a[1] - b[1])) < 6:
                a[2] = max(0, a[2] - 1)
    return [tuple(s) for s in stars], [(names.index(a), names.index(b)) for a, b in links]


def line(x1, y1, x2, y2):
    """Bresenham."""
    dx, dy = abs(x2 - x1), -abs(y2 - y1)
    sx, sy, e = 1 if x1 < x2 else -1, 1 if y1 < y2 else -1, dx + dy
    out = []
    while True:
        out.append((x1, y1))
        if (x1, y1) == (x2, y2):
            return out
        e2 = 2 * e
        if e2 >= dy:
            e += dy; x1 += sx
        if e2 <= dx:
            e += dx; y1 += sy


def draw_links(g, y0, stars, links):
    """Dashes, two big pixels on and one off, evenly placed and clear of the stars."""
    for i, j in links:
        a, b = stars[i], stars[j]
        for clear in ([2, 3, 4, 5], [1, 2, 2, 3]):      # close stars: let the line run up between the rays
            pts = [p for p in line(a[0], a[1], b[0], b[1])
                   if all(max(abs(p[0] - s[0]), abs(p[1] - s[1])) >= clear[s[2]] for s in stars)]
            if len(pts) > 1:
                break
        n = len(pts)
        while n > 2 and n % 3 != 2:     # start and end on a dash
            n -= 1
            pts = pts[:-1]
        for k, (x, y) in enumerate(pts):
            if k % 3 != 2:
                g.put(x, y0 + y, 255)


# ---------- the Milky Way ----------
BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


def sky_value(seed=7):
    """Smooth noise 0-1 on the big-pixel grid."""
    rnd = random.Random(seed)
    lat = [[rnd.random() for _ in range(64)] for _ in range(64)]

    def at(x, y):
        total = amp = 0.0
        for step, w in ((22, .5), (11, .3), (5, .2)):
            fx, fy = x / step + step, y / step + step
            ix, iy = int(fx), int(fy)
            u, v = fx - ix, fy - iy
            u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
            c = [lat[(iy + b) % 64][(ix + a) % 64] for b in (0, 1) for a in (0, 1)]
            total += w * ((c[0] * (1 - u) + c[1] * u) * (1 - v) + (c[2] * (1 - u) + c[3] * u) * v)
            amp += w
        return total / amp
    return at


def milky_way():
    """The band as {(tile column, tile row): 26 x 26 levels}, on the whole screen's grid (155 big pixels)."""
    noise = sky_value()
    tiles = {}
    for ty in range(0, 4):
        for tx in range(0, 6):
            t = [[0] * SKY for _ in range(SKY)]
            lit = 0
            for y in range(SKY):
                for x in range(SKY):
                    X, Y = tx * SKY + x, ty * SKY + y
                    if (X - 77.5) ** 2 + (Y - 77.5) ** 2 > 75 ** 2 or Y > 82 or Y < 14:
                        continue
                    across = (X * 0.5 + Y * 0.866) - 84          # distance from the band's middle line
                    band = math.exp(-(across / 14.0) ** 2)
                    # fade out at the round edge, above the name, around the pole star and at the last tiles' edges
                    edge = min(1, (78 - Y) / 12.0, (Y - 26 + 0.7 * max(0, X - 98)) / 9.0, (Y - 13) / 9.0, (130 - X) / 9.0, (75 - math.hypot(X - 77.5, Y - 77.5)) / 9.0,
                               max(0, math.hypot(X - 137, Y - 57) - 12) / 9.0)
                    v = band * (0.12 + 1.3 * (noise(X, Y) - 0.3)) * max(0, edge)
                    n = v * 2.1 - (BAYER[Y % 4][X % 4] + 0.5) / 16.0
                    lv = 0 if n < 0 else 1 if n < 0.55 else 2
                    t[y][x] = lv * 85
                    lit += lv > 0
            if lit > 40:
                tiles[(tx, ty)] = (lit, t)
    best = sorted(tiles, key=lambda k: -tiles[k][0])[:SKY_N]
    return {k: tiles[k][1] for k in sorted(best, key=lambda k: (k[1], k[0]))}


# ---------- strips ----------
def strip(arts, w, h, name, level=None, dx=0):
    g = Grid(w * len(arts), h)
    for i, art in enumerate(arts):
        for y, r in enumerate(px.rows(art)):
            for x, c in enumerate(r):
                v = level(c, x, y) if level else (255 if c == '#' else 0)
                if v:
                    g.put(i * w + dx + x, y, v)
    g.save(name)


def main():
    # zodiac links, three figures to an image, one above the other
    for f in range(0, 12, FIGS_PER_IMAGE):
        g = Grid(FIG_W, FIG_H * FIGS_PER_IMAGE)
        for i in range(FIGS_PER_IMAGE):
            draw_links(g, i * FIG_H, *figure(ZODIAC[f + i]))
        g.save('fig%d-q.png' % (f // FIGS_PER_IMAGE))
    # stars: blank, 4 dim, 4 lit glows, 4 lit white cores
    glow = lambda c, x, y: LEVEL[c] if c != '#' else 0
    core = lambda c, x, y: 255 if c == '#' else 0
    g = Grid(STAR * 13, STAR)
    for n, (art, pick) in enumerate([(a, glow) for a in px.STAR_DIM] + [(a, glow) for a in px.STAR_LIT] +
                                    [(a, core) for a in px.STAR_LIT]):
        for y, r in enumerate(art):
            for x, c in enumerate(r):
                g.put((n + 1) * STAR + x, y, pick(c, x, y))
    g.save('star-q.png')
    # pole star: 5 glows, then 5 white cores
    g = Grid(POLE * 10, POLE)
    for n, (art, pick) in enumerate([(a, glow) for a in px.POLE] + [(a, core) for a in px.POLE]):
        for y, r in enumerate(art):
            for x, c in enumerate(r):
                g.put(n * POLE + x, y, pick(c, x, y))
    g.save('pole-q.png')
    strip(px.SPARK, SPARK, SPARK, 'dot-q.png', lambda c, x, y: LEVEL[c])
    strip(px.SIGN, SIGN, SIGN, 'sign-q.png')
    strip([px.FONT[c] for c in px.CHARS], TXT_W, TXT_H, 'txt-q.png')
    # time digits: solid at the top, dithered to two thirds towards the foot; blank and colon last
    digits = [px.scale2x(px.rows(px.BIG[c])) for c in '0123456789']
    dots = [['.' * 16] * 24, ['......####......' if y in (6, 7, 8, 9, 15, 16, 17, 18) else '.' * 16 for y in range(24)]]

    def shade(c, x, y):
        if c != '#':
            return 0
        return 170 if y >= 21 or (y >= 17 and (x + y) % 2) or (y in (14, 15) and (x + y) % 2 and x % 4 < 2) else 255
    strip(digits + dots, BIG_W, BIG_H, 'big-q.png', shade, 1)
    # always-on digits: outlines only
    strip([px.outline(d) for d in digits] + [dots[0], px.outline(dots[1])], BIG_W, BIG_H, 'aod-q.png', None, 1)
    tiles = milky_way()
    strip([[''.join(chr(48 + v // 85) for v in r) for r in t] for t in tiles.values()], SKY, SKY, 'sky-q.png',
          lambda c, x, y: (ord(c) - 48) * 85)


if __name__ == '__main__':
    main()

"""Draws every PNG of the World map face from map.txt and the art in pixels.py. Needs Python 3 and Pillow.

  python make-images.py

Every name starts with TAG. A watch with several faces on it can show another face's image of the same name (seen with
Block island, which got Pip-Boy's digits), so take the next number whenever an image changes: here, and in manifest.json.

  map-q.png   the dotted world map, 1 px to a degree: 360 x 138
  hor-q.png   the crosshair's lines, twice the map's size so that they can slide under their windows, with a gap in the
  ver-q.png   middle for the place itself
  spot-q.png  the dot on the place, 10 x 10
  big-q.png   time digits 0-9, blank, colon, cells of 77 x 91, dots of 5 px every 7
  aod-q.png   the same in single rows of small dots, for always-on
  bar-q.png   the side gauges, 0-13 dots lit, cells of 7 x 91
  txt-q.png   the line font, cells 21 x 27, in the order of pixels.CHARS
  ico-q.png   footprints, heart, arrows, cells 33 x 27
  wx-q.png    weather, cells 33 x 27: types 0-8, none, clear and few clouds at night
  moon-q.png  16 phases, cells 27 x 27

All are white alpha2bit images (4 levels), coloured by the watch."""
import os

from PIL import Image

import pixels as px
from pixels import P

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MAP = open(os.path.join(HERE, 'map.txt')).read().split()
TAG = 'wm2'
STEP, DOT = 6, 3                                        # px (and degrees) to a map dot, and the dot's size
MW, MH, NORTH = 360, STEP * len(MAP), 81                # the map's size in px = degrees, and its north edge
GAP, LINE, SPOT = 11, 2, 10                             # crosshair: half its gap, line width, the dot
PITCH, BIG, SMALL, DW, DH = 7, 5, 3, 11, 13             # time: px to a dot, dot sizes, digit in dots
BW, BH = PITCH * DW, PITCH * DH
TW, TH, IW, IH, MOON = 7 * P, 9 * P, 11 * P, 9 * P, 27


class Pic:
    def __init__(self, w, h):
        self.im = Image.new('RGBA', (w, h), (255, 255, 255, 0))

    def box(self, x, y, w, h, level=3):
        self.im.paste((255, 255, 255, 85 * level), (x, y, x + w, y + h))

    def rows(self, x, y, rows):
        for j, r in enumerate(rows.split()):
            for i, ch in enumerate(r):
                if ch == '#':
                    self.box(x + P * i, y + P * j, P, P)

    def save(self, name):
        self.im.save(os.path.join(ROOT, TAG + name), optimize=True)


def main():
    g = Pic(MW, MH)
    for r, row in enumerate(MAP):
        for c, ch in enumerate(row):
            if ch == '#':
                g.box(c * STEP + 1, r * STEP + 1, DOT, DOT)
    g.save('map-q.png')
    g = Pic(2 * MW, LINE)
    g.box(0, 0, MW - GAP, LINE)
    g.box(MW + GAP, 0, MW - GAP, LINE)
    g.save('hor-q.png')
    g = Pic(LINE, 2 * MH)
    g.box(0, 0, LINE, MH - GAP)
    g.box(0, MH + GAP, LINE, MH - GAP)
    g.save('ver-q.png')
    g = Pic(SPOT, SPOT)
    g.box(2, 0, SPOT - 4, SPOT)
    g.box(0, 2, SPOT, SPOT - 4)
    g.box(1, 1, SPOT - 2, SPOT - 2)
    g.save('spot-q.png')

    colon = {(x, y) for y0 in (2, 8) for x in range(3) for y in range(y0, y0 + 3)}
    big, aod = Pic(BW * 12, BH), Pic(BW * 12, BH)
    for n in range(12):
        for x, y in px.digit(str(n)) if n < 10 else colon if n == 11 else ():
            big.box(n * BW + PITCH * x, PITCH * y, BIG, BIG)
        # single strokes, a dot in from the edge, so they sit in the middle of the full ones
        for x, y in px.digit(str(n), DW - 2, DH - 2, 1) if n < 10 else ((0, 2), (0, 8)) if n == 11 else ():
            aod.box(n * BW + PITCH * (x + 1) + 1, PITCH * (y + 1) + 1, SMALL, SMALL)
    big.save('big-q.png')
    aod.save('aod-q.png')
    g = Pic(PITCH * (DH + 1), BH)
    for n in range(DH + 1):
        for y in range(DH):
            g.box(PITCH * n, PITCH * (DH - 1 - y), BIG, BIG, 3 if y < n else 1)
    g.save('bar-q.png')

    g = Pic(TW * len(px.CHARS), TH)
    for n, c in enumerate(px.CHARS):
        g.rows(n * TW, 0, px.FONT[c])
    g.save('txt-q.png')
    for name, art in (('ico-q.png', px.ICONS), ('wx-q.png', px.WEATHER)):
        g = Pic(IW * len(art), IH)
        for n, a in enumerate(art):
            g.rows(n * IW, 0, a)
        g.save(name)
    g = Pic(MOON * 16, MOON)
    for k in range(16):
        for y, row in enumerate(px.moon(MOON, k)):
            for x, v in enumerate(row):
                if v:
                    g.box(k * MOON + x, y, 1, 1, v)
    g.save('moon-q.png')


if __name__ == '__main__':
    main()

"""Draws every PNG of the Deep dive face from the art in pixels.py and creatures.py. Needs Python 3 and Pillow.

  python make-images.py

  cre0-q.png .. cre5-q.png  the creatures in colour, two to an image, 240 x 159 px each (c64)
  out0-q.png, out1-q.png    their outlines for always-on, two across and three down, 240 x 159 px each
  big-q.png, bigs-q.png     the time: the white of the digits, and the theme colour under it (0-9, blank, colon; 48 x 75)
  aod-q.png                 the digits' outlines, same cells
  txt-q.png                 5 x 7 font, cells 18 x 21, in the order of pixels.CHARS
  scl-q.png                 the depth scale, all of it
  bit-q.png                 4 cells of 30 x 27: speck, long mark, short mark, pointer

All but the creatures are white alpha2bit images (4 levels), coloured by the watch."""
import os

from PIL import Image

import creatures as cr
import pixels as px
from pixels import P

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CW, CH = cr.CW, cr.CH
DW, DH, DT = 15, 24, 4                                  # time digits: size and stroke
BW, BH = 16, 25                                         # their cell, with room for the shadow
TW, TH = 6, 7
# the depth scale: a mark every 200 m, 2 art pixels apart, along the left edge of the screen
SY, ROWS, RAD = 26, 100, 73                             # first row, rows from 0 to 10,000 m, radius
LONG, SHORT = 9, 5
BITW, BITH = 10, 9


def scale_x(row):
    """left end of the mark at a row (0-100) of the scale; the face's script does the same sum"""
    y = SY + row - 77
    return 77 - int((RAD * RAD - y * y) ** .5)


SX = min(scale_x(r) for r in range(ROWS + 1))
SW = max(scale_x(r) for r in range(ROWS + 1)) + LONG - SX


class Grid:
    """white art pixels at one of the 4 alpha2bit levels"""
    def __init__(self, w, h):
        self.im = Image.new('RGBA', (w, h), (255, 255, 255, 0))

    def put(self, x, y, a):
        self.im.putpixel((x, y), (255, 255, 255, a))

    def save(self, name):
        save(self.im, name)


def save(im, name):
    im.resize((im.width * P, im.height * P), Image.NEAREST).save(os.path.join(ROOT, name), optimize=True)


def main():
    pics = []
    for _, _, draw in cr.CREATURES:
        im = Image.new('RGB', (CW, CH))
        draw(im, 40, 0)
        pics.append(im)
    for i in range(0, len(pics), 2):                    # colour, on opaque black as in the Nuka-Cola images
        im = Image.new('RGBA', (CW * 2, CH), (0, 0, 0, 255))
        for k, p in enumerate(pics[i:i + 2]):
            im.paste(p, (CW * k, 0))
        save(im, 'cre%d-q.png' % (i // 2))
    glow = {cr.CY, cr.Y, px.h('C6FFF6'), px.h('FF8AD0')}
    for f in (0, 1):                                    # always-on: the outline, and its lights
        part = pics[6 * f:6 * f + 6]
        g = Grid(CW * 2, CH * 3)
        for k, p in enumerate(part):
            on = {(x, y) for x in range(CW) for y in range(CH) if p.getpixel((x, y)) != (0, 0, 0)}
            for x, y in px.edge(on):
                g.put(CW * (k % 2) + x, CH * (k // 2) + y, 85 if (x + y) % 2 else 170)
            for x, y in on:
                if p.getpixel((x, y)) in glow:
                    g.put(CW * (k % 2) + x, CH * (k // 2) + y, 255)
        g.save('out%d-q.png' % f)

    colon = {(x, y) for y0 in (7, 15) for x in range(DT) for y in range(y0, y0 + DT)}
    digits = [px.digit(c, DW, DH, DT) for c in '0123456789'] + [set(), colon]
    big, under, aod = Grid(BW * 12, BH), Grid(BW * 12, BH), Grid(BW * 12, BH)
    for n, pts in enumerate(digits):
        for x, y in pts:
            under.put(n * BW + x + 1, y + 1, 85)
        for x, y in pts:
            under.put(n * BW + x, y, 255)
            big.put(n * BW + x, y, 255 if y < 15 else 170 if y < 20 else 85)
        for x, y in px.edge(pts):
            aod.put(n * BW + x, y, 170)
    big.save('big-q.png')
    under.save('bigs-q.png')
    aod.save('aod-q.png')

    g = Grid(TW * len(px.CHARS), TH)
    for n, c in enumerate(px.CHARS):
        for y, r in enumerate(px.FONT[c].split()):
            for x, v in enumerate(r):
                if v == '#':
                    g.put(n * TW + x, y, 255)
    g.save('txt-q.png')

    g = Grid(SW, ROWS + 1)
    for r in range(0, ROWS + 1, 2):
        for x in range(LONG if r % 10 == 0 else SHORT):
            g.put(scale_x(r) - SX + x, r, 255)
    g.save('scl-q.png')
    g = Grid(BITW * 4, BITH)
    g.put(0, 0, 255)
    for x in range(LONG):
        g.put(BITW + x, 0, 255)
    for x in range(SHORT):
        g.put(BITW * 2 + x, 0, 255)
    for i in range(5):
        for y in range(4 - i, 5 + i):
            g.put(BITW * 3 + i, y, 255)
    g.save('bit-q.png')


if __name__ == '__main__':
    main()

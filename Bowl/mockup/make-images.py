"""Draws every PNG of the Bowl face from the art in art.py. Needs Python 3 and Pillow.

  python make-images.py

  pcs-q.png   every shape of piece, cells of 66 x 66: the upper row dark with a light top, the lower row bright
  big-q.png   time digits 0-9 and the colon, cells of 48 x 75      aod-q.png   their outlines, same cells
  txt-q.png   5 x 7 font, cells 18 x 21, in the order of art.CHARS
  bar-q.png   a white square of 22 x 22, for the pile's outline in always-on

The file names start with art.TAG. All are white alpha2bit images (4 levels), coloured by the watch."""
import os

from PIL import Image

import art
from art import BH, BW, C, CELL, P

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def canvas(w, h):
    return Image.new('RGBA', (w, h), (255, 255, 255, 0))


def save(im, name):
    im.save(os.path.join(ROOT, art.TAG + name), optimize=True)


def piece(im, x0, y0, cells, bright):
    full = {(x * C + i, y * C + j) for x, y in cells for i in range(C) for j in range(C)}
    on = {(x, y) for x, y in full if all((x + a, y + b) in full for a in (-1, 0, 1) for b in (-1, 0, 1))}
    sx, sy = min(cells, key=lambda c: (c[1], c[0]))
    stud = {(sx * C + 9 + i, sy * C + 10 + j) for i in range(4) for j in range(4)}
    for x, y in on:
        if bright:
            a = 85 if (x, y + 2) not in on or (x, y) in stud else 170 if (x, y + 4) not in on else 255
        else:
            a = 255 if (x, y - 2) not in on else 170 if (x, y) in stud else 85
        im.putpixel((x0 + x, y0 + y), (255, 255, 255, a))


def main():
    im = canvas(CELL * len(art.SHAPES), CELL * 2)
    for n, s in enumerate(art.SHAPES):
        for bright in (0, 1):
            piece(im, CELL * n, CELL * bright, s, bright)
    save(im, 'pcs-q.png')
    colon = {(x, y) for y0 in (7, 15) for x in range(art.DT) for y in range(y0, y0 + art.DT)}
    big, aod = canvas(BW * 11, BH), canvas(BW * 11, BH)
    for n, p in enumerate([art.digit(c) for c in '0123456789'] + [colon]):
        for x, y in p:
            big.putpixel((n * BW + x, y), (255, 255, 255, 255))
        for x, y in art.edge(p):
            aod.putpixel((n * BW + x, y), (255, 255, 255, 255))
    txt = canvas(6 * len(art.CHARS), 7)
    for n, c in enumerate(art.CHARS):
        for y, r in enumerate(art.FONT[c].split()):
            for x, v in enumerate(r):
                if v == '#':
                    txt.putpixel((6 * n + x, y), (255, 255, 255, 255))
    for im, name in ((big, 'big-q.png'), (aod, 'aod-q.png'), (txt, 'txt-q.png')):
        save(im.resize((im.width * P, im.height * P), Image.NEAREST), name)
    save(Image.new('RGBA', (C, C), (255, 255, 255, 255)), 'bar-q.png')


if __name__ == '__main__':
    main()

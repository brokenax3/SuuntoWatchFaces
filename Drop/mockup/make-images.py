"""Draws every PNG of the Drop face from the art in art.py. Needs Python 3 and Pillow.

  python make-images.py

  pa-q.png, pb-q.png, pc-q.png  the first, second and third piece of each digit, 10 cells of 90 x 150
  aod-q.png                     the digits' outlines for always-on, same cells
  txt-q.png                     5 x 7 font, cells 18 x 21, in the order of art.CHARS
  sq-q.png                      one small square, 12 x 12

The file names start with art.TAG. All are white alpha2bit images (4 levels), coloured by the watch."""
import os

from PIL import Image

import art
from art import C, DH, DW

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAP, EDGE = 1, 3                            # dark seam round a piece, height of each shade of its foot


def shape(cells, gap=GAP):
    """pixels of a joined piece, a seam's width inside its squares"""
    full = {(x * C + i, y * C + j) for x, y in cells for i in range(C) for j in range(C)}
    return {(x, y) for x, y in full if all((x + a, y + b) in full for a in (-gap, 0, gap) for b in (-gap, 0, gap))}


def canvas(w, h):
    return Image.new('RGBA', (w, h), (255, 255, 255, 0))


def draw_piece(im, x0, cells):
    on = shape(cells)
    px = im.load()
    sx, sy = min(cells, key=lambda c: (c[1], c[0]))
    stud = {(sx * C + 12 + i, sy * C + 13 + j) for i in range(6) for j in range(6)}
    for x, y in on:
        a = 85 if (x, y + EDGE) not in on or (x, y) in stud else 170 if (x, y + 2 * EDGE) not in on else 255
        px[x0 + x, y] = (255, 255, 255, a)


def main():
    for p in 'abc':
        im = canvas(DW * 10, DH)
        for n in range(10):
            draw_piece(im, DW * n, art.cells(n, p))
        im.save(os.path.join(ROOT, art.TAG + 'p%s-q.png' % p), optimize=True)
    im = canvas(DW * 10, DH)
    for n in range(10):
        on = shape(art.cells(n))
        for x, y in on:
            if not {(x - 2, y), (x + 2, y), (x, y - 2), (x, y + 2), (x - 2, y - 2), (x + 2, y + 2), (x - 2, y + 2), (x + 2, y - 2)} <= on:
                im.putpixel((DW * n + x, y), (255, 255, 255, 255))
    im.save(os.path.join(ROOT, art.TAG + 'aod-q.png'), optimize=True)
    im = canvas(6 * len(art.CHARS), 7)
    for n, c in enumerate(art.CHARS):
        for y, r in enumerate(art.FONT[c].split()):
            for x, v in enumerate(r):
                if v == '#':
                    im.putpixel((6 * n + x, y), (255, 255, 255, 255))
    im.resize((im.width * art.P, im.height * art.P), Image.NEAREST).save(os.path.join(ROOT, art.TAG + 'txt-q.png'), optimize=True)
    Image.new('RGBA', (12, 12), (255, 255, 255, 255)).save(os.path.join(ROOT, art.TAG + 'sq-q.png'), optimize=True)


if __name__ == '__main__':
    main()

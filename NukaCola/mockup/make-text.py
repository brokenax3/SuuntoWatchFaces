"""Makes the Nuka-Cola face's lettering: one fill image and one matching outline image.

The readings are lettered the way the poster letters itself: a cream (or gold) fill with a dark-red outline, so
they read on red, on cream and over stars without any panel behind them. On the watch every character window
holds two images of the same cell: the outline strip (tinted dark red) and on top the fill strip (tinted cream).
Both are white on transparent, alpha2bit, and slid together by wf.html (ids nkX for the fill, nkXo for the outline).

The watch takes at most 16 images per face (the build prints "DisplayId q has 19 images exceeding the maximum
of 16" and writes nothing), so the three strips are stacked as rows of ONE image, txt-q.png (fill), and its
outline txt-o-q.png, 810 x 136 each. A window picks its row with top and its cell with left:
    row y 0    time digits 0-9, cells 44 x 80
    row y 80   small text, cells 18 x 26: 0-9, 10-35 A-Z, 36 ':', 37 blank, 38 '.', 39 '%', 40 '-', 41 '/',
               42 degree, 43 bullet, 44 ','
    row y 106  weather icons 0-8, 9 = no data, cells 30 x 30 (from wx-q.png, made by make-assets.ps1; that file is
               only a source here, not in the manifest)

Each glyph is sized from its real outline (not the font's line box), centred in its cell, and leaves room for
the outline inside the cell. Run after make-assets.ps1:  python -I mockup/make-text.py
"""
import os
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FONT = 'C:/Windows/Fonts/impact.ttf'

SMALL = [str(n) for n in range(10)] + [chr(c) for c in range(ord('A'), ord('Z') + 1)] + \
        [':', ' ', '.', '%', '-', '/', '\u00b0', '\u2022', ',']


def glyph_strip(chars, cw, ch, cap, maxw, base):
    """One cell per character: the glyph drawn at a font size whose digit height is cap px, centred
    horizontally, sitting on a common baseline at y = base. Glyphs wider than maxw are squeezed to it."""
    size = cap
    f = ImageFont.truetype(FONT, size)
    # find the size whose '8' is cap px tall
    for _ in range(40):
        b = f.getbbox('8')
        h = b[3] - b[1]
        if abs(h - cap) < 1:
            break
        size = size * cap / float(h)
        f = ImageFont.truetype(FONT, int(round(size)))
    strip = Image.new('L', (cw * len(chars), ch), 0)
    for i, c in enumerate(chars):
        if c == ' ':
            continue
        # draw on the cell's baseline in a wide scratch cell, then keep only the glyph's columns
        g = Image.new('L', (cw * 4, ch), 0)
        ImageDraw.Draw(g).text((cw, base), c, font=f, fill=255, anchor='ls')
        b = g.getbbox()
        if not b:
            continue
        g = g.crop((b[0], 0, b[2], ch))
        if g.size[0] > maxw:
            g = g.resize((maxw, ch), Image.LANCZOS)
        strip.paste(g, (i * cw + (cw - g.size[0]) // 2, 0), g)
    return strip


def outline(alpha, r):
    """The glyphs grown by r px (the outline is drawn under the fill, so only the ring shows)."""
    a = alpha.point(lambda v: 255 if v > 90 else 0)
    return a.filter(ImageFilter.MaxFilter(2 * r + 1))


def save(alpha, name):
    w, h = alpha.size
    im = Image.new('RGBA', (w, h), (255, 255, 255, 0))
    im.putalpha(alpha)
    im.save(os.path.join(ROOT, name))
    print('wrote %s  %d x %d' % (name, w, h))


ROW_BIG, ROW_SMALL, ROW_WX = 0, 80, 106
TXT_W, TXT_H = 810, 136


def main():
    # time digits: 64 px tall, at most 36 wide, outline 3 px -> fits 44 x 80 with a margin
    big = glyph_strip([str(n) for n in range(10)], 44, 80, 64, 36, 72)
    # small text: 18 px caps, at most 13 wide, outline 2 px -> fits 18 x 26
    small = glyph_strip(SMALL, 18, 26, 17, 13, 22)
    wx = Image.open(os.path.join(ROOT, 'wx-q.png')).getchannel('A')

    fill = Image.new('L', (TXT_W, TXT_H), 0)
    line = Image.new('L', (TXT_W, TXT_H), 0)
    for strip, r, y in ((big, 3, ROW_BIG), (small, 2, ROW_SMALL), (wx, 2, ROW_WX)):
        fill.paste(strip, (0, y))
        line.paste(outline(strip, r), (0, y))
    save(fill, 'txt-q.png')
    save(line, 'txt-o-q.png')


if __name__ == '__main__':
    main()

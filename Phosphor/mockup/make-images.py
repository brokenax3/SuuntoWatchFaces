"""Renders the image strips for the Phosphor face (Suunto Race S, 466 x 466, display id q).

Every image is white on a transparent background with only 4 opacity levels (0, 85, 170, 255), so it can be
stored as alpha2bit. The watch tints each one by its class / colour style. Each lit pixel of a glyph is a
square block with a 1 px gap, surrounded by a faint glow (opacity 85). Large glyphs (digits, mascot) also get
scan lines: every third pixel row is drawn at opacity 170.

Run with Python 3 and Pillow:  python make-images.py
Writes into the folder above this one:
  big-q.png   time digits 0-9, cells 51 x 105 (5 x 9 blocks of 9 x 11 px)
  med-q.png   medium font (date), cells 26 x 34 (5 x 7 blocks of 4 px), CHARS below
  sml-q.png   small font (readouts), cells 19 x 25 (5 x 7 blocks of 3 px), CHARS below
  wx-q.png    weather icons, cells 34 x 34 (7 x 7 blocks of 4 px): Suunto weather types 0-8, 9 = no data
  bat-q.png   battery bar, cells 160 x 22: 0-10 lit segments, unlit segments faint
  goal-q.png  step goal bar, cells 102 x 16: 0-10 lit segments
  bot-q.png   the mascot (Blip the robot), cells 126 x 150: 0 = arms down, 1 = waving
"""
import os

from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ---------- glyph tables ----------
# 5 x 9 blocky time digits, '#' = lit
BIG = {
    '0': ['#####', '#...#', '#...#', '#...#', '#.#.#', '#...#', '#...#', '#...#', '#####'],
    '1': ['..#..', '.##..', '..#..', '..#..', '..#..', '..#..', '..#..', '..#..', '.###.'],
    '2': ['#####', '....#', '....#', '....#', '#####', '#....', '#....', '#....', '#####'],
    '3': ['#####', '....#', '....#', '....#', '.####', '....#', '....#', '....#', '#####'],
    '4': ['#...#', '#...#', '#...#', '#...#', '#####', '....#', '....#', '....#', '....#'],
    '5': ['#####', '#....', '#....', '#....', '#####', '....#', '....#', '....#', '#####'],
    '6': ['#####', '#....', '#....', '#....', '#####', '#...#', '#...#', '#...#', '#####'],
    '7': ['#####', '....#', '....#', '...#.', '...#.', '..#..', '..#..', '..#..', '..#..'],
    '8': ['#####', '#...#', '#...#', '#...#', '#####', '#...#', '#...#', '#...#', '#####'],
    '9': ['#####', '#...#', '#...#', '#...#', '#####', '....#', '....#', '....#', '#####'],
}

# 5 x 7 font as row values, 16 = leftmost column (letters and digits as in DotMatrix/mockup/make-digits.ps1)
DIG7 = [
    [14, 17, 17, 17, 17, 17, 14], [4, 12, 4, 4, 4, 4, 14], [14, 17, 1, 2, 4, 8, 31],
    [31, 2, 4, 2, 1, 17, 14], [2, 6, 10, 18, 31, 2, 2], [31, 16, 30, 1, 1, 17, 14],
    [6, 8, 16, 30, 17, 17, 14], [31, 1, 2, 4, 8, 8, 8], [14, 17, 17, 14, 17, 17, 14],
    [14, 17, 17, 15, 1, 2, 12],
]
LET7 = [
    [14, 17, 17, 31, 17, 17, 17], [30, 17, 17, 30, 17, 17, 30], [14, 17, 16, 16, 16, 17, 14],
    [28, 18, 17, 17, 17, 18, 28], [31, 16, 16, 30, 16, 16, 31], [31, 16, 16, 30, 16, 16, 16],
    [14, 17, 16, 23, 17, 17, 15], [17, 17, 17, 31, 17, 17, 17], [14, 4, 4, 4, 4, 4, 14],
    [7, 2, 2, 2, 2, 18, 12], [17, 18, 20, 24, 20, 18, 17], [16, 16, 16, 16, 16, 16, 31],
    [17, 27, 21, 21, 17, 17, 17], [17, 17, 25, 21, 19, 17, 17], [14, 17, 17, 17, 17, 17, 14],
    [30, 17, 17, 30, 16, 16, 16], [14, 17, 17, 17, 21, 18, 13], [30, 17, 17, 30, 20, 18, 17],
    [15, 16, 16, 14, 1, 1, 30], [31, 4, 4, 4, 4, 4, 4], [17, 17, 17, 17, 17, 17, 14],
    [17, 17, 17, 17, 17, 10, 4], [17, 17, 17, 21, 21, 21, 10], [17, 17, 10, 4, 10, 17, 17],
    [17, 17, 17, 10, 4, 4, 4], [31, 1, 2, 4, 8, 16, 31],
]
# Cells of med-q.png and sml-q.png: 0-9 digits, 10-35 A-Z, then these (keep in step with wf.html)
EXTRA = [
    (':', [0, 12, 12, 0, 12, 12, 0]),       # 36
    (' ', [0, 0, 0, 0, 0, 0, 0]),           # 37 blank
    ('-', [0, 0, 0, 14, 0, 0, 0]),          # 38
    ('deg', [12, 18, 12, 0, 0, 0, 0]),      # 39 degree sign
    ('%', [24, 25, 2, 4, 8, 19, 3]),        # 40
    ('/', [1, 1, 2, 4, 8, 16, 16]),         # 41
    ('>', [16, 8, 4, 2, 4, 8, 16]),         # 42 prompt
    ('.', [0, 0, 0, 0, 0, 12, 12]),         # 43
    ('up', [4, 14, 21, 4, 4, 4, 4]),        # 44 arrow up (sunrise)
    ('down', [4, 4, 4, 4, 21, 14, 4]),      # 45 arrow down (sunset)
    ('heart', [0, 10, 31, 31, 14, 4, 0]),   # 46
    ('walk', [4, 0, 14, 21, 4, 10, 17]),    # 47 walking figure (steps)
    ('block', [31, 31, 31, 31, 31, 31, 31]),  # 48 cursor
]
CHARS7 = DIG7 + LET7 + [rows for _, rows in EXTRA]

# 7 x 7 weather icons, 64 = leftmost column (same drawings as DotMatrix/mockup/make-digits.ps1)
WX = [
    [8, 34, 28, 93, 28, 34, 8],        # 0 clear
    [32, 112, 38, 15, 63, 127, 0],     # 1 few clouds
    [0, 0, 24, 62, 127, 127, 0],       # 2 scattered clouds
    [0, 6, 15, 48, 124, 126, 0],       # 3 broken clouds
    [24, 62, 127, 127, 0, 36, 0],      # 4 shower rain
    [24, 62, 127, 127, 0, 85, 85],     # 5 rain
    [24, 62, 127, 127, 12, 24, 8],     # 6 thunderstorm
    [8, 42, 28, 127, 28, 42, 8],       # 7 snow
    [0, 127, 0, 127, 0, 127, 0],       # 8 mist
    [0, 0, 0, 54, 0, 0, 0],            # 9 no data
]

# Blip, an original robot mascot: 20 x 24 blocks. Frame 0 arms down, frame 1 waving with its right arm.
BOT0 = [
    '.........##.........',
    '........####........',
    '.........##.........',
    '.........##.........',
    '...##############...',
    '...#............#...',
    '...#..##....##..#...',
    '...#..##....##..#...',
    '...#............#...',
    '...#...######...#...',
    '...#............#...',
    '...##############...',
    '........####........',
    '..################..',
    '..#..............#..',
    '.##..##########..##.',
    '.##..#........#..##.',
    '.##..#..#..#..#..##.',
    '.##..##########..##.',
    '..################..',
    '....##........##....',
    '....##........##....',
    '...###........###...',
    '...###........###...',
]


def wave(frame):
    rows = [list(r) for r in frame]
    for y in range(15, 19):           # take the right arm off the body edge
        rows[y][18] = '.'
    for y, x in ((14, 18), (13, 18), (12, 19), (11, 19), (10, 19), (9, 19)):   # raised right arm
        rows[y][x] = '#'
    for y, x in ((8, 18), (8, 19), (7, 18), (7, 19), (6, 19)):                  # open hand
        rows[y][x] = '#'
    rows[6][7], rows[6][12] = '.', '.'   # happy squint: the eyes lose one corner
    return [''.join(r) for r in rows]


BOT1 = wave(BOT0)


def from_values(vals, ncols):
    return [''.join('#' if (v >> (ncols - 1 - c)) & 1 else '.' for c in range(ncols)) for v in vals]


# ---------- rendering ----------
LEVELS = (0, 85, 170, 255)


def quantize(img):
    a = img.getchannel('A').point(lambda v: min(LEVELS, key=lambda l: abs(l - v)))
    out = Image.new('RGBA', img.size, (255, 255, 255, 0))
    out.putalpha(a)
    return out


def glyph(rows, px, glow, scan, cell_w, cell_h, dim=None):
    """One cell: blocks of px (or (width, height)) minus a 1 px gap, glow of `glow` px at opacity 85,
    optional scan lines. `dim` is an optional list of rectangles drawn at opacity 85."""
    pw, ph = px if isinstance(px, tuple) else (px, px)
    core = Image.new('L', (cell_w, cell_h), 0)
    d = ImageDraw.Draw(core)
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch == '#':
                x0, y0 = glow + x * pw, glow + y * ph
                d.rectangle([x0, y0, x0 + pw - 2, y0 + ph - 2], fill=255)
    if scan:
        pix = core.load()
        for yy in range(cell_h):
            if yy % 3 == 2:
                for xx in range(cell_w):
                    if pix[xx, yy] == 255:
                        pix[xx, yy] = 170
    alpha = core
    if glow:
        halo = core.point(lambda v: 255 if v else 0).filter(ImageFilter.MaxFilter(2 * glow + 1))
        halo = halo.point(lambda v: 85 if v else 0)
        a, h = core.load(), halo.load()
        out = Image.new('L', (cell_w, cell_h), 0)
        o = out.load()
        for yy in range(cell_h):
            for xx in range(cell_w):
                o[xx, yy] = max(a[xx, yy], h[xx, yy])
        alpha = out
    if dim:
        d2 = ImageDraw.Draw(alpha)
        for (x0, y0, x1, y1) in dim:
            d2.rectangle([x0, y0, x1, y1], fill=85)
    img = Image.new('RGBA', (cell_w, cell_h), (255, 255, 255, 0))
    img.putalpha(alpha)
    return img


def strip(cells, name):
    w, h = cells[0].size
    out = Image.new('RGBA', (w * len(cells), h), (255, 255, 255, 0))
    for i, c in enumerate(cells):
        out.paste(c, (i * w, 0))
    out = quantize(out)
    out.save(os.path.join(ROOT, name))
    print('%-10s %d cells of %d x %d' % (name, len(cells), w, h))


def main():
    # time digits (hours above minutes): tall 9 x 11 px blocks, 3 px glow -> 51 x 105
    strip([glyph(BIG[str(n)], (9, 11), 3, True, 51, 105) for n in range(10)], 'big-q.png')
    # medium font: 4 px blocks, 3 px glow -> 26 x 34
    strip([glyph(from_values(c, 5), 4, 3, False, 26, 34) for c in CHARS7], 'med-q.png')
    # small font: 3 px blocks, 2 px glow -> 19 x 25
    strip([glyph(from_values(c, 5), 3, 2, False, 19, 25) for c in CHARS7], 'sml-q.png')
    # weather icons: 4 px blocks, 3 px glow -> 34 x 34
    strip([glyph(from_values(c, 7), 4, 3, False, 34, 34) for c in WX], 'wx-q.png')
    # battery: 10 segments of 12 x 18 with 4 px gaps, 2 px glow on lit ones -> 160 x 22
    cells = []
    for lit in range(11):
        img = Image.new('L', (160, 22), 0)
        d = ImageDraw.Draw(img)
        for s in range(10):
            x0 = 2 + s * 16
            d.rectangle([x0, 2, x0 + 11, 19], fill=255 if s < lit else 85)
        halo = img.point(lambda v: 255 if v == 255 else 0).filter(ImageFilter.MaxFilter(5)).point(lambda v: 85 if v else 0)
        a, h = img.load(), halo.load()
        for yy in range(22):
            for xx in range(160):
                a[xx, yy] = max(a[xx, yy], h[xx, yy])
        c = Image.new('RGBA', (160, 22), (255, 255, 255, 0))
        c.putalpha(img)
        cells.append(c)
    strip(cells, 'bat-q.png')
    # step goal bar: 10 segments of 8 x 12 with 2 px gaps, 2 px glow -> 102 x 16
    cells = []
    for lit in range(11):
        img = Image.new('L', (102, 16), 0)
        d = ImageDraw.Draw(img)
        for s in range(10):
            x0 = 2 + s * 10
            d.rectangle([x0, 2, x0 + 7, 13], fill=255 if s < lit else 85)
        halo = img.point(lambda v: 255 if v == 255 else 0).filter(ImageFilter.MaxFilter(5)).point(lambda v: 85 if v else 0)
        a, h = img.load(), halo.load()
        for yy in range(16):
            for xx in range(102):
                a[xx, yy] = max(a[xx, yy], h[xx, yy])
        c = Image.new('RGBA', (102, 16), (255, 255, 255, 0))
        c.putalpha(img)
        cells.append(c)
    strip(cells, 'goal-q.png')
    # mascot: 6 px blocks, 3 px glow -> 126 x 150
    strip([glyph(BOT0, 6, 3, True, 126, 150), glyph(BOT1, 6, 3, True, 126, 150)], 'bot-q.png')


if __name__ == '__main__':
    main()

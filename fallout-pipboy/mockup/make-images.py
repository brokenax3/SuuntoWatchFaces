"""Renders the image strips for the Fallout Pip-Boy face (Suunto Race S, 466 x 466, display id q).

Look: an old green CRT. Smooth condensed type with a soft glow, scan lines (every third pixel row dimmer),
a dark screen that glows a little in the middle and fades at the edges, and the Vault Boy mascot, cut from
the supplied sprite strip (mockup/mascot-strip.jpeg).

Every image is white on a transparent background with only 4 opacity levels (0, 85, 170, 255), so it can be
stored as alpha2bit; soft parts (glow, background) are dithered. The watch tints each image by its colour.

Font (SIL Open Font License, copy and licence in fonts/): Oswald, SemiBold for the time, Medium and
Regular for the rest. Symbols (degree, arrows, heart, walking figure) are drawn here.

Run with Python 3 and Pillow:  python make-images.py
Writes into the folder above this one:
  big-q.png   time digits 0-9, cells 64 x 95
  med-q.png   medium font, cells 20 x 32, CHARS below
  sml-q.png   small font, cells 15 x 24, CHARS below
  wx-q.png    weather icons, cells 34 x 34: Suunto weather types 0-8, 9 = no data
  bat-q.png   body resources bar, 320 x 22: a full 160 px bar, then 160 px of nothing
  goal-q.png  step goal bar, cells 102 x 16: 0-10 lit segments
  bot-q.png   the Vault Boy mascot, cells 166 x 209: 0 full, 1 high, 2 normal, 3 low, 4 critical,
              5 dead, cut from mockup/mascot-strip.jpeg
  bg-q.png    the screen: 466 x 466, centre glow fading to the edges, with scan lines
"""
import math
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FONTS = os.path.join(HERE, 'fonts')
K = 4   # supersampling

# Cells of med-q.png and sml-q.png (keep in step with CH in wf.html):
# 0-9 digits, 10-35 A-Z, 36 ':', 37 blank, 38 '-', 39 degree, 40 '%', 41 '/', 42 '>', 43 '.',
# 44 arrow up, 45 arrow down, 46 heart, 47 walking figure, 48 block
CHARS = list('0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ') + [':', ' ', '-', 'deg', '%', '/', '>', '.',
                                                         'up', 'down', 'heart', 'walk', 'block']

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

# ---------- the CRT treatment ----------
BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


def finish(core, glow_radius=0, glow_strength=0.0, scan=True):
    """core: 'L' image (anti-aliased). Adds a soft glow and scan lines, then dithers to the 4 alpha2bit
    levels. Returns a white RGBA image."""
    w, h = core.size
    a = core.load()
    g = core.filter(ImageFilter.GaussianBlur(glow_radius)).load() if glow_radius else None
    out = Image.new('L', (w, h), 0)
    o = out.load()
    for y in range(h):
        f = 0.62 if (scan and y % 3 == 2) else 1.0
        for x in range(w):
            v = a[x, y] / 255.0
            if g:
                v = max(v, min(1.0, g[x, y] / 255.0 * glow_strength))
            v = v * f * 3.0                          # 0..3 levels
            lv = int(v)
            if v - lv > (BAYER[y % 4][x % 4] + 0.5) / 16.0:
                lv += 1
            o[x, y] = min(3, lv) * 85
    img = Image.new('RGBA', (w, h), (255, 255, 255, 0))
    img.putalpha(out)
    return img


def canvas(w, h):
    im = Image.new('L', (w * K, h * K), 0)
    return im, ImageDraw.Draw(im)


def down(im, w, h):
    return im.resize((w, h), Image.LANCZOS)


def save_strip(cells, name):
    w, h = cells[0].size
    out = Image.new('RGBA', (w * len(cells), h), (255, 255, 255, 0))
    for i, c in enumerate(cells):
        out.paste(c, (i * w, 0))
    out.save(os.path.join(ROOT, name))
    print('%-10s %d cells of %d x %d' % (name, len(cells), w, h))


# ---------- symbols, drawn in a square of side s (supersampled px) with top-left (x0, y0) ----------
def symbol(d, name, x0, y0, s, stroke):
    if name == 'deg':
        r = s * 0.17
        d.ellipse([x0 + s * 0.3 - r, y0, x0 + s * 0.3 + r, y0 + 2 * r], outline=255, width=stroke)
    elif name in ('up', 'down'):
        cx = x0 + s / 2
        top, bot = y0, y0 + s
        if name == 'up':
            d.line([cx, top + s * 0.3, cx, bot], fill=255, width=stroke)
            d.polygon([(cx, top), (cx - s * 0.32, top + s * 0.4), (cx + s * 0.32, top + s * 0.4)], fill=255)
        else:
            d.line([cx, top, cx, bot - s * 0.3], fill=255, width=stroke)
            d.polygon([(cx, bot), (cx - s * 0.32, bot - s * 0.4), (cx + s * 0.32, bot - s * 0.4)], fill=255)
    elif name == 'heart':
        r = s * 0.25
        cy = y0 + s * 0.3
        d.ellipse([x0 + s * 0.02, cy - r, x0 + s * 0.02 + 2 * r, cy + r], fill=255)
        d.ellipse([x0 + s * 0.98 - 2 * r, cy - r, x0 + s * 0.98, cy + r], fill=255)
        d.polygon([(x0 + s * 0.04, cy + r * 0.3), (x0 + s * 0.96, cy + r * 0.3), (x0 + s / 2, y0 + s)], fill=255)
    elif name == 'walk':
        u = s / 10.0
        d.ellipse([x0 + 4.2 * u, y0, x0 + 6.4 * u, y0 + 2.2 * u], fill=255)
        d.line([x0 + 5.2 * u, y0 + 2.4 * u, x0 + 4.4 * u, y0 + 6 * u], fill=255, width=stroke)
        d.line([x0 + 2.4 * u, y0 + 4.8 * u, x0 + 4.9 * u, y0 + 3.2 * u, x0 + 7.2 * u, y0 + 5 * u], fill=255, width=stroke)
        d.line([x0 + 4.4 * u, y0 + 6 * u, x0 + 2.6 * u, y0 + 10 * u], fill=255, width=stroke)
        d.line([x0 + 4.4 * u, y0 + 6 * u, x0 + 6.4 * u, y0 + 8 * u, x0 + 6.8 * u, y0 + 10 * u], fill=255, width=stroke)
    elif name == 'block':
        d.rectangle([x0 + s * 0.1, y0, x0 + s * 0.9, y0 + s], fill=255)


def text_strip(size, variation, cell_w, cell_h, baseline, name, glow, strength):
    """One cell per entry of CHARS, in Oswald. A glyph wider than the cell (less 2 px) is squeezed to fit.
    Symbols are drawn."""
    font = ImageFont.truetype(os.path.join(FONTS, 'Oswald-Variable.ttf'), size * K)
    font.set_variation_by_name(variation)
    bb = font.getbbox('H')
    cap = bb[3] - bb[1]
    maxw = (cell_w - 2) * K
    cells = []
    for ch in CHARS:
        im, d = canvas(cell_w, cell_h)
        if len(ch) == 1:
            if ch != ' ':
                wide = Image.new('L', (cell_w * K * 3, cell_h * K), 0)
                ImageDraw.Draw(wide).text((cell_w * K * 1.5, baseline * K), ch, font=font, fill=255, anchor='ms')
                box = wide.getbbox()
                g = wide.crop((box[0], 0, box[2], cell_h * K))
                if g.width > maxw:
                    g = g.resize((maxw, g.height), Image.LANCZOS)
                im.paste(g, ((cell_w * K - g.width) // 2, 0))
        else:
            symbol(d, ch, cell_w * K / 2 - cap / 2, baseline * K - cap, cap, max(K, int(size * K * 0.09)))
        cells.append(finish(down(im, cell_w, cell_h), glow, strength, False))
    save_strip(cells, name)


def big_digits():
    font = ImageFont.truetype(os.path.join(FONTS, 'Oswald-Variable.ttf'), 98 * K)
    font.set_variation_by_name('SemiBold')
    cells = []
    for n in range(10):
        im, d = canvas(64, 95)
        d.text((32 * K, 89 * K), str(n), font=font, fill=255, anchor='ms')
        cells.append(finish(down(im, 64, 95), 5, 1.0, True))
    save_strip(cells, 'big-q.png')


def weather():
    cells = []
    for icon in WX:
        im, d = canvas(34, 34)
        for row in range(7):
            for col in range(7):
                if (icon[row] >> (6 - col)) & 1:
                    x0, y0 = (3 + col * 4) * K, (3 + row * 4) * K
                    d.rounded_rectangle([x0, y0, x0 + 3 * K, y0 + 3 * K], radius=K, fill=255)
        cells.append(finish(down(im, 34, 34), 2, 0.7, False))
    save_strip(cells, 'wx-q.png')


def bar(name, w, h, seg_w, gap, pad):
    """11 cells: 0-10 lit segments with a glow; unlit segments as faint outlines."""
    cells = []
    for lit in range(11):
        im, d = canvas(w, h)
        for s in range(lit):
            x0 = pad + s * (seg_w + gap)
            d.rounded_rectangle([x0 * K, pad * K, (x0 + seg_w) * K - 1, (h - pad) * K - 1], radius=K, fill=255)
        cell = finish(down(im, w, h), 2, 0.7, False)
        a = cell.getchannel('A')
        al = a.load()
        for s in range(lit, 10):
            x0 = pad + s * (seg_w + gap)
            for x in range(x0, x0 + seg_w):
                for y in range(pad, h - pad):
                    if y in (pad, h - pad - 1) or x in (x0, x0 + seg_w - 1):
                        al[x, y] = max(al[x, y], 85)
        cell.putalpha(a)
        cells.append(cell)
    save_strip(cells, name)


def battery():
    """One continuous bar: the left 160 px are the full bar, the right 160 px are empty. wf.html slides it inside
    a 160 px window, so the lit part shows as long as the charge (left = -(160 - charge in px))."""
    im, d = canvas(320, 22)
    d.rectangle([2 * K, 5 * K, 157 * K, 17 * K - 1], fill=255)
    save_strip([finish(down(im, 320, 22), 2, 0.7, True)], 'bat-q.png')


# ---------- The mascot: Vault Boy, cut from mockup/mascot-strip.jpeg ----------
# The source is a strip of six illustrated panels (100 % FULL, 75 % HIGH, 50 % NORMAL, 25 % LOW,
# 10 % CRITICAL, 0 % DEAD) drawn on a very dark green screen. Each panel is cropped to just its figure,
# the dark screen is turned into transparency, and the six figures are scaled by one factor (so their
# relative sizes are kept) and centred, standing on a common baseline. The result is white on transparent
# like every other strip, so the watch tints it with the theme colour.
MASCOT_BOXES = [
    (70, 470, 450, 1108),     # 0 full: flexing
    (512, 490, 866, 1108),    # 1 high: thumbs up
    (982, 575, 1273, 1108),   # 2 normal: hands on hips
    (1425, 617, 1716, 1118),  # 3 low: slumped
    (1827, 610, 2159, 1118),  # 4 critical: bandaged
    (2235, 580, 2625, 1222),  # 5 dead: gravestone
]
MASCOT_W, MASCOT_H = 166, 209     # the cell, matching the #bot window in wf.html
MASCOT_TOP = 196                  # the tallest figure, in px
MASCOT_BASE = 6                   # px of space under the feet


def mascot_cells():
    """Cuts the six mascot figures out of mockup/mascot-strip.jpeg and returns one 166 x 209 white cell
    each, bottom-aligned on a common baseline."""
    src = Image.open(os.path.join(HERE, 'mascot-strip.jpeg')).convert('RGB')
    lo, hi = 45, 190              # the screen is far darker than the art, so this separates them cleanly
    lut = [max(0, min(255, int((v - lo) * 255.0 / (hi - lo)))) for v in range(256)]
    figs = [src.crop(b).convert('L').point(lut) for b in MASCOT_BOXES]
    scale = float(MASCOT_TOP) / max(f.height for f in figs)
    cells = []
    for f in figs:
        w = max(1, int(round(f.width * scale)))
        h = max(1, int(round(f.height * scale)))
        cell = Image.new('L', (MASCOT_W, MASCOT_H), 0)
        cell.paste(f.resize((w, h), Image.LANCZOS), ((MASCOT_W - w) // 2, MASCOT_H - MASCOT_BASE - h))
        cells.append(finish(cell, 0, 0.0, False))
    return cells


def background():
    S = 466
    im = Image.new('L', (S, S), 0)
    p = im.load()
    c = S / 2.0
    for y in range(S):
        for x in range(S):
            r = math.hypot(x - c + 0.5, y - c + 0.5) / c
            p[x, y] = int(max(0.0, 1.0 - r ** 2.4) * 0.6 * 255)   # at most opacity 170
    return finish(im, 0, 0, True)


def main():
    big_digits()
    text_strip(28, 'Medium', 20, 32, 27, 'med-q.png', 2, 0.75)
    text_strip(21, 'Regular', 15, 24, 20, 'sml-q.png', 2, 0.65)
    weather()
    battery()
    bar('goal-q.png', 102, 16, 8, 2, 2)
    save_strip(mascot_cells(), 'bot-q.png')
    save_strip([background()], 'bg-q.png')


if __name__ == '__main__':
    main()

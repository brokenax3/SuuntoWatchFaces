"""Renders the image strips for the Fallout Pip-Boy face (Suunto Race S, 466 x 466, display id q).

Look: an old green CRT. Monofonto terminal type with a thin glow (kept thin so edges stay sharp on the watch),
a dark screen that glows a little in the middle and fades at the edges, and the Vault Boy mascot, cut from
the supplied sprite strip (mockup/mascot-strip.jpeg).

Every image is white on a transparent background with only 4 opacity levels (0, 85, 170, 255), so it can be
stored as alpha2bit: levels are rounded, and only the screen glow spreads in-between levels over whole rows. The watch tints each image by its colour.

Font (Typodermic Desktop EULA, PDF next to it in fonts/): Monofonto, one weight for everything, as on a
Pip-Boy terminal. Symbols (degree, arrows, heart, walking figure) are drawn here.

Run with Python 3 and Pillow:  python make-images.py
Writes into the folder above this one:
  big-q.png   time digits 0-9, cells 69 x 103
  med-q.png   medium font, cells 22 x 35, CHARS below
  sml-q.png   small font, cells 16 x 26, CHARS below
  wx-q.png    weather icons, cells 37 x 37: Suunto weather types 0-8, 9 = no data
  bat-q.png   body resources bar, 220 x 24: a full 110 px bar, then 110 px of nothing
  goal-q.png  step goal bar, cells 82 x 16: 0-5 lit segments
  bot-q.png   the Vault Boy mascot, cells 200 x 252: 0 full, 1 high, 2 normal, 3 low, 4 critical,
              5 dead, cut from mockup/mascot-strip.jpeg
  sml-d-q.png sml-q.png one alpha level dimmer (24H/12H, today's low)
  bg-q.png    the screen: 466 x 466, centre glow fading to the edges in scan lines, with the fixed dim parts
              (lines, frames, ticks, TEMP/GOAL/RES, walking figure) baked in at the places in screen-layout.json
"""
import math
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FONTS = os.path.join(HERE, 'fonts')
FONT = os.path.join(FONTS, 'Monofonto-Regular.otf')
K = 4   # supersampling

# Cells of med-q.png and sml-q.png (keep in step with CH in wf.html):
# 0-9 digits, 10-35 A-Z, 36 ':', 37 blank, 38 '-', 39 degree, 40 '%', 41 '/', 42 '>', 43 '.',
# 44 arrow up, 45 arrow down, 46 heart, 47 walking figure, 48 block, 49 Vault-Tec
CHARS = list('0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ') + [':', ' ', '-', 'deg', '%', '/', '>', '.',
                                                         'up', 'down', 'heart', 'walk', 'block', 'vt']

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
ROW_ORDER = [0, 2, 1, 3]   # threshold order of the rows in each group of 4 (screen glow only)


def finish(core, glow_radius=0, glow_strength=0.0, scan=True, rows=False):
    """core: 'L' image (anti-aliased). Adds a soft glow and scan lines, then reduces to the 4 alpha2bit levels
    by rounding to the nearest level, so edges and glow are smooth bands rather than a dotted pattern.
    rows=True (the screen glow): in-between levels are spread over whole pixel rows instead, which reads as
    scan lines rather than grain. Returns a white RGBA image."""
    w, h = core.size
    a = core.load()
    g = core.filter(ImageFilter.GaussianBlur(glow_radius)).load() if glow_radius else None
    out = Image.new('L', (w, h), 0)
    o = out.load()
    for y in range(h):
        f = 0.62 if (scan and y % 3 == 2) else 1.0
        t = (ROW_ORDER[y % 4] + 0.5) / 4.0
        for x in range(w):
            v = a[x, y] / 255.0
            if g:
                v = max(v, min(1.0, g[x, y] / 255.0 * glow_strength))
            v = v * f * 3.0                          # 0..3 levels
            if rows:
                lv = int(v)
                if v - lv > t:
                    lv += 1
            else:
                lv = int(v + 0.5)
            o[x, y] = min(3, lv) * 85
    img = Image.new('RGBA', (w, h), (255, 255, 255, 0))
    img.putalpha(out)
    return img


def canvas(w, h):
    im = Image.new('L', (w * K, h * K), 0)
    return im, ImageDraw.Draw(im)


def down(im, w, h):
    return im.resize((w, h), Image.LANCZOS)


def save_strip(cells, name, folder=ROOT):
    w, h = cells[0].size
    out = Image.new('RGBA', (w * len(cells), h), (255, 255, 255, 0))
    for i, c in enumerate(cells):
        out.paste(c, (i * w, 0))
    out.save(os.path.join(folder, name))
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
        pts = []
        for i in range(64):
            t = 2 * math.pi * i / 64
            hx = 16 * math.sin(t) ** 3
            hy = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
            pts.append((x0 + s / 2 + hx / 34.0 * s, y0 + s * 0.42 - hy / 34.0 * s))
        d.polygon(pts, fill=255)
    elif name == 'walk':
        u = s / 10.0
        d.ellipse([x0 + 4.2 * u, y0, x0 + 6.4 * u, y0 + 2.2 * u], fill=255)
        d.line([x0 + 5.2 * u, y0 + 2.4 * u, x0 + 4.4 * u, y0 + 6 * u], fill=255, width=stroke)
        d.line([x0 + 2.4 * u, y0 + 4.8 * u, x0 + 4.9 * u, y0 + 3.2 * u, x0 + 7.2 * u, y0 + 5 * u], fill=255, width=stroke)
        d.line([x0 + 4.4 * u, y0 + 6 * u, x0 + 2.6 * u, y0 + 10 * u], fill=255, width=stroke)
        d.line([x0 + 4.4 * u, y0 + 6 * u, x0 + 6.4 * u, y0 + 8 * u, x0 + 6.8 * u, y0 + 10 * u], fill=255, width=stroke)
    elif name == 'block':
        d.rectangle([x0 + s * 0.1, y0, x0 + s * 0.9, y0 + s], fill=255)
    elif name == 'vt':
        # the Vault-Tec mark: a lightning bolt in a circle
        d.ellipse([x0 + s * 0.03, y0 + s * 0.03, x0 + s * 0.97, y0 + s * 0.97], outline=255, width=stroke)
        d.polygon([(x0 + s * 0.60, y0 + s * 0.10), (x0 + s * 0.30, y0 + s * 0.54), (x0 + s * 0.46, y0 + s * 0.54),
                   (x0 + s * 0.36, y0 + s * 0.92), (x0 + s * 0.72, y0 + s * 0.42), (x0 + s * 0.52, y0 + s * 0.42),
                   (x0 + s * 0.66, y0 + s * 0.10)], fill=255)


def text_strip(size, cell_w, cell_h, baseline, name, glow, strength):
    """One cell per entry of CHARS, in Monofonto. A glyph wider than the cell (less 2 px) is squeezed to fit.
    Symbols are drawn."""
    font = ImageFont.truetype(FONT, size * K)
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
    font = ImageFont.truetype(FONT, 106 * K)
    cells = []
    for n in range(10):
        im, d = canvas(69, 103)
        d.text((34.5 * K, 96 * K), str(n), font=font, fill=255, anchor='ms')
        cells.append(finish(down(im, 69, 103), 2, 0.55, False))
    save_strip(cells, 'big-q.png')


def weather():
    cells = []
    for icon in WX:
        im, d = canvas(37, 37)
        for row in range(7):
            for col in range(7):
                if (icon[row] >> (6 - col)) & 1:
                    x0, y0 = (3.2 + col * 4.3) * K, (3.2 + row * 4.3) * K
                    d.rounded_rectangle([x0, y0, x0 + 3.3 * K, y0 + 3.3 * K], radius=K, fill=255)
        cells.append(finish(down(im, 37, 37), 1, 0.5, False))
    save_strip(cells, 'wx-q.png')


def bar(name, w, h, seg_w, gap, pad, n=5):
    """n + 1 cells: 0-n lit segments with a glow; unlit segments as faint outlines."""
    cells = []
    for lit in range(n + 1):
        im, d = canvas(w, h)
        for s in range(lit):
            x0 = pad + s * (seg_w + gap)
            d.rounded_rectangle([x0 * K, pad * K, (x0 + seg_w) * K - 1, (h - pad) * K - 1], radius=K, fill=255)
        cell = finish(down(im, w, h), 2, 0.7, False)
        a = cell.getchannel('A')
        al = a.load()
        for s in range(lit, n):
            x0 = pad + s * (seg_w + gap)
            for x in range(x0, x0 + seg_w):
                for y in range(pad, h - pad):
                    if y in (pad, h - pad - 1) or x in (x0, x0 + seg_w - 1):
                        al[x, y] = max(al[x, y], 85)
        cell.putalpha(a)
        cells.append(cell)
    save_strip(cells, name)


def battery():
    """One continuous bar: the left 110 px are the full bar, the right 110 px are empty. wf.html slides it inside
    a 110 px window, so the lit part shows as long as the value (left = -(110 - value in px))."""
    im, d = canvas(220, 24)
    d.rectangle([2 * K, 5 * K, 107 * K, 19 * K - 1], fill=255)
    save_strip([finish(down(im, 220, 24), 2, 0.7, True)], 'bat-q.png')


# ---------- The mascot: Vault Boy, cut from mockup/mascot-strip.jpeg ----------
# The source is a strip of six illustrated panels (100 % FULL, 75 % HIGH, 50 % NORMAL, 25 % LOW,
# 10 % CRITICAL, 0 % DEAD) drawn on a black screen. Each panel is cropped to just its figure, the black
# screen is turned into transparency, and the six figures are scaled by one factor (so their relative sizes
# are kept) and centred, standing on a common baseline. Like every other strip it is white on transparent,
# so the watch tints it with the accent colour; the art's own shading (dark suit, bright trim) comes out
# as different opacity levels.
MASCOT_BOXES = [
    (70, 470, 450, 1108),     # 0 full: flexing
    (512, 490, 866, 1108),    # 1 high: thumbs up
    (982, 575, 1273, 1108),   # 2 normal: hands on hips
    (1425, 617, 1716, 1118),  # 3 low: slumped
    (1827, 610, 2159, 1118),  # 4 critical: bandaged
    (2235, 580, 2625, 1222),  # 5 dead: gravestone
]
MASCOT_W, MASCOT_H = 200, 252     # the cell, matching the #bot window in wf.html
MASCOT_TOP = 240                  # the tallest figure, in px
MASCOT_BASE = 6                   # px of space under the feet
QUIET_R = 135    # px: within this circle of the screen centre the screen draws only every 8th scan line, so the
                 # lines don't show through the mascot's shaded parts. Circular, to match the round glow


def mascot_cells():
    """Cuts the six mascot figures out of mockup/mascot-strip.jpeg and returns one 200 x 252 white cell
    each (4 alpha levels), bottom-aligned on a common baseline."""
    src = Image.open(os.path.join(HERE, 'mascot-strip.jpeg')).convert('RGB')
    lo, hi = 30, 205              # the black screen is far darker than the art, so this separates them cleanly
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
    """The screen in one image, all in the theme colour: a glow fading to the edges, drawn as faint scan
    lines (every 4th pixel row at most, opacity 1/3), with the fixed dim parts baked in
    one alpha level down from the bright text: the lines, frames, scale ticks, TEMP/GOAL/RES and the walking figure.
    Their places come from screen-layout.json, which wf.html's generator writes."""
    import json
    S = 466
    c = S / 2.0
    # Scan lines on every 4th row only, at opacity 1/3: in the middle all of them, further out every other one
    # (every 8th row), and none near the edge, so the glow still fades. Inside QUIET_R (a circle round the middle,
    # where the mascot sits) the middle rows are dropped, so only every 8th row shows through its shaded parts.
    lv = Image.new('L', (S, S), 0)
    q = lv.load()
    quiet2 = QUIET_R * QUIET_R
    for y in range(S):
        if y % 4:
            continue
        need = 0.06 if y % 8 == 0 else 0.3          # how much glow the row needs to be lit here
        mid = y % 8 != 0                           # this is one of the extra middle rows
        dy = y - c + 0.5
        for x in range(S):
            dx = x - c + 0.5
            if mid and dx * dx + dy * dy < quiet2:
                continue
            r = math.hypot(dx, dy) / c
            if max(0.0, 1.0 - r ** 2.4) * 0.6 > need:
                q[x, y] = 1
    lay = json.load(open(os.path.join(HERE, 'screen-layout.json')))
    for x, y, w, h in lay['clear']:                     # dark box behind the sun times
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                q[xx, yy] = 0
    for x, y, w, h, level in lay['lines']:
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                q[xx, yy] = max(q[xx, yy], level)
    strips = {'sml': (Image.open(os.path.join(ROOT, 'sml-q.png')), 16), 'med': (Image.open(os.path.join(ROOT, 'med-q.png')), 22)}
    for t in lay['text']:
        strip, cw = strips[t['strip']]
        n = CHARS.index(t['ch'])
        cell = strip.crop((n * cw, 0, (n + 1) * cw, strip.height)).getchannel('A').load()
        for yy in range(strip.height):
            for xx in range(cw):
                v = max(0, cell[xx, yy] // 85 - 1)      # one level dimmer
                X, Y = t['x'] + xx, t['y'] + yy
                if 0 <= X < S and 0 <= Y < S:
                    q[X, Y] = max(q[X, Y], v)
    out = Image.new('RGBA', (S, S), (255, 255, 255, 0))
    out.putalpha(lv.point(lambda v: v * 85))
    return out


def dim_copy(src, dst):
    """The same strip one alpha level down (glow gone, edges and cores dimmer), for dim text that changes."""
    im = Image.open(os.path.join(ROOT, src)).convert('RGBA')
    im.putalpha(im.getchannel('A').point(lambda a: max(0, a // 85 - 1) * 85))
    im.save(os.path.join(ROOT, dst))
    print('%-10s dim copy of %s' % (dst, src))


def main():
    big_digits()
    text_strip(30, 22, 35, 29, 'med-q.png', 1, 0.5)
    text_strip(23, 16, 26, 22, 'sml-q.png', 1, 0.45)
    weather()
    battery()
    bar('goal-q.png', 82, 16, 14, 2, 2)
    save_strip(mascot_cells(), 'bot-q.png')
    dim_copy('sml-q.png', 'sml-d-q.png')
    save_strip([background()], 'bg-q.png')


if __name__ == '__main__':
    main()

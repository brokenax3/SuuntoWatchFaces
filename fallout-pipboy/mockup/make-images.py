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
  bat-q.png   body resources bar, 11 cells of 110 x 24: 0-10 of 10 segments lit
  arc-q.png   the step arc's 20 bright pieces, cells 24 x 24 (their places are in screen-layout.json)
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
# 44 arrow up, 45 arrow down, 46 heart, 47 walking figure, 48 block, 49 triangle up, 50 triangle down
CHARS = list('0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ') + [':', ' ', '-', 'deg', '%', '/', '>', '.',
                                                         'up', 'down', 'heart', 'walk', 'block', 'tri_up', 'tri_down']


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
        # a walker mid-stride, drawn with round-ended strokes: head, leaning body, swinging arms, long legs
        u = s / 10.0
        st = int(stroke * 1.15)
        def seg(*pts):
            pts = [(x0 + a * u, y0 + b * u) for a, b in pts]
            d.line(pts, fill=255, width=st, joint='curve')
            for px, py in (pts[0], pts[-1]):
                d.ellipse([px - st / 2, py - st / 2, px + st / 2, py + st / 2], fill=255)
        d.ellipse([x0 + 4.6 * u, y0 - 0.2 * u, x0 + 6.8 * u, y0 + 2.0 * u], fill=255)    # head
        seg((5.4, 2.9), (4.8, 6.0))                     # body
        seg((5.3, 3.6), (3.4, 5.0), (2.6, 6.4))         # back arm
        seg((5.3, 3.6), (6.6, 5.0), (7.8, 5.4))         # front arm
        seg((4.8, 6.0), (3.6, 8.0), (2.4, 9.8))         # back leg
        seg((4.8, 6.0), (6.0, 7.8), (6.4, 9.8))         # front leg
    elif name == 'block':
        d.rectangle([x0 + s * 0.1, y0, x0 + s * 0.9, y0 + s], fill=255)
    elif name in ('tri_up', 'tri_down'):
        cx, h = x0 + s / 2, s * 0.55
        top = y0 + (s - h) / 2
        if name == 'tri_up':
            d.polygon([(cx, top), (cx - s * 0.36, top + h), (cx + s * 0.36, top + h)], fill=255)
        else:
            d.polygon([(cx, top + h), (cx - s * 0.36, top), (cx + s * 0.36, top)], fill=255)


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


def cloud(d, cx, cy, w):
    """A filled cloud w wide (supersampled px), its flat base on y = cy."""
    r1, r2, r3 = w * 0.2, w * 0.27, w * 0.17
    d.ellipse([cx - w * 0.5, cy - 2 * r1, cx - w * 0.5 + 2 * r1, cy], fill=255)
    d.ellipse([cx - w * 0.28, cy - 2 * r2 - w * 0.12, cx - w * 0.28 + 2 * r2, cy - w * 0.12], fill=255)
    d.ellipse([cx + w * 0.5 - 2 * r3 - w * 0.02, cy - 2 * r3 - w * 0.06, cx + w * 0.5 - w * 0.02, cy - w * 0.06], fill=255)
    d.rounded_rectangle([cx - w * 0.5 + r1 * 0.4, cy - r1 * 1.3, cx + w * 0.5 - w * 0.03, cy], radius=r1 * 0.9, fill=255)


def sun(d, cx, cy, r, rays=True):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
    if rays:
        for i in range(8):
            a = math.pi * i / 4
            d.line([cx + math.cos(a) * r * 1.45, cy + math.sin(a) * r * 1.45,
                    cx + math.cos(a) * r * 2.0, cy + math.sin(a) * r * 2.0], fill=255, width=int(1.8 * K))


def weather():
    """Filled weather icons in 70 x 70 cells (as tall as the two temperature rows): 0 clear, 1 few clouds,
    2 scattered clouds, 3 broken clouds,
    4 shower rain, 5 rain, 6 thunderstorm, 7 snow, 8 mist, 9 no data. Where one shape sits in front of another,
    a thin dark gap is cut round the front one."""
    from PIL import ImageChops
    cell = 70                                   # as tall as the two temperature rows together
    k = K * cell / 37.0

    def layer(fn):
        im, d = canvas(cell, cell)
        fn(d)
        return im

    def front(back, fore, gap=2):
        size = int(2 * gap * k + 1)
        size += 1 - size % 2                         # MaxFilter needs an odd size
        halo = fore.filter(ImageFilter.MaxFilter(size))
        return ImageChops.lighter(ImageChops.subtract(back, halo), fore)

    cells = []
    for t in range(10):
        if t == 0:
            im = layer(lambda d: sun(d, 18.5 * k, 18.5 * k, 7 * k))
        elif t in (1, 4):
            cy = 29 if t == 1 else 24
            im = front(layer(lambda d: sun(d, 24 * k, 12 * k, 5.2 * k)), layer(lambda d: cloud(d, 16 * k, cy * k, 26 * k)))
        elif t == 3:
            im = front(layer(lambda d: cloud(d, 23 * k, 18 * k, 20 * k)), layer(lambda d: cloud(d, 16 * k, 29 * k, 27 * k)))
        elif t in (2, 5, 6, 7):
            im = layer(lambda d: cloud(d, 17.5 * k, (28 if t == 2 else 22) * k, 28 * k))
        elif t == 8:
            def mist(d):
                for i, (a0, b0) in enumerate(((8, 29), (4, 33), (8, 29))):
                    y = (11 + 7 * i) * k
                    d.rounded_rectangle([a0 * k, y, b0 * k, y + 3 * k], radius=1.5 * k, fill=255)
            im = layer(mist)
        else:
            im = layer(lambda d: d.rounded_rectangle([11 * k, 17 * k, 26 * k, 20 * k], radius=1.5 * k, fill=255))
        if t in (4, 5):                           # rain: slanted drops under the cloud
            xs = (10, 17, 24) if t == 5 else (11, 18)
            im = ImageChops.lighter(im, layer(lambda d: [d.line([(x + 2) * k, 26 * k, x * k, 33 * k], fill=255, width=int(2.2 * k)) for x in xs]))
        if t == 6:                                # lightning bolt over the cloud's lower edge
            bolt = layer(lambda d: d.polygon([(19 * k, 15 * k), (24 * k, 15 * k), (20.5 * k, 23 * k), (24.5 * k, 23 * k),
                                              (14 * k, 35 * k), (17 * k, 25 * k), (13.5 * k, 25 * k)], fill=255))
            im = front(im, bolt, 1)
        if t == 7:                                # snow: dots under the cloud
            im = ImageChops.lighter(im, layer(lambda d: [d.ellipse([x * k - 1.6 * k, y * k - 1.6 * k, x * k + 1.6 * k, y * k + 1.6 * k], fill=255)
                                                          for x, y in ((10, 27), (18, 30), (26, 27), (14, 34), (22, 34))]))
        cells.append(finish(down(im, cell, cell), 1, 0.5, False))
    save_strip(cells, 'wx-q.png')


def battery():
    """Body resources: 10 segments in a 110 x 24 window, 11 cells (0-10 lit). Unlit segments stay as dim blocks."""
    n, seg, gap, pad = 10, 9, 2, 2
    cells = []
    for lit in range(n + 1):
        im, d = canvas(110, 24)
        for i in range(lit):
            x0 = pad + i * (seg + gap)
            d.rectangle([x0 * K, 5 * K, (x0 + seg) * K - 1, 19 * K - 1], fill=255)
        cell = finish(down(im, 110, 24), 1, 0.5, False)
        a = cell.getchannel('A')
        al = a.load()
        for i in range(lit, n):
            x0 = pad + i * (seg + gap)
            for x in range(x0, x0 + seg):
                for y in range(5, 19):
                    al[x, y] = max(al[x, y], 85)
        cell.putalpha(a)
        cells.append(cell)
    save_strip(cells, 'bat-q.png')


def arc_strip():
    """The step arc's bright pieces, one 24 x 24 cell each, drawn where screen-layout.json puts their windows."""
    import json
    arc = json.load(open(os.path.join(HERE, 'screen-layout.json')))['arc']
    cs, n = arc['cell'], arc['n']
    cells = []
    for i, (wx, wy) in enumerate(arc['wins']):
        im, d = canvas(cs, cs)
        a0 = arc['a0'] + (arc['a1'] - arc['a0']) * i / float(n)
        a1 = arc['a0'] + (arc['a1'] - arc['a0']) * (i + 1) / float(n)
        lo, hi = min(a0, a1) - 0.4, max(a0, a1) + 0.4       # a little overlap, so the pieces join without seams
        pts, steps = [], 12
        for rr, rng in ((arc['r'] + arc['w'] / 2.0, range(steps + 1)), (arc['r'] - arc['w'] / 2.0, range(steps, -1, -1))):
            for j in rng:
                a = math.radians(lo + (hi - lo) * j / steps)
                pts.append(((arc['cx'] + rr * math.cos(a) - wx) * K, (arc['cy'] - rr * math.sin(a) - wy) * K))
        d.polygon(pts, fill=255)
        cells.append(finish(down(im, cs, cs), 0, 0, False))
    save_strip(cells, 'arc-q.png')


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
MASCOT_X, MASCOT_Y = 133, 114   # the #bot window on the screen; the scan lines are cleared inside its poses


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
    lines (every 8th pixel row at most, opacity 1/3), with the fixed dim parts baked in
    one alpha level down from the bright text: the lines, frames, scale ticks, TEMP/NOTIF/RES and the walking figure.
    Their places come from screen-layout.json, which wf.html's generator writes."""
    import json
    S = 466
    c = S / 2.0
    # Scan lines on every 8th row only, at opacity 1/3: in the middle all of them, further out every other one
    # (every 16th row), and none near the edge, so the glow still fades. They are then cleared behind the
    # mascot, so the lines stay in the background and don't show through its shaded parts.
    lv = Image.new('L', (S, S), 0)
    q = lv.load()
    for y in range(S):
        if (y - 1) % 8:
            continue
        need = 0.06 if (y - 1) % 16 == 0 else 0.3   # how much glow the row needs to be lit here
        for x in range(S):
            r = math.hypot(x - c + 0.5, y - c + 0.5) / c
            if max(0.0, 1.0 - r ** 2.4) * 0.6 > need:
                q[x, y] = 1
    from PIL import ImageChops
    bot = Image.open(os.path.join(ROOT, 'bot-q.png')).convert('RGBA')
    union = Image.new('L', (MASCOT_W, MASCOT_H), 0)
    for i in range(6):                              # every pose, so the cleared area covers them all
        union = ImageChops.lighter(union, bot.crop((i * MASCOT_W, 0, (i + 1) * MASCOT_W, MASCOT_H)).getchannel('A'))
    union = union.filter(ImageFilter.MaxFilter(9))  # a little wider than the ink
    u = union.load()
    for yy in range(MASCOT_H):
        for xx in range(MASCOT_W):
            if u[xx, yy]:
                X, Y = MASCOT_X + xx, MASCOT_Y + yy
                if 0 <= X < S and 0 <= Y < S:
                    q[X, Y] = 0
    lay = json.load(open(os.path.join(HERE, 'screen-layout.json')))
    for x, y, w, h in lay['clear']:                     # dark box behind the sun times
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                q[xx, yy] = 0
    arc = lay['arc']                                    # the step arc, dim, with a tick at each end
    for y in range(S):
        for x in range(S):
            dx, dy = x + 0.5 - arc['cx'], arc['cy'] - (y + 0.5)
            rr = math.hypot(dx, dy)
            a = math.degrees(math.atan2(dy, dx))
            if abs(rr - arc['r']) <= arc['w'] / 2.0 and min(arc['a0'], arc['a1']) <= a <= max(arc['a0'], arc['a1']):
                q[x, y] = max(q[x, y], 1)
    for a in (arc['a0'], arc['a1']):
        t = math.radians(a)
        for j in range(int(arc['r'] - 12) * 4, int(arc['r'] + arc['w'] / 2.0) * 4):
            rr = j / 4.0
            for o in (-0.6, 0.0, 0.6):
                x = arc['cx'] + rr * math.cos(t) + o * math.sin(t)
                y = arc['cy'] - rr * math.sin(t) + o * math.cos(t)
                q[int(x), int(y)] = max(q[int(x), int(y)], 2)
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


def vault_tec():
    """The Vault-Tec emblem only (the winged circle, not the wordmark), cut from mockup/vault-tec-logo.png,
    as one white 108 x 36 cell for the header row."""
    src = Image.open(os.path.join(HERE, 'vault-tec-logo.png')).convert('L')
    crop = src.crop((30, 263, 570, 443))              # the emblem band, under the wordmark
    w, h = 108, 36
    ink = Image.eval(crop, lambda v: 255 - v)         # black ink on white -> white ink on black
    core = down(ink.resize((w * K, h * K), Image.LANCZOS), w, h)
    save_strip([finish(core, 0, 0, False)], 'vt-q.png')


def main():
    big_digits()
    text_strip(30, 22, 35, 29, 'med-q.png', 1, 0.5)
    text_strip(23, 16, 26, 22, 'sml-q.png', 1, 0.45)
    weather()
    battery()
    arc_strip()
    vault_tec()
    save_strip(mascot_cells(), 'bot-q.png')
    dim_copy('sml-q.png', 'sml-d-q.png')
    save_strip([background()], 'bg-q.png')


if __name__ == '__main__':
    main()

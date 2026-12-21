"""Renders the image strips for the Phosphor face (Suunto Race S, 466 x 466, display id q).

Look: an old green CRT. Smooth condensed type with a thin glow (kept thin so edges stay sharp on the watch),
a dark screen that glows a little in the middle and fades at the edges, and Blip, a 1950s-style tin-toy
robot drawn solid with dark details.

Every image is white on a transparent background with only 4 opacity levels (0, 85, 170, 255), so it can be
stored as alpha2bit: levels are rounded, and only the screen glow spreads in-between levels over whole rows. The watch tints each image by its colour.

Font (SIL Open Font License, copy and licence in fonts/): Oswald, SemiBold for the time, Medium and
Regular for the rest. Symbols (degree, arrows, heart, walking figure) are drawn here.

Run with Python 3 and Pillow:  python make-images.py
Writes into the folder above this one:
  big-q.png   time digits 0-9, cells 69 x 103
  med-q.png   medium font, cells 22 x 35, CHARS below
  sml-q.png   small font, cells 16 x 26, CHARS below
  wx-q.png    weather icons, cells 37 x 37: Suunto weather types 0-8, 9 = no data
  bat-q.png   body resources bar, 11 cells of 110 x 24: 0-10 of 10 segments lit
  arc-q.png   the step arc's 20 bright pieces, cells 24 x 24 (their places are in screen-layout.json)
  blip-q.png  Blip the robot, cells 200 x 252, written to mockup/ (never over ../bot-q.png, which may hold your own
              mascot; copy it there to use Blip): 0 idle, 1 waving, 2 jumping for joy, 3 walking, 4 asleep,
              5 tired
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
    font = ImageFont.truetype(os.path.join(FONTS, 'Oswald-Variable.ttf'), 106 * K)
    font.set_variation_by_name('SemiBold')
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
    """Filled weather icons in 37 x 37 cells: 0 clear, 1 few clouds, 2 scattered clouds, 3 broken clouds,
    4 shower rain, 5 rain, 6 thunderstorm, 7 snow, 8 mist, 9 no data. Where one shape sits in front of another,
    a thin dark gap is cut round the front one."""
    from PIL import ImageChops
    k = K

    def layer(fn):
        im, d = canvas(37, 37)
        fn(d)
        return im

    def front(back, fore, gap=2):
        halo = fore.filter(ImageFilter.MaxFilter(2 * gap * k + 1))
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
        cells.append(finish(down(im, 37, 37), 1, 0.5, False))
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


# ---------- Blip: a 1950s tin-toy robot, our own design, drawn solid with dark details ----------
# Six poses in one strip (cells 200 x 252): 0 idle (hand on hip), 1 waving, 2 jumping for joy,
# 3 walking, 4 asleep, 5 tired. Each is built from the same parts: a head (tilted per pose), a body, arms and legs
# given as point lists, and extras (motion lines, sparkles, Zzz).
BW, BH = 156, 196      # drawing units
OUT_W, OUT_H = 200, 252   # the cells, drawn about 28 % larger than the units
ON, OFF = 255, 0

POSES = {
    # dy: lift for a jump; tilt: head tilt (degrees, + = to the left); eyes: open / happy / shut;
    # mouth: grin / open / flat; arms and legs: points from the shoulder / hip (cell units)
    0: dict(dy=0, tilt=0, eyes='open', mouth='grin',
            left=[(42, 94), (26, 116), (26, 128)], lhand=(26, 134),
            right=[(114, 94), (134, 110), (118, 126)], rhand=None,
            legs=[[(64, 141), (62, 172)], [(92, 141), (94, 172)]], extras=[]),
    1: dict(dy=0, tilt=-6, eyes='happy', mouth='open',
            left=[(42, 94), (26, 116), (26, 128)], lhand=(26, 134),
            right=[(114, 94), (134, 76), (138, 54)], rhand=(139, 46),
            legs=[[(64, 141), (62, 172)], [(92, 141), (94, 172)]], extras=['wave']),
    2: dict(dy=-6, tilt=0, eyes='happy', mouth='open',
            left=[(42, 94), (22, 74), (16, 52)], lhand=(15, 44),
            right=[(114, 94), (134, 74), (140, 52)], rhand=(141, 44),
            legs=[[(64, 141), (52, 158), (58, 170)], [(92, 141), (104, 158), (98, 170)]], extras=['sparkle', 'shadow']),
    3: dict(dy=0, tilt=5, eyes='open', mouth='grin',
            left=[(42, 94), (30, 112), (40, 128)], lhand=(42, 134),
            right=[(114, 94), (128, 112), (120, 128)], rhand=(118, 134),
            legs=[[(66, 141), (50, 158), (42, 172)], [(90, 141), (100, 156), (112, 170)]], extras=['speed']),
    4: dict(dy=0, tilt=14, eyes='shut', mouth='flat',
            left=[(42, 94), (32, 118), (34, 130)], lhand=(34, 136),
            right=[(114, 94), (124, 118), (122, 130)], rhand=(122, 136),
            legs=[[(64, 141), (62, 172)], [(92, 141), (94, 172)]], extras=['zzz']),
    5: dict(dy=4, tilt=-9, eyes='tired', mouth='wobbly',
            left=[(42, 94), (34, 120), (36, 134)], lhand=(36, 140),
            right=[(114, 94), (122, 120), (120, 134)], rhand=(120, 140),
            legs=[[(64, 141), (60, 168)], [(92, 141), (96, 168)]], extras=['sweat', 'droop']),
}


def head(pose):
    """The head on its own canvas (100 x 100 units, neck at the bottom centre), as (values, mask)."""
    k = K
    v = Image.new('L', (100 * k, 100 * k), 0)
    m = Image.new('L', (100 * k, 100 * k), 0)
    dv, dm = ImageDraw.Draw(v), ImageDraw.Draw(m)

    def both(fn, box, **kw):
        getattr(dv, fn)([c * k for c in box], fill=ON, **kw)
        getattr(dm, fn)([c * k for c in box], fill=255, **kw)

    # antenna (droops when asleep) with a ball, ear bolts, head
    if pose['eyes'] in ('shut', 'tired'):
        both('line', (50, 34, 50, 22), width=3 * k)
        both('line', (50, 22, 60, 16), width=3 * k)
        both('ellipse', (56, 10, 68, 22))
    else:
        both('line', (50, 34, 50, 14), width=3 * k)
        both('ellipse', (44, 4, 56, 16))
        dv.ellipse([47 * k, 7 * k, 51 * k, 11 * k], fill=OFF)
    for cx in (14, 86):
        both('ellipse', (cx - 7, 52, cx + 7, 66))
    both('rounded_rectangle', (18, 32, 82, 86), radius=15 * k)
    dv.line([25 * k, 39 * k, 38 * k, 36 * k], fill=OFF, width=2 * k)       # shine
    for cx in (37, 63):
        if pose['eyes'] == 'open':
            dv.ellipse([(cx - 10) * k, 42 * k, (cx + 10) * k, 62 * k], fill=OFF)
            dv.ellipse([(cx - 2) * k, 48 * k, (cx + 7) * k, 57 * k], fill=ON)
        elif pose['eyes'] == 'tired':
            dv.ellipse([(cx - 10) * k, 42 * k, (cx + 10) * k, 62 * k], fill=OFF)
            dv.ellipse([(cx - 3) * k, 51 * k, (cx + 5) * k, 59 * k], fill=ON)           # pupils low
            dv.rectangle([(cx - 11) * k, 41 * k, (cx + 11) * k, 51 * k], fill=ON)       # heavy lids
            dv.line([(cx - 10) * k, 51 * k, (cx + 10) * k, 51 * k], fill=OFF, width=2 * k)
        elif pose['eyes'] == 'happy':
            dv.arc([(cx - 10) * k, 45 * k, (cx + 10) * k, 67 * k], 200, 340, fill=OFF, width=3 * k)
        else:
            dv.arc([(cx - 9) * k, 44 * k, (cx + 9) * k, 60 * k], 20, 160, fill=OFF, width=4 * k)
    if pose['mouth'] == 'grin':
        dv.rounded_rectangle([28 * k, 68 * k, 72 * k, 79 * k], radius=4 * k, fill=OFF)
        for x in (37, 46, 55, 64):
            dv.line([x * k, 69 * k, x * k, 78 * k], fill=ON, width=2 * k)
    elif pose['mouth'] == 'open':
        dv.chord([28 * k, 58 * k, 72 * k, 82 * k], 0, 180, fill=OFF)
        for x in (38, 46, 54, 62):
            dv.line([x * k, 70 * k, x * k, 75 * k], fill=ON, width=k)
    elif pose['mouth'] == 'wobbly':
        dv.line([36 * k, 75 * k, 43 * k, 72 * k, 50 * k, 75 * k, 57 * k, 72 * k, 64 * k, 75 * k], fill=OFF, width=3 * k)
    else:
        dv.line([40 * k, 74 * k, 60 * k, 74 * k], fill=OFF, width=3 * k)
    if pose['tilt']:
        c = (50 * k, 86 * k)
        v = v.rotate(pose['tilt'], resample=Image.BICUBIC, center=c)
        m = m.rotate(pose['tilt'], resample=Image.BICUBIC, center=c)
    return v, m


def robot(n):
    pose = POSES[n]
    k = K
    im = Image.new('L', (BW * k, BH * k), 0)
    d = ImageDraw.Draw(im)
    dy = pose['dy'] + 6          # everything sits 6 px lower so the antenna clears the top

    def P(*pts):
        out = []
        for i, c in enumerate(pts):
            out.append((c + (dy if i % 2 else 0)) * k)
        return out

    # legs and boots first, so the body covers the hips
    for leg in pose['legs']:
        pts = [c for xy in leg for c in xy]
        d.line(P(*pts), fill=ON, width=13 * k, joint='curve')
        fx, fy = leg[-1]
        d.rounded_rectangle(P(fx - 15, fy, fx + 15, fy + 13), radius=5 * k, fill=ON)
        d.line(P(fx - 15, fy + 1, fx + 15, fy + 1), fill=OFF, width=k)
    # body with a chest panel, two dials and a grille cut in
    d.rounded_rectangle(P(38, 86, 118, 146), radius=16 * k, fill=ON)
    d.rounded_rectangle(P(50, 95, 106, 120), radius=5 * k, outline=OFF, width=2 * k)
    for cx, ang in ((64, 220), (92, 320)):
        d.ellipse(P(cx - 8, 99, cx + 8, 115), fill=OFF)
        a = math.radians(ang)
        d.line(P(cx, 107, cx + 7 * math.cos(a), 107 + 7 * math.sin(a)), fill=ON, width=2 * k)
    for y in (127, 132, 137):
        d.line(P(54, y, 102, y), fill=OFF, width=2 * k)
    # neck
    d.rectangle(P(70, 78, 86, 88), fill=ON)
    # arms with round claw hands
    for side in ('left', 'right'):
        pts = [c for xy in pose[side] for c in xy]
        d.line(P(*pts), fill=ON, width=9 * k, joint='curve')
        hand = pose['lhand' if side == 'left' else 'rhand']
        if hand:
            hx, hy = hand
            d.ellipse(P(hx - 10, hy - 10, hx + 10, hy + 10), fill=ON)
            d.pieslice(P(hx - 6, hy - 2, hx + 6, hy + 12), 240, 300, fill=OFF)
    # head, tilted, pasted with its own mask so its dark details stay dark
    hv, hm = head(pose)
    im.paste(hv, (28 * k, (-8 + dy) * k), hm)
    # extras
    for e in pose['extras']:
        if e == 'wave':
            for ang in (-170, -130, -90, -50):
                a = math.radians(ang)
                d.line(P(139 + 16 * math.cos(a), 46 + 16 * math.sin(a), 139 + 23 * math.cos(a), 46 + 23 * math.sin(a)),
                       fill=ON, width=2 * k)
        elif e == 'sparkle':
            for sx, sy, r in ((8, 26, 6), (148, 24, 6), (6, 96, 4), (150, 98, 4)):
                d.line([(sx - r) * k, sy * k, (sx + r) * k, sy * k], fill=ON, width=2 * k)
                d.line([sx * k, (sy - r) * k, sx * k, (sy + r) * k], fill=ON, width=2 * k)
        elif e == 'shadow':
            d.ellipse([46 * k, 189 * k, 110 * k, 195 * k], outline=ON, width=2 * k)
        elif e == 'speed':
            for y, x0 in ((100, 16), (114, 12), (128, 18)):
                d.line([x0 * k, y * k, (x0 + 18) * k, y * k], fill=ON, width=2 * k)
        elif e == 'sweat':
            d.polygon(P(26, 44, 21, 56, 31, 56), fill=ON)
            d.ellipse(P(21, 51, 31, 61), fill=ON)
        elif e == 'zzz':
            f = ImageFont.truetype(os.path.join(FONTS, 'Oswald-Variable.ttf'), 18 * k)
            f.set_variation_by_name('Bold')
            for (x, y, sz) in ((116, 30, 18), (130, 14, 14), (142, 2, 11)):
                fz = ImageFont.truetype(os.path.join(FONTS, 'Oswald-Variable.ttf'), sz * k)
                fz.set_variation_by_name('Bold')
                d.text((x * k, y * k), 'Z', font=fz, fill=ON)
    return finish(down(im, OUT_W, OUT_H), 3, 0.7, True)


def background():
    """The screen in one image, all in the theme colour: a glow fading to the edges, drawn as faint scan
    lines (every 8th pixel row at most, opacity 1/3), with the fixed dim parts baked in
    one alpha level down from the bright text: the lines, frames, scale ticks, TEMP/GOAL/RES and the walking figure.
    Their places come from screen-layout.json, which wf.html's generator writes."""
    import json
    S = 466
    c = S / 2.0
    # Scan lines on every 8th row only, at opacity 1/3: in the middle all of them, further out every other one
    # (every 16th row), and none near the edge, so the glow still fades.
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


def main():
    big_digits()
    text_strip(30, 'Medium', 22, 35, 29, 'med-q.png', 1, 0.5)
    text_strip(23, 'Regular', 16, 26, 22, 'sml-q.png', 1, 0.45)
    weather()
    battery()
    arc_strip()
    save_strip([robot(n) for n in range(6)], 'blip-q.png', HERE)   # not bot-q.png: that is the face's mascot
    dim_copy('sml-q.png', 'sml-d-q.png')
    save_strip([background()], 'bg-q.png')


if __name__ == '__main__':
    main()

"""Renders the image strips for the Fallout Pip-Boy face (Suunto Race S, 466 x 466, display id q).

Look: an old green CRT. Monofonto terminal type with a thin glow (kept thin so edges stay sharp on the watch),
a dark screen that glows a little in the middle and fades at the edges, and the animated Vault Boy mascot,
cut from the supplied clips (mockup/mascot-anim/).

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
  bot0-q.png .. bot5-q.png  the Vault Boy mascot, one image per pose, 3 frames each, cells 200 x 252: full, high, normal, low,
              critical, dead, cut from mockup/mascot-anim-strip.jpeg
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

# Cells of med-q.png and sml-q.png (keep in step with the string in makeCells in wf.html):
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
    """Filled weather icons in 52 x 52 cells (as tall as the two temperature rows): 0 clear, 1 few clouds,
    2 scattered clouds, 3 broken clouds,
    4 shower rain, 5 rain, 6 thunderstorm, 7 snow, 8 mist, 9 no data. Where one shape sits in front of another,
    a thin dark gap is cut round the front one."""
    from PIL import ImageChops
    cell = 52                                   # as tall as the two temperature rows together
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


def arc_pieces():
    """The step arc's 20 bright pieces, each drawn in a 24 x 24 cell at the place screen-layout.json gives it."""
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
    return arc, cells


def arc_strip():
    """The step arc's bright pieces, one 24 x 24 cell each, drawn where screen-layout.json puts their windows.
    Kept as 20 small windows: merging them into 4 larger windows of 5 made the face laggy on the watch."""
    save_strip(arc_pieces()[1], 'arc-q.png')


# ---------- The mascot: Vault Boy, animated ----------
# Source: mockup/mascot-anim-strip.jpeg, a 6 x 4 grid of frames cut from the supplied clips
# (mockup/mascot-anim/*.mp4). Rows are the six poses in the same order as before: full, high, normal, low,
# critical, dead. Columns are four evenly spaced frames (0, 7, 15, 22 of the 30-frame clips), of which
# MASCOT_COLS picks the ones used: 0, 1 and 3 (clip frames 0, 7 and 22), so the three frames still go round the
# whole loop and the strip is a quarter smaller than with all four. Each source
# cell is 360 x 580 (the 360 x 640 clip cropped at y 20..600) on a black screen. The black screen is turned
# into transparency, and every pose/frame is scaled by one factor (so their relative sizes are kept) and
# centred, standing on a common baseline. Like every other strip it is white on transparent, so the watch
# tints it with the accent colour; the art's own shading (dark suit, bright trim) comes out as different
# opacity levels. Each pose is its own image, bot0-q.png (full) to bot5-q.png (dead), frames side by side: one
# strip of all 18 or 24 frames (3600 or 4800 px wide) left the mascot blank on the watch.
# BOT_FRAMES in wf.html must match MASCOT_FRAMES; check-face.py checks the strip's size against it.
MASCOT_SRC = os.path.join(HERE, 'mascot-anim-strip.jpeg')
MASCOT_SRC_W, MASCOT_SRC_H = 360, 580
MASCOT_MODES = 6
MASCOT_COLS = (0, 1, 3)           # which columns of the 4-column source grid become frames
MASCOT_FRAMES = len(MASCOT_COLS)
MASCOT_CUTS = (48, 48, 48, 48, 48, 78)
MASCOT_W, MASCOT_H = 200, 252     # the cell, matching the #bot window in wf.html
MASCOT_TOP = 240                  # the tallest figure, in px
MASCOT_BASE = 6                   # px of space under the feet
# The last pose (dead) comes from its own clip instead of the grid: mockup/mascot-angel.gif (640 x 360, 30 frames
# of 100 ms, a ghost with wings and a halo rising from the body lying below; mascot-angel.jpeg is a still of it).
# Three frames evenly round the loop (0, 10, 20: frame 20 is closest to 0, so the jump back is smallest), cut to
# the box the figure covers in every frame and scaled to MASCOT_TOP tall. One cut can't suit both figures: the
# glowing ghost needs a high one (or its glow turns it into a blob) and the dark blue body the usual low one, so
# rows above ANGEL_SPLIT (the gap between the ghost's tail and the body, in GIF px) use ANGEL_CUTS[0], the rest [1].
ANGEL_POSE = 5
ANGEL_SRC = os.path.join(HERE, 'mascot-angel.gif')
ANGEL_FRAMES = (0, 10, 20)
ANGEL_BOX = (186, 11, 455, 343)
ANGEL_SPLIT = 254
ANGEL_CUTS = (130, 48)
# The lying body makes this pose wider than the rest; centred in the 200 px cell it ran into the clock's minutes.
# So it is at most ANGEL_W wide and sits at the cell's right edge: on screen x 157-333, between the clock (to 152)
# and the right-hand column (from 337).
ANGEL_W = 176


def mascot_cells():
    """Cuts the six animated figures (one 200 x 252 white cell per frame) out of
    mockup/mascot-anim-strip.jpeg, bottom-aligned on a common baseline. The figure is fully opaque, so the
    screen's scan lines show only round it, never through it."""
    src = Image.open(MASCOT_SRC).convert('RGB')
    scale = float(MASCOT_TOP) / MASCOT_SRC_H
    w = max(1, int(round(MASCOT_SRC_W * scale)))
    h = max(1, int(round(MASCOT_SRC_H * scale)))
    cells = []
    for r in range(MASCOT_MODES):
        # Luminance above the cut is the figure; below it the black screen or an outline. The gravestone
        # (dead) uses a higher cut, so its small lettering stays legible once it is scaled to the cell.
        cut = MASCOT_CUTS[r]
        lut = [255 if v > cut else 0 for v in range(256)]
        for c in MASCOT_COLS:
            box = (c * MASCOT_SRC_W, r * MASCOT_SRC_H,
                   (c + 1) * MASCOT_SRC_W, (r + 1) * MASCOT_SRC_H)
            fig = src.crop(box).convert('L').point(lut)
            cell = Image.new('L', (MASCOT_W, MASCOT_H), 0)
            cell.paste(fig.resize((w, h), Image.LANCZOS),
                       ((MASCOT_W - w) // 2, MASCOT_H - MASCOT_BASE - h))
            cells.append(finish(cell, 0, 0.0, False))
    if ANGEL_POSE is not None and os.path.exists(ANGEL_SRC):
        cells[ANGEL_POSE * MASCOT_FRAMES:(ANGEL_POSE + 1) * MASCOT_FRAMES] = angel_cells()
    return cells


def angel_cells():
    """The dead pose's three frames from mockup/mascot-angel.gif (see ANGEL_SRC above), standing on the same
    baseline as the other poses."""
    gif = Image.open(ANGEL_SRC)
    split = ANGEL_SPLIT - ANGEL_BOX[1]
    out = []
    for f in ANGEL_FRAMES:
        gif.seek(f)
        fig = gif.convert('L').crop(ANGEL_BOX)
        hi = [255 if v > ANGEL_CUTS[0] else 0 for v in range(256)]
        lo = [255 if v > ANGEL_CUTS[1] else 0 for v in range(256)]
        top = fig.crop((0, 0, fig.width, split)).point(hi)
        fig = fig.point(lo)
        fig.paste(top, (0, 0))
        h = MASCOT_TOP
        w = int(round(fig.width * float(h) / fig.height))
        if w > ANGEL_W:
            w, h = ANGEL_W, int(round(fig.height * float(ANGEL_W) / fig.width))
        cell = Image.new('L', (MASCOT_W, MASCOT_H), 0)
        cell.paste(fig.resize((w, h), Image.LANCZOS), (MASCOT_W - w, MASCOT_H - MASCOT_BASE - h))
        out.append(finish(cell, 0, 0.0, False))
    return out



# Where the 200 x 252 mascot area sits on the screen (the tap window in wf.html covers all of it)
MASCOT_X, MASCOT_Y = 133, 114


def mascot_strips(cells):
    """Saves bot0-q.png .. bot5-q.png, each pose cropped to the box its figure covers in any of its frames (the
    rest of the 200 x 252 cell is empty, but the watch would still store and draw it), and writes each pose's
    window, placed so the figure stays where it was, to mockup/mascot-windows.html: paste those lines back into
    wf.html between the MASCOT comments, and the widths into BOT_W."""
    lines, widths = [], []
    for p in range(MASCOT_MODES):
        frames = cells[p * MASCOT_FRAMES:(p + 1) * MASCOT_FRAMES]
        box = None
        for f in frames:
            b = f.getchannel('A').getbbox()
            if b is None:
                continue
            box = b if box is None else (min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3]))
        if box is None:
            box = (0, 0, MASCOT_W, MASCOT_H)
        save_strip([f.crop(box) for f in frames], 'bot%d-q.png' % p)
        w, h = box[2] - box[0], box[3] - box[1]
        widths.append(w)
        lines.append('  <div style="left:%dpx; top:%dpx; width:%dpx; height:%dpx;"><img id="bot%d" class="t-color" '
                     'src="bot%d-q.png" style="left:0px; visibility:hidden;" /></div>'
                     % (MASCOT_X + box[0], MASCOT_Y + box[1], w, h, p, p))
    lines.append('  <!-- BOT_W = [%s] -->' % ', '.join('%d' % w for w in widths))
    open(os.path.join(HERE, 'mascot-windows.html'), 'w', encoding='utf8', newline='').write('\n'.join(lines) + '\n')
    print('mascot     %d px a frame at most (was %d)' % (max(w * h for w, h in
          [(int(l.split('width:')[1].split('px')[0]), int(l.split('height:')[1].split('px')[0])) for l in lines[:-1]]),
          MASCOT_W * MASCOT_H))

def background(scan=True):
    """The screen in one image, all in the theme colour: a glow fading to the edges, drawn as faint scan
    lines (every 8th pixel row at most, opacity 1/3), with the fixed dim parts baked in
    one alpha level down from the bright text: the lines, frames, scale ticks, TEMP/NOTIF/RES and the walking figure.
    Their places come from screen-layout.json, which wf.html's generator writes. scan=False: the fixed parts only."""
    import json
    S = 466
    c = S / 2.0
    # Scan lines on every 8th row only, at opacity 1/3: in the middle all of them, further out every other one
    # (every 16th row), and none near the edge, so the glow still fades. They run right across the screen;
    # the mascot is opaque, so none show through it.
    lv = Image.new('L', (S, S), 0)
    q = lv.load()
    for y in range(S):
        if not scan or (y - 1) % 8:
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


def fixed_parts(tile=32):
    """The fixed dim parts without the scan lines, cut into small windows instead of one 466 x 466 image: drawing
    the full-screen image on every wake was about 39 % of all the pixels the face drew. The screen is cut into
    tile x tile squares; the lit squares of a row that touch are joined, and each run is cropped to its pixels.
    The pieces are packed side by side into fix-q.png (one row, each piece at the top). Writes the windows for
    wf.html to fixed-windows.html, to paste between the FIXED PARTS comments, and returns them."""
    a = background(scan=False).getchannel('A')
    S = a.width
    boxes = []
    for ty in range(0, S, tile):
        cur = None
        for tx in list(range(0, S, tile)) + [None]:
            b = None
            if tx is not None:
                bb = a.crop((tx, ty, min(S, tx + tile), min(S, ty + tile))).getbbox()
                b = bb and (tx + bb[0], ty + bb[1], tx + bb[2], ty + bb[3])
            if b and cur and b[0] - cur[2] <= 2:
                cur = (min(cur[0], b[0]), min(cur[1], b[1]), max(cur[2], b[2]), max(cur[3], b[3]))
            else:
                if cur:
                    boxes.append(cur)
                cur = b
    H = max(b[3] - b[1] for b in boxes)
    W = sum(b[2] - b[0] for b in boxes)
    sheet = Image.new('L', (W, H), 0)
    lines, x = [], 0
    for i, (x0, y0, x1, y1) in enumerate(boxes):
        sheet.paste(a.crop((x0, y0, x1, y1)), (x, 0))
        lines.append('  <div style="left:%dpx; top:%dpx; width:%dpx; height:%dpx;"><img id="f%d" class="t-color" '
                     'src="fix-q.png" style="left:%dpx;" /></div>' % (x0, y0, x1 - x0, y1 - y0, i, -x))
        x += x1 - x0
    out = Image.new('RGBA', (W, H), (255, 255, 255, 0))
    out.putalpha(sheet)
    out.save(os.path.join(ROOT, 'fix-q.png'))
    open(os.path.join(HERE, 'fixed-windows.html'), 'w', encoding='utf8', newline='').write('\n'.join(lines) + '\n')
    print('fix-q.png  %d pieces in %d x %d; %d px drawn instead of %d' %
          (len(boxes), W, H, sum((b[2] - b[0]) * (b[3] - b[1]) for b in boxes), S * S))
    return boxes


def scan_lines():
    """bg-q.png's faint scan lines as thin windows: one 1 px tall window per run of lit pixels in a row (the dark
    box behind the sun times splits some rows in two), all onto scan-q.png, one 466 x 1 line at opacity 1/3.
    The same rule as background(): every 8th row in the middle, every 16th further out, none near the edge.
    About 15 000 px drawn instead of a 466 x 466 image. Writes the windows for wf.html to scan-windows.html,
    to paste between the SCAN LINES comments, and returns the runs (x0, y, x1)."""
    import json
    S = 466
    c = S / 2.0
    lay = json.load(open(os.path.join(HERE, 'screen-layout.json')))
    runs = []
    for y in range(S):
        if (y - 1) % 8:
            continue
        need = 0.06 if (y - 1) % 16 == 0 else 0.3
        lit = []
        for x in range(S):
            r = math.hypot(x - c + 0.5, y - c + 0.5) / c
            on = max(0.0, 1.0 - r ** 2.4) * 0.6 > need
            for bx, by, bw, bh in lay['clear']:
                if bx <= x < bx + bw and by <= y < by + bh:
                    on = False
            lit.append(on)
        x = 0
        while x < S:
            if lit[x]:
                x0 = x
                while x < S and lit[x]:
                    x += 1
                runs.append((x0, y, x))
            x += 1
    line = Image.new('RGBA', (S, 1), (255, 255, 255, 85))
    line.save(os.path.join(ROOT, 'scan-q.png'))
    lines = ['  <div style="left:%dpx; top:%dpx; width:%dpx; height:1px;"><img id="sl%d" class="t-color" '
             'src="scan-q.png" style="left:0px;" /></div>' % (x0, y, x1 - x0, i) for i, (x0, y, x1) in enumerate(runs)]
    open(os.path.join(HERE, 'scan-windows.html'), 'w', encoding='utf8', newline='').write('\n'.join(lines) + '\n')
    print('scan-q.png  %d line windows, %d px drawn' % (len(runs), sum(x1 - x0 for x0, y, x1 in runs)))
    return runs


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
    mascot_strips(mascot_cells())
    dim_copy('sml-q.png', 'sml-d-q.png')
    save_strip([background()], 'bg-q.png')        # not used by wf.html at the moment: see fixed_parts()
    scan_lines()
    fixed_parts()


if __name__ == '__main__':
    main()

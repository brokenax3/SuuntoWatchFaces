"""Renders the image strips for the Phosphor face (Suunto Race S, 466 x 466, display id q).

Look: an old green CRT. Smooth condensed type with a soft glow, scan lines (every third pixel row dimmer),
a dark screen that glows a little in the middle and fades at the edges, and Blip, a 1950s-style tin-toy
robot drawn solid with dark details.

Every image is white on a transparent background with only 4 opacity levels (0, 85, 170, 255), so it can be
stored as alpha2bit; soft parts (glow, background) are dithered. The watch tints each image by its colour.

Font (SIL Open Font License, copy and licence in fonts/): Oswald, SemiBold for the time, Medium and
Regular for the rest. Symbols (degree, arrows, heart, walking figure) are drawn here.

Run with Python 3 and Pillow:  python make-images.py
Writes into the folder above this one:
  big-q.png   time digits 0-9, cells 68 x 101
  med-q.png   medium font, cells 20 x 32, CHARS below
  sml-q.png   small font, cells 15 x 24, CHARS below
  wx-q.png    weather icons, cells 34 x 34: Suunto weather types 0-8, 9 = no data
  bat-q.png   battery bar, 320 x 22: a full 160 px bar, then 160 px of nothing
  goal-q.png  step goal bar, cells 102 x 16: 0-10 lit segments
  bot-q.png   Blip the robot, cells 130 x 160: 0 = hand on hip, 1 = waving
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
    font = ImageFont.truetype(os.path.join(FONTS, 'Oswald-Variable.ttf'), 104 * K)
    font.set_variation_by_name('SemiBold')
    cells = []
    for n in range(10):
        im, d = canvas(68, 101)
        d.text((34 * K, 94 * K), str(n), font=font, fill=255, anchor='ms')
        cells.append(finish(down(im, 68, 101), 5, 1.0, True))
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


# ---------- Blip: a 1950s tin-toy robot, our own design, drawn solid with dark details ----------
def robot(waving):
    W, H = 130, 160
    im, d = canvas(W, H)
    k = K

    def P(*pts):
        return [v * k for v in pts]

    ON, OFF = 255, 0
    # antenna with a ball
    d.line(P(65, 24, 65, 10), fill=ON, width=3 * k)
    d.ellipse(P(59, 1, 71, 13), fill=ON)
    d.ellipse(P(62, 4, 66, 8), fill=OFF)                     # shine
    # ear bolts and head
    for cx in (30, 100):
        d.ellipse(P(cx - 6, 38, cx + 6, 50), fill=ON)
        d.line(P(cx - 3, 44, cx + 3, 44), fill=OFF, width=k)
    d.rounded_rectangle(P(35, 22, 95, 68), radius=13 * k, fill=ON)
    d.line(P(41, 28, 52, 26), fill=OFF, width=2 * k)          # shine on the head
    # eyes
    for cx in (52, 78):
        if waving:
            d.arc(P(cx - 9, 33, cx + 9, 53), 200, 340, fill=OFF, width=3 * k)
        else:
            d.ellipse(P(cx - 9, 31, cx + 9, 49), fill=OFF)
            d.ellipse(P(cx - 2, 36, cx + 6, 44), fill=ON)
    # big grin with teeth
    if waving:
        d.chord(P(44, 46, 86, 66), 0, 180, fill=OFF)
        for x in (54, 61, 69, 76):
            d.line(P(x, 56, x, 62), fill=ON, width=k)
    else:
        d.rounded_rectangle(P(45, 53, 85, 63), radius=4 * k, fill=OFF)
        for x in (53, 61, 69, 77):
            d.line(P(x, 54, x, 62), fill=ON, width=2 * k)
    # neck
    d.rectangle(P(57, 68, 73, 75), fill=ON)
    d.line(P(57, 71, 73, 71), fill=OFF, width=k)
    # body with a chest panel, two dials and a grille cut in
    d.rounded_rectangle(P(29, 74, 101, 129), radius=15 * k, fill=ON)
    d.rounded_rectangle(P(41, 82, 89, 105), radius=5 * k, outline=OFF, width=2 * k)
    for cx, ang in ((54, 220), (76, 320)):
        d.ellipse(P(cx - 7, 86, cx + 7, 100), fill=OFF)
        a = math.radians(ang)
        d.line(P(cx, 93, cx + 6 * math.cos(a), 93 + 6 * math.sin(a)), fill=ON, width=2 * k)
    for y in (112, 117, 122):
        d.line(P(44, y, 86, y), fill=OFF, width=2 * k)
    # left arm hanging with a claw hand
    d.line(P(32, 84, 16, 106, 18, 114), fill=ON, width=8 * k, joint='curve')
    d.ellipse(P(8, 110, 28, 130), fill=ON)
    d.pieslice(P(12, 116, 24, 132), 240, 300, fill=OFF)
    # right arm: on the hip, or raised and waving with motion lines
    if waving:
        d.line(P(98, 84, 114, 64, 118, 46), fill=ON, width=8 * k, joint='curve')
        d.ellipse(P(108, 26, 128, 46), fill=ON)
        for ang in (-160, -120, -80, -40):
            a = math.radians(ang)
            d.line(P(118 + 14 * math.cos(a), 36 + 14 * math.sin(a), 118 + 20 * math.cos(a), 36 + 20 * math.sin(a)),
                   fill=ON, width=2 * k)
    else:
        d.line(P(98, 84, 118, 99, 102, 115), fill=ON, width=8 * k, joint='curve')
    # legs and boots
    for x0 in (42, 74):
        d.rectangle(P(x0, 129, x0 + 14, 146), fill=ON)
        d.line(P(x0, 137, x0 + 14, 137), fill=OFF, width=k)
    d.rounded_rectangle(P(35, 146, 61, 158), radius=5 * k, fill=ON)
    d.rounded_rectangle(P(69, 146, 95, 158), radius=5 * k, fill=ON)
    d.line(P(29, 146, 101, 146), fill=OFF, width=k)
    return finish(down(im, W, H), 3, 0.7, True)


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
    save_strip([robot(False), robot(True)], 'bot-q.png')
    save_strip([background()], 'bg-q.png')


if __name__ == '__main__':
    main()

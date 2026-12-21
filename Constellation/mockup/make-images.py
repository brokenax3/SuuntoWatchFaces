"""Draws every image of the Constellation face (white on transparent, 4 alpha levels for alpha2bit) and writes
them next to wf.html. Needs Python 3 and Pillow.

  python make-images.py

The zodiac figures come from data/zodiac.json: the stick figures' star positions (right ascension and
declination, in degrees) and each star's magnitude, taken from the d3-celestial star atlas data (BSD licence,
Hipparcos positions). Each figure is projected north up with east to the left, as the sky looks, and fitted
into the figure window. Don't edit the PNGs by hand: change this script and run it again."""
import json
import math
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FONTS = os.path.join(HERE, 'fonts')
SS = 4  # supersampling

# Sizes shared with wf.html (keep them in step: see the header comment there)
FIG_W, FIG_H = 280, 196        # figure window, one image per zodiac constellation
BIG_W, BIG_H = 46, 72          # time digits 0-9 + blank
COL_W = 18                     # time colon, same height
SML_W, SML_H = 11, 20          # small font
STAR_W = 44                    # pole star, 5 brightness levels
DOT_W = 8                      # background star, 2 sizes

# fig00 .. fig11 in this order: the sign that starts in January first
ZODIAC = ['Aqr', 'Psc', 'Ari', 'Tau', 'Gem', 'Cnc', 'Leo', 'Vir', 'Lib', 'Sco', 'Sgr', 'Cap']
SML_CHARS = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ: -~%/,.'


def quantise(a):
    """alpha2bit keeps 4 levels: round every alpha to 0, 85, 170 or 255."""
    return a.point(lambda v: int(round(v / 85.0)) * 85)


def save(alpha, name):
    out = Image.new('RGBA', alpha.size, (255, 255, 255, 0))
    out.putalpha(quantise(alpha))
    out.save(os.path.join(ROOT, name))
    print('wrote %-14s %4d x %3d' % (name, alpha.width, alpha.height))


def down(big, w, h):
    return big.resize((w, h), Image.LANCZOS)


# ---------- the zodiac figures ----------
def project(z):
    """Orthographic projection about the figure's centre; returns segments of (x, y, mag) in sky units."""
    data = json.load(open(os.path.join(HERE, 'data', 'zodiac.json')))[z]
    pts = [p for seg in data['lines'] for p in seg]
    vx = vy = vz = 0.0
    for ra, de in pts:
        r, d = math.radians(ra), math.radians(de)
        vx += math.cos(d) * math.cos(r); vy += math.cos(d) * math.sin(r); vz += math.sin(d)
    ra0 = math.atan2(vy, vx); de0 = math.atan2(vz, math.hypot(vx, vy))
    segs = []
    for seg in data['lines']:
        s = []
        for ra, de in seg:
            r, d = math.radians(ra), math.radians(de)
            x = -math.cos(d) * math.sin(r - ra0)   # east to the left
            y = -(math.cos(de0) * math.sin(d) - math.sin(de0) * math.cos(d) * math.cos(r - ra0))   # north up
            s.append((x, y, data['mag']['%.4f,%.4f' % (ra, de)]))
        segs.append(s)
    return segs


def figure(z):
    segs = project(z)
    xs = [p[0] for s in segs for p in s]; ys = [p[1] for s in segs for p in s]
    m = 14
    sc = min((FIG_W - 2 * m) / (max(xs) - min(xs)), (FIG_H - 2 * m) / (max(ys) - min(ys)))
    ox = (FIG_W - (max(xs) - min(xs)) * sc) / 2 - min(xs) * sc
    oy = (FIG_H - (max(ys) - min(ys)) * sc) / 2 - min(ys) * sc
    big = Image.new('L', (FIG_W * SS, FIG_H * SS), 0)
    d = ImageDraw.Draw(big)

    def rad(mag):
        return max(1.7, min(4.6, 4.6 - 0.62 * (mag - 1)))

    stars = {}
    for s in segs:
        for x, y, mag in s:
            stars[(round(x * sc + ox, 2), round(y * sc + oy, 2))] = mag
    # lines, stopping short of each star, as star charts draw them
    for s in segs:
        for (x1, y1, m1), (x2, y2, m2) in zip(s, s[1:]):
            x1, y1, x2, y2 = x1 * sc + ox, y1 * sc + oy, x2 * sc + ox, y2 * sc + oy
            L = math.hypot(x2 - x1, y2 - y1)
            g1, g2 = rad(m1) + 3, rad(m2) + 3
            if L <= g1 + g2 + 2:
                continue
            ux, uy = (x2 - x1) / L, (y2 - y1) / L
            d.line([((x1 + ux * g1) * SS, (y1 + uy * g1) * SS), ((x2 - ux * g2) * SS, (y2 - uy * g2) * SS)],
                   fill=200, width=int(1.8 * SS))
    for (x, y), mag in stars.items():
        r = rad(mag)
        d.ellipse([(x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS], fill=255)
    return down(big, FIG_W, FIG_H)


# ---------- fonts ----------
def glyph_strip(chars, cw, ch, font_file, size, baseline):
    f = ImageFont.truetype(os.path.join(FONTS, font_file), size * SS)
    big = Image.new('L', (cw * len(chars) * SS, ch * SS), 0)
    d = ImageDraw.Draw(big)
    for i, c in enumerate(chars):
        if c == ' ':
            continue
        t = '\u00b0' if c == '~' else c
        d.text(((i * cw + cw / 2) * SS, baseline * SS), t, font=f, fill=255, anchor='ms')
    return down(big, cw * len(chars), ch)


def main():
    for i, z in enumerate(ZODIAC):
        save(figure(z), 'fig%02d-q.png' % i)
    # dimming cover: black at 2 of 3 alpha levels, slid off the figure as the steps add up
    save(Image.new('L', (FIG_W, FIG_H), 170), 'cov-q.png')
    save(glyph_strip('0123456789 ', BIG_W, BIG_H, 'InterDisplay-ExtraLight.otf', 74, 63), 'big-q.png')
    save(glyph_strip(':', COL_W, BIG_H, 'InterDisplay-ExtraLight.otf', 74, 58), 'col-q.png')
    save(glyph_strip(SML_CHARS, SML_W, SML_H, 'Inter-SemiBold.otf', 14, 15), 'sml-q.png')
    # pole star: 5 levels for body resources 0-19, 20-39, 40-59, 60-79, 80-100 %
    big = Image.new('L', (STAR_W * 5 * SS, STAR_W * SS), 0)
    d = ImageDraw.Draw(big)
    for n in range(5):
        cx, cy = (n * STAR_W + STAR_W / 2) * SS, STAR_W / 2 * SS
        glow = 8 + 3.2 * n
        if n:
            d.ellipse([cx - glow * SS, cy - glow * SS, cx + glow * SS, cy + glow * SS], fill=60)
            d.ellipse([cx - glow * 0.6 * SS, cy - glow * 0.6 * SS, cx + glow * 0.6 * SS, cy + glow * 0.6 * SS], fill=120)
        arm = 6 + 3.6 * n
        w = (1.3 + 0.15 * n) * SS
        d.line([cx - arm * SS, cy, cx + arm * SS, cy], fill=255, width=int(w))
        d.line([cx, cy - arm * SS, cx, cy + arm * SS], fill=255, width=int(w))
        r = 2.2 + 0.5 * n
        d.ellipse([cx - r * SS, cy - r * SS, cx + r * SS, cy + r * SS], fill=255)
    save(down(big, STAR_W * 5, STAR_W), 'pole-q.png')
    # background stars: small and medium dot
    big = Image.new('L', (DOT_W * 2 * SS, DOT_W * SS), 0)
    d = ImageDraw.Draw(big)
    for n, r in enumerate((1.1, 1.7)):
        cx, cy = (n * DOT_W + DOT_W / 2) * SS, DOT_W / 2 * SS
        d.ellipse([cx - r * SS, cy - r * SS, cx + r * SS, cy + r * SS], fill=255)
    save(down(big, DOT_W * 2, DOT_W), 'dot-q.png')


if __name__ == '__main__':
    main()

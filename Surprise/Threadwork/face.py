"""Threadwork: straight threads strung between nails draw a flower with as many petals as the hour, and the nails count
the minutes. `python face.py` writes the images and the screens."""
import colorsys
import math
import os
import sys
from multiprocessing import get_context

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'kit'))
import ink
from kit import Face, Font, Img, Sheet, Strip, Win

WHITE, GREY = '#FFFFFF', '#A8ADB4'
f = Face(HERE, 'zwthrd01', 'thr1', 'Threadwork', 'Straight threads weave a flower with as many petals as the hour', 'blue')
C, R, NAILS = 233, 209, 223
FREE = 140                                      # threads stay this far from the middle, where the time is


def flower(h, count=190):
    """Thread i goes from the point at angle i to the point at (h + 1) times that angle. All of them together touch a
    curve with h cusps, which nobody draws."""
    n = h * round(count / h)
    S = 4
    im = Image.new('L', (466 * S, 466 * S))
    d = ImageDraw.Draw(im)
    turn = -math.pi / 2 - math.pi / h               # a cusp at the top
    pt = lambda t: (C + R * math.cos(t + turn), C + R * math.sin(t + turn))
    for i in range(n):
        a = 2 * math.pi * (i + .5) / n
        p, q = pt(a), pt((h + 1) * a)
        # it touches the curve at 1 / (h + 2) of the way, and may run on to where the one through the middle meets FREE
        t = max(1 / (h + 2), (1 - FREE / R) / 2 if h > 3 else 0)
        d.line([p[0] * S, p[1] * S, (p[0] + (q[0] - p[0]) * t) * S, (p[1] + (q[1] - p[1]) * t) * S], fill=255, width=4)
    return np.asarray(im.resize((466, 466), Image.BOX)) / 255.


def pieces(a, most=9, g=14):
    """cuts a picture into at most so many boxes that hold all of it and little else: [(x, y, picture)]"""
    n = -(-466 // g)
    own = [[(i, j)] for j in range(n) for i in range(n) if a[j * g:(j + 1) * g, i * g:(i + 1) * g].max() > .15]
    def box(cells):
        i, j = [c[0] for c in cells], [c[1] for c in cells]
        return min(i), min(j), max(i) + 1, max(j) + 1
    bs = [box(c) for c in own]
    size = lambda b: (b[2] - b[0]) * (b[3] - b[1])
    join = lambda p, q: (min(p[0], q[0]), min(p[1], q[1]), max(p[2], q[2]), max(p[3], q[3]))
    while len(bs) > most:
        # join the two whose common box wastes the least
        _, i, j = min((size(join(bs[i], bs[j])) - size(bs[i]) - size(bs[j]) + .02 * size(join(bs[i], bs[j])), i, j)
                      for i in range(len(bs)) for j in range(i + 1, len(bs)))
        own[i] += own.pop(j)
        bs[i] = join(bs[i], bs.pop(j))
    out = []
    for cells in own:
        q = np.zeros_like(a)
        for i, j in cells:
            q[j * g:(j + 1) * g, i * g:(i + 1) * g] = a[j * g:(j + 1) * g, i * g:(i + 1) * g]
        c, r = np.where(q.max(axis=0) > .15)[0], np.where(q.max(axis=1) > .15)[0]
        out.append((int(c[0]), int(r[0]), q[r[0]:r[-1] + 1, c[0]:c[-1] + 1]))
    return out


def cut_flower(h):
    return pieces(flower(h))


def tint(h, light=.70, sat=1.0):
    r, g, b = colorsys.hls_to_rgb(((h - 1) / 12 + .04) % 1, light, sat)
    return '#%02X%02X%02X' % tuple(max(1, round(255 * v)) for v in (r, g, b))


o = f.awake
order = {}
sheets = [Sheet(f, 'fl%d' % k, 480) for k in range(6)]
with get_context('fork').Pool() as pool:
    cut = pool.map(cut_flower, range(1, 13))
for h in range(1, 13):
    sh = sheets[(h - 1) // 2]
    # in the order of their angle from the top, so that the flower can be woven round
    bs = sorted(cut[h - 1], key=lambda b: math.atan2(b[0] + b[2].shape[1] / 2 - C, C - b[1] - b[2].shape[0] / 2) % (2 * math.pi))
    order[h] = [(x, y, q.shape[1], q.shape[0]) for x, y, q in bs]
    for i, (x, y, q) in enumerate(bs):
        sh.add((h, i), q)
for sh in sheets:
    sh.pack()
for h, bs in order.items():
    for i, b in enumerate(bs):
        o.append(Win(*b, sheets[(h - 1) // 2].img((h, i), 'f%dx%d' % (h, i), tint(h), True)))

# ---------- nails: one a minute, a longer one every five ----------
NW = 13
def nail(r, k):
    return ink.stroke([[(NW / 2, NW / 2)]], NW, NW, r) * k
nails = Strip(f, 'nail', [nail(3.4, .36), nail(4.6, 1), nail(5.6, .4), nail(7.6, 1), np.clip(nail(12.4, 1) - nail(6, 1), 0, 1)])
for m in range(60):
    t = math.radians(6 * m - 90)
    o.append(nails.win(round(C + NAILS * math.cos(t) - NW / 2), round(C + NAILS * math.sin(t) - NW / 2), 0 if m % 5 else 2, 'k%d' % m, WHITE))

# ---------- lettering ----------
g = ink.glyphs(2.35)
DW, DH, PEN = 47, 80, 7
CW = DW + 10
def cells(pen, k=1):
    return [ink.stroke(ink.place(g[str(n)], 5, 5, DW, DH), CW, DH + 10, pen) * k for n in range(10)]
big, thin = Strip(f, 'num', cells(PEN)), Strip(f, 'aod', cells(2.2))
font = Font(f, 'txt', '0123456789ABCDEFGHIJLMNOPRSTUVWY,', 12, 18, 17, 2.6, 2.5, foot=3)
dots = np.maximum(ink.stroke([[(6, 32)]], 12, 90, 8), ink.stroke([[(6, 58)]], 12, 90, 8))
colon = Strip(f, 'dot', [dots])
XS = {'H': 105, 'h': 163, 'M': 246, 'm': 304}       # the time, and the place of a time without its first digit
TY = C - 53
o.append(Win(0, 0, 466, 466, [big.win(XS[d], TY, 0, 'n' + d, WHITE, True) for d in 'HhMm'] + [colon.win(227, TY, 0, 'colon', WHITE)], id='time'))
o += [font.line('d', 6, C, 278, GREY), font.line('p', 6, C, 303, WHITE)]
o.append(Win(83, 100, 300, 266, tap='weave();'))

f.values = dict(CHARS=font.chars, TW=font.w, CW=CW, AW=CW, AOD_MOVE=14, NW=NW,
                COUNT='[0, ' + ', '.join(str(len(order[h])) for h in range(1, 13)) + ']')
f.js = """
    var COUNT = [[COUNT]];       // how many windows the flower of each hour has
    var hour = 0, woke = 1, lastM = -1;
    // the flower is woven round from the top while the nails light up to the minute
    function frame(n) {
      var i, c = COUNT[hour], all = n == animN, upto = all ? M : Math.floor(M * n / animN);
      for (i = 0; i < c; i++) show('#f' + hour + 'x' + i, all || i < c * n / animN);
      for (i = 0; i < 60; i++) nail(i, i <= upto && n > 0, i == upto);
    }
    function nail(i, on, last) {
      sty('#k' + i, 'left', (-[[NW]] * (last ? 4 : (i % 5 ? 0 : 2) + (on ? 1 : 0))) + 'px');
    }
    function weave() { animGo(12, 60); }
    function setTime() {
      var h = (H % 12) || 12, i;
      cell('#nH', [[CW]], HD);
      cell('#nh', [[CW]], hd);
      cell('#nM', [[CW]], MD);
      cell('#nm', [[CW]], md);
      show('#colon', 1);
      sty('#time', 'left', (HD < 0 ? -28 : 0) + 'px');
      if (h != hour) {
        animStop();
        for (i = 0; hour && i < COUNT[hour]; i++) show('#f' + hour + 'x' + i, 0);
        hour = h;
        weave();
      } else if (woke) weave();
      else if (animT == null) { animN = 0; frame(0); }
      woke = 0;
    }
    function setDate() { txt('d', 6, DAY + ' ' + DD, 233); }
    function setSteps() { txt('p', 6, thousands(STEPS), 233); }
"""
f.off = "    woke = 1;\n    show('#nH', 0);\n    show('#nh', 0);\n    show('#nM', 0);\n    show('#nm', 0);\n    show('#colon', 0);"

# ---------- always-on: the time, a dot for each cusp of the flower, and the nail of the minute ----------
a = f.asleep
for k in range(12):
    a.append(nails.win(0, 0, 3, 'c%d' % k, '#7C8CA8', True))
    a[-1].id = 'b%d' % k
a.append(nails.win(0, 0, 4, 'now', '#C8CCD4', True))
a[-1].id = 'at'
a += [Win(0, 0, 466, 466, [thin.win(XS[d], TY, 0, 'a' + d, '#BDBDBD', True) for d in 'HhMm'] + [colon.win(227, TY, 0, '', '#6A6A6A')], id='time')]
f.asleep_js = """
    function more() {
      var h = (H % 12) || 12, k, t, r;
      setStyle('#time', 'left', (!H24 && h < 10 ? -28 : 0) + 'px');
      for (k = 0; k < 12; k++) {
        show('#c' + k, k < h);
        t = 2 * Math.PI * k / h - Math.PI / 2;
        r = h < 3 ? 80 + 20 * h : 190 * h / (h + 2) + 14;
        if (k < h) {
          setStyle('#b' + k, 'left', Math.round(226 + r * Math.cos(t)) + 'px');
          setStyle('#b' + k, 'top', Math.round(226 + r * Math.sin(t)) + 'px');
        }
      }
      t = Math.PI * (M / 30 - 0.5);
      setStyle('#at', 'left', Math.round(226 + 206 * Math.cos(t)) + 'px');
      setStyle('#at', 'top', Math.round(226 + 206 * Math.sin(t)) + 'px');
      show('#now', 1);
    }
"""
f.icons, f.icons_asleep = (340, 218), (340, 218)
f.write((6, 24, 7240))

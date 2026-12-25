"""Rose window: stained glass with a petal for every hour, noon at the top. `python face.py` writes the images and the
screens."""
import colorsys
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'kit'))
import ink
from kit import Face, Font, Img, Sheet, Strip, Win

f = Face(HERE, 'zwrose01', 'ros1', 'Rose window', 'Stained glass with a petal for every hour, noon at the top', 'orange')
SS = 4
N = 466
y, x = np.mgrid[0:N * SS, 0:N * SS].astype('float32')
X, Y = (x + .5) / SS - N / 2, (y + .5) / SS - N / 2
del x, y
Q, A = np.hypot(X, Y), np.arctan2(X, -Y)                       # from the middle; clockwise from the top
down = lambda a: a.reshape(a.shape[0] // SS, SS, a.shape[1] // SS, SS).mean((1, 3))
rng = np.random.RandomState(11)


def crop(a, box=None):
    ys, xs = np.where(a > .1)
    return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1


def petal(k):
    """border, core and medallion of the petal at 15 k degrees, on the whole window"""
    a = 2 * math.pi * k / 24
    u, v = X * math.cos(a) + Y * math.sin(a), X * math.sin(a) - Y * math.cos(a)      # across, and outwards
    def shape(inset):
        side = v * math.tan(math.pi / 24) - 1.6 - inset
        head = 204 - inset * .2
        r = 204 * math.tan(math.pi / 24) - 1.6 - inset
        return ((abs(u) < side) & (v > 160 + inset) & (v <= head)) | ((np.hypot(u, v - head) < r) & (v > head))
    outer, inner = shape(0), shape(6.6)
    border = outer & ~shape(5)
    # the border is cut into pieces of glass
    for q in (176, 192, 208):
        border &= abs(v - q - (3 if k % 2 else 0)) > .8
    medal = np.hypot(u, v - 209) < 9.2
    core = inner & ~(np.hypot(u, v - 209) < 11)
    core = core * 1.0
    # and so is the core: two leads across, at a slant, and one piece paler than the others
    s1, s2 = rng.uniform(-.5, .5, 2)
    l1, l2 = v - 177 - s1 * u, v - 191 - s2 * u
    piece = (l1 > 0) * 1 + (l2 > 0) * 1
    order = rng.permutation([1, .667, 1])
    core *= np.choose(piece, order)
    core[(abs(l1) < .9) | (abs(l2) < .9)] = 0
    return border * 1.0, core, medal * 1.0


sheets = [Sheet(f, 'pe%d' % i, 480) for i in range(2)]
petals = []
for k in range(24):
    s, spots = sheets[k // 12], []
    for name, a in zip('bcm', petal(k)):
        d = down(a)
        x0, y0, x1, y1 = crop(d)
        s.add(name + str(k), d[y0:y1, x0:x1])
        spots.append((x0, y0, x1 - x0, y1 - y0))
    petals.append((s, spots))

# the inner ring: twelve roundels with a flower each, and the glass between them
RR = 131
ground = (Q > 108) & (Q < 154)
ground &= ~((Q > 108) & (abs((A / (2 * math.pi) * 12) % 1 - .5) * 2 * math.pi / 12 * Q < 0))
flower = Sheet(f, 'flow', 480)
rounds = []
discs = np.zeros_like(Q, bool)
for k in range(12):
    a = 2 * math.pi * (k + .5) / 12
    cx, cy = RR * math.sin(a), -RR * math.cos(a)
    dx, dy = X - cx, Y - cy
    q, t = np.hypot(dx, dy), np.arctan2(dx, -dy) - a
    discs |= q < 24.4
    r = 20.4
    leaf = (q < 6 + 13.5 * abs(np.cos(2 * t)) ** .55) & (q > 6.6) & (abs(np.sin(2 * t) * q) > -1)
    leaf &= abs(np.mod(t + math.pi / 4, math.pi / 2) - 0) * q > .9
    eye = q < 5.2
    rim = (q < 22.6) & (q > 0) & ~(q < 7.6 + 13.5 * abs(np.cos(2 * t)) ** .55)
    spot = []
    for name, m in (('l', leaf), ('e', eye), ('r', rim)):
        d = down(m * 1.0)
        x0, y0, x1, y1 = crop(d)
        flower.add(name + str(k), d[y0:y1, x0:x1])
        spot.append((x0, y0, x1 - x0, y1 - y0))
    rounds.append(spot)
ground &= ~discs
ground &= abs(Q - 131) > .9
g = down(ground * np.where(Q > 131, 1.0, .667))
b0 = 233 - 156
gr = Sheet(f, 'grnd').column([g[b0:N - b0, b0:N - b0]])
for s in sheets:
    s.pack()
flower.pack()

# the colour of each hour: blue at night, rose at dawn, gold at noon
STOPS = [(0, (52, 60, 235)), (3, (70, 40, 225)), (5, (165, 40, 215)), (6.5, (245, 45, 120)), (8, (255, 110, 30)), (10, (255, 160, 15)), (12, (255, 190, 25)),
         (14, (255, 160, 15)), (16, (255, 115, 25)), (17.5, (240, 50, 40)), (19, (205, 35, 130)), (21, (120, 40, 215)), (24, (52, 60, 235))]


def hour(h, light=1.0, white=0.0):
    for (a, p), (b, q) in zip(STOPS, STOPS[1:]):
        if a <= h <= b:
            c = [p[i] + (q[i] - p[i]) * (h - a) / (b - a) for i in range(3)]
            return '#%02X%02X%02X' % tuple(int(max(1, min(255, (v + (255 - v) * white) * light))) for v in c)


o = f.awake
for k in range(24):
    h = (k + 12) % 24
    s, spots = petals[k]
    looks = {'b': hour((h + 20.5) % 24, .46, .05), 'c': hour(h, .86), 'm': hour((h + 2.5) % 24, .82, .30)}
    bright = {'c': hour(h, 1, .38), 'm': '#FFFFFF', 'b': hour(h, .95)}
    for i, name in enumerate('bcm'):
        px, py, w, hh = spots[i]
        o.append(Win(px, py, w, hh, [s.img(name + str(k), '', looks[name]), s.img(name + str(k), 'h%d%s' % (h, name), bright[name], True)]))
o.append(Win(b0, b0, N - 2 * b0, N - 2 * b0, Img(gr.src, 0, 0, '', '#14449C')))
for k in range(12):
    for i, (name, dim, lit) in enumerate((('l', '#0F6350', '#25E0A0'), ('e', '#FFD94A', ''), ('r', '#4A1030', '#E0205A'))):
        px, py, w, hh = rounds[k][i]
        o.append(Win(px, py, w, hh, [flower.img(name + str(k), '', dim)] + ([] if name == 'e' else [flower.img(name + str(k), 's%d%s' % (k, name), lit, True)])))

NW, NH, PEN = 28, 60, 10
big = Strip(f, 'num', [ink.stroke(ink.place(ink.glyphs(1.45)[str(n)], 6, 6, NW, NH), NW + 12, NH + 12, PEN) for n in range(10)] +
            [ink.stroke([[(20, 6 + NH * .3)], [(20, 6 + NH * .7)]], NW + 12, NH + 12, 10)])
font = Font(f, 'txt', "0123456789,ADEFHIMNORSTUW", 12, 18, 16, 3.4, 2.7, foot=3)
AW, AH = 32, 62
thin = Strip(f, 'aod', [ink.stroke(ink.place(ink.glyphs(3)[str(n)], 5, 5, AW, AH), AW + 10, AH + 10, 2.4) for n in range(10)])
TX = 233 - 84
o.append(Win(TX, 233 - big.h // 2, 170, big.h, [big.win(x, 0, 0, 'n' + d, '#FFFFFF', True) for x, d in zip((0, 38, 90, 128), 'HhMm')] +
             [big.win(64, 0, 10, '', '#FFC83A')], id='time'))
o += [font.line('d', 6, 233, 168, '#FFC83A'), font.line('p', 6, 233, 274, '#25E0A0')]
o.append(Win(60, 60, 346, 346, tap='sweep(24);'))

f.values = dict(CHARS=font.chars, TW=font.w, NW=big.w, AW=AW + 10, AOD_MOVE=14, TX=TX)
f.js = """
    // the light runs round the window and stops at the hour
    var lit = -1, start = 0, woke = 1;
    function light(h) {
      if (h == lit) return;
      if (lit >= 0) { show('#h' + lit + 'b', 0); show('#h' + lit + 'c', 0); show('#h' + lit + 'm', 0); }
      lit = h;
      show('#h' + h + 'b', 1); show('#h' + h + 'c', 1); show('#h' + h + 'm', 1);
    }
    function frame(n) {
      light(n < animN ? (H + 48 - start + Math.round(start * (1 - (1 - n / animN) * (1 - n / animN)))) % 24 : H);
    }
    function sweep(far) {
      start = far;
      animGo(far, 60);
    }
    function setTime() {
      cell('#nH', [[NW]], HD);
      cell('#nh', [[NW]], hd);
      cell('#nM', [[NW]], MD);
      cell('#nm', [[NW]], md);
      // 9:41 has one digit less: slide the time to keep it in the middle
      sty('#time', 'left', ([[TX]] - (HD < 0 ? 19 : 0)) + 'px');
      if (woke) sweep(10);
      else if (animT == null) light(H);
      woke = 0;
    }
    function setDate() { txt('d', 6, DAY + ' ' + DD, 233); }
    // a flower for every 1,000 steps
    function setSteps() {
      var i, on;
      txt('p', 6, thousands(STEPS), 233);
      for (i = 0; i < 12; i++) {
        on = STEPS >= 1000 * (i + 1);
        show('#s' + i + 'l', on); show('#s' + i + 'r', on);
      }
    }
"""
f.off = """    woke = 1;
    // nothing of the old time is left for the next wake
    show('#nH', 0); show('#nh', 0); show('#nM', 0); show('#nm', 0);"""

# ---------- always-on: the time, a small light for each hour, and the hour's own petal ----------
a = f.asleep
a.append(Win(0, 233 - thin.h // 2, 466, thin.h, [thin.win(x, 0, 0, 'a' + d, '#C4C4C4', True) for x, d in zip((139, 181, 243, 285), 'HhMm')], id='abox'))
dot = Sheet(f, 'dot')
dot.column([down((np.hypot(X, Y) < 3.6) * 1.0)[227:239, 227:239]])
a.append(Win(227, 210, 12, 46, [Win(0, 0, 12, 12, Img(dot.src, 0, 0, '', '#8A6A20')), Win(0, 34, 12, 12, Img(dot.src, 0, 0, '', '#8A6A20'))], id='colon'))
for h in range(24):
    t = 2 * math.pi * (h - 12) / 24
    k = (h + 12) % 24
    s, spots = petals[k]
    a.append(Win(227 + 190 * math.sin(t), 227 - 190 * math.cos(t), 12, 12, Img(dot.src, 0, 0, '', hour(h, .55))))
    px, py, w, hh = spots[0]
    a.append(Win(px - 14 * math.sin(t), py + 14 * math.cos(t), w, hh, s.img('b%d' % k, 'h%d' % h, hour(h, .62), True)))
f.asleep_js = """
    var lit = -1;
    function more() {
      var s = !H24 && H % 12 < 10 && H % 12 ? -21 : 0;
      setStyle('#abox', 'left', s + 'px');
      setStyle('#colon', 'left', (227 + s) + 'px');
      if (H == lit) return;
      if (lit >= 0) show('#h' + lit, 0);
      lit = H;
      show('#h' + H, 1);
    }
"""
f.icons, f.icons_asleep = (302, 218), (296, 218)
f.write((10, 9, 7240))

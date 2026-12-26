"""Road trip: a drive with the dog, to a new place every 2,000 steps. `python face.py` writes the images and the screens.
The places and the car are drawn in scene.py."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'kit'))
import scene
from kit import Face, Img, Paint, Sheet, Strip, Win

f = Face(HERE, 'zwroad01', 'rod1', 'Road trip', 'A drive with the dog, to a new place every 2,000 steps', 'orange')
PX, PHASES = 4, 4
big = lambda a: np.kron(np.asarray(a, float), np.ones((PX, PX)))
TOP, LEFT, HORIZON = 144, 1, 228
VIEW = scene.H * PX

o = f.awake
views = [Paint(f, 'vw%d' % k, scene.picture(k)) for k in range(6)]
o.append(Win(LEFT, TOP, scene.W * PX, VIEW, [v.img(0, 0, 'v%d' % k, True) for k, v in enumerate(views)]))

# ---------- the road: bands that come nearer over four pictures ----------
ROWS = 48
r = np.arange(ROWS)[:, None] + .0
x = abs(np.arange(scene.W)[None, :] + .5 - scene.W / 2)
half = 1.6 + r * .60                                            # half the road, in squares
kerb = np.maximum(1, np.round(r * .085 + .3))
far = 64 / (r + 1.6)                                            # how far away a row is


def parts(phase):
    """land, light kerb with the middle line, dark kerb"""
    t = far * 1.75 + phase * 2 / PHASES
    band = (np.floor(t) % 2 == 0) | (r < 3)
    road, side = x < np.round(half), x < np.round(half) + kerb
    # the land fades to black towards you, which keeps most of the screen dark
    light = np.where(band, 1.0, .55) * np.clip(1.12 - r / 40, 0, 1)
    land = np.floor(light * 3 + np.tile(scene.BAYER, (ROWS // 4, scene.W // 4))) / 3 * ~side
    mark = (x < np.maximum(.6, np.round(r * .045))) & band & (r > 1) & (r < 38)            # not below the car
    return land, (side & ~road & band) | (road & mark), side & ~road & ~band


frames = [parts(p) for p in range(PHASES)]
cut = lambda a: a[:, 24:92]                                     # the kerbs leave the round screen before they get wider
land = Sheet(f, 'land').column([big(p[0]) for p in frames])
light = Sheet(f, 'kerb').column([big(cut(p[1] * 1.0)) for p in frames])
dark = Sheet(f, 'red').column([big(cut(p[2] * 1.0)) for p in frames])
RH = ROWS * PX
for n in range(2):
    o.append(Win(LEFT, HORIZON, scene.W * PX, RH, [Img(land.src, 0, 0, 'g%d%d' % (n, k), g[n], True) for k, g in enumerate(scene.GROUND)]))
o.append(Win(LEFT + 24 * PX, HORIZON, 68 * PX, RH, [Img(light.src, 0, 0, 'kl', '#FFFFFF'), Img(dark.src, 0, 0, 'kd', '#F03A3A')]))

# ---------- the car ----------
poses = [scene.car(0), scene.car(1)]
still = np.where(poses[0] == poses[1], poses[0], '')
body = Sheet(f, 'car', 480)
layers = []
for name, a in [('', still)] + [(str(i), np.where(poses[0] == poses[1], '', p)) for i, p in enumerate(poses)]:
    for c in scene.COLOURS:
        m = a == c
        if not m.any():
            continue
        ys, xs = np.where(m)
        # a colour in several places apart is cut in left and right halves, so that no window is mostly empty
        for side in ((0, 22), (22, 44)):
            q = m.copy()
            q[:, :side[0]] = q[:, side[1]:] = False
            if not q.any() or c in scene.WHOLE and side[0]:
                continue
            if c in scene.WHOLE:
                q = m
            ys, xs = np.where(q)
            x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
            key = body.add(c + name + str(side[0]), big(q[y0:y1, x0:x1]))
            layers.append((key, c, name, x0, y0, x1 - x0, y1 - y0))
body.pack()
CX, CY = 233 - scene.CW * PX // 2, 268
inner = []
flaps = {'0': [], '1': []}
for key, c, name, x0, y0, w, h in layers:
    id = ''
    if name:
        id = 'q%s%d' % (name, len(flaps[name]))
        flaps[name].append('#' + id)
    inner.append(Win(x0 * PX, y0 * PX, w * PX, h * PX, body.img(key, id, scene.COLOURS[c], name == '1')))
small = Strip(f, 'num', [big(np.pad(scene.bits(s), ((0, 0), (0, 1)))) for s in scene.SMALL])
inner.append(Win((scene.CW // 2 - 10) * PX, 20 * PX, 21 * PX, 5 * PX,
                 [Win(0, 0, small.w * 5, small.h, [small.win(i * small.w, 0, 0, 'p%d' % i, '#010101', True) for i in range(5)], id='pbox')]))
o.append(Win(CX, CY, scene.CW * PX, scene.CH * PX, inner, id='car'))

# ---------- date and time ----------
CHARS = '0123456789ADEFHIMNORSTUW'
font = Strip(f, 'txt', [big(np.pad(scene.bits(scene.LETTERS[c]), ((0, 0), (0, 1)))) for c in CHARS])
o.append(Win(233 - 3 * font.w, 18, 6 * font.w, font.h, [Win(i * font.w, 0, font.w, font.h, font.img(0, 'd%d' % i, '#FFC24A', True)) for i in range(6)], id='dbox'))
up, low = [], []
for b in scene.BIG + [None]:
    b = np.zeros((16, 11)) if b is None else b
    a, c = b.copy(), b.copy()
    a[10:], c[:10] = 0, 0
    up.append(big(a))
    low.append(big(c))
colon = np.zeros((16, 11))
colon[4:7, 0:3] = colon[10:13, 0:3] = 1
up[10], low[10] = big(colon * (np.arange(16)[:, None] < 10)), big(colon * (np.arange(16)[:, None] >= 10))
hi, lo = Strip(f, 'big', up), Strip(f, 'bigs', low)
TW = (4 * 11 + 2 * 1 + 3 + 2 * 2) * PX                          # squares: digits, gaps, the colon with its gaps
TX, TY = 233 - TW // 2, 62
AT = [0, 12, 30, 42]
inner = []
for x0, d in zip(AT, 'HhMm'):
    inner.append(Win(x0 * PX, 0, hi.w, hi.h, [hi.img(0, 'n' + d, '#FFFFFF', True), lo.img(0, 'n%ss' % d, '#FFB03A', True)]))
inner.append(Win(25 * PX, 0, 3 * PX, hi.h, [hi.img(10, '', '#FFFFFF'), lo.img(10, '', '#FFB03A')]))
o.append(Win(TX, TY, TW, hi.h, inner, id='time'))
o.append(Win(60, 60, 346, 346, tap='tour();'))

f.values = dict(CHARS=CHARS, TW=font.w, NW=hi.w, SW=small.w, VIEW=VIEW, RH=RH, TX=TX, CY=CY, AOD_MOVE=14, FLAP0=', '.join(flaps['0']), FLAP1=', '.join(flaps['1']))
f.js = """
    var place = -1, light = -1, shown = '', phase = 0, touring = 0, woke = 1;
    // one of six places, by day (8 to 17), at dawn and dusk, or by night (20 to 5)
    function view(p, l) {
      var k = '' + p + l;
      if (k == shown) return;
      if (shown != '') {
        show('#v' + shown.substr(0, 1), 0);
        show('#g' + (shown.substr(1, 1) == '2' ? 1 : 0) + shown.substr(0, 1), 0);
      }
      shown = k;
      sty('#v' + p, 'top', (-[[VIEW]] * l) + 'px');
      show('#v' + p, 1);
      sty(ground(), 'top', (-[[RH]] * phase) + 'px');
      show(ground(), 1);
    }
    function ground() { return '#g' + (shown.substr(1, 1) == '2' ? 1 : 0) + shown.substr(0, 1); }
    function here() {
      if (H < 0 || place < 0) return;
      light = H < 5 || H > 19 ? 2 : H < 8 || H > 16 ? 1 : 0;
      view(place, light);
    }
    var bump = [0, 0, -4, 0, 0, 0, 0, -4];
    function frame(n) {
      var i = n % 8;
      if (n >= animN) touring = 0;
      // a tap shows all six places on the way, starting with the next one
      if (touring && place >= 0) view((place + 1 + Math.floor(n / 10)) % 6, light);
      else here();
      phase = n % [[PHASES]];
      if (shown != '') sty(ground(), 'top', (-[[RH]] * phase) + 'px');
      sty('#kl', 'top', (-[[RH]] * phase) + 'px');
      sty('#kd', 'top', (-[[RH]] * phase) + 'px');
      sty('#car', 'top', ([[CY]] + (n < animN ? bump[i] : 0)) + 'px');
      i = n < animN && Math.floor(n / 2) % 2;
      show('[[FLAP0]]', !i);
      show('[[FLAP1]]', i);
    }
    function drive(n) {
      touring = 0;
      animGo(n, 80);
    }
    function tour() {
      touring = 1;
      animGo(60, 80);
      touring = 1;
    }
    function digit(id, n) {
      cell(id, [[NW]], n);
      cell(id + 's', [[NW]], n);
    }
    function setTime() {
      digit('#nH', HD);
      digit('#nh', hd);
      digit('#nM', MD);
      digit('#nm', md);
      // 9:41 has one digit less: slide the time to keep it in the middle
      sty('#time', 'left', ([[TX]] - (HD < 0 ? 24 : 0)) + 'px');
      if (!touring) here();
      if (woke) drive(24);
      else if (animT == null) drive(12);
      woke = 0;
    }
    function setDate() { txt('d', 6, DAY + ' ' + DD, 235); }
    // the steps are the number plate, and every 2,000 lead to a new place
    function setSteps() {
      var s = '' + STEPS, i;
      for (i = 0; i < 5; i++) cell('#p' + i, [[SW]], i < s.length ? +s.substr(i, 1) : -1);
      sty('#pbox', 'left', (2 * (5 - s.length) * 4) + 'px');
      place = STEPS >= 10000 ? 5 : Math.floor(STEPS / 2000);
      if (!touring) here();
    }
"""
f.values['PHASES'] = PHASES
f.off = """    woke = 1;
    // nothing of the old time is left for the next wake
    show('#nH', 0); show('#nh', 0); show('#nM', 0); show('#nm', 0);
    show('#nHs', 0); show('#nhs', 0); show('#nMs', 0); show('#nms', 0);"""

# ---------- always-on: outlines of the digits, and the car's lights on the road ----------
def outline(b):
    p = np.pad(b, 1)
    return b * (1 - (p[:-2, 1:-1] * p[2:, 1:-1] * p[1:-1, :-2] * p[1:-1, 2:]))


fine = lambda b: np.kron(np.asarray(b, float), np.ones((PX, PX))) * 1.0


def line(b):
    """a line of 2 px round the digit"""
    a = np.pad(np.kron(b, np.ones((PX, PX))), 2)
    keep = a.copy()
    for dx in (-2, 0, 2):
        for dy in (-2, 0, 2):
            keep = np.minimum(keep, np.roll(np.roll(a, dx, 1), dy, 0))
    return (a - keep)[2:-2, 2:-2]


thin = Strip(f, 'aod', [line(b) for b in scene.BIG] + [line(colon)])
a = f.asleep
a.append(Win(TX, TY + 20, TW, thin.h, [thin.win(x0 * PX, 0, 0, 'a' + d, '#B8B8B8', True) for x0, d in zip(AT, 'HhMm')] +
             [Win(25 * PX, 0, 3 * PX, thin.h, thin.img(10, '', '#8A6A30'))], id='abox'))
lamp = Sheet(f, 'lamp').column([big(np.pad(np.ones((3, 6)), 0))])
for x0 in (3, scene.CW - 9):
    a.append(Win(CX + x0 * PX, CY + 20 * PX, 24, 12, Img(lamp.src, 0, 0, '', '#8A2028')))
f.values['AW'] = thin.w
f.asleep_js = """
    function more() { setStyle('#abox', 'left', ([[TX]] - (!H24 && H % 12 < 10 && H % 12 ? 24 : 0)) + 'px'); }
"""
f.icons, f.icons_asleep = (406, 218), (240, 218)
f.write((17, 9, 7240))

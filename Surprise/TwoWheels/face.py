"""Two wheels: the hours turn on the left one, the minutes on the right, and the time is where their teeth meet.
`python face.py` writes the images and the screens."""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'kit'))
import ink
from kit import Face, Font, Img, Sheet, Strip, Win

BRASS, STEEL, WHITE, GREY, RUBY = '#F0B24A', '#8FB4D8', '#FFF6E4', '#A8ADB4', '#FF4658'
f = Face(HERE, 'zwgear01', 'ger1', 'Two wheels', 'Hours and minutes on two wheels that mesh', 'orange')

PITCH_R = 190                                   # where the teeth meet, from each wheel's centre
CXL, CXR, CY = 233 - PITCH_R, 233 + PITCH_R, 233
TEETH = 36
STEP = 2 * math.pi / TEETH                      # one tooth
FRAMES = 6


def wheel(cx, phase):
    """outline of the teeth, and the rings inside them, as lines on the whole screen"""
    pts = []
    for k in range(TEETH + 1):
        a = k * STEP + phase
        for da, r in ((-.27, -9), (-.13, 9), (.13, 9), (.27, -9)):
            pts.append((cx + (PITCH_R + r) * math.cos(a + da * STEP), CY + (PITCH_R + r) * math.sin(a + da * STEP)))
    return pts


def ring(cx, r, n=240):
    return [(cx + r * math.cos(2 * math.pi * i / n), CY + r * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def on_screen(line):
    out, run = [], []
    for p in line:
        if math.hypot(p[0] - 233, p[1] - 233) < 245:
            run.append(p)
        else:
            if len(run) > 1:
                out.append(run)
            run = []
    if len(run) > 1:
        out.append(run)
    return out


yy, xx = np.mgrid[0:466, 0:466] + .5
ROUND = np.clip(231 - np.hypot(xx - 233, yy - 233) + .5, 0, 1)

# the left wheel has a tooth on the line between the centres, the right one a gap
teeth = {}
for side, cx, phase, turn in (('l', CXL, 0, 1), ('r', CXR, math.pi + STEP / 2, -1)):
    teeth[side] = [ink.stroke(on_screen(wheel(cx, phase + turn * STEP * k / FRAMES)), 466, 466, 2.6) * ROUND for k in range(FRAMES)]

# the band of teeth in pieces, each with a row of FRAMES pictures
sheets = {}
pieces = {'l': [], 'r': []}
allp = Sheet(f, 'rim', 1000)
for side, cx in (('l', CXL), ('r', CXR)):
    for y0 in range(0, 466, 60):
        y1 = min(466, y0 + 60)
        cols = np.where(np.max([t[y0:y1] for t in teeth[side]], axis=0).max(axis=0) > .15)[0]
        if not len(cols):
            continue
        rows = np.where(np.max([t[y0:y1] for t in teeth[side]], axis=0).max(axis=1) > .15)[0]
        x0, x1, ya, yb = cols[0], cols[-1] + 1, y0 + rows[0], y0 + rows[-1] + 1
        pieces[side].append((x0, ya, x1 - x0, yb - ya))
        allp.add((side, len(pieces[side]) - 1), np.hstack([t[ya:yb, x0:x1] for t in teeth[side]]))
allp.pack()

# what doesn't move: the rings and the spokes' bosses
still = Sheet(f, 'ring', 480)
def cut(sheet, key, a, tile=None):
    c, r = np.where(a.max(axis=0) > .15)[0], np.where(a.max(axis=1) > .15)[0]
    sheet.add(key, a[r[0]:r[-1] + 1, c[0]:c[-1] + 1])
    return (c[0], r[0], c[-1] + 1 - c[0], r[-1] + 1 - r[0])
rings, RINGS = {'l': [], 'r': []}, {}
for side, cx in (('l', CXL), ('r', CXR)):
    pic = np.maximum(ink.stroke(on_screen(ring(cx, 170)), 466, 466, 1.6), ink.stroke(on_screen(ring(cx, 58)), 466, 466, 1.6)) * ROUND
    for i, (a, b) in enumerate(((60, 118), (118, 176), (176, 290), (290, 348), (348, 406))):
        part = np.zeros_like(pic)
        part[a:b] = pic[a:b]
        for j, (u, v) in enumerate(((0, 160), (160, 306), (306, 466))):
            q = np.zeros_like(part)
            q[:, u:v] = part[:, u:v]
            if q.max() > .15:
                k = (side, i, j)
                RINGS[k] = cut(still, k, q)
                rings[side].append(k)
still.add('ruby', np.clip(np.array([[min(1, max(0, 8.5 - abs(x - 8.5) - abs(y - 8.5) + .5)) for x in range(18)] for y in range(18)]), 0, 1))
still.pack()

# ---------- numbers ----------
g = ink.glyphs(2.9)
DW, DH, PEN = 38, 66, 7.4
CW = DW + 10
cells = lambda pen, k=1: [ink.stroke(ink.place(g[str(n)], 5, 5, DW, DH), CW, DH + 10, pen) * k for n in range(10)]
big, thin = Strip(f, 'num', cells(PEN)), Strip(f, 'aod', cells(2.2))
font = Font(f, 'txt', '0123456789ABCDEFGHIJLMNOPRSTUVWY,', 12, 18, 17, 2.6, 2.7, foot=3)

NUM_R = 121                                     # the numbers' circle on each wheel
SLOTS = ((2, 65), (1, 36), (-1, -36), (-2, -65))   # how many steps on, and where (degrees above the line)
SW, SH, SC = 20, 32, 40
turned = Sheet(f, 'turn', 1000)
slot = {}
for side, cx, sgn in (('l', CXL, 1), ('r', CXR, -1)):
    for step, deg in SLOTS:
        a = math.radians(-deg * 1.0)
        lean = a * sgn
        X, Y = cx + sgn * NUM_R * math.cos(a), CY + NUM_R * math.sin(a)
        rot = lambda x, y: (SC / 2 + x * math.cos(lean) - y * math.sin(lean), SC / 2 + x * math.sin(lean) + y * math.cos(lean))
        row = [ink.stroke(ink.place(g[str(n)], -SW / 2, -SH / 2, SW, SH, rot, 2), SC, SC, 3.4) * (1 if abs(step) == 1 else .8) for n in range(10)]
        key = (side, step)
        if (side, step) not in slot:
            turned.add(key, np.hstack(row))
        dx, dy = 14 * math.cos(lean), 14 * math.sin(lean)
        slot[key] = [(round(X - dx - SC / 2), round(Y - dy - SC / 2)), (round(X + dx - SC / 2), round(Y + dy - SC / 2))]
turned.pack()

o = f.awake
COL = {'l': BRASS, 'r': STEEL}
tids = {'l': [], 'r': []}
for side in 'lr':
    for k in rings[side]:
        o.append(Win(*RINGS[k], still.img(k, 'rg%s%d%d' % k, COL[side])))
for side in 'lr':
    for i, (x, y, w, h) in enumerate(pieces[side]):
        o.append(Win(x, y, w, h, allp.img((side, i), 't%s%d' % (side, i), COL[side])))
        tids[side].append((f"#t{side}{i}", int(allp.at[(side, i)][0]), int(w)))
for side in 'lr':
    for i, (step, _) in enumerate(SLOTS):
        for j in range(2):
            x, y = slot[(side, step)][j]
            o.append(Win(x, y, SC, SC, turned.img((side, step), 'n%s%d%d' % (side, i, j), COL[side], True)))
XS = {'H': 109, 'h': 157, 'M': 261, 'm': 309}
TY = CY - DH // 2 - 5
for d in 'HhMm':
    o.append(big.win(XS[d], TY, 0, 'n' + d, WHITE, True))
o.append(Win(224, 224, 18, 18, still.img('ruby', 'ruby', RUBY)))
o += [font.line('e', 6, 233, 44, WHITE), font.line('d', 3, 233, 68, GREY), font.line('p', 6, 233, 376, WHITE), font.line('q', 5, 233, 400, GREY)]
o.append(Win(83, 60, 300, 340, tap='turn();'))

f.values = dict(CHARS=font.chars, TW=font.w, CW=CW, AW=CW, AOD_MOVE=24, SC=SC, FRAMES=FRAMES, SLOTS=[s for s, _ in SLOTS],
                NX=str({s: [turned.at[(s, st)][0] for st, _ in SLOTS] for s in 'lr'}),
                TEETH=str([v for s in 'lr' for t in tids[s] for v in t]))
f.js = """
    // TEETH: for each piece of the rims its id, where its pictures start and how wide one is
    var SLOTS = [[SLOTS]], TEETH = [[TEETH]], NX = [[NX]];
    var woke = 1, lastM = -1;
    // both wheels turn by almost three teeth and come to rest, the numbers coming from above
    function frame(n) {
      var i, j = animN - n, k = j < 3 ? j : 2 * j - 2;       // how far from rest, slowing down
      k = (60 - k) % [[FRAMES]];
      for (i = 0; i < TEETH.length; i += 3) sty(TEETH[i], 'left', (-TEETH[i + 1] - TEETH[i + 2] * k) + 'px');
    }
    function turn() { animGo(5, 90); }
    // two digits in slot i of a side; a blank for the ten where there is none
    function pair(side, i, n, blank) {
      var t = Math.floor(n / 10), x = NX[side][i];
      sty('#n' + side + i + '0', 'left', (-x - [[SC]] * t) + 'px');
      show('#n' + side + i + '0', t > 0 || !blank);
      sty('#n' + side + i + '1', 'left', (-x - [[SC]] * (n % 10)) + 'px');
      show('#n' + side + i + '1', 1);
    }
    function setTime() {
      var i, h;
      cell('#nH', [[CW]], HD);
      cell('#nh', [[CW]], hd);
      cell('#nM', [[CW]], MD);
      cell('#nm', [[CW]], md);
      for (i = 0; i < 4; i++) {
        h = (H + SLOTS[i] + 24) % 24;
        if (!H24) h = (h % 12) || 12;
        pair('l', i, h, !H24);
        pair('r', i, (M + SLOTS[i] + 60) % 60, 0);
      }
      if (woke || lastM != M) turn();
      woke = 0;
      lastM = M;
    }
    function setDate() { txt('d', 3, DAY, 233); txt('e', 6, DD + ' ' + MON, 233); }
    function setSteps() { txt('p', 6, thousands(STEPS), 233); txt('q', 5, 'STEPS', 233); }
"""
f.off = "    woke = 1;\n    show('#nH', 0);\n    show('#nh', 0);\n    show('#nM', 0);\n    show('#nm', 0);"

# ---------- always-on: the time, and the few teeth that meet ----------
a = f.asleep
dim = Sheet(f, 'dim', 400)
box = {}
for side, cx, phase in (('l', CXL, 0), ('r', CXR, math.pi + STEP / 2)):
    pic = np.maximum(ink.stroke(on_screen(wheel(cx, phase)), 466, 466, 1.3), ink.stroke(on_screen(ring(cx, 170)), 466, 466, 1.5) * .7) * ROUND
    keep = np.zeros_like(pic)
    keep[90:376] = pic[90:376]
    keep[CY - 40:CY + 40] = 0
    for i, (u, v) in enumerate(((90, 193), (273, 376))):
        q = np.zeros_like(keep)
        q[u:v] = keep[u:v]
        box[(side, i)] = cut(dim, (side, i), q)
dim.pack()
for k, b in box.items():
    a.append(Win(*b, dim.img(k, '', '#8E6A30' if k[0] == 'l' else '#58708A')))
for d in 'HhMm':
    a.append(thin.win(XS[d], TY, 0, 'a' + d, '#C0B9AA', True))
f.asleep_js = "    function more() {}\n"
f.icons, f.icons_asleep = (18, 218), (420, 218)
f.write((10, 9, 7240))

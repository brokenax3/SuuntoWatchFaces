"""Munch: a creature that eats the minutes. When one is over it chews twice and the next is in its mouth. Its left eye
looks where the hour hand would point, its right eye where the minute hand would. `python face.py` writes the images and the screens."""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'kit'))
import ink
from kit import Face, Font, Img, Sheet, Strip, Win

WHITE, GREY, GOLD, PINK, BLACK = '#FFFFFF', '#A8ADB4', '#FFD24A', '#FF6F91', '#010101'
f = Face(HERE, 'zwmunc01', 'mun1', 'Munch', 'It eats every minute, and its eyes point where the hands would', 'orange')

EYE = {'l': (147, 160), 'r': (319, 160)}
ER, EW = 56, 124                                # an eye: radius and window
IW, REACH = 52, 25                              # the iris: window, and how far it goes from the middle
E = EW / 2
yy, xx = np.mgrid[0:EW, 0:EW] + .5
inside = np.clip(ER - np.hypot(xx - E, yy - E) + .5, 0, 1)
rim = ink.stroke([ink.arc(E, E, ER, ER, 0, 360, n=90)], EW, EW, 5)
LID = 52                                        # where a heavy lid ends
half = np.maximum(ink.stroke([ink.arc(E, E, ER, ER, -10.3, 190.3, n=60)], EW, EW, 5),
                  ink.stroke([[(E - ER * .98, LID), (E + ER * .98, LID)]], EW, EW, 6))
shut = ink.stroke([ink.arc(E, E - 26, 52, 52, 22, 158, n=40)] +
                  [[(E + 52 * math.cos(math.radians(a)), E - 26 + 52 * math.sin(math.radians(a))),
                    (E + 66 * math.cos(math.radians(a)), E - 26 + 66 * math.sin(math.radians(a)))] for a in (40, 65, 90, 115, 140)], EW, EW, 5)
eyes = Strip(f, 'eye', [rim, half, shut])
cover = Strip(f, 'lid', [inside * (yy < LID)])
I = IW / 2
def star(r, k):
    pts = [(I + (r if i % 2 == 0 else r * .45) * math.sin(math.pi * i / 5), I - (r if i % 2 == 0 else r * .45) * math.cos(math.pi * i / 5)) for i in range(11)]
    yy, xx = np.mgrid[0:IW * 4, 0:IW * 4] / 4 + .125
    ins = np.zeros((IW * 4, IW * 4), bool)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        with np.errstate(divide='ignore', invalid='ignore'):
            ins ^= ((y0 > yy) != (y1 > yy)) & (xx < (x1 - x0) * (yy - y0) / (y1 - y0) + x0)
    return ins.reshape(IW, 4, IW, 4).mean((1, 3)) * k
disc = ink.stroke([[(I, I)]], IW, IW, 48)
hole = ink.stroke([[(I, I)]], IW, IW, 25)
glint = ink.stroke([[(I + 6, I - 7)]], IW, IW, 8)
iris = Strip(f, 'iris', [np.maximum(np.clip(disc - hole, 0, 1) * np.where(np.hypot(*(np.mgrid[0:IW, 0:IW] + .5 - I)) > 20, 1, .7), glint), star(25, 1)])

# ---------- brows, nose ----------
BW, BH = 104, 44
brow = lambda a, b, c: [[(8 + 88 * t, a * (1 - t) ** 2 + 2 * b * t * (1 - t) + c * t * t) for t in [i / 16 for i in range(17)]]]
BROWS = [brow(34, 26, 14), brow(27, 20, 22), brow(25, 5, 18), brow(24, -14, 20)]     # the left brow, from glum to delighted
flip = lambda ls: [[(BW - x, y) for x, y in l] for l in ls]
brows = Strip(f, 'brow', [ink.stroke(b, BW, BH, 9) for b in BROWS] + [ink.stroke(flip(b), BW, BH, 9) for b in BROWS])

# ---------- the mouth ----------
UP = lambda t: 262 - 30 * t * t + 4
LOW = lambda t: 236 + 172 * (1 - abs(t) ** 4.2) if abs(t) < 1 else 236
MX = 176
upper = [(233 + MX * t, UP(t)) for t in [i / 40 for i in range(-40, 41)]]
lower = [(233 + MX * t, LOW(t)) for t in [i / 60 for i in range(-60, 61)]]
corner = [ink.arc(233 + s * (MX - 2), 236, s * 11, 19, -65, 65) for s in (-1, 1)]
def fang(x, y, w, h):
    return [(x - w, y), (x, y + h), (x + w, y)]
fangs = [fang(233 + s * 133, UP(133 / MX), 10, 22) for s in (-1, 1)] + [fang(233 + s * 24, LOW(24 / MX), 9, -17) for s in (-1, 1)]
lips = ink.stroke([upper, lower] + corner, 466, 466, 6)
lips = np.maximum(lips, ink.stroke(fangs, 466, 466, 4) * .7)
# chewing: the mouth shut, a zigzag of teeth between the cheeks
SHUT = lambda t: 312 - 54 * t * t
zig = [(233 + 150 * t, SHUT(t) + (9 if i % 2 else -9)) for i, t in enumerate([j / 11 for j in range(-11, 12)])]
bite = ink.stroke([zig] + [[(x + s * 24, y + 22) for x, y in ink.arc(233 + s * 130, 236, s * 11, 19, -65, 65)] for s in (-1, 1)], 466, 466, 6)
mouth = Sheet(f, 'lip', 420)
LIPS = []
for i, (x0, y0, x1, y1) in enumerate(((40, 215, 233, 275), (233, 215, 426, 275), (40, 275, 140, 400), (326, 275, 426, 400), (140, 350, 326, 410))):
    q = lips[y0:y1, x0:x1]
    c, r = np.where(q.max(axis=0) > .15)[0], np.where(q.max(axis=1) > .15)[0]
    mouth.add(i, q[r[0]:r[-1] + 1, c[0]:c[-1] + 1])
    LIPS.append((x0 + int(c[0]), y0 + int(r[0]), int(c[-1] - c[0]) + 1, int(r[-1] - r[0]) + 1))
q = bite[230:340, 50:416]
mouth.add('bite', q)
mouth.add('nose', ink.stroke([[(6, 6), (4, 12)], [(26, 6), (28, 12)]], 32, 18, 6))
mouth.pack()

# ---------- the time ----------
g = ink.glyphs(2.9)
DW, DH, PEN = 42, 74, 10
TW, TH = 56, 88
cells = lambda pen: [ink.stroke(ink.place(g[str(n)], 7, 7, DW, DH), TW, TH, pen) for n in range(10)]
teeth, thin = Strip(f, 'num', cells(PEN)), Strip(f, 'aod', cells(2.4))
font = Font(f, 'txt', '0123456789ABCDEFGHIJLMNOPRSTUVWY,Z', 12, 18, 17, 2.7, 2.7, foot=3)

XS = {'H': 108, 'h': 166, 'M': 244, 'm': 302}
TY = 271

o = f.awake
for k, (x, y) in EYE.items():
    X, Y = x - EW // 2, y - EW // 2
    o.append(Win(X, Y, EW, EW, Win(EW // 2 - IW // 2, EW // 2 - IW // 2, IW, IW, [iris.img(0, 'ir' + k, 't-color', True), iris.img(1, 'st' + k, GOLD, True)], id='ey' + k)))
    o.append(Win(X, Y, EW, LID, cover.img(0, 'co' + k, BLACK, True)))
    o.append(eyes.win(X, Y, 0, 'rim' + k, WHITE))
o += [brows.win(147 - BW // 2 - 4, 56, 0, 'brl', 't-color'), brows.win(319 - BW // 2 + 4, 56, 4, 'brr', 't-color')]
for i, b in enumerate(LIPS):
    o.append(Win(*b, mouth.img(i, 'lip%d' % i, 't-color', True)))
o.append(Win(50, 230, 366, 110, mouth.img('bite', 'bite', 't-color', True)))
o.append(Win(217, 226, 32, 18, mouth.img('nose', 'nose', 't-color')))
for d in 'HhMm':
    o.append(teeth.win(XS[d], TY, 0, 'n' + d, WHITE, True))
o += [font.line('d', 6, 233, 30, GREY), font.line('p', 6, 233, 417, WHITE)]
o.append(Win(83, 60, 300, 340, tap='chew();'))

f.values = dict(CHARS=font.chars, TW=font.w, CW=TW, AW=TW, AOD_MOVE=22, EW=EW, BW=BW, MIDDLE=EW // 2 - IW // 2, REACH=REACH)
f.js = """
    var woke = 1, lastM = -1, mode = 0, open = -1;
    // an eye: 0 open, 1 heavy, 2 shut
    function eye(k, s) {
      sty('#rim' + k, 'left', (-[[EW]] * s) + 'px');
      show('#co' + k, s == 1);
      show('#ir' + k, s < 2 && STEPS < 10000);
      show('#st' + k, s < 2 && STEPS >= 10000);
    }
    // looks as far as r of the way to where a hand at this part of the round would point
    function look(k, turn, r, low) {
      var a = 2 * Math.PI * turn;
      var y = -r * [[REACH]] * Math.cos(a);
      if (low && y < 12) y = 12;              // under a heavy lid
      put('#ey' + k, [[MIDDLE]] + r * [[REACH]] * Math.sin(a), [[MIDDLE]] + y);
    }
    // the mouth open with the time in it, or shut
    function mouth(on) {
      if (on != open) {
        show('#lip0, #lip1, #lip2, #lip3, #lip4', on);
        show('#bite', !on);
        open = on;
      }
      cell('#nH', [[CW]], on ? HD : -1);
      cell('#nh', [[CW]], on ? hd : -1);
      cell('#nM', [[CW]], on ? MD : -1);
      cell('#nm', [[CW]], on ? md : -1);
    }
    // mode 0, a wake: it blinks, looks straight at you, then at the time. 1, a new minute or a tap: it chews twice, one
    // eye shut. Heavy lids from 22 to 6
    var LIDS = [2, 2, 1, 0, 0, 0, 0, 0, 0], AWAY = [0, 0, 0, 0, 0, 0.35, 0.8, 1.1, 1.05], CHEW = [0, 0, 1, 0, 0];
    function frame(n) {
      var all = n >= animN, tired = H >= 22 || H < 6 ? 1 : 0, r = all || mode ? 1 : AWAY[n], s = all ? 0 : mode ? 2 : LIDS[n];
      if (s < tired) s = tired;
      mouth(all || !mode ? 1 : CHEW[n]);
      look('l', (H % 12) / 12 + M / 720, r, tired);
      look('r', M / 60, r, tired);
      eye('l', mode && !all ? tired : s);
      eye('r', s);
    }
    function chew() {
      mode = 1;
      animGo(5, 130);
    }
    function setTime() {
      if (woke) {
        mode = 0;
        animGo(9, 90);
      } else if (lastM != M) chew();
      else if (animT == null) frame(animN);
      woke = 0;
      lastM = M;
    }
    function setDate() { txt('d', 6, DAY + ' ' + DD, 233); }
    // the brows go up with the steps, and from 10,000 on it sees stars
    function setSteps() {
      var b = STEPS < 2500 ? 0 : STEPS < 5000 ? 1 : STEPS < 10000 ? 2 : 3;
      txt('p', 6, thousands(STEPS), 233);
      sty('#brl', 'left', (-[[BW]] * b) + 'px');
      sty('#brr', 'left', (-[[BW]] * (b + 4)) + 'px');
      if (H >= 0 && animT == null) frame(animN);
    }
"""
f.off = "    woke = 1;\n    show('#nH', 0);\n    show('#nh', 0);\n    show('#nM', 0);\n    show('#nm', 0);\n    eye('l', 2);\n    eye('r', 2);"

# ---------- always-on: asleep, with the time still in its teeth ----------
a = f.asleep
# in the watch's colour at a third of its strength
nap = Sheet(f, 'nap', 420)
q = ink.stroke([[(183 + MX * t, 6 + 56 * (1 - abs(t) ** 2.4)) for t in [i / 40 for i in range(-40, 41)]]], 366, 70, 2.4) * .34
nap.add('smile', q)
nap.add('eye', np.clip(shut[56:112], 0, 1) * .34)
nap.pack()
for k, (x, y) in EYE.items():
    a.append(Win(x - EW // 2, y - EW // 2 + 64, EW, 56, nap.img('eye', '', 't-color')))
a.append(Win(50, 338, 366, 70, nap.img('smile', '', 't-color')))
for d in 'HhMm':
    a.append(thin.win(XS[d], 254, 0, 'a' + d, '#C4C4C4', True))
z = font.chars.index('Z')
for x, y in ((330, 92), (350, 70)):
    a.append(font.win(x, y, z, '', '#6E7A84'))
f.asleep_js = "    function more() {}\n"
f.icons, f.icons_asleep = (6, 218), (390, 218)
f.write((10, 9, 7240))

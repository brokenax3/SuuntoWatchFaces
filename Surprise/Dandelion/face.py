"""Dandelion clock: sixty seeds, and one flies off every minute. `python face.py` writes the images and the screens."""
import math
import os
import random
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'kit'))
import ink
from kit import Face, Font, Img, Sheet, Strip, Win

WHITE, SEED, GREEN, GREY, GOLD, BROWN = '#F6F2E4', '#E9EEF6', '#7CC46A', '#A8ADB4', '#FFD24A', '#C79A62'
CX, CY, R = 233, 148, 100                       # the head: centre, and how far out the tufts sit
HAIR = 25
f = Face(HERE, 'zwdand01', 'dnd1', 'Dandelion', 'Sixty seeds, and one flies off every minute', 'green')
random.seed(4)

# ---------- the head, in three dimensions: 60 seeds spread evenly over the near half of a ball ----------
def basis(d):
    a = (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0)
    u = np.cross(d, a)
    u /= np.linalg.norm(u)
    return u, np.cross(d, u)


seeds = []
for i in range(60):
    z = 1 - (i + .5) / 60 * .97
    t = i * math.pi * (3 - math.sqrt(5)) + .4
    r = math.sqrt(1 - z * z)
    d = np.array([r * math.cos(t), r * math.sin(t), z])
    u, v = basis(d)
    p = d * R
    turn = random.random()
    hairs = []
    for k in range(11):
        a = 2 * math.pi * (k + turn) / 11
        q = p + HAIR * (d * .42 + .9 * (u * math.cos(a) + v * math.sin(a))) * random.uniform(.88, 1.06)
        hairs.append([(CX + p[0], CY + p[1]), (CX + q[0], CY + q[1])])
    stalk = [[(CX + p[0] * .62, CY + p[1] * .62), (CX + p[0], CY + p[1])]] if r > .75 else []
    # the wind comes from the left: the far right goes first, with a little chance in it
    seeds.append(dict(hairs=hairs, stalk=stalk, go=-(p[0] * .95 - p[1] * .30) + random.uniform(-16, 16)))
seeds.sort(key=lambda s: s['go'])

tufts = Sheet(f, 'tuft', 480)
for i, s in enumerate(seeds):
    pts = [c for l in s['hairs'] + s['stalk'] for c in l]
    x0, y0 = int(min(p[0] for p in pts)) - 2, int(min(p[1] for p in pts)) - 2
    x1, y1 = int(max(p[0] for p in pts)) + 3, int(max(p[1] for p in pts)) + 3
    mv = lambda ls: [[(x - x0, y - y0) for x, y in l] for l in ls]
    a = np.maximum(ink.stroke(mv(s['hairs']), x1 - x0, y1 - y0, 1.15) * .72, ink.stroke(mv(s['stalk']), x1 - x0, y1 - y0, 1.5) * .5)
    dot = ink.stroke(mv([s['hairs'][0][:1]]), x1 - x0, y1 - y0, 3.4)
    tufts.add(i, np.maximum(a, dot))
    s['box'] = (x0, y0, x1 - x0, y1 - y0)
tufts.pack()

# a seed on its way, leaning three ways
FW, FH = 48, 56
fly = []
for lean in (-18, 4, 22):
    a = math.radians(lean)
    rot = lambda x, y: (FW / 2 + x * math.cos(a) - y * math.sin(a), 26 + x * math.sin(a) + y * math.cos(a))
    hairs = [[rot(0, 0), rot(22 * math.sin(math.radians(b)), -20 * math.cos(math.radians(b)))] for b in range(-75, 76, 15)]
    body = ink.stroke([[rot(0, 0), rot(0, 20)]], FW, FH, 1.2) * .8
    fly.append(np.maximum(np.maximum(ink.stroke(hairs, FW, FH, 1.2) * .85, body), ink.stroke([[rot(0, 20), rot(0, 25)]], FW, FH, 3.6)))
flyers = Strip(f, 'fly', fly)

# ---------- stem, core, ground ----------
parts = Sheet(f, 'part', 300)
SX, SY, SW, SH = 205, CY, 56, 290
stem = [[(28 + 7 * math.sin((y - 8) / SH * 4.4), y) for y in range(10, SH - 4, 4)]]
parts.add('stem', ink.stroke(stem, SW, SH, 4.2) * .86)
core = np.zeros((34, 34))
for i in range(26):
    a, r = i * 2.39996, 2.7 * math.sqrt(i)
    core = np.maximum(core, ink.stroke([[(17 + r * math.cos(a), 17 + r * math.sin(a))]], 34, 34, 2.6 if i % 3 else 3.4) * (1 if i % 3 else .7))
parts.add('core', core)
BW, BH = 22, 38                                 # a flower: green parts, then petals
def leaf(x, y, dx, dy, bend):
    return [(x + dx * t, y + dy * t + bend * math.sin(math.pi * t)) for t in [i / 8 for i in range(9)]]
parts.add('sprout', ink.stroke([leaf(11, 36, -8, -8, -3), leaf(11, 36, 8, -8, -3)], BW, BH, 2.2) * .7)
parts.add('green', ink.stroke([leaf(11, 36, -9, -8, -3), leaf(11, 36, 9, -8, -3), [(11, 36), (11, 14)]], BW, BH, 2.4))
petals = [[(11, 10), (11 + 9 * math.cos(math.radians(b)), 10 + 9 * math.sin(math.radians(b)) * .8)] for b in range(0, 360, 24)]
parts.add('petal', np.maximum(ink.stroke(petals, BW, 20, 1.6), ink.stroke([[(11, 10)]], BW, 20, 9) * .7))
parts.pack()

# ---------- lettering ----------
DW, DH, PEN = 44, 78, 5
g = ink.glyphs(2.3)
CW = DW + 8
def digits(pen, k=1):
    return [ink.stroke(ink.place(g[str(n)], 4, 4, DW, DH), CW, DH + 8, pen) * k for n in range(10)]
big, thin = Strip(f, 'num', digits(PEN)), Strip(f, 'aod', digits(2.2))
font = Font(f, 'txt', '0123456789ABCDEFGHIJLMNOPRSTUVWY,', 12, 18, 17, 2.6, 2.4, foot=3)

XS = [106, 162, 257, 313]
TY = 282
LX, RX = 162, 311                               # middle of the two small lines
FLOWERS = [(x, 398 + round((1 - ((x + 11 - 233) / 126) ** 2) * 8)) for x in (116, 138, 160, 182, 204)]
FLOWERS += [(466 - 22 - x, y) for x, y in FLOWERS[::-1]]

o = f.awake
o.append(Win(SX, SY, SW, SH, parts.img('stem', 'stem', GREEN)))
for i, s in enumerate(seeds):
    o.append(Win(*s['box'], tufts.img(i, 's%d' % i, SEED, True)))
o.append(Win(CX - 17, CY - 17, 34, 34, parts.img('core', 'core', BROWN)))
for i in range(3):
    o.append(Win(0, 0, FW, FH, flyers.img(i, 'fly%d' % i, SEED, True), id='air%d' % i))
for x, n in zip(XS, 'HhMm'):
    o.append(big.win(x, TY, 0, 'n' + n, WHITE, True))
o += [font.line('d', 6, LX, 372, GREY), font.line('p', 6, RX, 372, WHITE)]
for i, (x, y) in enumerate(FLOWERS):
    o.append(Win(x, y, BW, BH, [parts.img('sprout', 'gs%d' % i, GREEN, True), parts.img('green', 'gg%d' % i, GREEN, True)]))
    o.append(Win(x, y, BW, 20, parts.img('petal', 'gp%d' % i, GOLD, True)))
o.append(Win(83, 30, 300, 340, tap='fly();'))

f.values = dict(CHARS=font.chars, TW=font.w, CW=CW, LX=LX, RX=RX, AW=CW, AOD_MOVE=24, CX=CX, CY=CY, FW=FW, FH=FH,
                AT=str([round(v) for s in seeds for v in (s['box'][0] + s['box'][2] / 2, s['box'][1] + s['box'][3] / 2)]))
f.js = """
    // the order in which the seeds leave is the order of their windows, s0 first; AT has the middle of each, x and y
    var AT = [[AT]];
    var gone = -1, woke = 1, from = [0, 0, 0];
    function setSeeds() {
      var i;
      if (gone == M) return;
      for (i = 0; i < 60; i++) if (gone < 0 || (i < M) != (i < gone)) show('#s' + i, i >= M);
      gone = M;
    }
    // three seeds sail off to the right: the last one to leave, and two that left just before
    function frame(n) {
      var i, t, x, y, on;
      for (i = 0; i < 3; i++) {
        t = n - i * 3;
        on = M > i && n < animN && t >= 0;
        if (on) {
          x = AT[2 * (M - 1 - i)] - [[FW]] / 2 + t * (6 + t * 1.3);
          y = AT[2 * (M - 1 - i) + 1] - 26 - t * (3 + i) + 9 * Math.sin(t * 0.8 + i * 2);
          if (x > 430 || y < -40) on = 0;
          else put('#air' + i, x, y);
        }
        if (on) sty('#fly' + i, 'left', (-[[FW]] * ((n + i) % 6 < 2 ? 0 : (n + i) % 6 < 4 ? 1 : 2)) + 'px');
        show('#fly' + i, on);
      }
    }
    function fly() { if (M > 0) animGo(17, 80); }
    function setTime() {
      var was = gone;
      cell('#nH', [[CW]], HD);
      cell('#nh', [[CW]], hd);
      cell('#nM', [[CW]], MD);
      cell('#nm', [[CW]], md);
      setSeeds();
      if (woke || was != M) fly();
      woke = 0;
    }
    function setDate() { txt('d', 6, DAY + ' ' + DD, [[LX]]); }
    function setSteps() {
      var i;
      txt('p', 6, thousands(STEPS), [[RX]]);
      for (i = 0; i < 10; i++) {
        show('#gs' + i, STEPS < 1000 * (i + 1));
        show('#gg' + i, STEPS >= 1000 * (i + 1));
        show('#gp' + i, STEPS >= 1000 * (i + 1));
      }
    }
"""
f.off = "    woke = 1;\n    show('#nH', 0);\n    show('#nh', 0);\n    show('#nM', 0);\n    show('#nm', 0);"

# ---------- always-on: the time, a stem, and a tuft for every five minutes that are left ----------
puff = Sheet(f, 'puff', 200)
puff.add('t', np.maximum(ink.stroke([[(15, 15), (15 + 13 * math.cos(k * math.pi / 4.5), 15 + 13 * math.sin(k * math.pi / 4.5))] for k in range(9)], 30, 30, 1.1) * .7,
                         ink.stroke([[(15, 15)]], 30, 30, 3)))
puff.add('s', ink.stroke([[(6, 2), (6, 200)]], 12, 200, 1.4))
puff.pack()
a = f.asleep
a.append(Win(227, CY + 10, 12, 200, puff.img('s', '', '#4E8A42')))
for k in range(12):
    t = math.radians(-90 + 30 * k + 15)
    a.append(Win(CX - 15 + 62 * math.cos(t), CY + 14 - 15 + 62 * math.sin(t), 30, 30, puff.img('t', 'w%d' % k, '#9AA4B4', True)))
for x, n in zip(XS, 'HhMm'):
    a.append(thin.win(x, TY - 6, 0, 'a' + n, '#B9B6AA', True))
f.asleep_js = """
    // twelve tufts at the hour, going round clockwise as the seeds do
    function more() {
      var k;
      for (k = 0; k < 12; k++) show('#w' + k, M < 5 * (k + 1));
    }
"""
f.icons, f.icons_asleep = (440, 218), (400, 218)
f.write((10, 9, 7240))

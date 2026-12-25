"""Ribbon: the time folded from two striped ribbons, a warm one for the hours and a cool one for the minutes.
`python face.py` writes the images and the screens."""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'kit'))
import ink
from kit import Face, Font, Strip, Win

f = Face(HERE, 'zwribn01', 'rib1', 'Ribbon', 'The time, folded from two striped ribbons', 'orange')
W, H, HW = 158, 157, 21.5                        # a digit's cell, and half the ribbon
L, R, T, B = HW + 3, W - HW - 3, HW + 1, H - HW - 1
CX, CY = W / 2, H / 2
SS = 4


def turn(*pts):
    """a line through points; (x, y, r) rounds the corner there"""
    out = []
    for i, p in enumerate(pts):
        if len(p) == 2:
            out.append(p)
            continue
        x, y, r = p
        (ax, ay), (bx, by) = pts[i - 1][:2], pts[i + 1][:2]
        da, db = math.hypot(ax - x, ay - y), math.hypot(bx - x, by - y)
        ua, ub = ((ax - x) / da, (ay - y) / da), ((bx - x) / db, (by - y) / db)
        half = math.acos(max(-1, min(1, ua[0] * ub[0] + ua[1] * ub[1]))) / 2
        d = r / math.tan(half)
        cx, cy = x + (ua[0] + ub[0]) / math.hypot(ua[0] + ub[0], ua[1] + ub[1]) * r / math.sin(half), y + (ua[1] + ub[1]) / math.hypot(ua[0] + ub[0], ua[1] + ub[1]) * r / math.sin(half)
        s, e = (x + ua[0] * d, y + ua[1] * d), (x + ub[0] * d, y + ub[1] * d)
        a0, a1 = math.atan2(s[1] - cy, s[0] - cx), math.atan2(e[1] - cy, e[0] - cx)
        while a1 - a0 > math.pi: a1 -= 2 * math.pi
        while a1 - a0 < -math.pi: a1 += 2 * math.pi
        out += [(cx + r * math.cos(a0 + (a1 - a0) * k / 24), cy + r * math.sin(a0 + (a1 - a0) * k / 24)) for k in range(25)]
    return out


def ring(x0, y0, x1, y1, r):
    """clockwise, closed, from the middle of the foot"""
    m = (x0 + x1) / 2
    return turn((m, y1), (x0, y1, r), (x0, y0, r), (x1, y0, r), (x1, y1, r), (m, y1))


back = lambda l: l[::-1]
half_turn = lambda ls: [[(W - x, H - y) for x, y in l] for l in ls]
r1 = (CY - T) / 2 - .01                         # the two loops of an 8 and a 3
r5 = (B - CY + 8) / 2 - .01
six = [ring(L, CY - 11, R, B, 30), turn((L, B - 34), (L, T, 52), (R + 4, T))]
DIGITS = [
    [ring(L, T, R, B, 48)],
    [turn((CX - 48, T + 40), (CX + 4, T - 12)), [(CX + 4, 0), (CX + 4, H)]],
    [turn((L, T + 34), (L, T, 30), (R, T, 34), (R, CY + 2, 30), (L - 12, B + 6)), [(0, B), (W, B)]],
    [turn((L - 6, T), (R, T, r1), (R, CY, r1), (CX - 26, CY)), turn((CX - 26, CY), (R, CY, r1), (R, B, r1), (L - 6, B))],
    [back(turn((L + 6, 0), (L + 6, CY + 26, 26), (W, CY + 26))), [(R - 14, 34), (R - 14, H)]],
    [back(turn((R + 14, T), (L, T, 26), (L, CY + 10))), turn((3, CY - 8), (R, CY - 8, r5), (R, B, r5), (L - 10, B))],
    six,
    [turn((0, T), (R + 2, T, 24), (CX - 22, H + 8))],
    [ring(L, CY, R, B, r1), ring(L + 5, T, R - 5, CY, r1)],
    half_turn(six),
]


def digit(strokes):
    """which stripe (1 to 4) each point has; a later stroke lies over an earlier one, with a thin dark edge"""
    lab = np.zeros((H * SS, W * SS), 'uint8')
    yy, xx = np.mgrid[0:H * SS, 0:W * SS]
    xx, yy = (xx + .5) / SS, (yy + .5) / SS
    for line in strokes:
        line = ink.dense(line, 2)
        for (x0, y0), (x1, y1) in zip(line, line[1:]):
            d = math.hypot(x1 - x0, y1 - y0)
            if d < 1e-6:
                continue
            m = HW + 6
            a, b = max(0, int((min(x0, x1) - m) * SS)), int((max(x0, x1) + m) * SS)
            c, e = max(0, int((min(y0, y1) - m) * SS)), int((max(y0, y1) + m) * SS)
            X, Y = xx[c:e, a:b] - x0, yy[c:e, a:b] - y0
            ux, uy = (x1 - x0) / d, (y1 - y0) / d
            t, s = X * ux + Y * uy, X * uy - Y * ux          # along, and to the left of the way it goes
            on = (t > -1.3) & (t < d + 1.3) & (abs(s) < HW + 3.2)
            v = (s + HW) / (2 * HW) * 4
            band = np.where((v >= 0) & (v < 4), np.floor(v) + 1, 0)
            band[abs(v - np.round(v)) < .055] = 0
            sub = lab[c:e, a:b]
            sub[on] = band[on]
    return [(lab == k).reshape(H, SS, W, SS).mean((1, 3)) for k in (1, 2, 3, 4)]


cells = [digit(d) for d in DIGITS]
stripes = [Strip(f, 's%d' % k, [c[k] for c in cells]) for k in range(4)]
WARM = ['#FFD9A0', '#FFB400', '#FF6A13', '#E0263C']
COOL = ['#D6F5E3', '#2FD6B5', '#1E8FEA', '#5A48E0']

font = Font(f, 'txt', "0123456789,ADEFHIMNORSTUW", 12, 18, 17, 3.6, 2.7, foot=3)
AW, AH = 62, 108
thin = Strip(f, 'aod', [ink.stroke(ink.place(ink.glyphs(2.7)[str(n)], 5, 5, AW, AH), AW + 10, AH + 10, 2.4) for n in range(10)])

o = f.awake
X0, X1, Y0, Y1 = 233 - W - 3, 233 + 3, 233 - 15 - H, 233 + 15
for d, x, y, colours in (('H', X0, Y0, WARM), ('h', X1, Y0, WARM), ('M', X0, Y1, COOL), ('m', X1, Y1, COOL)):
    o.append(Win(x, y, W, H, [stripes[k].img(0, 'n%s%s' % (d, k if k else ''), colours[k], True) for k in range(4)], id='b' + d))
o += [font.line('d', 6, 170, 222, '#FFFFFF'), font.line('p', 6, 296, 222, '#FFB400')]
o.append(Win(60, 60, 346, 346, tap='unroll();'))

f.values = dict(CHARS=font.chars, TW=font.w, DW=W, AW=AW + 10, AOD_MOVE=16, X1=X1, MID=233 - W // 2)
f.js = """
    // a digit is four stripes, one window each, that move together; they come in one after another
    var IDS = ['H', 'h', 'M', 'm'], now = [-1, -1, -1, -1], from = [0, 0, 0, 0], woke = 1;
    function stripe(i, k, n) { cell('#n' + IDS[i] + (k || ''), [[DW]], n); }
    function frame(n) {
      var i, k;
      for (i = 0; i < 4; i++) for (k = 0; k < 4; k++) stripe(i, k, k == 3 || n > from[i] + 5 - k ? now[i] : -1);
    }
    // the outer stripe is there at once, so that the time can be read from the first moment
    function unroll() {
      from = [-3, -2, -1, 0];
      animGo(6, 70);
    }
    function setTime() {
      var d = [HD, hd, MD, md], i, c = 0;
      for (i = 3; i >= 0; i--) {
        // a new digit unrolls; the others stay as they are
        from[i] = d[i] == now[i] ? -9 : -3;
        now[i] = d[i];
      }
      // 9:41 has one digit less: the hour goes to the middle
      sty('#bh', 'left', (HD < 0 ? [[MID]] : [[X1]]) + 'px');
      if (woke) unroll();
      else animGo(4, 70);
      woke = 0;
    }
    // the date and the steps in one line, centred together
    function line() {
      var d = DAY + ' ' + DD, p = thousands(STEPS < 0 ? 0 : STEPS), a = d.length, b = p.length, x = 233 - (a + b) * [[TW]] / 2 - 11;
      txt('d', 6, d, x + a * [[TW]] / 2);
      txt('p', 6, p, x + 22 + (a + b / 2) * [[TW]]);
    }
    function setDate() { line(); }
    function setSteps() { if (H >= 0) line(); }
"""
f.off = """    var i, k;
    woke = 1;
    for (i = 0; i < 4; i++) for (k = 0; k < 4; k++) stripe(i, k, -1);"""

a = f.asleep
for d, x, y, c in (('H', 233 - AW - 12, 233 - AH - 14, '#D88A2A'), ('h', 235, 233 - AH - 14, '#D88A2A'), ('M', 233 - AW - 12, 237, '#4FB3C9'), ('m', 235, 237, '#4FB3C9')):
    a.append(Win(x, y, thin.w, thin.h, thin.img(0, 'a' + d, c, True), id='c' + d))
f.values.update(AX1=235, AMID=233 - thin.w // 2)
f.asleep_js = """
    function more() { setStyle('#ch', 'left', (!H24 && H % 12 < 10 && H % 12 ? [[AMID]] : [[AX1]]) + 'px'); }
"""
f.icons, f.icons_asleep = (4, 218), (400, 218)
f.write((10, 9, 7240))

"""Sandwich: one more filling for every 1,000 steps, with a mouse waiting beside it. `python face.py` writes the images and
the screens; the sandwich and the mouse are drawn in art.py."""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'Surprise', 'kit'))
import art
from kit import Face, Img, Sheet, Strip, Win
from pixel import AWAY, COLON, DIGITS, PX, Sprites, Text, big, line


class Same(dict):
    __missing__ = lambda self, k: str(k)          # the pictures hold the colours themselves


f = Face(HERE, 'zwsand01', 'snd1', 'Sandwich', 'A filling more for every 1,000 steps', 'orange')
o = f.awake
AT_PX = lambda x, y: (1 + x * PX, 1 + y * PX)
cast = Sprites(f, 'cast', Same())
for name, a in [('plate', art.PLATE), ('low', art.bun(False)), ('top', art.bun(True)), ('olive', art.OLIVE), ('heart', art.HEART), ('zzz', art.ZZZ)] + list(art.MOUSE.items()):
    cast.add(name, a)
for name, _ in art.FILLINGS:
    cast.add(name, art.filling(name))
cast.sheet.pack()

SX, PLATE = 30, 92                                # the sandwich's left side, the plate's top row
o.append(cast.win('plate', *AT_PX(14, PLATE)))
o.append(cast.win('low', *AT_PX(SX, PLATE - 6)))
row, FY, BY = PLATE - 6, [], []                   # where each filling lies, and the top half on 0 to 10 of them
for name, high in art.FILLINGS:
    BY.append(AT_PX(0, row - 9)[1])
    FY.append(AT_PX(0, row - 1 - art.FLOOR)[1])
    row -= high
BY.append(AT_PX(0, row - 9)[1])
X = AT_PX(SX, 0)[0]
o += [cast.win(name, X, FY[i], 's%d' % i, True) for i, (name, _) in enumerate(art.FILLINGS)]
OLIVE = AT_PX(SX + 27, row - 9 - 8)
o += [cast.win('olive', *OLIVE, id='olive', hidden=True), cast.win('top', X, BY[0], 'bun')]
MOUSE, NAP, ZZZ, HEART = AT_PX(16, PLATE - 13), AT_PX(14, PLATE - 13), AT_PX(17, PLATE - 17), AT_PX(19, PLATE - 21)
o += [cast.win(n, *(NAP if n == 'nap' else MOUSE), id='k%d' % i, hidden=i > 0) for i, n in enumerate(('sit', 'wink', 'up', 'nap'))]
o += [cast.win('zzz', *ZZZ, id='zzz', hidden=True), cast.win('heart', *HEART, id='heart', hidden=True)]

ROW = np.arange(16)[:, None]
hi = Strip(f, 'num', [big(d * (ROW < 10)) for d in DIGITS + [COLON]])
lo = Strip(f, 'nums', [big(d * (ROW >= 10)) for d in DIGITS + [COLON]])
TX, TY, AT = 233 - 53 * PX // 2, 52, [0, 12, 30, 42]
WHITE, YELLOW, GREEN = '#FFFFFF', '#FFD24A', '#9CDC6C'
o.append(Win(TX, TY, 53 * PX, hi.h, [Win(x * PX, 0, hi.w, hi.h, [hi.img(0, 'n' + d, WHITE, True), lo.img(0, 'n%ss' % d, YELLOW, True)]) for x, d in zip(AT, 'HhMm')] +
             [Win(25 * PX, 0, 3 * PX, hi.h, [hi.img(10, '', WHITE), lo.img(10, '', YELLOW)])], id='time'))
font = Text(f, 'txt', '0123456789,ADEFHIMNORSTUW')
o += [font.line('d', 6, 235, 19, GREEN), font.line('p', 6, 235, 397, YELLOW)]
o.append(Win(60, 60, 346, 346, tap='again();'))

f.values = dict(CHARS=font.chars, TW=font.w, NW=hi.w, AW=hi.w, AOD_MOVE=14, TX=TX, AWAY=AWAY, X=X, FY=str(FY), BY=str(BY), O=OLIVE[0], OY=OLIVE[1], K=MOUSE[0], KY=MOUSE[1], N=NAP[0], Z=ZZZ[0], ZY=ZZZ[1], HX=HEART[0])
f.js = """
    var FY = [[FY]], BY = [[BY]];
    var making = 0, tapped = 0, woke = 1;
    function far(id, x, on) { sty(id, 'left', (on ? x : x - [[AWAY]]) + 'px'); }
    function frame(n) {
      // a filling for every 1,000 steps: they drop in one after another, then the top half comes down
      var i, up, all = STEPS > 0 ? Math.min(10, Math.floor(STEPS / 1000)) : 0, on = all, end = n >= animN, drop = 0, nap, pose = 0;
      if (end) { making = 0; tapped = 0; }
      if (making) {
        on = Math.min(all, Math.floor(n / 2));
        drop = on < all || n < 2 * all + 1 ? 24 : n < 2 * all + 2 ? 8 : 0;
      }
      for (i = 0; i < 10; i++) {
        up = making && i == on && i < all && n % 2 ? 16 : 0;
        far('#s' + i, [[X]], i < on || up > 0);
        sty('#s' + i, 'top', (FY[i] - up) + 'px');
      }
      sty('#bun', 'top', (BY[on] - drop) + 'px');
      far('#olive', [[O]], all > 9 && on > 9);
      sty('#olive', 'top', ([[OY]] - drop) + 'px');
      // the mouse sleeps from 22 to 6, unless a tap wakes it
      nap = !tapped && (H > 21 || H < 6);
      if (nap) pose = 3;
      else if (!end) pose = making ? (Math.floor(n / 3) % 2 ? 2 : 0) : n % 8 > 3 && n % 8 < 6 ? 1 : 0;
      for (i = 0; i < 4; i++) far('#k' + i, i > 2 ? [[N]] : [[K]], i == pose);
      sty('#k2', 'top', ([[KY]] - (pose == 2 ? 4 : 0)) + 'px');
      far('#zzz', [[Z]], nap);
      sty('#zzz', 'top', ([[ZY]] - (nap && !end && n % 8 > 3 ? 4 : 0)) + 'px');
      far('#heart', [[HX]], !nap && making && all > 9 && n > 21);
    }
    function again() {
      making = 1;
      tapped = 1;
      animGo(30, 90);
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
      if (woke) {
        making = 1;
        tapped = 0;
        animGo(30, 90);
      } else if (animT == null) animGo(16, 90);
      woke = 0;
    }
    function setDate() { txt('d', 6, DAY + ' ' + DD, 235); }
    function setSteps() {
      txt('p', 6, thousands(STEPS), 235);
      if (animT == null) frame(animN);
    }
"""
f.off = """    woke = 1;
    // nothing of the old time is left for the next wake
    show('#nH', 0); show('#nh', 0); show('#nM', 0); show('#nm', 0);
    show('#nHs', 0); show('#nhs', 0); show('#nMs', 0); show('#nms', 0);"""

# ---------- always-on: the time over the layers as waves ----------
thin = Strip(f, 'aod', [line(d) for d in DIGITS + [COLON]])
a = f.asleep
a.append(Win(TX, 120, 53 * PX, thin.h, [thin.win(x * PX, 0, 0, 'a' + d, '#B8AC88', True) for x, d in zip(AT, 'HhMm')] +
             [Win(25 * PX, 0, 3 * PX, thin.h, thin.img(10, '', '#7E7250'))], id='abox'))
def wave(flat, k):
    w = np.zeros((12, 200))
    for x in range(0, 200, 2):
        if (x // 2 + k) % 4 < 2:
            y = 5 + (0 if flat else 2 * round(2 * math.sin(x * .15 + k)))
            w[y:y + 2, x:x + 2] = 1
    return w
waves = Sheet(f, 'wave').column([wave(k in (0, 5), k) for k in range(6)])
a += [Win(133, 236 + 18 * k, 200, 12, Img(waves.src, 0, 12 * k, '', c)) for k, c in enumerate(('#9A6428', '#4E9234', '#B0382E', '#AA841E', '#985268', '#9A6428'))]
f.asleep_js = """
    function more() { setStyle('#abox', 'left', ([[TX]] - (!H24 && H % 12 < 10 && H % 12 ? 24 : 0)) + 'px'); }
"""
f.icons, f.icons_asleep = (424, 218), (400, 218)
f.write((9, 41, 7240))

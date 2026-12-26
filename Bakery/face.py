"""Bakery: a duck's bakery in a slice of bread, with one bread more on the shelves for every 1,000 steps. `python face.py`
writes the images and the screens; the room, the breads and the baker are drawn in art.py."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'Surprise', 'kit'))
import art
from kit import Face, Img, Sheet, Strip, Win
from pixel import AWAY, COLON, DIGITS, PX, Sprites, Text, big, line, paint

f = Face(HERE, 'zwbake01', 'bak1', 'Bakery', 'A duck bakes a bread for every 1,000 steps', 'orange')
o = f.awake
TOP = 129
AT_PX = lambda x, y: (1 + x * PX, TOP + y * PX)
for k, a in enumerate(art.ROOMS):
    o.append(Win(1, TOP, art.W * PX, art.H * PX, paint(f, 'rm%d' % k, a).img(0, 0, 'v%d' % k, True)))
cast = Sprites(f, 'cast', art.COLOURS)
for name, a in ([('b%d' % i, a) for i, a in enumerate(art.BREADS)] + [('fire%d' % i, a) for i, a in enumerate(art.FIRE)] + [('steam%d' % i, a) for i, a in enumerate(art.STEAM)] +
                list(art.BAKER.items()) + [('peel', art.PEEL), ('dough', art.DOUGH), ('gold', art.GOLD), ('embers', art.EMBERS), ('heart', art.HEART), ('zzz', art.ZZZ)]):
    cast.add(name, a)
cast.sheet.pack()

BX = [AT_PX(x, 0)[0] for x in art.SHELF_X] * 2
o += [cast.win('b%d' % i, BX[i], TOP + (art.SHELF[1 - i // 5] - 7) * PX, 's%d' % i, True) for i in range(10)]
FIRE, PEEL, LOAF, DUCK, STEAM, HEART, ZZZ = AT_PX(24, 47), AT_PX(37, 50), AT_PX(37, 47), AT_PX(55, 34), AT_PX(47, 42), AT_PX(73, 30), AT_PX(69, 29)
o += [cast.win('fire%d' % i, *FIRE, id='f%d' % i, hidden=i > 0) for i in range(3)] + [cast.win('embers', *FIRE, id='f3', hidden=True)]
o += [cast.win('peel', *PEEL, id='peel'), cast.win('dough', *LOAF, id='raw', hidden=True), cast.win('gold', *LOAF, id='gold')]
o += [cast.win(n, *DUCK, id=i, hidden=i != 'k0') for n, i in (('duck', 'k0'), ('wink', 'k1'), ('nap', 'k2'))]
o += [cast.win('steam%d' % i, *STEAM, id='m%d' % i, hidden=True) for i in range(2)]
o += [cast.win('heart', *HEART, id='heart', hidden=True), cast.win('zzz', *ZZZ, id='zzz', hidden=True)]

ROW = np.arange(16)[:, None]
hi = Strip(f, 'num', [big(d * (ROW < 10)) for d in DIGITS + [COLON]])
lo = Strip(f, 'nums', [big(d * (ROW >= 10)) for d in DIGITS + [COLON]])
TX, TY, AT = 233 - 53 * PX // 2, 52, [0, 12, 30, 42]
WHITE, CRUST = '#FFF6E4', '#F4B04C'
o.append(Win(TX, TY, 53 * PX, hi.h, [Win(x * PX, 0, hi.w, hi.h, [hi.img(0, 'n' + d, WHITE, True), lo.img(0, 'n%ss' % d, CRUST, True)]) for x, d in zip(AT, 'HhMm')] +
             [Win(25 * PX, 0, 3 * PX, hi.h, [hi.img(10, '', WHITE), lo.img(10, '', CRUST)])], id='time'))
font = Text(f, 'txt', '0123456789,ADEFHIMNORSTUW')
o += [font.line('d', 6, 235, 19, CRUST), font.line('p', 6, 235, 393, '#FFD890')]
o.append(Win(60, 60, 346, 346, tap='bake();'))

f.values = dict(CHARS=font.chars, TW=font.w, NW=hi.w, AW=hi.w, AOD_MOVE=14, TX=TX, AWAY=AWAY, BX=str(BX), F=FIRE[0], P=PEEL[0], D=DUCK[0], S=STEAM[0], HX=HEART[0], Z=ZZZ[0], ZY=ZZZ[1])
f.js = """
    var BX = [[BX]];
    var light = -1, shelf = 0, baking = 0, woke = 1;
    function far(id, x, on) { sty(id, 'left', (on ? x : x - [[AWAY]]) + 'px'); }
    // the light at hour h: day 8 to 17, night 20 to 5
    function open(h) {
      var l = h < 5 || h > 19 ? 2 : h < 8 || h > 16 ? 1 : 0;
      if (h < 0 || l == light) return;
      if (light >= 0) show('#v' + light, 0);
      light = l;
      show('#v' + l, 1);
    }
    // a bread for every 1,000 steps, up to n of them
    function breads(n) {
      var i;
      for (i = 0; i < 10; i++) far('#s' + i, BX[i], i < n && STEPS >= 1000 * (i + 1));
    }
    function frame(n) {
      // the baker sleeps from 20 to 4, unless a tap wakes him
      var i, s = Math.floor(n / 2), end = n >= animN, nap, x = 0, raw = 0;
      if (end) baking = 0;
      nap = !baking && (H > 19 || H < 4);
      if (baking) {
        // out comes the bread, up goes a heart, in goes the next one
        x = n < 9 ? n : n < 22 ? 9 : n < 31 ? 31 - n : 0;
        raw = n > 21 && n < 42;
      }
      for (i = 0; i < 3; i++) far('#f' + i, [[F]], !nap && i == (end ? 0 : s % 3));
      far('#f3', [[F]], nap);
      far('#peel', [[P]] + 4 * x, !nap);
      far('#raw', [[P]] + 4 * x, raw);
      far('#gold', [[P]] + 4 * x, !nap && !raw);
      i = [[D]] + 4 * Math.floor(x / 2);
      far('#k0', i, !nap && (end || n % 15 < 11 || n % 15 > 12));
      far('#k1', i, !nap && !end && n % 15 > 10 && n % 15 < 13);
      far('#k2', i, nap);
      for (i = 0; i < 2; i++) far('#m' + i, [[S]], baking && n > 8 && n < 22 && s % 2 == i);
      far('#heart', [[HX]], baking && n > 11 && n < 22);
      far('#zzz', [[Z]], nap);
      sty('#zzz', 'top', ([[ZY]] - (nap && !end && s % 4 > 1 ? 4 : 0)) + 'px');
      if (shelf < 10) {
        shelf = end ? 10 : n;
        breads(shelf);
      }
    }
    function bake() {
      baking = 1;
      animGo(45, 90);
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
      open(H);
      if (woke) {
        shelf = 0;
        baking = 0;
        animGo(24, 90);
      } else if (animT == null) animGo(14, 90);
      woke = 0;
    }
    function setDate() { txt('d', 6, DAY + ' ' + DD, 235); }
    function setSteps() {
      txt('p', 6, thousands(STEPS), 235);
      if (shelf >= 10) breads(10);
    }
"""
f.off = """    woke = 1;
    // nothing of the old time is left for the next wake
    show('#nH', 0); show('#nh', 0); show('#nM', 0); show('#nm', 0);
    show('#nHs', 0); show('#nhs', 0); show('#nMs', 0); show('#nms', 0);"""

# ---------- always-on: the time in the outline of the slice ----------
thin = Strip(f, 'aod', [line(d) for d in DIGITS + [COLON]])
a = f.asleep
a.append(Win(1, 105, art.W * PX, art.H * PX, Img(Sheet(f, 'edge').column([art.outline()]).src, 0, 0, '', '#9A5A20')))
a.append(Win(TX, 209, 53 * PX, thin.h, [thin.win(x * PX, 0, 0, 'a' + d, '#D8B070', True) for x, d in zip(AT, 'HhMm')] +
             [Win(25 * PX, 0, 3 * PX, thin.h, thin.img(10, '', '#94703C'))], id='abox'))
f.asleep_js = """
    function more() { setStyle('#abox', 'left', ([[TX]] - (!H24 && H % 12 < 10 && H % 12 ? 24 : 0)) + 'px'); }
"""
f.icons, f.icons_asleep = (424, 218), (400, 218)
f.write((9, 41, 7240))

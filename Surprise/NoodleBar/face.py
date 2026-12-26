"""Noodle bar: a stall whose neon sign is the time, with guests that come and go by the hour. `python face.py` writes the
images and the screens; the stall, the cook and the guests are drawn in art.py."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'kit'))
import art
from kit import Face, Img, Sheet, Strip, Win
from pixel import AWAY, COLON, DIGITS, PX, Sprites, Text, big, line, paint

f = Face(HERE, 'zwnood01', 'ndl1', 'Noodle bar', 'A stall whose guests come and go by the hour', 'orange')
o = f.awake
TOP = 157
AT_PX = lambda x, y: (1 + x * PX, TOP + y * PX)
for k, a in enumerate(art.STALLS):
    o.append(Win(1, TOP, art.W * PX, art.H * PX, paint(f, 'st%d' % k, a).img(0, 0, 'v%d' % k, True)))
cast = Sprites(f, 'cast', art.COLOURS)
for name, a in art.COOKS.items():
    a = a[:art.COUNTER - 16]                                    # the counter hides the rest
    cast.add(name, a)
for name, a in list(art.LADLE.items()) + list(art.GUESTS.items()):
    cast.add(name, a)
for name, a in [('pot', art.POT), ('zzz', art.ZZZ), ('lamp', art.LANTERN)] + [('steam%d' % i, a) for i, a in enumerate(art.STEAM)]:
    cast.add(name, a)
cast.sheet.pack()
dim = dict(cast.colours, E='#4A3A44', o='#6A3426', y='#7A4A2C', r='#5A2430')

COOK, LADLE, STEAM = AT_PX(43, 16), (AT_PX(62, 20), AT_PX(62, 23)), AT_PX(70, 18)
o += [cast.win('cook', *COOK, id='cook'), cast.win('nap', *COOK, id='nap', hidden=True)]
o += [cast.win('up', *LADLE[0], id='l0', hidden=True), cast.win('down', *LADLE[1], id='l1')]
o.append(cast.win('pot', *AT_PX(66, 28)))
o += [cast.win('steam%d' % i, *STEAM, id='m%d' % i, hidden=i > 0) for i in range(3)]
o.append(cast.win('zzz', *AT_PX(62, 13), id='zzz', hidden=True))
LX = [1 + (19 + 8 * i) * PX for i in range(10)]
for x in LX:
    lit, cast.colours = cast.colours, dim
    o.append(cast.win('lamp', x, TOP + 9 * PX))
    cast.colours = lit
o += [cast.win('lamp', x, TOP + 9 * PX, 's%d' % i, True) for i, x in enumerate(LX)]
SEATS = [1 + x * PX for x in (19, 62, 81)]
GY = TOP + 31 * PX
o += [cast.win(g, SEATS[0], GY, 'g%d' % i, True) for i, g in enumerate(art.GUESTS)]

# ---------- the sign ----------
SW, SH, SY = 69, 24, 49
SX = 233 - SW * PX // 2
tube = np.zeros((SH + 3, SW))
tube[0, 2:-2] = tube[SH - 1, 2:-2] = tube[2:SH - 2, 0] = tube[2:SH - 2, -1] = 1
tube[1, 1] = tube[1, -2] = tube[SH - 2, 1] = tube[SH - 2, -2] = 1
tube[2, 4:-4] = tube[SH - 3, 4:-4] = tube[4:SH - 4, 2] = tube[4:SH - 4, -3] = .333
tube[SH:, 8:10] = tube[SH:, -10:-8] = .333
o.append(Win(SX, SY, SW * PX, (SH + 3) * PX, Img(Sheet(f, 'sign').column([big(tube)]).src, 0, 0, '', '#46E6F4')))
ROW = np.arange(16)[:, None]
hi = Strip(f, 'num', [big(d * (ROW < 9)) for d in DIGITS + [COLON]])
lo = Strip(f, 'nums', [big(d * (ROW >= 9)) for d in DIGITS + [COLON]])
TX, TY, AT = 233 - 53 * PX // 2, SY + 4 * PX, [0, 12, 30, 42]
o.append(Win(TX, TY, 53 * PX, hi.h, [Win(x * PX, 0, hi.w, hi.h, [hi.img(0, 'n' + d, '#FFD6E8', True), lo.img(0, 'n%ss' % d, '#FF4F9A', True)]) for x, d in zip(AT, 'HhMm')] +
             [Win(25 * PX, 0, 3 * PX, hi.h, [hi.img(10, '', '#FFD6E8'), lo.img(10, '', '#FF4F9A')])], id='time'))
font = Text(f, 'txt', '0123456789,ADEFHIMNORSTUW')
o += [font.line('d', 6, 235, 19, '#FFD23C'), font.line('p', 6, 235, 393, '#FFB45A')]
o.append(Win(60, 60, 346, 346, tap='pass();'))

# who sits where at each hour: left, middle, right
NAMES = list(art.GUESTS)
WHO = """owl - - | owl - - | owl - - | - - - | - - - | - - rabbit | rabbit - frog | rabbit fox frog | penguin - frog | panda - - | - - fox | frog - panda | fox rabbit penguin | panda frog rabbit |
penguin - - | - - owl | rabbit - fox | frog - panda | fox panda rabbit | penguin frog panda | owl fox penguin | owl - panda | fox - owl | owl - penguin"""
who = [[NAMES.index(g) if g != '-' else -1 for g in h.split()] for h in WHO.split('|')]
assert len(who) == 24 and all(len(h) == 3 for h in who)

f.values = dict(CHARS=font.chars, TW=font.w, NW=hi.w, AW=hi.w, AOD_MOVE=14, TX=TX, AWAY=AWAY, WHO=str(sum(who, [])), SEATS=str(SEATS), LX=str(LX), GY=GY, CX=COOK[0], L=LADLE[0][0],
                M=STEAM[0], Z=AT_PX(62, 13)[0])
f.js = """
    var WHO = [[WHO]], SEATS = [[SEATS]], LX = [[LX]];
    var hour = -1, light = -1, lamps = 0, passing = 0, woke = 1;
    function far(id, x, on) { sty(id, 'left', (on ? x : x - [[AWAY]]) + 'px'); }
    // the stall at hour h: the sky (day 8 to 17, night 20 to 5), the guests, and from 2 to 5 a cook who naps
    function open(h) {
      var i, j, l = h < 5 || h > 19 ? 2 : h < 8 || h > 16 ? 1 : 0, nap = h > 1 && h < 5;
      if (h == hour || h < 0) return;
      hour = h;
      if (l != light) {
        if (light >= 0) show('#v' + light, 0);
        light = l;
        show('#v' + l, 1);
      }
      for (i = 0; i < 6; i++) {
        for (j = 0; j < 3 && WHO[h * 3 + j] != i; j++);
        far('#g' + i, SEATS[j < 3 ? j : 0], j < 3);
      }
      far('#cook', [[CX]], !nap);
      far('#nap', [[CX]], nap);
      far('#zzz', [[Z]], nap);
    }
    // a lantern for every 1,000 steps, up to n of them
    function lanterns(n) {
      var i;
      for (i = 0; i < 10; i++) far('#s' + i, LX[i], i < n && STEPS >= 1000 * (i + 1));
    }
    function frame(n) {
      var i, s = Math.floor(n / 2), nap;
      if (n >= animN) passing = 0;
      // a tap lets a whole day pass at the stall
      open(passing ? (H + 1 + Math.floor(n / 3)) % 24 : H);
      nap = hour > 1 && hour < 5;
      for (i = 0; i < 3; i++) far('#m' + i, [[M]], !nap && i == s % 3);
      far('#l0', [[L]], !nap && s % 2);
      far('#l1', [[L]], !nap && s % 2 == 0);
      // the guests bob in turn
      for (i = 0; i < 6; i++) sty('#g' + i, 'top', ([[GY]] - (n < animN && s % 6 == i ? 4 : 0)) + 'px');
      if (lamps < 10) {
        lamps = n >= animN ? 10 : n;
        lanterns(lamps);
      }
    }
    function cook(n) {
      passing = 0;
      animGo(n, 90);
    }
    function pass() {
      passing = 1;
      animGo(72, 90);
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
      if (!passing) open(H);
      if (woke) {
        lamps = 0;
        cook(24);
      } else if (animT == null) cook(12);
      woke = 0;
    }
    function setDate() { txt('d', 6, DAY + ' ' + DD, 235); }
    function setSteps() {
      txt('p', 6, thousands(STEPS), 235);
      if (lamps >= 10) lanterns(10);
    }
"""
f.off = """    woke = 1;
    // nothing of the old time is left for the next wake
    show('#nH', 0); show('#nh', 0); show('#nM', 0); show('#nm', 0);
    show('#nHs', 0); show('#nhs', 0); show('#nMs', 0); show('#nms', 0);"""

# ---------- always-on: the sign and three lanterns, dimmed ----------
thin = Strip(f, 'aod', [line(d) for d in DIGITS + [COLON]])
a = f.asleep
a.append(Win(TX, 150, 53 * PX, thin.h, [thin.win(x * PX, 0, 0, 'a' + d, '#D0608C', True) for x, d in zip(AT, 'HhMm')] +
             [Win(25 * PX, 0, 3 * PX, thin.h, thin.img(10, '', '#8A4A64'))], id='abox'))
for i in range(3):
    lit, cast.colours = cast.colours, dict(dim, o='#7A4020', y='#94662A')
    a.append(cast.win('lamp', 233 - 8 + (i - 1) * 64, 262))
    cast.colours = lit
f.asleep_js = """
    function more() { setStyle('#abox', 'left', ([[TX]] - (!H24 && H % 12 < 10 && H % 12 ? 24 : 0)) + 'px'); }
"""
f.icons, f.icons_asleep = (424, 218), (330, 218)
f.write((19, 9, 7240))

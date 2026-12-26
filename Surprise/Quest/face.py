"""Quest: a hero with a new monster to face for every 1,000 steps. `python face.py` writes the images and the screens; the
hero, the monsters and the places are drawn in art.py."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'kit'))
import art
from kit import Face, Img, Sheet, Strip, Win
from pixel import AWAY, COLON, DIGITS, PX, Sprites, Text, big, line, paint

f = Face(HERE, 'zwqust01', 'qst1', 'Quest', 'A hero, and a new monster for every 1,000 steps', 'orange')
o = f.awake
TOP = 49                                         # of the places
for k, a in enumerate(art.PLACES):
    o.append(Win(1, TOP, art.W * PX, art.H * PX, paint(f, 'pl%d' % k, a).img(0, 0, 'v%d' % k, True)))

actors = Sprites(f, 'act', art.COLOURS)
for name, a in art.MONSTERS:
    actors.add(name.lower(), a)
for name, a in (('hero', art.HERO), ('sword', art.SWORD), ('strike', art.STRIKE)):
    actors.add(name, a)
hearts = Sprites(f, 'hrt', dict(art.COLOURS, x='#5A2030'), 200)
empty = np.where(art.HEART == '.', '.', 'x')
half = art.HEART.copy()
half[:, 4:] = '.'
for name, a in (('no', empty), ('half', half), ('full', art.HEART)):
    hearts.add(name, a)
actors.sheet.pack()
hearts.sheet.pack()

FOOT = TOP + (art.FLOOR + 1) * PX
MX = []
for k, (name, a) in enumerate(art.MONSTERS):
    h, w = a.shape
    x = 1 + (77 - w // 2) * PX
    MX.append(x)
    o.append(actors.win(name.lower(), x, FOOT - h * PX - (24 if name in ('BEE', 'BAT', 'GHOST') else 0), 'e%d' % k, True))
HX = 1 + 25 * PX
HY = FOOT - art.HERO.shape[0] * PX
o.append(actors.win('hero', HX, HY, 'hero'))
o.append(actors.win('sword', HX + 13 * PX, HY + 4 * PX, 'sword'))
o.append(actors.win('strike', HX + 13 * PX, HY + 8 * PX, 'hit', True))

# the watch's battery as five hearts
o.append(Win(155, 17, 39 * PX, 6 * PX, [hearts.win(n, i * 8 * PX, 0, 'x' + n[0] + str(i), n != 'no') for i in range(5) for n in ('no', 'half', 'full')], id='hbox'))

# the box with the monster's name and the time
BW, BH, BY = 76, 31, 237
BX = 233 - BW * PX // 2
frame = np.zeros((BH, BW))
frame[0, 1:-1] = frame[-1, 1:-1] = frame[1:-1, 0] = frame[1:-1, -1] = 1
frame[2, 3:-3] = frame[-3, 3:-3] = frame[3:-3, 2] = frame[3:-3, -3] = .667
frame[2, 2] = frame[2, -3] = frame[-3, 2] = frame[-3, -3] = 0
o.append(Win(BX, BY, BW * PX, BH * PX, Img(Sheet(f, 'box').column([big(frame)]).src, 0, 0, '', '#E8ECFF')))
font = Text(f, 'txt', '0123456789,ABCDEFGHIKLMNOPRSTUVWY')
num = Strip(f, 'num', [big(d) for d in DIGITS + [COLON]])
o += [font.line('n', 8, 160, BY + 4 * PX, '#5CE8F0'), font.line('l', 5, 330, BY + 4 * PX, '#FFD23C')]
TX, TY, AT = 233 - 53 * PX // 2, BY + 10 * PX, [0, 12, 30, 42]
o.append(Win(TX, TY, 53 * PX, num.h, [num.win(x * PX, 0, 0, 't' + d, '#FFFFFF', True) for x, d in zip(AT, 'HhMm')] +
             [Win(25 * PX, 0, 3 * PX, num.h, num.img(10, '', '#FFD23C'))], id='time'))

# the way to the next level, the steps, the date
XW = 50
bar = np.zeros((4, XW + 2))
bar[0, 1:-1] = bar[3, 1:-1] = bar[1:3, 0] = bar[1:3, -1] = 1
bars = Sheet(f, 'bar').column([big(bar), big(np.pad(np.ones((2, XW)), 1))])
o.append(Win(233 - 26 * PX, 371, (XW + 2) * PX, 4 * PX, Img(bars.src, 0, 0, '', '#8A92B8')))
o.append(Win(233 - 25 * PX, 375, XW * PX, 2 * PX, Win(-XW * PX, 0, XW * PX, 2 * PX, Img(bars.src, PX, 5 * PX, '', '#5CDC5A'), id='xp')))
o += [font.line('p', 6, 235, 395, '#FFFFFF'), font.line('d', 6, 235, 423, '#FFD23C')]
o.append(Win(60, 60, 346, 346, tap='tour();'))

f.values = dict(CHARS=font.chars, TW=font.w, NW=num.w, AW=num.w, AOD_MOVE=14, TX=TX, AWAY=AWAY, HX=HX, HY=HY, SX=HX + 13 * PX, SY=HY + 4 * PX, MX=str(MX), XW=XW, BX=BX + 5 * PX,
                BR=BX + (BW - 4) * PX, NAMES=str([m[0] for m in art.MONSTERS]))
f.js = """
    var NAMES = [[NAMES]], MX = [[MX]];
    var stage = -1, light = -1, shown = -1, place = -1, touring = 0, woke = 1;
    function far(id, x, on) { sty(id, 'left', (on ? x : x - [[AWAY]]) + 'px'); }
    // monster k in its place: 0 to 3 in the fields by day (8 to 17), at dawn and dusk or by night (20 to 5), 4 to 7 in the
    // dungeon, 8 to 11 at the mountain of fire; 11 is the treasure
    function face(k) {
      var p = k > 7 ? 4 : k > 3 ? 3 : light;
      if (light < 0 || k < 0) return;
      if (p != place) {
        if (place >= 0) show('#v' + place, 0);
        place = p;
        show('#v' + p, 1);
      }
      if (k == shown) return;
      if (shown >= 0) far('#e' + shown, MX[shown], 0);
      shown = k;
      far('#e' + k, MX[k], 1);
      txt('n', 8, NAMES[k], [[BX]] + NAMES[k].length * [[TW]] / 2);
    }
    // eight pictures: up to the monster, the blow, and back
    var STEP = [2, 5, 5, 5, 4, 2, 1, 0], SHAKE = [0, 0, 4, -1, 3, 0, 0, 0], HOP = [0, 2, 3, 2, 0, 2, 3, 0];
    function pose(i) {
      var win = shown == 11, x = win ? 0 : 4 * STEP[i], y = win ? 4 * HOP[i] : 0, blow = !win && i > 1 && i < 5;
      sty('#hero', 'left', ([[HX]] + x) + 'px');
      sty('#hero', 'top', ([[HY]] - y) + 'px');
      far('#sword', [[SX]] + x, !blow);
      sty('#sword', 'top', ([[SY]] - y) + 'px');
      far('#hit', [[SX]] + x, blow);
      if (shown >= 0) sty('#e' + shown, 'left', (MX[shown] + (win ? 0 : 4 * SHAKE[i])) + 'px');
    }
    function frame(n) {
      if (n >= animN) touring = 0;
      // a tap goes through all twelve, starting with the next one
      face(touring ? (stage + 1 + Math.floor(n / 8)) % 12 : stage);
      pose(n < animN ? n % 8 : 7);
    }
    function fight(n) {
      touring = 0;
      animGo(n, 80);
    }
    function tour() {
      touring = 1;
      animGo(96, 80);
    }
    function setTime() {
      cell('#tH', [[NW]], HD);
      cell('#th', [[NW]], hd);
      cell('#tM', [[NW]], MD);
      cell('#tm', [[NW]], md);
      // 9:41 has one digit less: slide the time to keep it in the middle
      sty('#time', 'left', ([[TX]] - (HD < 0 ? 24 : 0)) + 'px');
      light = H < 5 || H > 19 ? 2 : H < 8 || H > 16 ? 1 : 0;
      if (!touring) face(stage);
      if (woke) fight(16);
      else if (animT == null) fight(8);
      woke = 0;
    }
    function setDate() { txt('d', 6, DAY + ' ' + DD, 235); }
    function setSteps() {
      var level = Math.floor(STEPS / 1000), s = 'LV ' + (level > 98 ? 99 : level + 1);
      txt('p', 6, thousands(STEPS), 235);
      txt('l', 5, s, [[BR]] - s.length * [[TW]] / 2);
      sty('#xp', 'left', (4 * (Math.floor((STEPS - 1000 * level) / 20) - [[XW]])) + 'px');
      stage = level > 11 ? 11 : level;
      if (!touring) face(stage);
    }
    // the battery in half hearts; no hearts while there is no reading
    function onBattery(v) {
      var n = +((v && v.value != null) ? v.value : v), i;
      if (v == null || !(n >= 0)) { far('#hbox', 155, 0); return; }
      n = Math.ceil((n > 100 ? 100 : n) / 10);
      far('#hbox', 155, 1);
      for (i = 0; i < 5; i++) {
        far('#xf' + i, i * 32, n >= 2 * i + 2);
        far('#xh' + i, i * 32, n == 2 * i + 1);
      }
    }
"""
f.off = """    woke = 1;
    // nothing of the old time is left for the next wake
    show('#tH', 0); show('#th', 0); show('#tM', 0); show('#tm', 0);"""

# ---------- always-on: outlines of the digits, and somebody's eyes in the dark ----------
thin = Strip(f, 'aod', [line(d) for d in DIGITS + [COLON]])
a = f.asleep
a.append(Win(TX, TY - 40, 53 * PX, thin.h, [thin.win(x * PX, 0, 0, 'a' + d, '#B8B8B8', True) for x, d in zip(AT, 'HhMm')] +
             [Win(25 * PX, 0, 3 * PX, thin.h, thin.img(10, '', '#8A6A30'))], id='abox'))
eye = Sheet(f, 'eye').column([big(np.ones((3, 2)))])
for x in (292, 312):
    a.append(Win(x, 170, 8, 12, Img(eye.src, 0, 0, '', '#B8962E')))
f.asleep_js = """
    function more() { setStyle('#abox', 'left', ([[TX]] - (!H24 && H % 12 < 10 && H % 12 ? 24 : 0)) + 'px'); }
"""
f.icons, f.icons_asleep = (444, 218), (120, 218)
f.asks = [('/Device/Power/BatteryLevel', 'onBattery')]
f.write((10, 9, 7240))

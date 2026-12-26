"""Out loud: the time as you would say it, in letters bent to fill the round screen. `python face.py` writes the images
and the screens."""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'kit'))
import ink
from kit import Face, Font, Img, Sheet, Strip, Win

WHITE, AMBER, CORAL, GREY = '#FFFFFF', '#FFAA01', '#FF5E46', '#A8ADB4'
f = Face(HERE, 'zwword01', 'wrd1', 'Out loud', 'The time as you would say it, bent to fill the screen', 'orange')
R, PEN = 215, 8
HOURS = ['TWELVE', 'ONE', 'TWO', 'THREE', 'FOUR', 'FIVE', 'SIX', 'SEVEN', 'EIGHT', 'NINE', 'TEN', 'ELEVEN', 'HIGH', 'MID']
TENS = ["O'CLOCK", 'OH', 'TEN', 'ELEVEN', 'TWELVE', 'THIR', 'FOUR', 'FIF', 'SIX', 'SEVEN', 'EIGH', 'NINE', 'TWENTY', 'THIRTY', 'FORTY',
        'FIFTY', 'NOON', 'NIGHT']
ONES = ['SHARP', 'ONE', 'TWO', 'THREE', 'FOUR', 'FIVE', 'SIX', 'SEVEN', 'EIGHT', 'NINE', 'TEEN']

g = ink.glyphs(2.7)
WIDE = {'I': .25, 'M': 1.25, 'W': 1.35, "'": .2, 'O': 1.05, 'T': .95, 'E': .85, 'F': .82, 'L': .8, 'V': 1.05, 'S': .9, 'R': .95, 'G': 1.05, 'K': .95,
        'A': 1.05, 'P': .9}
GAP = .32
rim = lambda x: math.sqrt(max(0, R * R - (x - 233) ** 2))


def word(w, half, top, bottom, box):
    """letters between two edges, each edge a function of x; the pen stays as wide as it is"""
    x0, y0, bw, bh = box
    total = sum(WIDE.get(c, 1) for c in w) + GAP * (len(w) - 1)
    def bend(u, v):
        x = 233 - half + u * 2 * half
        return x - x0, top(x) * (1 - v) + bottom(x) * v - y0
    lines, u = [], 0
    for c in w:
        q = WIDE.get(c, 1)
        lines += ink.place(g[c], u / total, 0, q / total, 1, bend, 9)                 # 9: a straight stroke stays straight, only its ends move
        u += q + GAP
    return ink.stroke(lines, bw, bh, PEN)


B1 = (92, 13, 282, 121)                         # the hour, under the top of the rim
B2 = (34, 176, 398, 88)                         # the tens, straight
B3 = (60, 282, 346, 172)                        # the ones, over the foot of the rim
PER = {1: 4, 2: 4, 3: 3}                        # words to an image
sets = {}
for k, words, box, make in ((1, HOURS, B1, lambda w: word(w, 137, lambda x: 233 - rim(x), lambda x: 129, B1)),
                            (2, TENS, B2, lambda w: word(w, 160 if w == 'OH' else 195, lambda x: 180, lambda x: 260, B2)),
                            (3, ONES, B3, lambda w: word(w, 167, lambda x: 288, lambda x: 233 + rim(x), B3))):
    sets[k] = []
    for i in range(0, len(words), PER[k]):
        s = Sheet(f, 'r%d%s' % (k, 'abcdef'[i // PER[k]]), box[2])
        s.column([make(w) for w in words[i:i + PER[k]]])
        sets[k].append(s)

font = Font(f, 'txt', "0123456789:,ABCDEFGHIJKLMNOPRSTUVWXY", 12, 18, 17, 2.7, 2.7, foot=3)
AW, AH = 46, 80
thin = Strip(f, 'aod', [ink.stroke(ink.place(g[str(n)], 5, 5, AW, AH), AW + 10, AH + 10, 2.2) for n in range(10)] +
             [ink.stroke([[(28, 5 + AH * .3)], [(28, 5 + AH * .7)]], AW + 10, AH + 10, 7)])

o = f.awake
for k, box in ((1, B1), (2, B2), (3, B3)):
    # the ones sit in a window that moves inside this one
    o.append(Win(*box, Win(0, 0, *box[2:], [Img(s.src, 0, 0, 'r%di%d' % (k, i), (WHITE, AMBER, CORAL)[k - 1], True) for i, s in enumerate(sets[k])],
                           id='rise' if k == 3 else '')))
o += [font.line('t', 5, 233, 140, '#FFFFFF'), font.line('d', 6, 233, 140, GREY), font.line('p', 6, 233, 140, '#FFAA01')]
o.append(Win(60, 60, 346, 346, tap='say();'))

f.values = dict(CHARS=font.chars, TW=font.w, AW=AW + 10, AOD_MOVE=20, H1=B1[3], H2=B2[3], H3=B3[3], W2=B2[2],
                PER1=PER[1], PER2=PER[2], PER3=PER[3], WORDS1=str(HOURS[:12]), WORDS2="['O CLOCK'" + str(TENS[1:]).replace('[', ', '), WORDS3=str(ONES), CH=font.chars)
f.js = """
    // word n of a row: picture n % per of image floor(n / per)
    var at = { r1: -1, r2: -1, r3: -1 };
    function word(row, n, per, h) {
      var i = Math.floor(n / per), k;
      if (at[row] != n) {
        k = Math.floor(at[row] / per);
        if (at[row] >= 0 && k != i) show('#' + row + 'i' + k, 0);
        at[row] = n;
      }
      sty('#' + row + 'i' + i, 'top', (-h * (n % per)) + 'px');
      show('#' + row + 'i' + i, 1);
    }
    var w1 = 0, w2 = 0, w3 = 0, was = -1, woke = 1;
    // the words as numbers: hours 0 to 11 are their own, 12 is HIGH and 13 is MID; see face.py for the rest
    function pick() {
      w1 = H % 12;
      if (M == 0) {
        w2 = H == 12 ? 16 : H == 0 ? 17 : 0;
        w3 = 0;
        if (H == 12) w1 = 12;
        if (H == 0) w1 = 13;
      } else if (M < 10) {
        w2 = 1;
        w3 = M;
      } else if (M < 20) {
        w2 = M - 8;
        w3 = M < 13 ? 0 : 10;
      } else {
        w2 = 10 + Math.floor(M / 10);
        w3 = M % 10;
      }
    }
    // the ones come up into place under the others
    var UP = [110, 58, 26, 8, 0];
    function frame(n) {
      sty('#rise', 'top', (n < animN ? UP[n] : 0) + 'px');
    }
    function say() { animGo(4, 55); }
    function setTime() {
      pick();
      word('r1', w1, [[PER1]], [[H1]]);
      word('r2', w2, [[PER2]], [[H2]]);
      word('r3', w3, [[PER3]], [[H3]]);
      if (woke || was != M) say();
      woke = 0;
      was = M;
      line();
    }
    // the exact time, the date and the steps in one line, centred together
    function line() {
      var s = (HD < 0 ? '' : HD) + '' + hd + ':' + MD + md, d = DAY + ' ' + DD, p = thousands(STEPS < 0 ? 0 : STEPS);
      var a = s.length, b = d.length, c = p.length, x = 233 - (a + b + c) * [[TW]] / 2 - 14;
      txt('t', 5, s, x + a * [[TW]] / 2);
      txt('d', 6, d, x + 14 + (a + b / 2) * [[TW]]);
      txt('p', 6, p, x + 28 + (a + b + c / 2) * [[TW]]);
    }
    function setDate() { line(); }
    function setSteps() { if (H >= 0) line(); }
"""
f.off = """    var i;
    woke = 1;
    // nothing of the old time is left for the next wake
    for (i = 1; i < 4; i++) if (at['r' + i] >= 0) {
      show('#r' + i + 'i' + Math.floor(at['r' + i] / (i == 3 ? [[PER3]] : i == 2 ? [[PER2]] : [[PER1]])), 0);
      at['r' + i] = -1;
    }
    for (i = 0; i < 5; i++) show('#t' + i, 0);"""

# ---------- always-on: the time, and the same words small ----------
a = f.asleep
a.append(Win(0, 170, 466, thin.h, [thin.win(x, 0, 0, 'a' + d, '#C4C4C4', True) for x, d in zip((105, 161, 249, 305), 'HhMm')] +
             [thin.win(205, 0, 10, '', '#8A8A8A')], id='abox'))
a.append(Win(63, 276, 20 * font.w, font.h, [Win(i * font.w, 0, font.w, font.h, font.img(0, 'w%d' % i, '#C07A2A', True)) for i in range(20)], id='wbox'))
f.asleep_js = """
    var W1 = [[WORDS1]], W2 = [[WORDS2]], W3 = [[WORDS3]], CH = '[[CH]]';
    function more() {
      var s, i, j, c, h = W1[H % 12];
      if (M == 0) s = H == 12 ? 'HIGH NOON' : H == 0 ? 'MIDNIGHT' : h + ' ' + W2[0];
      else if (M < 10) s = h + ' OH ' + W3[M];
      else if (M < 13) s = h + ' ' + W2[M - 8];
      else if (M < 20) s = h + ' ' + W2[M - 8] + 'TEEN';
      else s = h + ' ' + W2[10 + Math.floor(M / 10)] + (M % 10 ? ' ' + W3[M % 10] : '');
      setStyle('#abox', 'left', (!H24 && H % 12 < 10 && H % 12 ? -28 : 0) + 'px');
      for (i = 0; i < 20; i++) {
        c = i < s.length ? s.substr(i, 1) : ' ';
        for (j = 0; j < CH.length && CH.substr(j, 1) != c; j++);
        cell('#w' + i, [[TW]], c == ' ' ? -1 : j);
      }
      setStyle('#wbox', 'left', (233 - Math.round(s.length * [[TW]] / 2)) + 'px');
    }
"""
f.icons, f.icons_asleep = (2, 218), (330, 218)
f.write((10, 9, 7240))

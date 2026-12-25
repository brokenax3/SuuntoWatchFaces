"""Planets: the eight planets where they are today, round a sun that holds the time. `python face.py` writes the images
and the screens."""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'kit'))
import ink
from kit import Face, Font, Img, Sheet, Strip, Win

f = Face(HERE, 'zwplan01', 'pla1', 'Planets', 'The planets where they are today, and the time in the sun', 'orange')
SUN, FLARES, DIRS = 92, 20, 16
#        orbit  across  colours: body, marks
PLANETS = [('mercury', 114, 15, '#C9B8A6', '#8E7A68'), ('venus', 129, 23, '#FFE08A', '#F2A93B'), ('earth', 147, 27, '#2F8BFF', '#4FD66A'),
           ('mars', 164, 21, '#FF5A36', '#B32E1C'), ('jupiter', 184, 53, '#F7D9B0', '#D9743A'), ('saturn', 190, 39, '#F4C95D', '#C98A2E'),
           ('uranus', 204, 29, '#8FF0E6', '#4CC4CF'), ('neptune', 216, 27, '#5A6BFF', '#A9C2FF')]
SS = 4


def grid(w, h):
    """coordinates from the middle, SS points to a pixel each way"""
    y, x = np.mgrid[0:h * SS, 0:w * SS]
    return (x + .5) / SS - w / 2, (y + .5) / SS - h / 2


down = lambda a: a.reshape(a.shape[0] // SS, SS, a.shape[1] // SS, SS).mean((1, 3))
BOX = 72
X, Y = grid(BOX, BOX)
blob = lambda x, y, a, b, t=0: (((X - x) * math.cos(t) + (Y - y) * math.sin(t)) / a) ** 2 + ((-(X - x) * math.sin(t) + (Y - y) * math.cos(t)) / b) ** 2 < 1


def planet(name, d):
    r = d / 2
    disc = np.hypot(X, Y) < r
    u, v = X / r, Y / r
    if name == 'mercury':
        marks = blob(-2.5, -2, 2.2, 2.2) | blob(3, 1.5, 1.8, 1.8) | blob(-1, 4, 1.6, 1.3)
    elif name == 'venus':
        marks = abs(v + .35 - .16 * np.sin(u * 3)) < .14
        marks |= abs(v - .32 - .16 * np.sin(u * 3 + 1)) < .17
    elif name == 'earth':
        marks = blob(-5.5, -5, 5.2, 3.6, .5) | blob(-3, 5, 2.6, 5, -.2) | blob(7, 0, 4, 6.5, .3) | blob(3, -10, 4, 2)
    elif name == 'mars':
        marks = blob(1, 1.5, 7, 2.1, .3) | blob(-4, -4.5, 2.6, 1.6)
    elif name == 'jupiter':
        marks = (abs(v + .42) < .13) | (abs(v - .12 - .03 * np.sin(u * 9)) < .15) | (abs(v - .62) < .07)
        marks &= ~blob(9, 8.5, 7.5, 4.6)
        marks |= blob(9, 8.5, 5.6, 3)
    elif name == 'saturn':
        marks = (abs(v + .45) < .1) | (abs(v - .5) < .16)
    elif name == 'uranus':
        marks = abs(u * .95 + v * .3 - .45) < .2
    else:
        marks = blob(-4, 1.5, 4.2, 2, .1) | blob(5, -5, 3.6, 1.2) | blob(4, 6, 4, 1.1)
    return down(disc * 1.0), down((marks & disc) * 1.0)


bodies = Sheet(f, 'body', 480)
for name, _, d, _, _ in PLANETS:
    a, b = planet(name, d)
    m = (BOX - d - 1) // 2
    bodies.add(name, a[m:BOX - m, m:BOX - m])
    bodies.add(name + ' marks', b[m:BOX - m, m:BOX - m])
# Saturn's ring, passing behind the planet at the top
t = math.radians(-20)
q = np.hypot(X * math.cos(t) + Y * math.sin(t), (-X * math.sin(t) + Y * math.cos(t)) / .30)
ringed = ((q > 25) & (q < 34)) & ~((np.hypot(X, Y) < 19.5) & (-X * math.sin(t) + Y * math.cos(t) < 0))
bodies.add('ring', down(ringed * 1.0)[14:58])
moon = Sheet(f, 'moon', 480)
moon.add('moon', down((np.hypot(X, Y) < 4.2) * 1.0)[30:42, 30:42])
moon.pack()
bodies.pack()
# the side turned away from the sun, for each planet (rows) and each direction (cells)
rows = []
for name, _, d, _, _ in PLANETS:
    cells = []
    for k in range(DIRS):
        a = 2 * math.pi * k / DIRS                       # the way from the sun to the planet, clockwise from the right
        r = d / 2 + .4
        x, y = X + math.cos(a) * d * .30, Y + math.sin(a) * d * .30
        dark = (np.hypot(X, Y) < r) * np.where(np.hypot(x, y) > r * .98, .667, 0)
        cells.append(down(dark)[8:64, 8:64])
    rows.append(np.hstack(cells))
shade = Sheet(f, 'shad').column(rows)
SH = 56

# the sun, its flares, and the orbits
D = 2 * SUN
SX, SY = grid(D, D)
R = np.hypot(SX, SY)
sun = Sheet(f, 'sun', 480)
sun.add('disc', down((R < SUN) * 1.0))
rng = np.random.RandomState(4)
rim = SUN - 9 - 3.2 * np.sin(np.arctan2(SY, SX) * 9 + 1) - 2 * np.sin(np.arctan2(SY, SX) * 14)
sun.add('edge', down(((R < SUN) & (R > rim)) * 1.0))
sun.pack()
flare = Sheet(f, 'flar', 480)
FR = 108
FX, FY = grid(2 * FR, 2 * FR)
FQ, FA = np.hypot(FX, FY), np.arctan2(FX, -FY)
place = []
whole = np.zeros((2 * FR, 2 * FR))
for k in range(FLARES):
    a = 2 * math.pi * (k + .5) / FLARES
    d = abs((FA - a + math.pi) % (2 * math.pi) - math.pi) * FQ
    tip = 105 if k % 2 else 101
    one = down(((FQ > SUN + 3) & (d < 9.5 * np.clip((tip - FQ) / (tip - SUN - 3), 0, 1) ** .7)) * 1.0)
    whole = np.maximum(whole, one)
    ys, xs = np.where(one > .1)
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    flare.add(k, one[y0:y1, x0:x1])
    place.append((233 - FR + x0, 233 - FR + y0, x1 - x0, y1 - y0))
flare.pack()
rest = Sheet(f, 'rest').column([whole])
OX, OY = grid(442, 442)
OQ, OA = np.hypot(OX, OY), np.arctan2(OY, OX)
orbits = np.zeros((442, 442))
for _, r, *_ in PLANETS:
    n = round(2 * math.pi * r / 11)
    a = (OA / (2 * math.pi) * n) % 1
    orbits = np.maximum(orbits, down(((abs(OQ - r) < 1.1) & (abs(a - .5) * 2 * math.pi * r / n < 1.5)) * 1.0))
orbit = Sheet(f, 'orb').column([orbits])

NW, NH, PEN = 27, 56, 9.5
big = Strip(f, 'num', [ink.stroke(ink.place(ink.glyphs(3)[str(n)], 6, 6, NW, NH), NW + 12, NH + 12, PEN) for n in range(10)] +
            [ink.stroke([[(19.5, 6 + NH * .3)], [(19.5, 6 + NH * .7)]], NW + 12, NH + 12, 10)])
font = Font(f, 'txt', "0123456789,ADEFHIMNORSTUW", 11, 17, 15, 3.4, 2.7, foot=3)
AW, AH = 32, 62
thin = Strip(f, 'aod', [ink.stroke(ink.place(ink.glyphs(3)[str(n)], 5, 5, AW, AH), AW + 10, AH + 10, 2.4) for n in range(10)])

BLACK = '#010101'
o = f.awake
o.append(Win(12, 12, 442, 442, Img(orbit.src, 0, 0, '', '#4A5E8C')))
o.append(Win(233 - FR, 233 - FR, 2 * FR, 2 * FR, Img(rest.src, 0, 0, '', '#5E2C12')))
for k, (x, y, w, h) in enumerate(place):
    o.append(Win(x, y, w, h, flare.img(k, 's%d' % k, '#FFC21A', True)))
o.append(Win(233 - SUN, 233 - SUN, D, D, [sun.img('disc', '', '#FF9A14'), sun.img('edge', '', '#FFC21A')]))
for i, (name, r, d, body, marks) in reversed(list(enumerate(PLANETS))):
    x, y, w, h = bodies.at[name]
    m = (BOX - w) // 2
    inner = [Win(m, m, w, h, [bodies.img(name, '', body), bodies.img(name + ' marks', '', marks)]),
             Win(8, 8, SH, SH, Img(shade.src, 0, SH * i, 'z%d' % i, BLACK))]
    if name == 'saturn':
        inner.append(Win(0, 14, 72, 44, bodies.img('ring', '', '#FFE9B8')))
    o.append(Win(233 - BOX // 2, 233 - BOX // 2, BOX, BOX, inner, id='w%d' % i))
o.append(Win(227, 227, 12, 12, moon.img('moon', '', '#FFFFFF'), id='w8'))
TX = 233 - (4 * 37 + 14) // 2
o.append(Win(TX - 2, 233 - big.h // 2, 170, big.h, [big.win(x, 0, 0, 'n' + d, BLACK, True) for x, d in zip((1, 38, 89, 126), 'HhMm')] +
             [big.win(63, 0, 10, '', BLACK)], id='time'))
o += [font.line('d', 6, 233, 172, BLACK), font.line('p', 6, 233, 270, BLACK)]
o.append(Win(60, 60, 346, 346, tap='year();'))

f.values = dict(CHARS=font.chars, TW=font.w, NW=big.w, AW=AW + 10, AOD_MOVE=14, TX=TX - 2, DIRS=DIRS, SH=SH,
                ORBITS=str([p[1] for p in PLANETS]))
SKY = """
    // days since 1 January 2000, a Saturday
    function days(y, m, d) {
      if (m < 3) { y = y - 1; m = m + 12; }
      return Math.floor(365.25 * y) - Math.floor(y / 100) + Math.floor(y / 400) + Math.floor(30.6 * (m + 1)) + d - 730548;
    }
    // The year comes from the clock's own number (seconds or milliseconds since 1970) if that date falls on the watch's
    // weekday, and is otherwise the first from 2026 on in which it does. As in the World map face.
    var WEEK = { Sat: 0, Sun: 1, Mon: 2, Tue: 3, Wed: 4, Thu: 5, Fri: 6 };
    function dayNumber(t) {
      var w = WEEK[formatValue(t, 'time ddd')], m = +formatValue(t, 'time MM'), d = +formatValue(t, 'time dd'), x = +t, y, i, c;
      if (x > 100000000000) x = x / 1000;
      if (w != null && x > 1700000000 && x < 4000000000) {
        y = 1970 + Math.floor(x / 31556952);
        for (i = 0; i < 3; i++) {
          c = i == 2 ? y - 1 : y + i;
          if (days(c, m, d) % 7 == w) return days(c, m, d);
        }
      }
      for (y = 2026; y < 2037; y++) if (w == null || days(y, m, d) % 7 == w) return days(y, m, d);
      return days(2026, m, d);
    }
    // Where planet i is as seen from the sun, in degrees along the ecliptic: mean orbits for 1800 to 2050 (JPL), good to
    // a fraction of a degree. One row each: longitude on 1 January 2000 at noon, degrees a day, perihelion, eccentricity
    var ORB = [252.25, 4.09233445, 77.46, 0.20564, 181.98, 1.60213034, 131.6, 0.00678, 100.46, 0.98560912, 102.94, 0.01671,
               355.45, 0.52403304, 336.06, 0.0934, 34.4, 0.08308676, 14.73, 0.04839, 49.95, 0.0334701, 92.6, 0.05386,
               313.24, 0.01173129, 170.95, 0.04726, 304.88, 0.00598106, 44.96, 0.00859];
    var RAD = Math.PI / 180, RINGS = [[ORBITS]];
    function longitude(i, day) {
      var k = i * 4, p = ORB[k + 2], e = ORB[k + 3], a = ((ORB[k] + ORB[k + 1] * day - p) % 360) * RAD;
      // the equation of the centre, to the third power of e
      return p + (a + (2 * e - e * e * e / 4) * Math.sin(a) + 1.25 * e * e * Math.sin(2 * a) + 13 / 12 * e * e * e * Math.sin(3 * a)) / RAD;
    }
"""
f.js = SKY + """
    var DAY0 = 0, clock = null, sun = [], woke = 1;
    // anticlockwise, as seen from above the earth's north pole
    function setPlanets(day, last) {
      var i, a, x, y, ex = 0, ey = 0;
      for (i = 0; i < 8; i++) {
        a = longitude(i, day) * RAD;
        x = 233 + RINGS[i] * Math.cos(a);
        y = 233 - RINGS[i] * Math.sin(a);
        if (i == 2) { ex = x; ey = y; }
        put('#w' + i, x - 36, y - 36);
        a = Math.round(-a / RAD * [[DIRS]] / 360) % [[DIRS]];
        sty('#z' + i, 'left', (-[[SH]] * (a < 0 ? a + [[DIRS]] : a)) + 'px');
      }
      // the moon, on its side of the earth: between the two at new moon
      a = (134.963 + 13.06499295 * day) * RAD;
      x = (297.85 + 12.19074912 * day) * RAD;
      a = (218.316 + 13.17639648 * day + 6.289 * Math.sin(a) + 1.274 * Math.sin(2 * x - a) + 0.658 * Math.sin(2 * x)) * RAD;
      put('#w8', ex + 20 * Math.cos(a) - 6, ey - 20 * Math.sin(a) - 6);
    }
    // the days before today that a wake and a tap play back
    var BACK = [60, 44, 31, 21, 13, 7, 3, 1, 0], back = BACK.length;
    function frame(n) {
      if (n >= animN) setPlanets(DAY0);
      else if (animN < 10) setPlanets(DAY0 - BACK[n]);
      else setPlanets(DAY0 - 365 * (1 - n / animN));
    }
    function year() { animGo(36, 70); }
    function setTime() {
      cell('#nH', [[NW]], HD);
      cell('#nh', [[NW]], hd);
      cell('#nM', [[NW]], MD);
      cell('#nm', [[NW]], md);
      // 9:41 has one digit less: slide the time to keep it in the middle
      sty('#time', 'left', ([[TX]] - (HD < 0 ? 18 : 0)) + 'px');
      if (woke && DAY0) animGo(8, 70);
      woke = 0;
    }
    function setDate() {
      txt('d', 6, DAY + ' ' + DD, 233);
      $.get('/Dev/Time/LocalTime/Min', function(t) {
        if (!t) return;
        DAY0 = dayNumber(t);
        animGo(8, 70);
      });
    }
    function setSteps() {
      var i;
      txt('p', 6, thousands(STEPS), 233);
      for (i = 0; i < 20; i++) show('#s' + i, STEPS >= 500 * (i + 1));
    }
"""
f.off = """    woke = 1;
    // nothing of the old time is left for the next wake
    show('#nH', 0); show('#nh', 0); show('#nM', 0); show('#nm', 0);"""

# ---------- always-on: the time, and a dot for each planet ----------
a = f.asleep
a.append(Win(0, 233 - thin.h // 2, 466, thin.h, [thin.win(x, 0, 0, 'a' + d, '#D98A2B', True) for x, d in zip((139, 181, 243, 285), 'HhMm')], id='abox'))
a.append(Win(227, 210, 12, 46, [Win(0, 0, 12, 12, moon.img('moon', '', '#6E4414')), Win(0, 34, 12, 12, moon.img('moon', '', '#6E4414'))], id='colon'))
DIM = ['#7A6F64', '#A08A50', '#2F7FE0', '#B5442C', '#A98F70', '#A3853C', '#5E9E98', '#4B57C4']
for i, (name, *_) in enumerate(PLANETS):
    a.append(Win(227, 227, 12, 12, moon.img('moon', '', DIM[i]), id='w%d' % i))
f.asleep_js = SKY + """
    var key = '';
    function more() { var s = !H24 && H % 12 < 10 && H % 12 ? -21 : 0; setStyle('#abox', 'left', s + 'px'); setStyle('#colon', 'left', (227 + s) + 'px'); }
    function planets(t) {
      var i, a, d;
      if (key == formatValue(t, 'time dd')) return;
      key = formatValue(t, 'time dd');
      d = dayNumber(t);
      for (i = 0; i < 8; i++) {
        a = longitude(i, d) * RAD;
        setStyle('#w' + i, 'left', Math.round(227 + 0.92 * RINGS[i] * Math.cos(a)) + 'px');
        setStyle('#w' + i, 'top', Math.round(227 - 0.92 * RINGS[i] * Math.sin(a)) + 'px');
      }
    }
"""
f.icons, f.icons_asleep = (308, 218), (300, 218)
f.asleep_time = 'planets(v);'
f.write((10, 9, 7240))

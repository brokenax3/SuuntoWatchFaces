"""Planets: the eight planets where they are today, in 4 px squares, round a sun that holds the time. `python face.py` writes
the images and the screens."""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'kit'))
from kit import Face, Img, Sheet, Strip, Win

f = Face(HERE, 'zwplan01', 'pla2', 'Planets', 'The planets where they are today, and the time in the sun', 'orange')
PX, FLARES, DIRS = 4, 20, 16
SUN = 24                                         # in squares, like every size below but the orbits
#        orbit  across  colours: body, marks
PLANETS = [('mercury', 118, 4, '#D8C4AE', '#94806C'), ('venus', 132, 6, '#FFE08A', '#F2A02E'), ('earth', 146, 8, '#2F8BFF', '#4FD66A'),
           ('mars', 162, 6, '#FF5A36', '#B32E1C'), ('jupiter', 177, 14, '#F9DDB4', '#D9743A'), ('saturn', 189, 10, '#F4C95D', '#C98A2E'),
           ('uranus', 201, 8, '#8FF0E6', '#4CC4CF'), ('neptune', 213, 8, '#5A6BFF', '#A9C2FF')]
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 + 1 / 32
big = lambda a: np.kron(np.asarray(a, float), np.ones((PX, PX)))
art = lambda t: np.array([[c == '#' for c in r] for r in t.split()]) * 1.0


def grid(n):
    """coordinates of the squares of a box of n x n, from its middle"""
    y, x = np.mgrid[0:n, 0:n] + .5
    return x - n / 2, y - n / 2


# ---------- the planets: what is not the body's own colour ----------
MARKS = {
    'mercury': '.... .##. ..#. ....',
    'venus': '...... ##.... ..#### ...... ###... ...##.',
    'earth': '..##.... .####... .###..## .##...## ..#...## ..##...# ..##.... ...#....',
    'mars': '...... .##... ..###. ....## .#.... ......',
    'jupiter': """.............. .............. ############## ############## .............. .............. ######.#######
                  ############## .............. ........####.. ........####.. ############## .............. ..............""",
    'saturn': '.......... .......... ########## .......... .......... .......... ########## ########## .......... ..........',
    'uranus': '.....#.. .....##. .....##. ......#. ......#. .....##. .....##. .....#..',
    'neptune': '........ .###.... ........ ....###. ........ .##..... ..##.... ........'}
BOX = 18
bodies = Sheet(f, 'body', 480)
rows = []
SH = 14
for name, _, d, _, _ in PLANETS:
    x, y = grid(d)
    disc = np.hypot(x, y) < d / 2 + (.12 if d > 4 else -.1)
    bodies.add(name, big(disc))
    bodies.add(name + ' marks', big(art(MARKS[name]) * disc))
    # the side turned away from the sun, in each direction
    X, Y = grid(SH)
    whole = np.hypot(X, Y) < d / 2 + (.12 if d > 4 else -.1)
    cells = []
    for k in range(DIRS):
        a = 2 * math.pi * k / DIRS                       # the way from the sun to the planet, clockwise from the right
        far = np.hypot(X + math.cos(a) * d * .30, Y + math.sin(a) * d * .30)
        cells.append(big(whole * (far > d / 2) * .667))
    rows.append(np.hstack(cells))
# Saturn's ring, tilted, passing behind the planet at the top
X, Y = grid(BOX)
t = math.radians(-22)
u, v = X * math.cos(t) + Y * math.sin(t), -X * math.sin(t) + Y * math.cos(t)
q = np.hypot(u, v / .30)
RING = (abs(q - 7.7) < 1.35) & ~((np.hypot(X, Y) < 5.12) & (v < 0))
bodies.add('ring', big(RING[3:15]))
moon = Sheet(f, 'moon')
moon.column([big(np.ones((2, 2)))])
bodies.pack()
shade = Sheet(f, 'shad').column(rows)

# ---------- the sun, its flares, and the orbits ----------
X, Y = grid(2 * SUN)
R = np.hypot(X, Y)
tile = lambda n: np.tile(BAYER, (n // 4 + 1, n // 4 + 1))[:n, :n]
sun = Sheet(f, 'sun', 480)
sun.add('disc', big(R < SUN))
sun.add('edge', big((R < SUN) & (np.clip((R - SUN + 6.2) / 5, 0, 1) > tile(2 * SUN))))
sun.pack()
FR = 28
X, Y = grid(2 * FR)
Q, A = np.hypot(X, Y), np.arctan2(X, -Y)
flare = Sheet(f, 'flar', 480)
place, whole = [], np.zeros((2 * FR, 2 * FR))
for k in range(FLARES):
    a = 2 * math.pi * (k + .5) / FLARES
    d = abs((A - a + math.pi) % (2 * math.pi) - math.pi) * Q
    one = (Q > SUN + .6) & (Q < SUN + 4.1) & (d < 2.45 - .62 * (Q - SUN))
    whole = np.maximum(whole, one)
    ys, xs = np.where(one)
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    flare.add(k, big(one[y0:y1, x0:x1]))
    place.append((233 + (x0 - FR) * PX, 233 + (y0 - FR) * PX, (x1 - x0) * PX, (y1 - y0) * PX))
flare.pack()
rest = Sheet(f, 'rest').column([big(whole)])
OR = 55
X, Y = grid(2 * OR)
Q = np.hypot(X, Y)
orbits = np.zeros((2 * OR, 2 * OR))
for _, r, *_ in PLANETS:
    # a circle one square wide: the square nearest to it in each column of the flat parts and each row of the steep ones
    for k in range(2 * OR):
        c = k + .5 - OR
        if abs(c) <= r / PX * .7072:
            h = int(round(math.sqrt((r / PX) ** 2 - c * c) - .5))
            orbits[[OR + h, OR - 1 - h], k] = orbits[k, [OR + h, OR - 1 - h]] = 1
orbit = Sheet(f, 'orb').column([big(orbits)])

# ---------- lettering ----------
DIGITS = [
    '.######. ######## ##....## ##....## ##....## ##....## ##....## ##....## ##....## ##....## ##....## ######## .######.',
    '...##... ..###... .####... ...##... ...##... ...##... ...##... ...##... ...##... ...##... ...##... .######. .######.',
    '.######. ######## ##....## ......## ......## .....### ....###. ...###.. ..###... .###.... ###..... ######## ########',
    '.######. ######## ##....## ......## ......## ..#####. ..#####. ......## ......## ......## ##....## ######## .######.',
    '....###. ...####. ...####. ..##.##. ..##.##. .##..##. .##..##. ##...##. ######## ######## .....##. .....##. .....##.',
    '######## ######## ##...... ##...... #######. ######## ......## ......## ......## ......## ##....## ######## .######.',
    '..#####. .######. ###..... ##...... #######. ######## ##....## ##....## ##....## ##....## ##....## ######## .######.',
    '######## ######## ......## ......## .....##. .....##. ....##.. ....##.. ...##... ...##... ..##.... ..##.... ..##....',
    '.######. ######## ##....## ##....## ##....## .######. .######. ##....## ##....## ##....## ##....## ######## .######.']
DIGITS = [art(d) for d in DIGITS]
DIGITS.append(DIGITS[6][::-1, ::-1])
COLON = np.zeros((13, 8))
COLON[3:5, :2] = COLON[8:10, :2] = 1
assert all(d.shape == (13, 8) for d in DIGITS)
num = Strip(f, 'num', [big(d) for d in DIGITS + [COLON]])
SMALL = {
    '0': '#### #..# #..# #..# ####', '1': '.#.. ##.. .#.. .#.. ###.', '2': '#### ...# #### #... ####', '3': '#### ...# .### ...# ####',
    '4': '#..# #..# #### ...# ...#', '5': '#### #... #### ...# ####', '6': '#### #... #### #..# ####', '7': '#### ...# ..#. .#.. .#..',
    '8': '#### #..# #### #..# ####', '9': '#### #..# #### ...# ####', ',': '.... .... .... .... .##. ..#.', 'A': '.##. #..# #### #..# #..#',
    'D': '###. #..# #..# #..# ###.', 'E': '#### #... ###. #... ####', 'F': '#### #... ###. #... #...', 'H': '#..# #..# #### #..# #..#',
    'I': '###. .#.. .#.. .#.. ###.', 'M': '#..# #### #### #..# #..#', 'N': '#..# ##.# #.## #..# #..#', 'O': '.##. #..# #..# #..# .##.',
    'R': '###. #..# ###. #.#. #..#', 'S': '.### #... .##. ...# ###.', 'T': '###. .#.. .#.. .#.. .#..', 'U': '#..# #..# #..# #..# .##.',
    'W': '#..# #..# #### #### #..#'}
CHARS = ''.join(SMALL)
font = Strip(f, 'txt', [big(np.pad(art(g), ((0, 6 - len(g.split())), (0, 1)))) for g in SMALL.values()])


def line(b):
    """a line of 2 px round the digit"""
    a = np.pad(big(b), 2)
    keep = a.copy()
    for dx in (-2, 0, 2):
        for dy in (-2, 0, 2):
            keep = np.minimum(keep, np.roll(np.roll(a, dx, 1), dy, 0))
    return (a - keep)[2:-2, 2:-2]


thin = Strip(f, 'aod', [line(d) for d in DIGITS + [COLON]])


def row(pre, y):
    """six letters in a box that the script centres"""
    return Win(233 - 3 * font.w, y, 6 * font.w, font.h, [Win(i * font.w, 0, font.w, font.h, font.img(0, '%s%d' % (pre, i), BLACK, True)) for i in range(6)], id=pre + 'box')


BLACK = '#010101'
o = f.awake
o.append(Win(233 - OR * PX, 233 - OR * PX, 2 * OR * PX, 2 * OR * PX, Img(orbit.src, 0, 0, '', '#2A3862')))
o.append(Win(233 - FR * PX, 233 - FR * PX, 2 * FR * PX, 2 * FR * PX, Img(rest.src, 0, 0, '', '#6A3214')))
for k, (x, y, w, h) in enumerate(place):
    o.append(Win(x, y, w, h, flare.img(k, 's%d' % k, '#FFC21A', True)))
o.append(Win(233 - SUN * PX, 233 - SUN * PX, 2 * SUN * PX, 2 * SUN * PX, [sun.img('disc', '', '#FF9414'), sun.img('edge', '', '#FFCB2E')]))
for i, (name, r, d, body, marks) in reversed(list(enumerate(PLANETS))):
    m = (BOX - d) // 2 * PX
    inner = [Win(m, m, d * PX, d * PX, [bodies.img(name, '', body), bodies.img(name + ' marks', '', marks)]),
             Win(2 * PX, 2 * PX, SH * PX, SH * PX, Img(shade.src, 0, SH * PX * i, 'z%d' % i, BLACK))]
    if name == 'saturn':
        inner.append(Win(0, 3 * PX, 18 * PX, 12 * PX, bodies.img('ring', '', '#FFEDC4')))
    o.append(Win(233 - BOX * PX // 2, 233 - BOX * PX // 2, BOX * PX, BOX * PX, inner, id='w%d' % i))
o.append(Win(229, 229, 8, 8, Img(moon.src, 0, 0, '', '#FFFFFF'), id='w8'))
TX, AT = 233 - 19 * PX, [0, 9, 21, 30]
o.append(Win(TX, 233 - 26, 38 * PX, num.h, [num.win(x * PX, 0, 0, 'n' + d, BLACK, True) for x, d in zip(AT, 'HhMm')] +
             [Win(18 * PX, 0, 2 * PX, num.h, num.img(10, '', BLACK))], id='time'))
o += [row('d', 233 - 16 * PX + 2), row('p', 233 + 10 * PX - 2 + 2)]
o.append(Win(60, 60, 346, 346, tap='year();'))

f.values = dict(CHARS=CHARS, TW=font.w, NW=num.w, AW=thin.w, AOD_MOVE=14, TX=TX, DIRS=DIRS, SH=SH * PX,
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
        // in whole squares, like everything here
        x = 233 + 4 * Math.round(RINGS[i] * Math.cos(a) / 4);
        y = 233 - 4 * Math.round(RINGS[i] * Math.sin(a) / 4);
        if (i == 2) { ex = x; ey = y; }
        put('#w' + i, x - 36, y - 36);
        a = Math.round(-a / RAD * [[DIRS]] / 360) % [[DIRS]];
        sty('#z' + i, 'left', (-[[SH]] * (a < 0 ? a + [[DIRS]] : a)) + 'px');
      }
      // the moon, on its side of the earth: between the two at new moon
      a = (134.963 + 13.06499295 * day) * RAD;
      x = (297.85 + 12.19074912 * day) * RAD;
      a = (218.316 + 13.17639648 * day + 6.289 * Math.sin(a) + 1.274 * Math.sin(2 * x - a) + 0.658 * Math.sin(2 * x)) * RAD;
      put('#w8', ex + 4 * Math.round(6.4 * Math.cos(a)) - 4, ey - 4 * Math.round(6.4 * Math.sin(a)) - 4);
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
      sty('#time', 'left', ([[TX]] - (HD < 0 ? 16 : 0)) + 'px');
      if (woke && DAY0) animGo(8, 70);
      woke = 0;
    }
    function setDate() {
      txt('d', 6, DAY + ' ' + DD, 235);
      $.get('/Dev/Time/LocalTime/Min', function(t) {
        if (!t) return;
        DAY0 = dayNumber(t);
        animGo(8, 70);
      });
    }
    function setSteps() {
      var i;
      txt('p', 6, thousands(STEPS), 235);
      for (i = 0; i < 20; i++) show('#s' + i, STEPS >= 500 * (i + 1));
    }
"""
f.off = """    woke = 1;
    // nothing of the old time is left for the next wake
    show('#nH', 0); show('#nh', 0); show('#nM', 0); show('#nm', 0);"""

# ---------- always-on: the time, and a dot for each planet ----------
a = f.asleep
a.append(Win(TX, 233 - 26, 38 * PX, thin.h, [thin.win(x * PX, 0, 0, 'a' + d, '#E0912C', True) for x, d in zip(AT, 'HhMm')] +
             [Win(18 * PX, 0, 2 * PX, thin.h, thin.img(10, '', '#8A5A1C'))], id='abox'))
DIM = ['#7A6F64', '#A08A50', '#2F7FE0', '#B5442C', '#A98F70', '#A3853C', '#5E9E98', '#4B57C4']
for i, (name, *_) in enumerate(PLANETS):
    a.append(Win(229, 229, 8, 8, Img(moon.src, 0, 0, '', DIM[i]), id='w%d' % i))
f.asleep_js = SKY + """
    var key = '';
    function more() { setStyle('#abox', 'left', ([[TX]] - (!H24 && H % 12 < 10 && H % 12 ? 16 : 0)) + 'px'); }
    function planets(t) {
      var i, a, d;
      if (key == formatValue(t, 'time dd')) return;
      key = formatValue(t, 'time dd');
      d = dayNumber(t);
      for (i = 0; i < 8; i++) {
        a = longitude(i, d) * RAD;
        setStyle('#w' + i, 'left', Math.round(229 + 0.92 * RINGS[i] * Math.cos(a)) + 'px');
        setStyle('#w' + i, 'top', Math.round(229 - 0.92 * RINGS[i] * Math.sin(a)) + 'px');
      }
    }
"""
f.icons, f.icons_asleep = (308, 218), (300, 218)
f.asleep_time = 'planets(v);'
f.write((10, 9, 7240))

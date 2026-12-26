"""Drawing with a pen: skeleton lettering and lines, rendered smoothly and cut to the four levels of alpha2bit.

Everything here is drawn by distance: a shape is a set of line segments, and a pixel's strength is how far it lies inside
the pen's radius of the nearest one. So lettering can be bent, squeezed or turned and the pen keeps its width."""
import math

import numpy as np
from PIL import Image


def arc(cx, cy, rx, ry, a0, a1, p=2.0, n=None):
    """points of an ellipse (p = 2) or a squarer one (p > 2), degrees, 0 = right, 90 = down"""
    n = n or max(4, int(abs(a1 - a0) / 6))
    out = []
    for i in range(n + 1):
        t = math.radians(a0 + (a1 - a0) * i / n)
        c, s = math.cos(t), math.sin(t)
        out.append((cx + rx * math.copysign(abs(c) ** (2 / p), c), cy + ry * math.copysign(abs(s) ** (2 / p), s)))
    return out


def curve(a, b, c, n=12):
    return [(a[0] * (1 - t) ** 2 + 2 * b[0] * t * (1 - t) + c[0] * t * t, a[1] * (1 - t) ** 2 + 2 * b[1] * t * (1 - t) + c[1] * t * t)
            for t in [i / n for i in range(n + 1)]]


def glyphs(p=2.5):
    """Lettering of our own: each sign is a list of strokes in a box 1 wide and 1 high (some narrower)."""
    A = lambda *a: arc(*a, p=p)
    p2 = min(p, 2.5)
    o = [A(.5, .5, .5, .5, -90, 270)]
    g = {
        '0': o,
        '1': [[(.12, .2), (.5, 0), (.5, 1)]],
        '2': [A(.5, .29, .48, .29, 190, 360) + [(.98, .29)] + A(.42, .30, .56, .32, 0, 50) + [(.02, 1), (1, 1)]],
        '3': [A(.48, .26, .45, .26, 205, 450), A(.48, .74, .52, .26, 270, 515)],
        '4': [[(.78, 1), (.78, 0), (0, .72), (1, .72)]],
        '5': [[(.92, 0), (.14, 0), (.07, .45)] + A(.47, .69, .53, .31, 215, 512)],
        '6': [arc(.5, .69, .5, .31, 180, 540, p=p2), curve((.70, 0), (0, .36), (0, .69))],
        '7': [[(0, 0), (1, 0), (.36, 1)]],
        '8': [A(.5, .245, .43, .245, 90, 450), A(.5, .745, .5, .255, -90, 270)],
        '9': [arc(.5, .31, .5, .31, 0, 360, p=p2), curve((1, .31), (1, .64), (.30, 1))],
        'A': [[(0, 1), (.5, 0), (1, 1)], [(.17, .68), (.83, .68)]],
        'B': [[(0, 1), (0, 0), (.5, 0)] + A(.5, .24, .42, .24, -90, 90) + [(0, .48)], [(.5, .48)] + A(.5, .74, .5, .26, -90, 90) + [(0, 1)]],
        'C': [A(.52, .5, .52, .5, -48, -312)],
        'D': [[(0, 0), (.45, 0)] + A(.45, .5, .55, .5, -90, 90) + [(0, 1), (0, 0)]],
        'E': [[(.95, 0), (0, 0), (0, 1), (.95, 1)], [(0, .49), (.8, .49)]],
        'F': [[(.95, 0), (0, 0), (0, 1)], [(0, .49), (.8, .49)]],
        'G': [A(.52, .5, .52, .5, -48, -270) + A(.52, .5, .48, .5, 90, 0)[0:] + [(1, .54), (.6, .54)]],
        'H': [[(0, 0), (0, 1)], [(1, 0), (1, 1)], [(0, .49), (1, .49)]],
        'I': [[(.5, 0), (.5, 1)]],
        'J': [[(.8, 0), (.8, .7)] + A(.42, .7, .38, .3, 0, 170)],
        'K': [[(0, 0), (0, 1)], [(.95, 0), (0, .6)], [(.3, .42), (1, 1)]],
        'L': [[(0, 0), (0, 1), (.9, 1)]],
        'M': [[(0, 1), (0, 0), (.5, .68), (1, 0), (1, 1)]],
        'N': [[(0, 1), (0, 0), (1, 1), (1, 0)]],
        'O': o,
        'P': [[(0, 1), (0, 0), (.5, 0)] + A(.5, .28, .48, .28, -90, 90) + [(0, .56)]],
        'R': [[(0, 1), (0, 0), (.5, 0)] + A(.5, .27, .47, .27, -90, 90) + [(0, .54)], [(.5, .54), (1, 1)]],
        'S': [A(.5, .25, .46, .25, -28, -270) + A(.5, .75, .5, .25, -90, 152)],
        'T': [[(0, 0), (.5, 0), (1, 0)], [(.5, 0), (.5, 1)]],
        'U': [[(0, 0), (0, .62)] + A(.5, .62, .5, .38, 180, 0) + [(1, 0)]],
        'V': [[(0, 0), (.5, 1), (1, 0)]],
        'W': [[(0, 0), (.25, 1), (.5, .3), (.75, 1), (1, 0)]],
        'X': [[(0, 0), (1, 1)], [(1, 0), (0, 1)]],
        'Y': [[(0, 0), (.5, .52), (1, 0)], [(.5, .52), (.5, 1)]],
        'Z': [[(0, 0), (1, 0), (0, 1), (1, 1)]],
        "'": [[(.5, 0), (.5, .24)]],
        ',': [[(.5, .93), (.4, 1.14)]],
        '-': [[(.1, .5), (.9, .5)]],
        ':': [[(.5, .27), (.5, .28)], [(.5, .73), (.5, .74)]],
        '%': [A(.2, .22, .2, .2, -90, 270), A(.8, .78, .2, .2, -90, 270), [(.9, 0), (.1, 1)]],
    }
    return g


def dense(pts, step=3.0):
    """the same line with more points, so that a bend can bend it"""
    out = [pts[0]]
    for a, b in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / step))
        out += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(1, n + 1)]
    return out


def place(strokes, x, y, w, h, f=None, step=3.0):
    """a glyph at x, y in px; f bends each point"""
    out = []
    for s in strokes:
        q = dense([(x + u * w, y + v * h) for u, v in s], step)
        out.append([f(*c) for c in q] if f else q)
    return out


def distance(lines, w, h, m=60):
    """distance of every pixel centre to the nearest line, as far as m"""
    d = np.full((h, w), 1e9)
    for l in lines:
        if len(l) == 1:
            l = l * 2
        for (x0, y0), (x1, y1) in zip(l, l[1:]):
            a, b = max(0, int(min(x0, x1) - m)), min(w, int(max(x0, x1) + m) + 1)
            c, e = max(0, int(min(y0, y1) - m)), min(h, int(max(y0, y1) + m) + 1)
            if a >= b or c >= e:
                continue
            yy, xx = np.mgrid[c:e, a:b] + .5
            dx, dy = x1 - x0, y1 - y0
            t = np.clip(((xx - x0) * dx + (yy - y0) * dy) / (dx * dx + dy * dy + 1e-9), 0, 1)
            d[c:e, a:b] = np.minimum(d[c:e, a:b], np.hypot(xx - x0 - t * dx, yy - y0 - t * dy))
    return d


def stroke(lines, w, h, width):
    """strength 0 to 1 of a pen of that width"""
    return np.clip(width / 2 - distance(lines, w, h, width / 2 + 2) + .5, 0, 1)


def levels(a):
    """0 to 1 -> the four levels of alpha2bit"""
    return (np.floor(np.clip(a, 0, 1) * 3 + .5) * 85).astype('uint8')


def png(a, path=None):
    """an array of strengths as a white picture with that alpha"""
    v = levels(a)
    im = Image.fromarray(np.dstack([np.full(v.shape + (3,), 255, 'uint8').reshape(v.shape + (3,)), v]), 'RGBA')
    if path:
        im.save(path, optimize=True)
    return im

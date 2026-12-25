"""Writes ../wf.html, ../wf-lowp-q.html and ../wf-preview-q.html from the templates in this folder, with every window at
its exact pixel position. Run it after changing the layout here or the sizes in make-images.py, then check-face.py.

  python build-wf.py"""
import importlib
import os

import pixels as px

art = importlib.import_module('make-images')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BW, BH, TW, TH, IW, IH, MOON = art.BW, art.BH, art.TW, art.TH, art.IW, art.IH, art.MOON

# ---------- layout, in px ----------
MID = 233
TOP_Y = 36                                              # weather and moon
MX, MY = 53, 74                                         # the map
MID_Y = 219                                             # steps, heart rate, body resources
TIME_Y = 257
DATE_Y, SUN_Y = 358, 394
DATE_N, TEMP_N = 13, 5                                  # characters in the date and the temperature
COLON_W, BAR = 19, 5
# left edges across the time row: gauge, H, h, colon, M, m, gauge
XG1, XH1, XH2, XC, XM1, XM2, XG2 = 36, 53, 138, 224, 254, 339, 425
DIGITS = list(zip('HhMm', (XH1, XH2, XM1, XM2)))
AOD_Y, AOD_MOVE = (466 - BH) // 2, 24
LAND = 'c-lightgrey'
OCEAN = 6                                               # empty dots in a row from which on it's cut in two


def img(iid, colour, src, left=0, hidden=False, top=0):
    s = 'left:%dpx;%s%s' % (left, ' top:%dpx;' % top if top else '', ' visibility:hidden;' if hidden else '')
    return '<img %sclass="%s" src="%s" style="%s" />' % ('id="%s" ' % iid if iid else '', colour, art.TAG + src, s)


def win(x, y, w, h, inner, did=''):
    return '  <div %sstyle="left:%dpx; top:%dpx; width:%dpx; height:%dpx;">%s</div>\n' % (
        'id="%s" ' % did if did else '', x, y, w, h, inner)


def letters(pre, n, x, y, colour):
    """n letter windows from x on"""
    blank = -TW * px.CHARS.index(' ')
    return ''.join(win(x + i * TW, y, TW, TH, img('%s%d' % (pre, i), colour, 'txt-q.png', blank, True)) for i in range(n))


def box(did, x, y, w, h, inner):
    """a box that the script slides sideways"""
    return win(x, y, w, h, '\n' + ''.join('  ' + s + '\n' for s in inner.splitlines()) + '  ', did)


def land():
    """The map as one window per row of dots, 3 px high and only as wide as its land, cut in two at the oceans, so the black
    between the rows isn't drawn. Returns the windows and what the script sets."""
    o, first = [], []
    for r, row in enumerate(art.MAP):
        at = [c for c, ch in enumerate(row) if ch == '#']
        runs = [[at[0], at[0]]]
        for c in at[1:]:
            if c - runs[-1][1] > OCEAN:
                runs.append([c, c])
            runs[-1][1] = c
        for a, b in runs:
            x, y, i = a * art.STEP + 1, r * art.STEP + 1, 'm%d' % len(o)
            o.append(win(MX + x, MY + y, (b - a) * art.STEP + art.DOT, art.DOT, img(i, LAND, 'map-q.png', -x, top=-y)))
            first.append("sty('#%s', 'left', '%dpx'); sty('#%s', 'top', '%dpx');" % (i, -x, i, -y))
    return ''.join(o), first


def main():
    rows, first = land()
    o = ['\n  <!-- WEATHER, MOON: slid by topRow() -->\n',
         win(MID, TOP_Y, IW, IH, img('wi', 't-base', 'wx-q.png', -9 * IW, True), 'wibox'),
         box('wbox', MID, TOP_Y, TEMP_N * TW, TH, letters('w', TEMP_N, 0, 0, 't-base')),
         win(MID, TOP_Y, MOON, MOON, img('mo', 't-base', 'moon-q.png', 0, True), 'mobox'),
         '\n  <!-- MAP, then the crosshair: each of its lines has a window as long as the map, and slides under it -->\n',
         rows,
         win(MX, MY, art.MW, art.LINE, img('hl', 't-color', 'hor-q.png', -art.MW, True), 'hw'),
         win(MX, MY, art.LINE, art.MH, img('vl', 't-color', 'ver-q.png', 0, True, -art.MH), 'vw'),
         win(MX, MY, art.SPOT, art.SPOT, img('pl', 't-color', 'spot-q.png', 0, True), 'pw'),
         '\n  <!-- STEPS, HEART RATE, BODY RESOURCES: slid by midRow() -->\n']
    for k, (pre, n) in enumerate((('s', 5), ('h', 3), ('r', 3))):
        o.append(box(pre + 'box', 40 + 130 * k, MID_Y, IW + 6 + n * TW, TH,
                     win(0, 0, IW, IH, img('i' + pre, 't-color', 'ico-q.png', -IW * k)) +
                     letters(pre, n, IW + 6, 0, 't-base')))
        first.append("sty('#i%s', 'left', '%dpx');" % (pre, -IW * k))
    o.append('\n  <!-- TIME between its gauges -->\n')
    for d, x in DIGITS:
        o.append(win(x, TIME_Y, BW, BH, img('t' + d, 't-base', 'big-q.png', -10 * BW, True)))
    o.append(win(XC, TIME_Y, COLON_W, BH, img('tc', 't-base', 'big-q.png', -11 * BW)))
    first.append("sty('#tc', 'left', '%dpx');" % (-11 * BW))
    for i, x in (('gb', XG1), ('gr', XG2)):
        o.append(win(x, TIME_Y, BAR, BH, img(i, 't-color', 'bar-q.png', 0, True)))
    o += ['\n  <!-- DATE, SUNRISE, SUNSET -->\n',
          box('dbox', MID - DATE_N * TW // 2, DATE_Y, DATE_N * TW, TH, letters('d', DATE_N, 0, 0, 't-base')),
          letters('u', 5, MID - 12 - 5 * TW + 3, SUN_Y, 'c-lightgrey'), letters('v', 5, MID + 12, SUN_Y, 'c-lightgrey')]

    a = ['  ' + win(x, AOD_Y, BW, BH, img('t' + d, 'c-lightgrey', 'aod-q.png', -10 * BW, True)) for d, x in DIGITS]
    a.append('  ' + win(XC, AOD_Y, COLON_W, BH, img('tc', 'c-lightgrey', 'aod-q.png', -11 * BW)))

    y = 24                                              # the picker: only the map and the time, so a little lower
    p = [win(MX, MY + y, art.MW, art.MH, img('', LAND, 'map-q.png'))]
    p += [win(x, TIME_Y - 6, BW, BH, img('', 't-base', 'big-q.png', -BW * n)) for (_, x), n in zip(DIGITS, (1, 0, 0, 8))]
    p.append(win(XC, TIME_Y - 6, COLON_W, BH, img('', 't-color', 'big-q.png', -11 * BW)))

    values = dict(CHARS=px.CHARS, TW=TW, BW=BW, IW=IW, MOON=MOON, MID=MID, DATE_N=DATE_N, TEMP_N=TEMP_N, DH=art.DH,
                  PITCH=art.PITCH, MX=MX, MY=MY, MW=art.MW, MH=art.MH, NORTH=art.NORTH, HALF=art.SPOT // 2,
                  FIRST='\n      '.join(first), WINDOWS=''.join(o), AOD=''.join(a), COLON=-11 * BW, AOD_MOVE=AOD_MOVE,
                  PREVIEW=''.join(p))
    for name in ('wf.html', 'wf-lowp-q.html', 'wf-preview-q.html'):
        t = open(os.path.join(HERE, 'template-' + name), encoding='utf8').read()
        for k, v in values.items():
            t = t.replace('[[%s]]' % k, str(v))
        assert '[[' not in t, name
        open(os.path.join(ROOT, name), 'w', encoding='utf8', newline='\n').write(t)
        print('wrote', name)


if __name__ == '__main__':
    main()

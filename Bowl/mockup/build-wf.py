"""Writes ../wf.html, ../wf-lowp-q.html and ../wf-preview-q.html from the templates in this folder, with every window at
its exact pixel position. Run it after changing the layout here or the art in art.py, then check-face.py.

  python build-wf.py"""
import os

import art
from art import BASE, C, CELL, COLS, P, PIECES, PX, PY, ROWS, TH, TW

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

# ---------- layout, in px ----------
MID = 233
DATE_Y, TIME_Y, STEP_Y = 78, 110, 200
BW, BH = art.BW * P, art.BH * P
PITCH = 54
COLON_X, COL_W = 2 * PITCH, art.DT * P
XS = [0, PITCH, COLON_X + 21, COLON_X + 21 + PITCH]     # H h M m, from the time's left edge
TIME_X = MID - (XS[3] + art.DW * P) // 2
AOD_MOVE = 24
FROM = 214                                              # a falling piece starts here, level with the step count
FALL = [.98, .94, .87, .77, .64, .48, .30, .10]          # share of the way left, a frame every GAP ms
LATER, GAP = 4, 45


def outline(n):
    """the always-on line for n pieces: (columns with a flat bar and its row, upright bars (px x, row))"""
    top = [b + 1 for b in BASE]
    for p in art.CELLS[:n]:
        for x, y in p:
            top[x] = min(top[x], y)
    flat = [(a, top[a]) for a in range(COLS) if top[a] <= BASE[a]]
    ups = []
    for a in range(COLS - 1):
        for r in range(min(top[a], top[a + 1]), max(top[a], top[a + 1])):
            if r <= BASE[a] and r <= BASE[a + 1]:
                ups.append((PX + C * (a + 1) - (2 if top[a] < top[a + 1] else 0), r))
    return flat, ups


UPS = max(len(outline(n)[1]) for n in range(PIECES + 1))


def img(iid, colour, src, hidden=False, left=0, top=0):
    return '<img %ssrc="%s%s" style="left:%dpx; top:%dpx; color:%s;%s" />' % (
        'id="%s" ' % iid if iid else '', art.TAG, src, left, top, colour, ' visibility:hidden;' if hidden else '')


def win(x, y, w, h, inner, did=''):
    return '  <div %sstyle="left:%dpx; top:%dpx; width:%dpx; height:%dpx;">%s</div>\n' % (
        'id="%s" ' % did if did else '', x, y, w, h, inner)


def text_row(pre, n, y, colour):
    """n letter windows in a box as wide as the line, which the script slides to centre the text"""
    cells = ''.join('  ' + win(i * TW, 0, TW, TH, img('%s%d' % (pre, i), colour, 'txt-q.png', True)) for i in range(n))
    return win(MID - round((n * TW - 3) / 2), y, n * TW, TH, '\n' + cells + '  ', pre + 'box')


def clock(src, colour, digits=None):
    """the time; digits: fixed ones, for the picker"""
    o = ''.join('  ' + win(x, 0, BW, BH, img('' if digits else 't' + d, colour, src, not digits, -BW * (digits or [0] * 4)[i]))
                for i, (x, d) in enumerate(zip(XS, 'HhMm')))
    o += '  ' + win(COLON_X, 0, COL_W, BH, img('' if digits else 'tc', colour, src, False, -10 * BW))
    return win(TIME_X, TIME_Y, XS[3] + BW, BH, '\n' + o + '  ', '' if digits else 'tbox')


def piece(i, bright=None):
    """a piece of the pile; bright: 0 or 1 for a fixed one, for the picker"""
    s, x, y, w, h = art.shape(i)
    fixed = bright is not None
    return win(PX + C * x, PY + C * y, C * w, C * h,
               img('' if fixed else 'i%d' % i, art.COLOURS[COL[i]], 'pcs-q.png', not fixed, -CELL * art.SHAPES.index(s),
                   -CELL * (bright or 0)), '' if fixed else 'b%d' % i)


COL = art.colours()


def main():
    o = ['\n  <!-- DATE, TIME, STEPS -->\n', text_row('d', 10, DATE_Y, art.GREY), clock('big-q.png', art.WHITE),
         text_row('s', 6, STEP_Y, art.AMBER), '\n  <!-- THE PILE: a window for each piece -->\n']
    o += [piece(i) for i in range(PIECES)]
    a = [clock('aod-q.png', art.AOD_TIME)]
    a += [win(PX + C * i, PY, C, 2, img('F%d' % i, art.AOD_PILE, 'bar-q.png', True), 'f%d' % i) for i in range(COLS)]
    a += [win(PX, PY, 2, C, img('U%d' % i, art.AOD_PILE, 'bar-q.png', True), 'u%d' % i) for i in range(UPS)]
    p = [clock('big-q.png', art.WHITE, [1, 0, 0, 8])] + [piece(i, i >= 23) for i in range(26)]
    tops = [[min(x for x, y in q)] + [min(y for x, y in q if x == c) for c in sorted({x for x, y in q})] for q in art.CELLS]
    values = dict(CHARS=art.CHARS, TW=TW, MID=MID, BW=BW, TIME_X=TIME_X, TIME_X1=TIME_X - PITCH // 2, FALL=FALL, LATER=LATER,
                  GAP=GAP, FROM=FROM, PIECES=PIECES, EACH=art.EACH, CELL=CELL, C=C, PX=PX, PY=PY, COLS=COLS, UPS=UPS,
                  SHAPE=[art.SHAPES.index(art.shape(i)[0]) for i in range(PIECES)],
                  TOP=[PY + C * art.shape(i)[2] for i in range(PIECES)], TOPS=tops, BASE=BASE, COLON=-10 * BW,
                  TAPX=PX, TAPW=C * COLS, TAPH=C * ROWS, AOD_MOVE=AOD_MOVE, WINDOWS=''.join(o), AOD=''.join(a),
                  PREVIEW=''.join(p))
    for name in ('wf.html', 'wf-lowp-q.html', 'wf-preview-q.html'):
        t = open(os.path.join(HERE, 'template-' + name), encoding='utf8').read()
        for k, v in values.items():
            t = t.replace('[[%s]]' % k, str(v))
        assert not any('[[%s]]' % k in t for k in values), name
        open(os.path.join(ROOT, name), 'w', encoding='utf8').write(t)
        print('wrote', name)


if __name__ == '__main__':
    main()

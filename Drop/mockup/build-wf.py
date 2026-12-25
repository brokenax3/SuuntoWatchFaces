"""Writes ../wf.html, ../wf-lowp-q.html and ../wf-preview-q.html from the templates in this folder, with every window at
its exact pixel position. Run it after changing the layout here or the art in art.py, then check-face.py.

  python build-wf.py"""
import os

import art
from art import C, DH, DW, TH, TW

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

# ---------- layout, in px ----------
X = {'H': 131, 'h': 245, 'M': 131, 'm': 245}            # the digits' windows
Y = {'H': 68, 'h': 68, 'M': 248, 'm': 248}
DATE_MID, DAY_Y, NUM_Y = 65, 212, 240
STEP_MID, STEP_Y = 398, 212
SQ_X, SQ_Y, SQ = 364, 243, 12                           # ten small squares, five to a row, the lower row first
AOD_MOVE = 24
# the fall, in px above the piece's place, a frame every GAP ms
FALL = [-140, -124, -101, -71, -35, 0]
LATER, GAP = 4, 45


def img(iid, colour, src, hidden=False, left=0, top=0):
    return '<img %ssrc="%s%s" style="left:%dpx; top:%dpx; color:%s;%s" />' % (
        'id="%s" ' % iid if iid else '', art.TAG, src, left, top, colour, ' visibility:hidden;' if hidden else '')


def win(x, y, w, h, inner, did=''):
    return '  <div %sstyle="left:%dpx; top:%dpx; width:%dpx; height:%dpx;">%s</div>\n' % (
        'id="%s" ' % did if did else '', x, y, w, h, inner)


def text_row(pre, n, y, mid, colour):
    """n letter windows in a box as wide as the line, which the script slides to centre the text"""
    cells = ''.join('  ' + win(i * TW, 0, TW, TH, img('%s%d' % (pre, i), colour, 'txt-q.png', True)) for i in range(n))
    return win(mid - round((n * TW - 3) / 2), y, n * TW, TH, '\n' + cells + '  ', pre + 'box')


SHOWS = {'H': range(3), 'h': range(10), 'M': range(6), 'm': range(10)}   # digits that each place can show


def corner(n, p):
    """left, top, width and height in squares of the box round a piece"""
    q = art.cells(n, p)
    x, y = min(a for a, b in q), min(b for a, b in q)
    return x, y, max(a for a, b in q) + 1 - x, max(b for a, b in q) + 1 - y


def digit(place, n=None):
    """a digit's box, which cuts off what is still above it, and in it a window for each piece of each digit, only as large
    as that piece. All are hidden but the three of the digit shown. n: a fixed one, for the picker"""
    o = ''
    for d in SHOWS[place] if n is None else [n]:
        for p, c in zip('abc', art.PLACES[place]):
            x, y, w, h = corner(d, p)
            i = '%s%s%d' % (place, p, d)
            o += '  ' + win(C * x, C * y, C * w, C * h, img(i if n is None else '', c, 'p%s-q.png' % p, n is None, -DW * d - C * x, -C * y),
                            i + 'w' if n is None else '')
    return win(X[place], Y[place], DW, DH, '\n' + o + '  ')


def square(i):
    return SQ_X + i % 5 * 14, SQ_Y + 14 - i // 5 * 14


def main():
    o = ['\n  <!-- TIME: three pieces to a digit -->\n'] + [digit(d) for d in 'HhMm']
    o += ['\n  <!-- DATE, STEPS -->\n', text_row('w', 3, DAY_Y, DATE_MID, art.WHITE), text_row('d', 2, NUM_Y, DATE_MID, art.GREY),
          text_row('s', 6, STEP_Y, STEP_MID, art.WHITE)]
    warm, cool = (art.CORAL, art.AMBER, art.ROSE), (art.MINT, art.IRIS, art.SKY)
    for i in range(10):
        o.append(win(*square(i), SQ, SQ, img('', art.OFF, 'sq-q.png') +
                     img('q%d' % i, (warm if i < 5 else cool)[i % 3], 'sq-q.png', True)))
    a = ['  ' + win(X[d], Y[d], DW, DH, img('a' + d, art.AOD[d], 'aod-q.png', True)) for d in 'HhMm']
    p = [digit(d, n) for d, n in zip('HhMm', (1, 0, 2, 4))]
    values = dict(TOP=[[C * corner(n, p)[1] for p in 'abc'] for n in range(10)], CHARS=art.CHARS, TW=TW, DW=DW, DH=DH, FALL=FALL, LATER=LATER, GAP=GAP, DATE_MID=DATE_MID,
                  STEP_MID=STEP_MID, X0=X['H'], Y0=Y['H'], TAPW=X['h'] + DW - X['H'], TAPH=Y['M'] + DH - Y['H'],
                  AOD_MOVE=AOD_MOVE, WINDOWS=''.join(o), AOD=''.join(a), PREVIEW=''.join(p))
    for name in ('wf.html', 'wf-lowp-q.html', 'wf-preview-q.html'):
        t = open(os.path.join(HERE, 'template-' + name), encoding='utf8').read()
        for k, v in values.items():
            t = t.replace('[[%s]]' % k, str(v))
        assert not any('[[%s]]' % k in t for k in values), name
        open(os.path.join(ROOT, name), 'w', encoding='utf8').write(t)
        print('wrote', name)


if __name__ == '__main__':
    main()

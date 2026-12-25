"""Writes ../wf.html, ../wf-lowp-q.html and ../wf-preview-q.html from the templates in this folder, with every window at
its exact pixel position. Run it after changing the layout here or the sizes in make-images.py, then check-face.py.

  python build-wf.py"""
import importlib
import os

import creatures as cr
import pixels as px
from pixels import P

art = importlib.import_module('make-images')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

# ---------- layout, in px (all on the 3 px grid) ----------
CX, CY = 126, 60                                        # the creature
TIME_X, TIME_Y, DATE_Y, STEP_Y, NAME_Y = 117, 234, 321, 354, 387
PITCH = 54                                              # from one digit to the next
COLON_X, COL_W = 108, 15                                # colon window, from the time's left edge
MID = 231
PTR_DX = 11                                             # pointer, big pixels right of its mark
DATE_N, STEP_N = 10, 8                                  # characters in each line
NAME_N = max(len(c[1]) for c in cr.CREATURES)
AOD_MOVE = 24
DIM, SAND = '#4A4A54', '#FFE27A'
# drifting specks: (x, y in big pixels, colour), clear of the creature, the scale and the lines of text
A, B, C = '#4A4A54', '#2C4A5E', '#5A7A8C'
SPECKS = [(49, 17, B), (58, 13, A), (97, 11, C), (106, 17, B), (117, 19, A), (126, 26, C), (131, 37, A), (139, 44, C),
          (128, 48, B), (145, 58, B), (134, 63, C), (146, 74, A), (127, 71, A), (136, 82, B), (143, 96, C), (124, 99, A),
          (134, 108, B), (125, 118, C), (122, 131, A), (60, 141, B), (73, 146, C), (92, 143, A), (103, 139, B), (33, 92, B)]

CW, CH = art.CW * P, art.CH * P
BW, BH = art.BW * P, art.BH * P
TW, TH = art.TW * P, art.TH * P
KW, KH = art.BITW * P, art.BITH * P
BLANK = px.CHARS.index(' ')
XS = [0, PITCH, COLON_X + 21, COLON_X + 21 + PITCH]     # H h M m, from the time's left edge


def img(iid, colour, src, left, hidden=False, top=0):
    c = 'class="%s" ' % colour if colour and colour[0] != '#' else ''
    s = 'left:%dpx;%s%s%s' % (left, ' top:%dpx;' % top if top else '',
                              ' color:%s;' % colour if colour[:1] == '#' else '', ' visibility:hidden;' if hidden else '')
    return '<img %s%ssrc="%s" style="%s" />' % ('id="%s" ' % iid if iid else '', c, src, s)


def win(x, y, w, h, inner, did=''):
    return '  <div %sstyle="left:%dpx; top:%dpx; width:%dpx; height:%dpx;">%s</div>\n' % (
        'id="%s" ' % did if did else '', x, y, w, h, inner)


def text_row(pre, n, y, colour):
    """n letter windows in a box as wide as the line, which the script slides to centre the text."""
    cells = ''.join('  ' + win(i * TW, 0, TW, TH, img('%s%d' % (pre, i), colour, 'txt-q.png', -TW * BLANK, True))
                    for i in range(n))
    return win(MID - 3 * round((n * TW - 3) / 6), y, n * TW, TH, '\n' + cells + '  ', pre + 'box')


def scale(lit=None):
    """the whole scale dim, then its ten pieces of 1,000 m in the theme colour; lit: how many show from the start"""
    x, y = art.SX * P, art.SY * P
    ids = lit is None
    o = [win(x, y, art.SW * P, (art.ROWS + 1) * P, img('scl' if ids else '', DIM, 'scl-q.png', 0))]
    for i in range(10):
        if ids or i < lit:
            o.append(win(x, y + 10 * P * i, art.SW * P, 9 * P,
                         img('q%d' % i if ids else '', 't-color', 'scl-q.png', 0, ids, -10 * P * i)))
    return ''.join(o)


def main():
    o = ['\n  <!-- SPECKS drifting in the dark -->\n']
    for i, (x, y, c) in enumerate(SPECKS):
        o.append(win(x * P, y * P, P, P, img('g%d' % i, c, 'bit-q.png', 0)))
    o.append('\n  <!-- CREATURE: two to an image, one shown -->\n')
    n = (len(cr.CREATURES) + 1) // 2
    o.append(win(CX, CY, CW, CH, ''.join(img('cre%d' % i, '', 'cre%d-q.png' % i, 0, True) for i in range(n))))
    o.append('\n  <!-- DEPTH SCALE: dim, the lit thousands over it, the marks of the current thousand, the pointer -->\n')
    o.append(scale())
    for i in range(5):
        o.append(win(0, 0, KW, P, img('ki%d' % i, 't-color', 'bit-q.png', -KW * (1 if i == 0 else 2), True), 'k%d' % i))
    o.append(win(0, 0, 5 * P, KH, img('pt', SAND, 'bit-q.png', -3 * KW), 'ptr'))
    o.append('\n  <!-- TIME: the theme colour, then the white over it, which lets it through towards the foot -->\n')
    o.append('  <div id="tbox" style="left:%dpx; top:%dpx; width:%dpx; height:%dpx;">\n' % (TIME_X, TIME_Y, XS[3] + BW, BH))
    for colour, suffix, src in (('t-color', 's', 'bigs-q.png'), ('t-base', '', 'big-q.png')):
        for x, d in zip(XS, 'HhMm'):
            o.append('  ' + win(x, 0, BW, BH, img('t' + d + suffix, colour, src, -10 * BW, True)))
        o.append('  ' + win(COLON_X, 0, COL_W, BH, img('tc' + suffix, colour, src, -11 * BW)))
    o.append('  </div>\n\n  <!-- DATE, DEPTH, NAME -->\n')
    o.append(text_row('d', DATE_N, DATE_Y, 'c-grey') + text_row('s', STEP_N, STEP_Y, 't-color') +
             text_row('n', NAME_N, NAME_Y, 't-base'))

    # offsets that never change: set once from the script, because the watch can ignore the ones in the HTML
    first = ["sty('#tc%s', 'left', '%dpx');" % (s, -11 * BW) for s in ('s', '')]
    first += ["sty('#q%d', 'top', '%dpx');" % (i, -10 * P * i) for i in range(1, 10)]
    first += ["sty('#ki%d', 'left', '%dpx');" % (i, -KW * (1 if i == 0 else 2)) for i in range(5)]
    first += ["sty('#pt', 'left', '%dpx');" % (-3 * KW)]
    first_js = '\n      '.join(' '.join(first[i:i + 3]) for i in range(0, len(first), 3))

    a = ['  ' + win(CX - 12, CY, CW, CH, img('out0', 't-color', 'out0-q.png', 0, True) + img('out1', 't-color', 'out1-q.png', 0, True))]
    for x, d in zip(XS, 'HhMm'):
        a.append('  ' + win(TIME_X + x, TIME_Y, BW, BH, img('t' + d, 't-color', 'aod-q.png', -10 * BW, True)))
    a.append('  ' + win(TIME_X + COLON_X, TIME_Y, COL_W, BH, img('tc', 't-color', 'aod-q.png', -11 * BW)))

    y = 18                                              # the picker: no lines of text, so a little lower
    p = [win(CX, CY + y, CW, CH, img('', '', 'cre3-q.png', 0)), scale(6)]
    for colour, src in (('t-color', 'bigs-q.png'), ('t-base', 'big-q.png')):
        for x, d in zip(XS, (1, 0, 0, 8)):
            p.append(win(TIME_X + x, TIME_Y + 12 + y, BW, BH, img('', colour, src, -BW * d)))
        p.append(win(TIME_X + COLON_X, TIME_Y + 12 + y, COL_W, BH, img('', colour, src, -11 * BW)))

    values = dict(NAMES=', '.join("'%s'" % c[1] for c in cr.CREATURES), CHARS=px.CHARS, TW=TW, MID=MID, BW=BW, P=P,
                  TIME_X=TIME_X, TIME_X1=TIME_X - PITCH // 2, DATE_N=DATE_N, STEP_N=STEP_N, NAME_N=NAME_N, CW=CW, CH=CH,
                  SY=art.SY, RAD2=art.RAD ** 2, PTR_DX=PTR_DX, FIRST=first_js, WINDOWS=''.join(o), AOD=''.join(a),
                  COLON=-11 * BW, AOD_MOVE=AOD_MOVE, PREVIEW=''.join(p))
    for name in ('wf.html', 'wf-lowp-q.html', 'wf-preview-q.html'):
        t = open(os.path.join(HERE, 'template-' + name), encoding='utf8').read()
        for k, v in values.items():
            t = t.replace('[[%s]]' % k, str(v))
        assert '[[' not in t.replace('[[[', ''), name
        open(os.path.join(ROOT, name), 'w', encoding='utf8').write(t)
        print('wrote', name)


if __name__ == '__main__':
    main()

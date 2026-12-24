"""Writes ../wf.html, ../wf-lowp-q.html and ../wf-preview-q.html from the templates in this folder: the star positions
and every window at its exact pixel position. Run it after changing the layout here or the sizes in make-images.py,
then run check-face.py.

  python build-wf.py"""
import importlib
import os

import pixels as px

art = importlib.import_module('make-images')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
P = art.P

# ---------- layout, in px (all on the 3 px grid) ----------
FX, FY = 93, 54                                 # constellation window
POLE_X, POLE_Y = 390, 141                       # pole star
BODY_X, BODY_Y = 378, 192                       # BODY and, under it, the value
NAME_Y, TIME_X, TIME_Y, DATE_Y, STEP_Y = 255, 114, 288, 372, 402
COL_W = 24                                      # colon window, cut from the middle of its cell
SHADOW = 3                                      # the time's shadow, right and down
NAME_N, DATE_N, STEP_N, BODY_N = 11, 14, 13, 4  # characters in each line
AOD_Y, AOD_MOVE = 197, 24

# ---------- colours that don't follow the theme ----------
STARS = ['#9CC8FF', '#FFE6A8', '#FF9A52']       # by the star's real colour: blue-white, yellow-white, orange
LINK_DIM = '#6A7298'
SKY = '#4A3FA0'
# background stars: (x, y in big pixels, size 0-3, colour)
B, W, Y = '#8E9AC8', '#E4E8FF', '#E8B070'
DOTS = [(50, 9, 1, B), (58, 13, 0, W), (97, 6, 2, W), (109, 12, 0, B), (118, 18, 1, Y), (33, 19, 2, B), (24, 27, 0, W),
        (127, 27, 3, W), (134, 38, 0, B), (16, 36, 1, Y), (21, 49, 3, W), (10, 56, 0, B), (8, 72, 1, B), (18, 77, 0, W),
        (25, 68, 0, Y), (13, 88, 2, W), (24, 95, 0, B), (19, 106, 1, W), (30, 114, 0, Y), (27, 124, 2, B), (37, 132, 0, W),
        (143, 86, 0, W), (134, 92, 1, B), (140, 99, 2, W), (130, 107, 0, Y), (133, 116, 1, W), (124, 124, 0, B),
        (121, 133, 2, Y), (47, 143, 1, B), (107, 144, 0, W)]

CW, CH = art.TXT_W * P, art.TXT_H * P
BW, BH = art.BIG_W * P, art.BIG_H * P
SW, SP, SD, SS = art.STAR * P, art.POLE * P, art.SPARK * P, art.SIGN * P
FW, FH = art.FIG_W * P, art.FIG_H * P
BLANK = px.CHARS.index(' ')


def img(iid, colour, src, left, hidden=False):
    c = 'class="%s" ' % colour if colour[0] != '#' else ''
    s = 'left:%dpx;%s%s' % (left, ' color:%s;' % colour if colour[0] == '#' else '', ' visibility:hidden;' if hidden else '')
    return '<img %s%ssrc="%s" style="%s" />' % ('id="%s" ' % iid if iid else '', c, src, s)


def win(x, y, w, h, inner, did=''):
    return '  <div %sstyle="left:%dpx; top:%dpx; width:%dpx; height:%dpx;">%s</div>\n' % (
        'id="%s" ' % did if did else '', x, y, w, h, inner)


def text_row(pre, n, y, colour, extra='', x=None, h=CH):
    """n letter windows in a box as wide as the line, which the script slides to centre the text."""
    w = n * CW
    x = 234 - w // 2 if x is None else x
    cells = ''.join('  ' + win(i * CW, 0, CW, CH, img('%s%d' % (pre, i), colour, 'txt-q.png', -CW * BLANK, True))
                    for i in range(n))
    return win(x, y, w, h, '\n' + extra + cells + '  ', pre + 'box')


def main():
    figs = [art.figure(z) for z in art.ZODIAC]
    pool = [max(sum(s[3] == c for s in f[0]) for f in figs) for c in range(3)]

    # ---------- the face ----------
    # stars of each figure as x, y, size triples, grouped by colour
    js = []
    for z, (stars, _) in zip(art.ZODIAC, figs):
        js.append('      [%s]' % ', '.join('[%s]' % ','.join('%d,%d,%d' % s[:3] for s in stars if s[3] == c)
                                           for c in range(3)))
    ends = ', '.join('[%d, %d]' % (min(s[0] for s in f[0]), max(s[0] for s in f[0])) for f in figs)

    o = []
    tiles = art.milky_way()
    o.append('\n  <!-- MILKY WAY: %d tiles of sky-q.png -->\n' % len(tiles))
    for i, (tx, ty) in enumerate(tiles):
        o.append(win(tx * art.SKY * P, ty * art.SKY * P, art.SKY * P, art.SKY * P, img('k%d' % i, SKY, 'sky-q.png', 0)))
    o.append('\n  <!-- BACKGROUND STARS -->\n')
    for i, (x, y, s, c) in enumerate(DOTS):
        o.append(win(x * P - 6, y * P - 6, SD, SD, img('g%d' % i, c, 'dot-q.png', -SD * s)))
    o.append('\n  <!-- CONSTELLATION LINES: all of them dim, then a sliding window that uncovers the lit ones from the left -->\n')
    o.append(win(FX, FY, FW, FH, ''.join(img('u%d' % i, LINK_DIM, 'fig%d-q.png' % i, 0, True) for i in range(4))))
    o.append(win(FX, FY, FW, FH, ''.join(img('v%d' % i, 't-color', 'fig%d-q.png' % i, 0, True) for i in range(4)), 'lit'))
    o.append('\n  <!-- CONSTELLATION STARS: %s blue-white, yellow-white and orange ones, placed by the script; a glow\n'
             '       and a white core each -->\n' % ' + '.join(map(str, pool)))
    for c in range(3):
        for i in range(pool[c]):
            n = 'star' + 'abc'[c] + str(i)
            o.append(win(FX, FY, SW, SW, img(n + 'g', STARS[c], 'star-q.png', 0, True) +
                         img(n + 'w', 't-base', 'star-q.png', 0, True), n))
    o.append('\n  <!-- NAME, with the zodiac sign in front -->\n')
    o.append(win(FX, NAME_Y - 3, 12 * P + NAME_N * CW, SS, '\n' +
                 '  ' + win(0, 0, SS, SS, img('sign', 't-color', 'sign-q.png', 0, True)) +
                 ''.join('  ' + win(12 * P + i * CW, 3, CW, CH, img('n%d' % i, 't-base', 'txt-q.png', -CW * BLANK, True))
                         for i in range(NAME_N)) + '  ', 'nbox'))
    o.append('\n  <!-- POLE STAR: body resources, and the value under it -->\n')
    o.append(win(POLE_X, POLE_Y, SP, SP, img('poleg', 't-color', 'pole-q.png', 0) + img('polew', 't-base', 'pole-q.png', -5 * SP)))
    for i, ch in enumerate('BODY'):
        o.append(win(BODY_X + i * CW, BODY_Y, CW, CH, img('l%d' % i, 'c-grey', 'txt-q.png', -CW * px.CHARS.index(ch))))
    o.append(text_row('b', BODY_N, BODY_Y + 27, 't-base', x=BODY_X))
    o.append('\n  <!-- TIME: the shadow in the theme colour, then the digits -->\n')
    xs = [TIME_X, TIME_X + BW, TIME_X + 2 * BW + COL_W, TIME_X + 3 * BW + COL_W]
    cx = TIME_X + 2 * BW
    cut = (BW - COL_W) // 2
    o.append('  <div id="tbox" style="left:%dpx; top:%dpx; width:%dpx; height:%dpx;">\n' %
             (TIME_X, TIME_Y, 4 * BW + COL_W + SHADOW, BH + SHADOW))
    for off, colour, suffix in ((SHADOW, 't-color', 's'), (0, 't-base', '')):
        for x, d in zip(xs, 'HhMm'):
            o.append('  ' + win(x - TIME_X + off, off, BW, BH, img('t' + d + suffix, colour, 'big-q.png', -10 * BW, True)))
        o.append('  ' + win(cx - TIME_X + off, off, COL_W, BH, img('tc' + suffix, colour, 'big-q.png', -11 * BW - cut)))
    o.append('  </div>\n\n  <!-- DATE and TEMPERATURE -->\n')
    o.append(text_row('d', DATE_N, DATE_Y, 'c-lightgrey'))
    o.append('\n  <!-- STEPS / TARGET -->\n')
    o.append(text_row('s', STEP_N, STEP_Y, 't-color'))

    first = ["sty('#k%d', 'left', '%dpx');" % (i, -art.SKY * P * i) for i in range(len(tiles))]
    first += ["sty('#g%d', 'left', '%dpx');" % (i, -SD * s) for i, (x, y, s, c) in enumerate(DOTS)]
    first += ["sty('#l%d', 'left', '%dpx');" % (i, -CW * px.CHARS.index(ch)) for i, ch in enumerate('BODY')]
    first += ["sty('#tc%s', 'left', '%dpx');" % (s, -11 * BW - cut) for s in ('s', '')]
    first_js = '\n      '.join(' '.join(first[i:i + 3]) for i in range(0, len(first), 3))

    values = dict(FIGS=',\n'.join(js), ENDS=ends, POOL=', '.join(map(str, pool)), CHARS=px.CHARS, FIRST=first_js,
                  WINDOWS=''.join(o), FX=FX, FY=FY, FW=FW, FH=FH, TIME_X=TIME_X, TIME_X1=TIME_X - 27, SW=SW, HALF=SW // 2 - 1, CW=CW, BW=BW, SP=SP, SS=SS, P=P,
                  NAME_N=NAME_N, DATE_N=DATE_N, STEP_N=STEP_N, BODY_N=BODY_N, SIGNGAP=12 * P,
                  BODY_X=BODY_X, AOD_MOVE=AOD_MOVE, TILES=len(tiles))

    # ---------- always-on ----------
    a = []
    for x, d in zip(xs, 'HhMm'):
        a.append('  ' + win(x, AOD_Y, BW, BH, img('t' + d, 't-color', 'aod-q.png', -10 * BW, True)))
    a.append('  ' + win(cx, AOD_Y, COL_W, BH, img('tc', 't-color', 'aod-q.png', -11 * BW - cut)))
    values.update(AOD=''.join(a), COLON=-11 * BW - cut)

    # ---------- face picker: Leo, fully lit, and a sample time ----------
    p = []
    leo = art.ZODIAC.index('Leo')
    p.append(win(FX, FY + 21, FW, FH, '<img class="t-color" src="fig%d-q.png" style="left:0px; top:%dpx;" />' % (leo // 3, -FH * (leo % 3))))
    for x, y, s, c in figs[leo][0]:
        p.append(win(FX + x * P - SW // 2 + 1, FY + 21 + y * P - SW // 2 + 1, SW, SW,
                     img('', STARS[c], 'star-q.png', -SW * (5 + s)) + img('', 't-base', 'star-q.png', -SW * (9 + s))))
    for off, colour in ((SHADOW, 't-color'), (0, 't-base')):
        for x, d in zip(xs, (1, 0, 0, 8)):
            p.append(win(x + off, TIME_Y + 12 + off, BW, BH, img('', colour, 'big-q.png', -BW * d)))
        p.append(win(cx + off, TIME_Y + 12 + off, COL_W, BH, img('', colour, 'big-q.png', -11 * BW - cut)))
    values['PREVIEW'] = ''.join(p)

    for name in ('wf.html', 'wf-lowp-q.html', 'wf-preview-q.html'):
        t = open(os.path.join(HERE, 'template-' + name), encoding='utf8').read()
        for k, v in values.items():
            t = t.replace('[[%s]]' % k, str(v))
        pass
        open(os.path.join(ROOT, name), 'w', encoding='utf8').write(t)
        print('wrote', name)


if __name__ == '__main__':
    main()

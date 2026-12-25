"""Writes ../wf.html, ../wf-lowp-q.html and ../wf-preview-q.html from the templates in this folder, with every window at
its exact pixel position. Run it after make-images.py, then check-face.py.

  python build-wf.py"""
import importlib
import json
import os

import explorer as ex
import island as isl
import pixels as px
from blocks import S, TAG
from pixels import P

art = importlib.import_module('make-images')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LAY = json.load(open(os.path.join(HERE, 'layout.json')))

# ---------- layout, in px ----------
IX, IY = 83, 24                                         # the island's picture
TIME_X, TIME_Y, DATE_Y, STEP_Y = 117, 294, 375, 402
PITCH = 54                                              # from one digit to the next
COLON_X, COL_W = 108, 15                                # colon window, from the time's left edge
MID = 231
DATE_N, STEP_N = 10, 6                                  # characters in each line
SKY_R, SKY_W, SKY_H = 214, 24, 26                       # sun and moon: radius of the arc, size of the cube
AOD_MOVE = 24
AOD_LAND, AOD_LIT = 't-color', '#FFC84A'
BW, BH = art.BW * P, art.BH * P
TW, TH = art.TW * P, art.TH * P
BLANK = px.CHARS.index(' ')
XS = [0, PITCH, COLON_X + 21, COLON_X + 21 + PITCH]     # H h M m, from the time's left edge
SHEET = {'day': 'a', 'ngt': 'b'}
LAYERS = [('black', '#000000')] + ex.MATERIALS
OUT_FROM = {'land': (0, 99), 'tree': (1, 99), 'hut4': (4, 5), 'hut5': (5, 99), 'fall': (7, 99), 'pink': (8, 99),
            'twr9': (9, 10), 'twr10': (10, 99), 'man': (0, 99), 'lit4': (4, 99), 'lit10': (10, 99)}  # from and until which stage


def img(iid, colour, src, left, hidden=False, top=0):
    c = 'class="%s" ' % colour if colour and colour[0] != '#' else ''
    s = 'left:%dpx;%s%s%s' % (left, ' top:%dpx;' % top if top else '',
                              ' color:%s;' % colour if colour[:1] == '#' else '', ' visibility:hidden;' if hidden else '')
    return '<img %s%ssrc="%s" style="%s" />' % ('id="%s" ' % iid if iid else '', c, TAG + src, s)


def win(x, y, w, h, inner, did=''):
    return '  <div %sstyle="left:%dpx; top:%dpx; width:%dpx; height:%dpx;">%s</div>\n' % (
        'id="%s" ' % did if did else '', x, y, w, h, inner)


def text_row(pre, n, y, colour):
    """n letter windows in a box as wide as the line, which the script slides to centre the text."""
    cells = ''.join('  ' + win(i * TW, 0, TW, TH, img('%s%d' % (pre, i), colour, 'txt-q.png', -TW * BLANK, True))
                    for i in range(n))
    return win(MID - 3 * round((n * TW - 3) / 6), y, n * TW, TH, '\n' + cells + '  ', pre + 'box')


def tile(set_, key, iid, hidden, fix):
    """one tile of an island: a window onto its place in the sheet"""
    q = LAY[set_]
    x0, y0, x1, y1 = q['fall'] if key[0] == 'f' else q['place'][key]
    ax, ay = q['at'][key]
    if iid:
        fix.append((iid, 'left', -ax * S))
        fix.append((iid, 'top', -ay * S))
    return win(IX + x0 * S, IY + y0 * S, (x1 - x0) * S, (y1 - y0) * S,
               img(iid, '', set_ + 'p-q.png', -ax * S, hidden, -ay * S))


def base(set_, iid, hidden):
    x0, y0, x1, y1 = LAY[set_]['base']
    return win(IX + x0 * S, IY + y0 * S, (x1 - x0) * S, (y1 - y0) * S, img(iid, '', set_ + '-q.png', 0, hidden))


def order(set_):
    return sorted(LAY[set_]['place'], key=lambda k: [int(v) for v in k.split('_')])


def explorer(pose, pre, hidden, fix):
    x, y, w, h = LAY['man'][pose]
    o = []
    for i, (_, colour) in enumerate(LAYERS):
        if pre:
            fix.append(('%s%d' % (pre, i), 'top', -h * S * i))
        o.append(win(IX + x * S, IY + y * S, w * S, h * S,
                     img('%s%d' % (pre, i) if pre else '', colour, pose + '-q.png', 0, hidden, -h * S * i)))
    return ''.join(o)


def main():
    fix = []                                            # offsets that never change: the script sets them once
    o, sky = [], ''
    for set_ in SHEET:
        ax, ay = LAY[set_]['at']['sky']
        iid = SHEET[set_] + 'sky'
        fix += [(iid, 'left', -ax * S), (iid, 'top', -ay * S)]
        sky += img(iid, '', set_ + 'p-q.png', -ax * S, True, -ay * S)
    groups = {}
    for set_, c in SHEET.items():
        o.append('\n  <!-- ISLAND BY %s: the bare land, then what each 1,000 steps adds, then the moving water -->\n'
                 % ('DAY' if c == 'a' else 'NIGHT'))
        o.append(base(set_, c + '0', True))
        g = groups[c] = [[] for _ in range(11)]
        g[0].append('#' + c + '0')
        for key in order(set_):
            iid = c + key.replace('_', 'x')
            g[int(key.split('_')[0])].append('#' + iid)
            o.append(tile(set_, key, iid, True, fix))
        for w in range(3):
            o.append(tile(set_, 'f%d' % w, '%sf%d' % (c, w), True, fix))
    o.append('\n  <!-- SUN AND MOON: one box on the arc, which stays clear of the island -->\n')
    o.append(win(0, 0, SKY_W, SKY_H, sky, 'skybox'))
    o.append('\n  <!-- EXPLORER: a window for each colour, the black under it first; one pose shown -->\n')
    for k, pose in enumerate(ex.POSES):
        o.append(explorer(pose, 'e%dl' % k, True, fix))
    o.append('\n  <!-- TIME: the theme colour, then the white over it, which lets it through towards the foot -->\n')
    o.append('  <div id="tbox" style="left:%dpx; top:%dpx; width:%dpx; height:%dpx;">\n' % (TIME_X, TIME_Y, XS[3] + BW, BH))
    for colour, suffix, src in (('t-color', 's', 'bigs-q.png'), ('t-base', '', 'big-q.png')):
        for x, d in zip(XS, 'HhMm'):
            o.append('  ' + win(x, 0, BW, BH, img('t' + d + suffix, colour, src, -10 * BW, True)))
        o.append('  ' + win(COLON_X, 0, COL_W, BH, img('tc' + suffix, colour, src, -11 * BW)))
        fix.append(('tc' + suffix, 'left', -11 * BW))
    o.append('  </div>\n\n  <!-- DATE AND STEPS -->\n')
    o.append(text_row('d', DATE_N, DATE_Y, 'c-grey') + text_row('s', STEP_N, STEP_Y, 't-color'))
    first = ["sty('#%s', '%s', '%dpx');" % f for f in fix if f[2]]
    first_js = '\n      '.join(' '.join(first[i:i + 3]) for i in range(0, len(first), 3))

    a, afix = [], []
    q = LAY['out']
    for name in OUT_FROM:
        x0, y0, x1, y1 = q['place'][name]
        ax, ay = q['at'][name]
        afix += [("setStyle('#o%s', '%s', '%dpx');" % (name, p, -v * S)) for p, v in (('left', ax), ('top', ay)) if v]
        a.append('  ' + win(IX + x0 * S, IY + y0 * S, (x1 - x0) * S, (y1 - y0) * S,
                            img('o' + name, AOD_LIT if name[:3] == 'lit' else AOD_LAND, 'out-q.png', -ax * S, True, -ay * S)))
    for x, d in zip(XS, 'HhMm'):
        a.append('  ' + win(TIME_X + x, TIME_Y, BW, BH, img('t' + d, 't-color', 'aod-q.png', -10 * BW, True)))
    a.append('  ' + win(TIME_X + COLON_X, TIME_Y, COL_W, BH, img('tc', 't-color', 'aod-q.png', -11 * BW)))

    p = [base('day', '', False)] + [tile('day', key, '', False, []) for key in order('day')]     # the picker
    p += [tile('day', 'f0', '', False, []), explorer('walk', '', False, [])]
    for colour, src in (('t-color', 'bigs-q.png'), ('t-base', 'big-q.png')):
        for x, d in zip(XS, (1, 0, 0, 8)):
            p.append(win(TIME_X + x, TIME_Y + 12, BW, BH, img('', colour, src, -BW * d)))
        p.append(win(TIME_X + COLON_X, TIME_Y + 12, COL_W, BH, img('', colour, src, -11 * BW)))

    js = lambda c: '[' + ', '.join("'%s'" % ', '.join(g) for g in groups[c]) + ']'
    values = dict(CHARS=px.CHARS, TW=TW, MID=MID, BW=BW, TIME_X=TIME_X, TIME_X1=TIME_X - PITCH // 2, DATE_N=DATE_N,
                  STEP_N=STEP_N, SKY_R=SKY_R, SKY_X=233 - SKY_W // 2, SKY_Y=233 - SKY_H // 2, DAYS=js('a'), NIGHTS=js('b'),
                  MAN=json.dumps([', '.join('#e%dl%d' % (k, i) for i in range(len(LAYERS))) for k in range(3)]).replace('"', "'"),
                  MAN_W=json.dumps([LAY['man'][pose][2] * S for pose in ex.POSES]), FIRST=first_js, WINDOWS=''.join(o),
                  AOD=''.join(a), AOD_FIRST='\n        '.join(afix), COLON=-11 * BW, AOD_MOVE=AOD_MOVE, PREVIEW=''.join(p),
                  OUTS='[' + ', '.join("['#o%s', %d, %d]" % ((n,) + r) for n, r in OUT_FROM.items()) + ']')
    for name in ('wf.html', 'wf-lowp-q.html', 'wf-preview-q.html'):
        t = open(os.path.join(HERE, 'template-' + name), encoding='utf8').read()
        for k, v in values.items():
            t = t.replace('[[%s]]' % k, str(v))
        left = [w for w in t.split('[[')[1:] if w.split(']]')[0].isupper()]
        assert not left, (name, left)
        open(os.path.join(ROOT, name), 'w', encoding='utf8').write(t)
        print('wrote', name, t.count('<img '), 'windows')


if __name__ == '__main__':
    main()

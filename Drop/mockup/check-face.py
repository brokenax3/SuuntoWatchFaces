"""Checks the Drop face against what is known to break a build or a face on the Race S (docs/crashes-and-pitfalls.md),
and its pictures against the time, date and steps they should show. Needs Python 3, Pillow and Node.

  python check-face.py

It can't replace building with the SuuntoPlus editor and trying it on the watch."""
import importlib
import json
import os
import re
import subprocess
import sys
import zipfile

from PIL import Image

import art
import draw
from art import C, DH, DW, TW

wf = importlib.import_module('build-wf')
mi = importlib.import_module('make-images')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
problems, notes = set(), []
manifest = json.load(open(os.path.join(ROOT, 'manifest.json')))
html = {t['name']: re.sub(r'<!--.*?-->', '', open(os.path.join(ROOT, t['name']), encoding='utf8').read(), flags=re.S)
        for t in manifest['template']}

# 1. manifest and images
kinds = {i['name']: i['type'] for i in manifest['image']}
used = set(re.findall(r'src="([a-z0-9-]+\.png)"', ''.join(html.values()))) - {'fullscreen-mask.png'}
if len(kinds) > 16 or not set(kinds) == used == {f for f in os.listdir(ROOT) if f.endswith('-q.png')}:
    problems.add('the images on disk, used and in the manifest are not the same')
if manifest.get('complications') != []:
    problems.add('complications should be []')
for n, kind in kinds.items():
    im = Image.open(os.path.join(ROOT, n)).convert('RGBA')
    if kind != 'alpha2bit' or not {v for _, v in im.getchannel('A').getcolors()} <= {0, 85, 170, 255} or im.width > 1122:
        problems.add('%s is not a small enough alpha2bit image' % n)

# the watch can show another face's image that has the same name, so no name may be used by any other face: the folders
# here, the built .wfa files in them, and every branch that git knows
others = {}
for d in sorted(os.listdir(os.path.dirname(ROOT))):
    folder = os.path.join(os.path.dirname(ROOT), d)
    if d == os.path.basename(ROOT) or not os.path.isdir(folder):
        continue
    for f in os.listdir(folder):
        if f.endswith('.png'):
            others[f[:-4]] = d
        elif f.endswith('.wfa'):
            others.update({n[:-4]: d + '/' + f for n in zipfile.ZipFile(os.path.join(folder, f)).namelist() if n.endswith('.pxb')})
git = subprocess.run(['git', '-C', ROOT, 'for-each-ref', '--format=%(objectname)', 'refs/heads', 'refs/remotes'], capture_output=True, text=True)
for ref in set(git.stdout.split()):
    for f in subprocess.run(['git', '-C', ROOT, 'ls-tree', '-r', '--name-only', '--full-tree', ref], capture_output=True, text=True).stdout.split('\n'):
        if f.endswith('-q.png') and f.count('/') == 1 and f.split('/')[0] != os.path.basename(ROOT):
            others[f.split('/')[1][:-4]] = f
for n in kinds:
    if not n.startswith(art.TAG) or n[:-4] in others:
        problems.add('image name %s is not this face\'s own (%s)' % (n, others.get(n[:-4], 'no tag')))
notes.append('image names compared with %d names of other faces' % len(others))

# 2. ids and script: only what works on the watch
RESERVED = {'si', 'circ-mask', 'c-wf', 'charging-icon', 'syncing-icon', 'dnd-icon', 'btnlock-icon', 'pasc-lock-icon',
            'storm-ind', 'fly-icon', 'nofly-icon'}
for name, h in html.items():
    ids = [i for i in re.findall(r'\bid="([^"]+)"', h) if i != 'circ-mask']
    if len(ids) != len(set(ids)) or RESERVED & set(ids):
        problems.add(name + ': an id is used twice or is Suunto\'s own')
    code = '\n'.join(re.findall(r'on(?:Load|Activate|Deactivate)="([^"]*)"', h))
    if code.count('{') != code.count('}') or code.count('(') != code.count(')'):
        problems.add(name + ': the script is cut short')
    bare = re.sub(r"'[^']*'", "''", re.sub(r'(?m)//.*$', '', code))
    for pat, what in ((r'[(=,]\s*/[^/]', 'regular expression'), (r'[^&]&[^&]|[^|]\|[^|]|<<|>>|~', 'bitwise operator'),
                      (r'toString|isNaN|\btry\b|\.fill\(|getContext|charAt|setInterval|\blet\b|\bconst\b|=>', 'risky call')):
        if re.search(pat, bare):
            problems.add('%s: %s in the script' % (name, what))
    if name != 'wf-lowp-q.html' and re.search(r'(left|top|width|height)\s*:\s*[\d.]+%', h):
        problems.add(name + ': percentage position')

# 3. the pieces: each digit is three joined pieces that can drop straight down in their order
for n in range(10):
    done = set()
    for p in 'abc':
        pc = art.cells(n, p)
        seen, todo = set(), [min(pc)]
        while todo:
            x, y = todo.pop()
            if (x, y) in pc and (x, y) not in seen:
                seen.add((x, y))
                todo += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
        if seen != pc or len(pc) not in (2, 3, 5):
            problems.add('digit %d: piece %s is not one piece of 2, 3 or 5 squares' % (n, p))
        if any(x == a and y < b for a, b in pc for x, y in done):
            problems.add('digit %d: piece %s would fall through another' % (n, p))
        done |= pc


def runs(rs):
    out = subprocess.run(['node', os.path.join(HERE, 'run-face.js'), ROOT], input=json.dumps(rs), capture_output=True, text=True)
    if out.returncode:
        sys.exit('script error: ' + out.stderr.strip()[-600:])
    return json.loads(out.stdout)


def look(its, when, reach=231):
    """whole cells only, nothing empty, nothing lit past the round edge"""
    for it in its:
        cell = {'t': TW, 's': 12}.get(it['src'][len(art.TAG)], DW)
        got = draw.lit(it, ROOT)
        if -it['left'] % cell and it['src'][len(art.TAG)] != 'p':          # a piece has a window of its own size
            problems.add('%s: %s shows part of a cell' % (when, it['id']))
        if not got or not got[0].getbbox():
            problems.add('%s: %s is visible but shows nothing' % (when, it['id']))
            continue
        a, x, y = got
        x0, y0, x1, y1 = a.getbbox()
        if max((x + i - 233) ** 2 + (y + j - 233) ** 2 for i in (x0, x1) for j in (y0, y1)) > reach ** 2:
            problems.add('%s: %s reaches past the round edge' % (when, it['id'] or it['src']))


def words(its, pre):
    row = sorted((it['win'][0], int(-it['left'] // TW)) for it in its if re.fullmatch(pre + r'\d', it['id']))
    if any(b[0] - a[0] != TW for a, b in zip(row, row[1:])):
        problems.add('a gap in the line ' + pre)
    return ''.join(art.CHARS[c] for _, c in row)


def clock(its):
    """the time that the squares on the screen read, or None"""
    s = ''
    for d in 'HhMm':
        got = set()
        for it in its:
            lit = draw.lit(it, ROOT) if it['id'][:1] == d and len(it['id']) == 3 else None
            if lit:
                a, x, y = lit
                a = a.point(lambda v: 255 if v else 0)
                got |= {(c, r) for c in range(3) for r in range(5) for q in [(wf.X[d] + c * C + 15 - x, wf.Y[d] + r * C + 6 - y)]
                        if 0 <= q[0] < a.width and 0 <= q[1] < a.height and a.getpixel(q)}
        s += {frozenset(): ' '}.get(frozenset(got)) or next((str(n) for n in range(10) if art.cells(n) == got), '?')
    return s


def shown(view, r):
    return draw.items(os.path.join(ROOT, view), r['styles'])


# 4. every minute of a day in both formats, waking up, with the fall followed to its end
COUNTS = [None, 0, 7, 999, 1000, 1999, 2000, 5240, 9999, 10000, 10320, 14250, 99999, 123456]
DAYS = [('2026-12-25', 'FRI', '25'), ('2027-01-01', 'FRI', '1'), ('2027-02-28', 'SUN', '28'), ('2027-05-05', 'WED', '5'),
        ('2027-08-31', 'TUE', '31'), ('2027-09-30', 'THU', '30'), ('2027-11-08', 'MON', '8'), ('2027-10-16', 'SAT', '16')]
rs, want = [], []
for m in range(1440):
    for h24 in (1, 0):
        day, n = DAYS[(m + h24) % 8], COUNTS[(m * 3 + h24) % len(COUNTS)]
        rs.append(dict(view='wf.html', h24=h24, timers=(m % 7 > 0) + 0, steps=[['wake', '%s %02d:%02d' % (day[0], m // 60, m % 60), n], ['settle']]))
        H = m // 60 if h24 else (m // 60 % 12 or 12)
        want.append((('%02d' if h24 else '%2d') % H + '%02d' % (m % 60), day, min(n or 0, 99999)))
for r, (t, day, n), out in zip(rs, want, runs(rs)):
    when = '%s %s, %s steps' % (day[0], t, n)
    its = shown('wf.html', out[-1])
    look(its, when)
    if clock(its) != t:
        problems.add('%s: the time reads %s' % (when, clock(its)))
    if out[-1]['waiting']:
        problems.add(when + ': the fall does not end')
    if clock(shown('wf.html', out[0]))[:3] != t[:3]:
        problems.add(when + ': the first three digits are not there at once')
    if (words(its, 'w'), words(its, 'd'), words(its, 's')) != (day[1], day[2], '{:,}'.format(n)):
        problems.add('%s: reads %s %s %s' % (when, words(its, 'w'), words(its, 'd'), words(its, 's')))
    if sum(it['id'][:1] == 'q' for it in its) != min(10, n // 1000):
        problems.add(when + ': wrong number of squares')
notes.append('%d wakes, every minute of a day in 12 and 24 hours, one in seven of them without a timer' % len(rs))

# 5. a long session: minutes passing with the screen on, taps and sleeps in the middle of a fall
steps, at = [['wake', '2026-12-25 08:55', 900]], ['0855']
for m in range(8 * 60 + 56, 13 * 60 + 5):
    t = '%02d%02d' % (m // 60, m % 60)
    add = [['minute', '2026-12-25 %s:%s' % (t[:2], t[2:])]] + [['frame']] * (m % 17) + ([['tap']] if m % 3 == 0 else [])
    if m % 5 == 0:
        add += [['frame']] * 3 + [['sleep'], ['wake', '2026-12-25 %s:%s' % (t[:2], t[2:]), 900 + 17 * m]]
    add += [['tap'], ['frame'], ['tap']] if m % 11 == 0 else []
    steps += add + [['settle']]
    at += [None] * len(add) + [t]
out = runs([dict(view='wf.html', steps=steps)])[0]
for s, t, r in zip(steps, at, out):
    its = shown('wf.html', r)
    if s[0] == 'settle' and clock(its) != t:
        problems.add('a session at %s ends up reading %s' % (t, clock(its)))
    if s[0] == 'sleep' and (r['waiting'] or clock(its).strip()):
        problems.add('asleep, but something still shows or runs')
notes.append('a session of %d steps with minutes, taps and sleeps in the middle of a fall' % len(steps))

# 6. work per frame: how many pieces move
one = runs([dict(view='wf.html', steps=[['wake', '2026-12-25 09:41', 5240]] + [['frame']] * 20 + [['tap']] + [['frame']] * 20)])[0]
frames = sum(1 for r in one[:21] if r['waiting'])
notes.append('the fall takes %d frames %d ms apart (%.1f s), moving at most %d pieces a frame, %d after a tap' % (
    frames, wf.GAP, frames * wf.GAP / 1000, max(r['calls'] for r in one[1:21]), max(r['calls'] for r in one[22:])))


# 7. light: share of full white the panel gives out (gamma 2.2), and share of pixels that are on
def light(im):
    lin = [(v / 255) ** 2.2 for v in range(256)]
    raw = im.tobytes()
    px = [tuple(raw[3 * i:3 * i + 3]) for i in range(466 * 466) if (i % 466 - 232.5) ** 2 + (i // 466 - 232.5) ** 2 < 233 ** 2]
    return 100 * sum(lin[r] + lin[g] + lin[b] for r, g, b in px) / 3 / len(px), 100 * sum(p != (0, 0, 0) for p in px) / len(px)


for view, name in (('wf.html', 'awake'), ('wf-lowp-q.html', 'always-on')):
    ts = ['0808', '1111', '2058', '1008', '0941', '2347']
    got = [light(draw.draw(os.path.join(ROOT, view), r[-1]['styles'])) for r in
           runs([dict(view=view, steps=[['wake', '2026-12-25 %s:%s' % (t[:2], t[2:]), 10320], ['settle']]) for t in ts])]
    notes.append('%s: %.2f to %.2f %% of full light, %.0f to %.0f %% of pixels on' % (
        name, min(g[0] for g in got), max(g[0] for g in got), min(g[1] for g in got), max(g[1] for g in got)))

# 8. always-on, every minute in both formats: the right outlines, inside the round edge wherever it moves
rs = [dict(view='wf-lowp-q.html', h24=h, steps=[['wake', '2026-12-25 %02d:%02d' % (m // 60, m % 60), 0]]) for m in range(1440) for h in (1, 0)]
for r, out in zip(rs, runs(rs)):
    t, its = r['steps'][0][1][-5:], shown('wf-lowp-q.html', out[-1])
    look(its, 'always-on ' + t)
    H = int(t[:2]) if r['h24'] else int(t[:2]) % 12 or 12
    got = ''.join(str(int(-i['left'] // DW)) for i in its)
    if got != ('%02d' if r['h24'] else '%d') % H + t[3:]:
        problems.add('always-on at %s reads %s' % (t, got))
far = max((x - 233) ** 2 + (y - 233) ** 2 for x in (wf.X['H'], wf.X['h'] + DW) for y in (wf.Y['H'], wf.Y['M'] + DH)) ** .5 + wf.AOD_MOVE
if far > 231:
    problems.add('always-on can move past the round edge')
look(draw.items(os.path.join(ROOT, 'wf-preview-q.html'), {}), 'picker')

print('PROBLEMS' if problems else 'No problems found.')
for p in sorted(problems)[:40]:
    print('  - ' + p)
print('Notes:')
for n in notes:
    print('  - ' + n)
sys.exit(1 if problems else 0)

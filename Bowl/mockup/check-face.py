"""Checks the Bowl face against what is known to break a build or a face on the Race S (docs/crashes-and-pitfalls.md),
and its pictures against the time, date and steps they should show. Needs Python 3, Pillow and Node.

  python check-face.py

It can't replace building with the SuuntoPlus editor and trying it on the watch."""
import importlib
import json
import os
import random
import re
import subprocess
import sys
import zipfile

from PIL import Image

import art
import draw
from art import C, CELL, CELLS, PIECES, PX, PY, TW

wf = importlib.import_module('build-wf')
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

# 3. the pile: 40 joined pieces that fill the bowl, each dropping straight down onto what is under it
done = set()
for i, p in enumerate(CELLS):
    seen, todo = set(), [p[0]]
    while todo:
        x, y = todo.pop()
        if (x, y) in p and (x, y) not in seen:
            seen.add((x, y))
            todo += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    if len(seen) != len(p) or len(p) not in (2, 3, 5) or max(art.shape(i)[3:]) > 3:
        problems.add('piece %s is not one piece of 2, 3 or 5 squares, at most 3 across' % art.ORDER[i])
    if any(x == a and y < b for a, b in p for x, y in done):
        problems.add('piece %s would fall through another' % art.ORDER[i])
    if any((x, y + 1) not in done and (x, y + 1) not in p and y < art.BASE[x] for x, y in p):
        problems.add('piece %s leaves a hole under it' % art.ORDER[i])
    done |= set(p)
if len(CELLS) != PIECES or any(max((PX + C * a - 233) ** 2 + (PY + C * b - 233) ** 2 for a in (x, x + 1) for b in (y, y + 1)) > 228 ** 2 for x, y in done):
    problems.add('the pile is not %d pieces inside the round edge' % PIECES)
if any(wf.COL[i] == wf.COL[j] and any(abs(x - a) + abs(y - b) == 1 for x, y in CELLS[i] for a, b in CELLS[j]) for i in range(PIECES) for j in range(i)):
    problems.add('two pieces of the same colour touch')


def runs(rs):
    out = subprocess.run(['node', os.path.join(HERE, 'run-face.js'), ROOT], input=json.dumps(rs), capture_output=True, text=True)
    if out.returncode:
        sys.exit('script error: ' + out.stderr.strip()[-600:])
    return json.loads(out.stdout)


BOX = {}


def look(its, when, reach=231):
    """whole cells only, nothing empty, no text lit past the round edge (the pieces are looked at above)"""
    for it in its:
        k = it['src'][len(art.TAG):][:3]
        cell = {'txt': TW, 'big': wf.BW, 'aod': wf.BW, 'pcs': CELL, 'bar': 1}[k]
        if -it['left'] % cell or -it['top'] % CELL:
            problems.add('%s: %s shows part of a cell' % (when, it['id']))
        key = (it['src'], it['left'], it['top'], it['win'], it['clip'])
        if key not in BOX:
            got = draw.lit(it, ROOT)
            b = got and got[0].getbbox()
            BOX[key] = b and max((got[1] + i - 233) ** 2 + (got[2] + j - 233) ** 2 for i in b[::2] for j in b[1::2])
        if not BOX[key]:
            problems.add('%s: %s is visible but shows nothing' % (when, it['id']))
        elif BOX[key] > reach ** 2 and k not in ('bar', 'pcs'):
            problems.add('%s: %s reaches past the round edge' % (when, it['id'] or it['src']))


def words(its, pre):
    s, last = '', None
    for x, c in sorted((it['win'][0], int(-it['left'] // TW)) for it in its if re.fullmatch(pre + r'\d', it['id'])):
        s += ' ' * int((x - last) // TW - 1) if last is not None else ''
        s, last = s + art.CHARS[c], x
    return s


def clock(its):
    row = sorted((it['win'][0], int(-it['left'] // wf.BW)) for it in its if re.fullmatch('t[HhMmc]', it['id']))
    if len(row) > 1 and abs(row[0][0] + row[-1][0] + art.DW * art.P - 466) > 3:
        problems.add('the time is off centre')
    return ''.join('0123456789:'[c] for _, c in row)


def shown(view, r):
    return draw.items(os.path.join(ROOT, view), r['styles'])


def pile(its):
    """{piece: (bright, px above its place)}, after making sure that each window shows its own shape"""
    o = {}
    for it in its:
        if it['id'][:1] == 'i':
            i = int(it['id'][1:])
            s, x, y, w, h = art.shape(i)
            if art.SHAPES[int(-it['left'] // CELL)] != s or it['win'][0] != PX + C * x or it['win'][2:] != (C * w, C * h):
                problems.add('piece %d shows another shape or stands in the wrong place' % i)
            o[i] = (it['top'] < 0, PY + C * y - it['win'][1])
    return o


def full(n):
    n = min(PIECES, n // art.EACH)
    return {i: (i >= n - 3, 0) for i in range(n)}


# 4. every minute of a day in both formats, and every count of pieces
MON = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC']
DAYS = [('2026-12-25', 'FRI'), ('2027-01-01', 'FRI'), ('2027-02-28', 'SUN'), ('2027-05-05', 'WED'), ('2027-08-31', 'TUE'),
        ('2027-09-30', 'THU'), ('2027-11-08', 'MON'), ('2027-10-16', 'SAT'), ('2027-03-02', 'TUE'), ('2027-04-10', 'SAT'),
        ('2027-06-11', 'FRI'), ('2027-07-12', 'MON')]
rs, want = [], []
for m in range(1440):
    for h24 in (1, 0):
        day = DAYS[(m + h24) % 12]
        n = [250 * (m % 41), 250 * (m % 41) + 249, 250 * (m % 60) + 17, 99999, 123456, 0][m % 6]
        rs.append(dict(view='wf.html', h24=h24, timers=(m % 7 > 0) + 0, steps=[['wake', '%s %02d:%02d' % (day[0], m // 60, m % 60), n], ['settle']]))
        H = m // 60 if h24 else (m // 60 % 12 or 12)
        want.append((('%02d' if h24 else '%d') % H + ':%02d' % (m % 60), day, min(n, 99999)))
for r, (t, day, n), out in zip(rs, want, runs(rs)):
    when = '%s %s, %s steps' % (day[0], t, n)
    its = shown('wf.html', out[-1])
    look(its, when)
    if clock(its) != t or clock(shown('wf.html', out[0])) != t:
        problems.add('%s: the time reads %s' % (when, clock(its)))
    if (words(its, 'd'), words(its, 's')) != ('%s %s %s' % (day[1], day[0][8:], MON[int(day[0][5:7]) - 1]), '{:,}'.format(n)):
        problems.add('%s: reads %s, %s' % (when, words(its, 'd'), words(its, 's')))
    if pile(its) != full(n) or out[-1]['waiting']:
        problems.add(when + ': the pile is not what it should be')
notes.append('%d wakes, every minute of a day in 12 and 24 hours, 0 to 40 pieces, one in seven of them without a timer' % len(rs))

# 5. days of walking with the screen on, taps, sleeps and missing readings, also in the middle of a fall
rnd, steps, at, n, awake = random.Random(4), [['wake', '2026-12-25 08:00', 0]], [0], 0, True
for k in range(4000):
    if not awake:
        n = 0 if rnd.random() < .04 else n + rnd.choice((0, 60, 300, 2500))     # 0: a new day
        steps.append(['wake', '2026-12-25 %02d:%02d' % (k // 60 % 24, k % 60), None if rnd.random() < .05 else n])
        awake = True
        at.append(at[-1] if steps[-1][2] is None else n)
        continue
    q = rnd.random()
    if q < .4:
        n += rnd.choice((3, 80, 260, 700))
        steps.append(['count', n])
    elif q < .75:
        steps.append(['frame'])
    elif q < .85:
        steps.append(['settle'])
    elif q < .93:
        steps.append(['tap'])
    else:
        steps.append(['sleep'])
        awake = False
    at.append(n if q < .4 else at[-1])
for s, n, r in zip(steps, at, runs([dict(view='wf.html', steps=steps)])[0]):
    its = shown('wf.html', r)
    p, f = pile(its), full(n)
    look(its, 'walking, %d steps' % n)
    if not r['waiting'] and p != f:
        problems.add('walking: the pile at %d steps is not what it should be after %s' % (n, s[0]))
    # while pieces fall: only the newest three may be missing or in the air, and never under their place
    if any(k not in f or p[k][0] != f[k][0] or p[k][1] < 0 for k in p) or any((k not in p or p[k][1]) and k < len(f) - 3 for k in f):
        problems.add('walking: a wrong piece moves at %d steps' % n)
    if s[0] == 'sleep' and (r['waiting'] or clock(its) != ':'):
        problems.add('asleep, but the time still shows or something runs')
notes.append('%d steps of walking, taps, sleeps, new days and missing readings, also in the middle of a fall' % len(steps))

# 6. work: what a wake sets, and how many pieces move
one = runs([dict(view='wf.html', steps=[['wake', '2026-12-25 09:41', 9400], ['settle'], ['sleep'], ['wake', '2026-12-25 09:52', 9430]] +
                 [['frame']] * 8 + [['tap']] + [['frame']] * 20)])[0]
frames = sum(1 for r in one[3:12] if r['waiting'])
notes.append('styles set: %d on the first wake, %d on a later one; then %d frames %d ms apart (%.1f s), at most %d a frame, %d after a tap' % (
    one[0]['calls'], one[3]['calls'], frames, wf.GAP, frames * wf.GAP / 1000, max(r['calls'] for r in one[4:12]), max(r['calls'] for r in one[13:])))


# 7. light: share of full white the panel gives out (gamma 2.2), and share of pixels that are on
def light(im):
    lin = [(v / 255) ** 2.2 for v in range(256)]
    raw = im.tobytes()
    px = [tuple(raw[3 * i:3 * i + 3]) for i in range(466 * 466) if (i % 466 - 232.5) ** 2 + (i // 466 - 232.5) ** 2 < 233 ** 2]
    return 100 * sum(lin[r] + lin[g] + lin[b] for r, g, b in px) / 3 / len(px), 100 * sum(p != (0, 0, 0) for p in px) / len(px)


for view, name in (('wf.html', 'awake'), ('wf-lowp-q.html', 'always-on')):
    for n in (0, 5000, 10000):
        got = [light(draw.draw(os.path.join(ROOT, view), r[-1]['styles'])) for r in
               runs([dict(view=view, steps=[['wake', '2026-12-25 ' + t, n], ['settle']]) for t in ('08:08', '11:11', '20:58')])]
        notes.append('%s, %d steps: %.2f to %.2f %% of full light, %.0f %% of pixels on' % (
            name, n, min(g[0] for g in got), max(g[0] for g in got), max(g[1] for g in got)))

# 8. always-on: every minute in both formats, every pile; the line follows the top of the pile
rs = [dict(view='wf-lowp-q.html', h24=h, steps=[['wake', '2026-12-25 %02d:%02d' % (m // 60, m % 60), None if m % 50 == 49 else 250 * (m % 50)]])
      for m in range(1440) for h in (1, 0)]
for r, out in zip(rs, runs(rs)):
    (_, t, n), its = r['steps'][0], shown('wf-lowp-q.html', out[-1])
    out[-1]['styles']['#aodcontent'] = {}
    its = shown('wf-lowp-q.html', out[-1])                      # without the shift
    look(its, 'always-on ' + t, 231 - wf.AOD_MOVE)
    H = int(t[-5:-3]) if r['h24'] else int(t[-5:-3]) % 12 or 12
    if clock(its) != ('%02d' if r['h24'] else '%d') % H + t[-3:]:
        problems.add('always-on at %s reads %s' % (t, clock(its)))
    flat, ups = wf.outline(min(PIECES, (n or 0) // 250))
    got = sorted(it['win'][:2] for it in its if it['id'][0] == 'F'), sorted(it['win'][:2] for it in its if it['id'][0] == 'U')
    if got != (sorted((PX + C * a, PY + C * b) for a, b in flat), sorted((x, PY + C * b) for x, b in ups)):
        problems.add('always-on at %s steps: the line does not follow the pile' % n)
look(draw.items(os.path.join(ROOT, 'wf-preview-q.html'), {}), 'picker')

print('PROBLEMS' if problems else 'No problems found.')
for p in sorted(problems)[:40]:
    print('  - ' + p)
print('Notes:')
for n in notes:
    print('  - ' + n)
sys.exit(1 if problems else 0)

"""Checks the Binary face against what the Race S build and watch are known to accept (docs/crashes-and-pitfalls.md), its
own images, and every minute of the day. Needs Python 3, Pillow and Node. It can't replace the real build and watch.

  python check-face.py"""
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
problems = []
manifest = json.load(open(os.path.join(ROOT, 'manifest.json')))
html = open(os.path.join(ROOT, 'wf.html'), encoding='utf8').read()

# manifest, images and ids
declared = {i['name'] for i in manifest['image']}
lowp = open(os.path.join(ROOT, 'wf-lowp-q.html'), encoding='utf8').read()       # check-always-on.py checks the rest of it
used = set(re.findall(r'src="([a-z0-9-]+\.png)"', html + lowp)) - {'fullscreen-mask.png'}
if used != declared:
    problems.append('images used and declared differ: %s' % (used ^ declared))
if len(declared) > 16 or manifest.get('complications') != []:
    problems.append('more than 16 images, or complications is not []')
for t in manifest['template']:
    if not os.path.exists(os.path.join(ROOT, t['name'])):
        problems.append('template missing: ' + t['name'])
ids = re.findall(r'\bid="([^"]+)"', html)
if len(ids) != len(set(ids)):
    problems.append('duplicate ids')
for i in set(ids) & {'si', 'c-wf', 'charging-icon', 'syncing-icon', 'dnd-icon', 'btnlock-icon', 'pasc-lock-icon',
                     'storm-ind', 'fly-icon', 'nofly-icon'}:
    problems.append('id clashes with a Suunto part: ' + i)

# script: nothing the watch is known to choke on, and no double quote cutting it short
code = ''.join(re.findall(r'on(?:Load|Activate|Deactivate)="([^"]*)"', html))
bare = re.sub(r'//[^\n]*', '', re.sub(r"'[^']*'", "''", code))
for pat in (r'(?:[(=,:]|return)\s*/[^/*]', r'[^&]&[^&]|[^|]\|[^|]|<<|>>|~', r'toString', r'isNaN', r'\btry\b', r'\.fill\s*\(',
            r'getContext'):
    if re.search(pat, bare):
        problems.append('not allowed in the script: ' + pat)

# windows: whole px cells, inside the round screen, not overlapping
win = re.compile(r'<div style="left:(\d+)px; top:(\d+)px; width:(\d+)px; height:(\d+)px;"><img id="([^"]+)"[^>]*src="([^"]+)"')
windows = {m.group(5): tuple(int(m.group(i)) for i in range(1, 5)) + (m.group(6),) for m in win.finditer(html)}
width = {}
for wid, (x, y, w, h, src) in windows.items():
    im = Image.open(os.path.join(ROOT, src))
    width[src] = im.width
    if im.height != h or im.width % w:
        problems.append('%s is %s, its window %s is %dx%d' % (src, im.size, wid, w, h))
    for cx, cy in ((x, y), (x + w, y), (x, y + h), (x + w, y + h)):
        if (cx - 233) ** 2 + (cy - 233) ** 2 > 228 ** 2:
            problems.append('window %s reaches the edge of the screen' % wid)
boxes = list(windows.items())
for i, (a, (x1, y1, w1, h1, _)) in enumerate(boxes):
    for b, (x2, y2, w2, h2, _) in boxes[i + 1:]:
        if x1 < x2 + w2 and x2 < x1 + w1 and y1 < y2 + h2 and y2 < y1 + h1:
            problems.append('windows overlap: %s and %s' % (a, b))


def run(*args):
    out = subprocess.run(['node', os.path.join(HERE, 'run-face.js'), ROOT] + [str(a) for a in args],
                         capture_output=True, text=True)
    if out.returncode:
        problems.append('script error with %s: %s' % (args, out.stderr.strip()[-300:]))
        return {}
    st = json.loads(out.stdout)['styles']
    for sel, props in st.items():
        if sel[1:] not in windows:
            problems.append('style set on an id that has no window: ' + sel)
        elif 'left' in props:
            w, src = windows[sel[1:]][2], windows[sel[1:]][4]
            off = -float(props['left'][:-2])
            if off < 0 or off % w or off + w > width[src]:
                problems.append('%s is between or outside its cells: %s' % (sel, props['left']))
    return st


def digits(st):
    # what someone reading the squares gets, from their position on the screen: 8 4 2 1 from left to right
    cols = sorted({windows[i][0] for i in windows if re.match(r'b\d\d$', i)})
    rows = sorted({windows[i][1] for i in windows if re.match(r'b\d\d$', i)})
    out = [0, 0, 0, 0]
    for i, (x, y, w, h, src) in windows.items():
        if re.match(r'b\d\d$', i):
            s = st.get('#' + i, {})
            if s.get('visibility') != 'VISIBLE':
                problems.append('square %s not shown' % i)
            if s.get('left') == '%dpx' % -w:
                out[rows.index(y)] += 2 ** (3 - cols.index(x))
    return '%d%d:%d%d' % tuple(out)


def text(st, pre, n):
    chars = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ '
    out = ''
    for i in range(n):
        s = st.get('#%s%d' % (pre, i), {})
        # a blank is a hidden window
        out += ' ' if s.get('visibility') == 'HIDDEN' else chars[int(-float(s['left'][:-2])) // windows[pre + '0'][2]]
    return out


runs = 0
MINUTES = ['%02d:%02d' % divmod(m, 60) for m in range(1440)]
with ThreadPoolExecutor(os.cpu_count()) as pool:
    results = list(pool.map(run, MINUTES))
for hm, st in zip(MINUTES, results):
    runs += 1
    got = digits(st)
    if got != hm:
        problems.append('%s reads %s' % (hm, got))
for h in range(24):
    hm, want = '%02d:59' % h, '%02d:59' % ((h % 12) or 12)
    runs += 1
    got = digits(run(hm, '2026-12-24', 0, 'none', 0))
    if got != want:
        problems.append('12-hour clock: %s reads %s' % (hm, got))
for day, want in (('2026-12-24', 'THU24DEC'), ('2027-01-01', 'FRI01JAN'), ('2027-02-28', 'SUN28FEB'), ('2027-03-31', 'WED31MAR'),
                  ('2027-05-03', 'MON03MAY'), ('2027-08-10', 'TUE10AUG'), ('2027-10-09', 'SAT09OCT')):
    for steps, battery in ((0, 0), (7, 4), (999, 'none'), (6420, 55), (12345, 100), (123456, 96)):
        st = run('09:21', day, steps, battery, 1, '23:47')      # sleep, then wake at 23:47
        runs += 1
        if digits(st) != '23:47' or text(st, 'd', 8) != want or text(st, 's', 5).strip() != str(min(steps, 99999)):
            problems.append('wrong after a second wake: %s %s %s' % (day, steps, battery))
        level = st.get('#bat', {})
        if battery == 'none':
            if level.get('visibility') == 'VISIBLE':
                problems.append('battery shown without a reading')
        elif abs(-float(level['left'][:-2]) / windows['bat'][2] - battery / 10.0) > 1:
            problems.append('battery %s shows %s' % (battery, level['left']))

print('\n'.join(['PROBLEMS'] + ['  - ' + p for p in dict.fromkeys(problems)]) if problems else 'No problems found.')
size = sum(Image.open(os.path.join(ROOT, n)).width * Image.open(os.path.join(ROOT, n)).height // 4 for n in declared)
print('%d runs of the script; %d image windows; images of both views as alpha2bit about %.1f KB' % (runs, len(windows), size / 1000.0))
sys.exit(1 if problems else 0)

"""Checks the always-on view, wf-lowp-q.html: its images and script, every minute of the day read back from both the squares
and the digits, that it stays on the round screen as it moves, and how much of the screen it lights. Needs Python 3,
Pillow and Node. It can't show how dim the watch makes it.

  python check-always-on.py"""
import json
import math
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LIMIT = 10          # % of the screen lit: Garmin's rule for its AMOLED watches, as Suunto gives none
problems = []
html = open(os.path.join(ROOT, 'wf-lowp-q.html'), encoding='utf8').read()

code = ''.join(re.findall(r'on(?:Load|Activate|Deactivate)="([^"]*)"', html))
bare = re.sub(r'//[^\n]*', '', re.sub(r"'[^']*'", "''", code))
for pat in (r'(?:[(=,:]|return)\s*/[^/*]', r'[^&]&[^&]|[^|]\|[^|]|<<|>>|~', r'toString', r'isNaN', r'\btry\b', r'\.fill\s*\(',
            r'getContext', r'\$\.get'):
    if re.search(pat, bare):
        problems.append('not allowed in the script: ' + pat)
if '#c-helper-lowp' not in html:
    problems.append('the #c-helper-lowp import is missing')

win = re.compile(r'<div style="left:(\d+)px; top:(\d+)px; width:(\d+)px; height:(\d+)px;"><img id="([^"]+)"[^>]*src="([^"]+)"')
windows = {m.group(5): tuple(int(m.group(i)) for i in range(1, 5)) + (m.group(6),) for m in win.finditer(html)}
if len(windows) != 17 or len(windows) != len(re.findall(r'<img ', html)):
    problems.append('expected 13 squares and 4 digits, found %d windows' % len(windows))
boxes = list(windows.values())
for i, (x1, y1, w1, h1, _) in enumerate(boxes):
    for x2, y2, w2, h2, _ in boxes[i + 1:]:
        if x1 < x2 + w2 and x2 < x1 + w1 and y1 < y2 + h2 and y2 < y1 + h1:
            problems.append('windows overlap')
strips, lit = {}, {}
for x, y, w, h, src in windows.values():
    if src not in strips:
        strips[src] = Image.open(os.path.join(ROOT, src)).getchannel('A')
    im = strips[src]
    if im.height != h or im.width % w:
        problems.append('%s is %s, its window is %dx%d' % (src, im.size, w, h))
    for n in range(im.width // w):
        lit[src, n] = sum(im.crop((n * w, 0, n * w + w, h)).histogram()[1:])


def run(args):
    out = subprocess.run(['node', os.path.join(HERE, 'run-face.js'), '--always-on', ROOT] + args, capture_output=True, text=True)
    return json.loads(out.stdout)['styles'] if out.returncode == 0 else out.stderr.strip()[-300:]


def check(hm, want, st):
    if isinstance(st, str):
        problems.append('script error at %s: %s' % (hm, st))
        return 0
    move = st.pop('#aodcontent', {'left': '0px', 'top': '0px'})
    mx, my = float(move['left'][:-2]), float(move['top'][:-2])
    if not 22 < math.hypot(mx, my) < 26:
        problems.append('%s moves %s' % (hm, move))
    if set(st) != {'#' + i for i in windows}:
        problems.append('%s leaves windows unset, or sets others' % hm)
        return 0
    cols = sorted({v[0] for i, v in windows.items() if i[0] == 'b'})
    rows = sorted({v[1] for i, v in windows.items() if i[0] == 'b'})
    squares, digits, total = [0] * 4, [None] * 4, 0
    for i, (x, y, w, h, src) in windows.items():
        cell = -float(st['#' + i]['left'][:-2]) / w
        if st['#' + i].get('visibility') != 'VISIBLE' or (src, cell) not in lit:
            problems.append('%s: %s is hidden or between cells' % (hm, i))
            return 0
        total += lit[src, cell]
        for cx, cy in ((x, y), (x + w, y), (x, y + h), (x + w, y + h)):
            if math.hypot(cx + mx - 233, cy + my - 233) > 228:
                problems.append('%s: %s reaches the edge of the screen' % (hm, i))
        if i[0] == 'b':
            squares[rows.index(y)] += 2 ** (3 - cols.index(x)) if cell == 1 else 0
        else:
            digits[min(range(4), key=lambda r: abs(rows[r] - y - h / 2))] = int(cell)
    for name, got in (('squares', squares), ('digits', digits)):
        if '%s%s:%s%s' % tuple(got) != want:
            problems.append('%s: the %s read %s' % (hm, name, got))
    return 100 * total / (math.pi * 233 ** 2)


jobs = [('%02d:%02d' % divmod(m, 60), '%02d:%02d' % divmod(m, 60), '1') for m in range(1440)]
jobs += [('%02d:59' % h, '%02d:59' % ((h % 12) or 12), '0') for h in range(24)]
with ThreadPoolExecutor(os.cpu_count()) as pool:
    results = list(pool.map(lambda j: run([j[0], '2026-12-24', '0', 'none', j[2]]), jobs))
shares = [check(hm, want, st) for (hm, want, _), st in zip(jobs, results)]
if max(shares) > LIMIT:
    problems.append('lights %.1f%% of the screen' % max(shares))

print('\n'.join(['PROBLEMS'] + ['  - ' + p for p in dict.fromkeys(problems)]) if problems else 'No problems found.')
print('%d runs; lights %.1f%% of the screen on average, %.1f%% at most' % (len(jobs), sum(shares) / len(shares), max(shares)))
sys.exit(1 if problems else 0)

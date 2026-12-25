"""Checks the Deep dive face against what is known to break a build or a face on the Race S
(docs/crashes-and-pitfalls.md) and against its own images and readings. Needs Python 3, Pillow and Node.

  python check-face.py

It can't replace building with the SuuntoPlus editor and trying it on the watch."""
import importlib
import json
import os
import re
import subprocess
import sys

from PIL import Image

import creatures as cr
import draw
import pixels as px
from pixels import P

art = importlib.import_module('make-images')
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
on_disk = {f for f in os.listdir(ROOT) if f.endswith('-q.png')}
if len(kinds) > 16:
    problems.add('%d images: the build takes at most 16 for a display' % len(kinds))
if not set(kinds) == used == on_disk:
    problems.add('images differ: manifest %s, used %s, on disk %s' % (sorted(kinds), sorted(used), sorted(on_disk)))
if manifest.get('complications') != []:
    problems.add('complications should be []')
size = 0
for n, kind in kinds.items():
    im = Image.open(os.path.join(ROOT, n)).convert('RGBA')
    size += im.width * im.height // (4 if kind == 'alpha2bit' else 1)
    if kind == 'c64':
        if len(im.getcolors(999999)) > 64 or im.width > 512 or im.width * im.height > 120000:
            problems.add('%s is too big or has too many colours for c64' % n)
        if im.getchannel('A').getextrema() != (255, 255):
            problems.add('%s is not opaque' % n)
    elif kind != 'alpha2bit' or not {v for _, v in im.getchannel('A').getcolors()} <= {0, 85, 170, 255}:
        problems.add('%s has other than the 4 levels of alpha2bit' % n)

# 2. ids
RESERVED = {'si', 'circ-mask', 'c-wf', 'charging-icon', 'syncing-icon', 'dnd-icon', 'btnlock-icon', 'pasc-lock-icon',
            'storm-ind', 'fly-icon', 'nofly-icon'}
for name, h in html.items():
    ids = [i for i in re.findall(r'\bid="([^"]+)"', h) if i != 'circ-mask']
    for i in ids:
        if ids.count(i) > 1 or i in RESERVED:
            problems.add('%s: id %s is used twice or is Suunto\'s own' % (name, i))

# 3. script: only what Suunto's own faces use, no double quote inside
PATHS = {'/Dev/Time/LocalTime/Min', '/Activity/ActivityMonitor/StepsCount'}
for name, h in html.items():
    code = '\n'.join(re.findall(r'on(?:Load|Activate|Deactivate)="([^"]*)"', h))
    if code.count('{') != code.count('}') or code.count('(') != code.count(')'):
        problems.add(name + ': the script is cut short')
    bare = re.sub(r"'[^']*'", "''", re.sub(r'(?m)//.*$', '', code))
    for pat, what in ((r'[(=,]\s*/[^/]', 'regular expression'), (r'[^&]&[^&]|[^|]\|[^|]|<<|>>|~', 'bitwise operator'),
                      (r'toString|isNaN|\btry\b|\.fill\(|getContext|charAt', 'risky call')):
        if re.search(pat, bare):
            problems.add('%s: %s in the script' % (name, what))
    if name != 'wf-lowp-q.html' and re.search(r'(left|top|width|height)\s*:\s*[\d.]+%', h):
        problems.add(name + ': percentage position')
    if name != 'wf-preview-q.html' and set(re.findall(r"'(/[A-Z][A-Za-z0-9/._-]*)'", code)) != PATHS:
        problems.add(name + ': data paths other than the time and the steps')

# 4. run the script on many times, dates and step counts, and look at every window
CELL = {'cre': cr.CW, 'out': cr.CW, 'big': art.BW, 'aod': art.BW, 'txt': art.TW, 'bit': art.BITW}


def run(view, hm, day, steps, h24):
    out = subprocess.run(['node', os.path.join(HERE, 'run-face.js'), ROOT, hm, day, str(steps), h24, view],
                         capture_output=True, text=True)
    if out.returncode:
        problems.add('script error on %s %s: %s' % (day, hm, out.stderr.strip()[-300:]))
        return []
    return draw.items(os.path.join(ROOT, view), json.loads(out.stdout)['styles'])


def look(its, when, reach=231):
    """Whole cells only, and nothing lit outside the round screen."""
    for it in its:
        cell = CELL.get(it['src'][:3], 1) * P
        if it['src'][:3] == 'cre' and it['id']:             # a window as big as the creature, inside its cell
            if -it['left'] % cell + it['win'][2] > cell:
                problems.add('%s: %s shows parts of two cells' % (when, it['id']))
        elif -it['left'] % cell:
            problems.add('%s: %s shows part of a cell' % (when, it['id']))
        got = draw.lit(it, ROOT)
        if not got:
            problems.add('%s: %s is visible but shows nothing' % (when, it['id']))
            continue
        a, x, y = got
        if kinds[it['src']] == 'c64':
            continue                                    # opaque: its outline is looked at in always-on
        for yy in range(0, a.height, P):
            row = [xx for xx in range(0, a.width, P) if a.getpixel((xx, yy))]
            for xx in row[:1] + row[-1:]:
                if (x + xx + 1 - 233) ** 2 + (y + yy + 1 - 233) ** 2 > reach ** 2:
                    problems.add('%s: %s lights pixels past the round edge' % (when, it['id'] or it['src']))


def words(its, pre):
    """What a line reads: its visible windows from left to right."""
    s, last = '', None
    for x, it in sorted((it['win'][0], it) for it in its if re.fullmatch(pre + r'\d+', it['id'])):
        s += ' ' if last is not None and x - last > art.TW * P else ''
        s += px.CHARS[int(-it['left'] // (art.TW * P))]
        last = x
    return s


def clock(its, suffix=''):
    row = sorted((i['win'][0], int(-i['left'] // (art.BW * P))) for i in its if re.fullmatch('t[HhMm]' + suffix, i['id']))
    return ''.join(str(c) for _, c in row if c < 10)


def lit_px(its):
    seen = set()
    for it in its:
        a, x, y = draw.lit(it, ROOT)
        seen |= {(x + i, y + j) for j in range(a.height) for i in range(a.width) if a.getpixel((i, j))}
    return seen


STEPS = sorted({0, 1, 99, 100, 199, 200, 999, 9999, 10000, 10935, 14250, 99999, 'none'} - {'none'} |
               {1000 * k + d for k in range(1, 10) for d in (0, 130, 450, 999)}) + ['none']
TIMES = ['00:00', '01:11', '04:44', '07:05', '09:59', '10:08', '12:34', '13:20', '16:06', '18:42', '20:47', '23:59']
DATES = [('2026-12-25', 'FRI 25 DEC'), ('2027-01-01', 'FRI 01 JAN'), ('2027-02-28', 'SUN 28 FEB'), ('2027-05-05', 'WED 05 MAY'),
         ('2027-08-31', 'TUE 31 AUG'), ('2027-09-30', 'THU 30 SEP'), ('2027-11-08', 'MON 08 NOV'), ('2027-10-16', 'SAT 16 OCT')]
runs = 0
for i, steps in enumerate(STEPS):
    for hm, h24 in ((TIMES[i % 12], '1'), (TIMES[(i + 5) % 12], '0')):
        day, date = DATES[(i + runs) % 8]
        n = 0 if steps == 'none' else steps
        when = '%s %s, %s steps' % (day, hm, steps)
        its = run('wf.html', hm, day, steps, h24)
        runs += 1
        look(its, when)
        H = int(hm[:2])
        want = ('%02d' % H if h24 == '1' else str(H % 12 or 12)) + hm[3:]
        if clock(its) != want or clock(its, 's') != want:
            problems.add('%s: the time reads %s' % (when, clock(its)))
        if words(its, 'd') != date:
            problems.add('%s: the date reads %r' % (when, words(its, 'd')))
        if words(its, 's') != '{:,} M'.format(n):
            problems.add('%s: the depth reads %r' % (when, words(its, 's')))
        k = min(n // 1000, 10)
        shown = [int(i['src'][3]) * 2 + int(-i['left'] // (cr.CW * P)) for i in its if i['src'][:3] == 'cre']
        if shown != [k] or [i['id'] for i in its if i['src'][:3] == 'cre'] != ['cre%d' % k] or words(its, 'n') != cr.CREATURES[k][1]:
            problems.add('%s: shows creature %s, named %r' % (when, shown, words(its, 'n')))
        # the scale: every mark down to the depth is lit, none under it, and the dim marks are the rest
        row = min(n // 100, 100)
        marks = lit_px([i for i in its if re.fullmatch(r'q\d|ki\d', i['id'])])
        expect = {(P * (art.scale_x(r) + x) + a, P * (art.SY + r) + b) for r in range(0, row + 1, 2)
                  for x in range(art.LONG if r % 10 == 0 else art.SHORT) for a in range(P) for b in range(P)}
        scale = {(P * (art.scale_x(r) + x) + a, P * (art.SY + r) + b) for r in range(0, 101, 2)
                 for x in range(art.LONG if r % 10 == 0 else art.SHORT) for a in range(P) for b in range(P)}
        if marks != expect or marks | lit_px([i for i in its if re.fullmatch(r'e\d+', i['id'])]) != scale:
            problems.add(when + ': the lit marks are not where they should be')
        ptr = lit_px([i for i in its if i['id'] == 'pt'])
        if min(y for _, y in ptr) != P * (art.SY + row - 4) or min(x for x, _ in ptr) != P * (art.scale_x(row) + wf.PTR_DX):
            problems.add(when + ': the pointer is out of place')
        others = lit_px([i for i in its if re.fullmatch(r't[HhMmc]s?|[dsng]\d+', i['id'])])
        if ptr & others or marks & others:
            problems.add(when + ': the scale runs into the text')
        bx, by = wf.CX, wf.CY
        if any(bx <= x < bx + wf.CW and by <= y < by + wf.CH for x, y in ptr | marks | others):
            problems.add(when + ': something sits in the creature\'s window')
notes.append('script runs: %d (%d step counts, 12- and 24-hour)' % (runs, len(STEPS)))

# 5. always-on: the time and the right outline, and how much of the screen it lights, shifted the most
most = 0
for i, steps in enumerate(STEPS):
    hm = TIMES[i % 12]
    its = run('wf-lowp-q.html', hm, '2026-12-25', steps, '1')
    look(its, 'always-on %s, %s steps' % (hm, steps), 233 - wf.AOD_MOVE)
    if clock(its) != hm.replace(':', ''):
        problems.add('always-on at %s reads %s' % (hm, clock(its)))
    got = [int(i['id'][3:]) * 6 + int(-i['left'] // (cr.CW * P)) + 2 * int(-i['top'] // (cr.CH * P)) for i in its if i['src'][:3] == 'out']
    if got != ([] if steps == 'none' else [min(steps // 1000, 10)]):
        problems.add('always-on at %s steps shows outline %s' % (steps, got))
    most = max(most, len(lit_px(its)))
notes.append('always-on lights at most %.1f %% of the screen' % (100 * most / (3.14159 * 233 ** 2)))
look(draw.items(os.path.join(ROOT, 'wf-preview-q.html'), {}), 'preview')

# 6. sizes, for the record
its = run('wf.html', '18:42', '2026-12-25', 6420, '1')
drawn = sum(g[0].width * g[0].height for g in (draw.lit(i, ROOT) for i in its) if g)
notes.append('%d images, at most %d KB unpacked; %d windows, %d of them shown, covering %d px (one full-screen image: '
             '217156 px)' % (len(kinds), size // 1000, html['wf.html'].count('<img '), len(its), drawn))

print('PROBLEMS' if problems else 'No problems found.')
for p in sorted(problems):
    print('  - ' + p)
print('Notes:')
for n in notes:
    print('  - ' + n)
sys.exit(1 if problems else 0)

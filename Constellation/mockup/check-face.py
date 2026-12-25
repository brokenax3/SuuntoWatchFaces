"""Checks the Constellation face against what is known to break a build or a face on the Race S
(docs/crashes-and-pitfalls.md) and against its own images and dates. Needs Python 3, Pillow and Node.

  python check-face.py

It can't replace building with the SuuntoPlus editor and trying it on the watch."""
import importlib
import json
import os
import re
import subprocess
import sys

import draw
import pixels as px

art = importlib.import_module('make-images')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
P = art.P
problems, notes = set(), []
manifest = json.load(open(os.path.join(ROOT, 'manifest.json')))
html = {t['name']: re.sub(r'<!--.*?-->', '', open(os.path.join(ROOT, t['name']), encoding='utf8').read(), flags=re.S)
        for t in manifest['template']}

# 1. manifest and images
declared = {i['name'] for i in manifest['image']}
used = set(re.findall(r'src="([a-z0-9-]+\.png)"', ''.join(html.values()))) - {'fullscreen-mask.png'}
on_disk = {f for f in os.listdir(ROOT) if f.endswith('-q.png')}
if len(declared) > 16:
    problems.add('%d images: the build takes at most 16 for a display' % len(declared))
if not declared == used == on_disk:
    problems.add('images differ: manifest %s, used %s, on disk %s' % (sorted(declared), sorted(used), sorted(on_disk)))
if any(i['type'] != 'alpha2bit' for i in manifest['image']):
    problems.add('an image is not alpha2bit')
if manifest.get('complications') != []:
    problems.add('complications should be []')
for n in sorted(on_disk):
    levels = {v for _, v in draw.strip_image(os.path.join(ROOT, n)).getcolors()}
    if not levels <= {0, 85, 170, 255}:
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
for name, h in html.items():
    code = '\n'.join(re.findall(r'on(?:Load|Activate|Deactivate)="([^"]*)"', h))
    if name != 'wf-preview-q.html' and ('onDeactivate' in h) != ('setStyle(\'#tH, #th, #tM, #tm, #tHs' in code):
        problems.add(name + ': the script is cut short')
    bare = re.sub(r"'[^']*'", "''", re.sub(r'(?m)//.*$', '', code))
    for pat, what in ((r'[(=,]\s*/[^/]', 'regular expression'), (r'[^&]&[^&]|[^|]\|[^|]|<<|>>|~', 'bitwise operator'),
                      (r'toString|isNaN|\btry\b|\.fill\(|getContext|charAt', 'risky call')):
        if re.search(pat, bare):
            problems.add('%s: %s in the script' % (name, what))
    if name != 'wf-lowp-q.html' and re.search(r'(left|top|width|height)\s*:\s*[\d.]+%', h):
        problems.add(name + ': percentage position')
    if name == 'wf.html':
        bare_paths = re.sub(r'(?m)//.*$', '', code)
        notes.append('data paths: ' + ', '.join(sorted(set(re.findall(r"'(/[A-Z][A-Za-z0-9/._-]*)'", code)))))
        if 'RecoveryData' in bare_paths:
            problems.add('/Hrv/RecoveryData stops the script on the Race S')

# 4. run the script on many dates, times and readings, and look at every window
CELL = {'star-q.png': art.STAR, 'pole-q.png': art.POLE, 'dot-q.png': art.SPARK, 'sign-q.png': art.SIGN,
        'big-q.png': art.BIG_W, 'txt-q.png': art.TXT_W, 'aod-q.png': art.BIG_W}


def run(view, hm, day, steps, body, h24):
    out = subprocess.run(['node', os.path.join(HERE, 'run-face.js'), ROOT, hm, day, str(steps), body, h24, view],
                         capture_output=True, text=True)
    if out.returncode:
        problems.add('script error on %s %s: %s' % (day, hm, out.stderr.strip()[-300:]))
        return []
    return draw.items(os.path.join(ROOT, view), json.loads(out.stdout)['styles'])


def look(its, when):
    """Whole cells only, and nothing lit outside the round screen or cut off by its window."""
    for it in its:
        cell = CELL.get(it['src'])
        if cell and re.fullmatch(r'g\d+|star[abc]\d+[gw]', it['id']):      # stars: a window as big as the star, inside its cell
            if -it['left'] % (cell * P) + it['win'][2] > cell * P:
                problems.add('%s: %s shows parts of two cells' % (when, it['id']))
        elif cell and it['win'][2] != 24:      # 24: the colon, cut from the middle of its cell
            if -it['left'] % (cell * P) or it['win'][2] != cell * P:
                problems.add('%s: %s shows part of a cell' % (when, it['id']))
        got = draw.lit(it, ROOT)
        if not got:
            problems.add('%s: %s is visible but shows nothing' % (when, it['id']))
            continue
        a, x, y = got
        bb = a.getbbox()
        if bb:
            for cx, cy in ((bb[0], bb[1]), (bb[2], bb[1]), (bb[0], bb[3]), (bb[2], bb[3])):
                if (x + cx - 233) ** 2 + (y + cy - 233) ** 2 > 231 ** 2:
                    problems.add('%s: %s lights pixels past the round edge' % (when, it['id']))


def words(its, pre, table=px.CHARS, w=art.TXT_W):
    """What a line reads: its visible windows from left to right."""
    row = sorted((it['win'][0], it) for it in its if re.fullmatch(pre + r'\d+', it['id']))
    s, last = '', None
    for x, it in row:
        if last is not None and x - last > w * P:
            s += ' '
        s += table[int(-it['left'] // (w * P))]
        last = x
    return s


NAMES = 'AQUARIUS PISCES ARIES TAURUS GEMINI CANCER LEO VIRGO LIBRA SCORPIUS SAGITTARIUS CAPRICORNUS'.split()
SIGNS = [('2027-01-19', 11), ('2027-01-20', 0), ('2026-02-18', 0), ('2026-02-19', 1), ('2026-03-20', 1),
         ('2026-03-21', 2), ('2026-04-19', 2), ('2026-04-20', 3), ('2026-05-21', 4), ('2026-06-21', 5), ('2026-07-22', 5),
         ('2026-07-23', 6), ('2026-08-23', 7), ('2026-09-23', 8), ('2026-10-23', 9), ('2026-11-21', 9),
         ('2026-11-22', 10), ('2026-12-21', 10), ('2026-12-22', 11), ('2026-12-31', 11)]
runs = 0
for day, want in SIGNS:
    stars = art.figure(art.ZODIAC[want])[0]
    before = -1
    for hm, steps, body, h24 in (('00:00', 0, '0', '1'), ('07:05', 123, '55', '1'), ('09:59', 4321, '0.68', '0'),
                                 ('12:34', 9999, '1', '0'), ('20:46', 10000, 'none', '0'), ('23:18', 99999, '0.2', '1')):
        when = '%s %s' % (day, hm)
        its = run('wf.html', hm, day, steps, body, h24)
        runs += 1
        look(its, when)
        if words(its, 'n') != NAMES[want]:
            problems.add('%s: the name reads %r' % (when, words(its, 'n')))
        sign = [it for it in its if it['id'] == 'sign']
        lines = [it for it in its if it['id'][0] in 'uv' and it['id'][1:].isdigit()]
        if [int(-i['left'] // (art.SIGN * P)) for i in sign] != [want] or len(lines) not in (1, 2) or \
                any(int(i['id'][1:]) != want or i['src'] != 'fig%d-q.png' % (want // 3) or
                    int(-i['top'] // (art.FIG_H * P)) != want % 3 for i in lines):
            problems.add(when + ': the wrong sign or lines')
        # stars: every one drawn, in place, none lit without steps, all at the target, never fewer with more steps
        glow = [it for it in its if re.fullmatch(r'star[abc]\d+g', it['id'])]
        core = [it for it in its if re.fullmatch(r'star[abc]\d+w', it['id'])]
        at = sorted((int(i['win'][0] + i['win'][2] / 2 - 93 - 1.5) // P, int(i['win'][1] + i['win'][3] / 2 - 54 - 1.5) // P) for i in glow)
        if at != sorted(s[:2] for s in stars):
            problems.add(when + ': stars missing or out of place')
        n = len(core)
        if n < before or (steps == 0 and n) or (steps >= 10000 and n != len(stars)) or (steps == 9999 and n == len(stars)):
            problems.add('%s: %d of %d stars lit at %d steps' % (when, n, len(stars), steps))
        before = n
        # the lit lines sit exactly on the dim ones
        if len({(i['x'], i['y']) for i in lines}) != 1:
            problems.add(when + ': lit and dim lines are apart')
        # and together they show the whole figure, with nothing drawn twice
        shown = [i for i in lines if i['win'][2] > 0]
        if len(shown) == 2:
            u, v = sorted(shown, key=lambda i: i['id'])
            if v['win'][0] + v['win'][2] != u['win'][0]:
                problems.add(when + ': a gap or an overlap between the lit and the dim lines')
        H, M = int(hm[:2]), hm[3:]
        want_time = ('%02d' % H if h24 == '1' else str(H % 12 or 12)) + M
        for suf in ('', 's'):
            row = sorted((i['win'][0], int(-i['left'] // (art.BIG_W * P))) for i in its if re.fullmatch('t[HhMm]' + suf, i['id']))
            if ''.join(str(c) for _, c in row if c < 10) != want_time:
                problems.add('%s: the time reads %s' % (when, row))
        if words(its, 's') != '{:,}/10,000'.format(steps):
            problems.add('%s: the steps read %r' % (when, words(its, 's')))
        if words(its, 'd')[-3:] != '28~' or words(its, 'd')[4:6] != day[8:]:
            problems.add('%s: the date reads %r' % (when, words(its, 'd')))
        value = {'0': '0', '55': '55', '0.68': '68', '1': '100', 'none': '--', '0.2': '20'}[body]
        if words(its, 'b') != value:
            problems.add('%s: body resources read %r' % (when, words(its, 'b')))
notes.append('script runs: %d (every sign change, 6 times and step counts each)' % runs)

# 5. always-on: the time at every hour and a spread of minutes, and how much of the screen it lights
most = 0
for t in list(range(0, 1440, 97)) + [59, 600, 688, 1439]:
    hm = '%02d:%02d' % (t // 60, t % 60)
    its = run('wf-lowp-q.html', hm, '2026-12-22', 1, '1', '1')
    look(its, 'always-on ' + hm)
    row = sorted((i['win'][0], int(-i['left'] // (art.BIG_W * P))) for i in its if i['id'] != 'tc')
    if ''.join(str(c) for _, c in row) != hm.replace(':', ''):
        problems.add('always-on at %s reads %s' % (hm, row))
    most = max(most, sum(sum(draw.lit(i, ROOT)[0].histogram()[1:]) for i in its))
notes.append('always-on lights at most %.1f %% of the screen' % (100 * most / (3.14159 * 233 ** 2)))
look(draw.items(os.path.join(ROOT, 'wf-preview-q.html'), {}), 'preview')

# 6. sizes, for the record
its = run('wf.html', '18:15', '2026-12-22', 6420, '0.68', '1')
drawn = sum(g[0].width * g[0].height for g in (draw.lit(i, ROOT) for i in its) if g)
size = sum(im.width * im.height // 4 for im in (draw.strip_image(os.path.join(ROOT, n)) for n in declared))
notes.append('%d images, about %d KB as alpha2bit; %d windows, %d of them shown, covering %d px (one full-screen image: '
             '217156 px)' % (len(declared), size // 1000, html['wf.html'].count('<img '), len(its), drawn))

print('PROBLEMS' if problems else 'No problems found.')
for p in sorted(problems):
    print('  - ' + p)
print('Notes:')
for n in notes:
    print('  - ' + n)
sys.exit(1 if problems else 0)

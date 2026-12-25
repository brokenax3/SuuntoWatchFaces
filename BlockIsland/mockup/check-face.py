"""Checks the Block island face against what is known to break a build or a face on the Race S
(docs/crashes-and-pitfalls.md) and against its own art and readings. Needs Python 3, Pillow and Node.

  python check-face.py

It can't replace building with the SuuntoPlus editor and trying it on the watch."""
import importlib
import io
import contextlib
import json
import math
import multiprocessing
import os
import re
import subprocess
import sys

from PIL import Image

import blocks
import draw
import explorer as ex
import pixels as px
from blocks import S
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
REPO = os.path.dirname(ROOT)                            # names that another face uses can show that face's image
for face in os.listdir(REPO):
    if face != os.path.basename(ROOT) and os.path.isdir(os.path.join(REPO, face)):
        for n in set(kinds) & set(os.listdir(os.path.join(REPO, face))):
            problems.add('%s has the same name as an image of %s' % (n, face))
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
    extra = {'/Dev/Time/LocalTime'} if name == 'wf.html' else set()     # only if the watch had no timer
    if name != 'wf-preview-q.html' and set(re.findall(r"'(/[A-Z][A-Za-z0-9/._-]*)'", code)) != PATHS | extra:
        problems.add(name + ': data paths other than the time and the steps')
    if name == 'wf-lowp-q.html' and re.search(r'setInterval|setTimeout', code):
        problems.add('the always-on view has a timer')


def run(view, hm, day, steps, h24, ticks=0):
    out = subprocess.run(['node', os.path.join(HERE, 'run-face.js'), ROOT, hm, day, str(steps), h24, view, str(ticks)],
                         capture_output=True, text=True)
    if out.returncode:
        problems.add('script error on %s %s: %s' % (day, hm, out.stderr.strip()[-300:]))
        return [], {'styles': {}}
    got = json.loads(out.stdout)
    return draw.items(os.path.join(ROOT, view), got['styles']), got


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


def in_circle(im, when, reach):
    """nothing lit past the round edge"""
    p, box = im.load(), im.getbbox()
    for y in range(box[1], box[3]) if box else ():
        row = [x for x in range(466) if p[x, y] != (0, 0, 0)]
        for x in row[:1] + row[-1:]:
            if (x + .5 - 233) ** 2 + (y + .5 - 233) ** 2 > reach ** 2:
                problems.add('%s: lights pixels past the round edge at %d, %d' % (when, x, y))
                return


def light(im):
    """how much of the light of an all-white screen, and how many of its pixels are on, in percent"""
    lin = [(v / 255) ** 2.2 for v in range(256)]
    total = on = 0
    for n, c in im.getcolors(999999):
        total += n * sum(lin[v] for v in c) / 3
        on += n * (c != (0, 0, 0))
    screen = math.pi * 233 ** 2
    return 100 * total / screen, 100 * on / screen


def screen(view, styles):
    """the view as drawn on the round screen"""
    return draw.draw(os.path.join(ROOT, view), styles, '#7CE07C', (0, 0, 0))


# 4. the art itself, put together without the windows: what the screen should show
with contextlib.redirect_stdout(io.StringIO()):
    refs = art.island_images({})
MAT = dict(ex.MATERIALS)


def expected(steps, hm, frame):
    n = min(steps // 1000, 10)
    m = int(hm[:2]) * 60 + int(hm[3:])
    night = not 420 <= m < 1140
    pics, falls, sky = refs['ngt' if night else 'day']
    isle = pics[n].copy()
    if n >= 7:                                          # the later stages don't touch the water
        isle.paste(falls[frame].crop(wf.LAY['day']['fall']), wf.LAY['day']['fall'][:2])
    pose = 'fire' if night else 'walk' if m < 780 else 'fish'
    mx, my = ex.PLACE[pose]
    for (x, y), (mat, level) in ex.frame(pose, frame).items():
        c = blocks.rgb(MAT[mat][1:]) if mat else (0, 0, 0)
        isle.putpixel((mx + x, my + y), blocks.mul(c, level / 3))
    im = Image.new('RGB', (466, 466))
    im.paste(isle.resize((isle.width * S, isle.height * S), 0), (wf.IX, wf.IY))
    im.paste(sky.resize((wf.SKY_W, wf.SKY_H), 0), sky_at(m))
    return im


def sky_at(m):
    """where the sun or moon is at minute m of the day"""
    a = math.pi * (1 - ((m + (1440 if m < 420 else 0)) - (420 if 420 <= m < 1140 else 1140)) / 720)
    return (233 - wf.SKY_W // 2 + math.floor(wf.SKY_R * math.cos(a) + .5),
            233 - wf.SKY_H // 2 - math.floor(wf.SKY_R * math.sin(a) + .5))


# the sun and moon's box never covers a part of the finished island, at any minute
for m in range(1440):
    x, y = sky_at(m)
    pic = refs['day' if 420 <= m < 1140 else 'ngt'][0][-1]
    if pic.crop(((x - wf.IX) // S, (y - wf.IY) // S, (x - wf.IX + wf.SKY_W + 1) // S, (y - wf.IY + wf.SKY_H + 1) // S)).getbbox():
        problems.add('the sun or moon covers the island at %02d:%02d' % (m // 60, m % 60))


STEPS = [0, 1, 999] + [1000 * k + d for k in range(1, 10) for d in (0, 999)] + [10000, 14250, 99999, 'none']
TIMES = ['00:00', '01:11', '04:44', '06:59', '07:00', '09:59', '12:59', '13:00', '16:06', '18:59', '19:00', '20:47', '23:59']
DATES = [('2026-12-25', 'FRI 25 DEC'), ('2027-01-01', 'FRI 01 JAN'), ('2027-02-28', 'SUN 28 FEB'), ('2027-05-05', 'WED 05 MAY'),
         ('2027-08-31', 'TUE 31 AUG'), ('2027-09-30', 'THU 30 SEP'), ('2027-11-08', 'MON 08 NOV'), ('2027-10-16', 'SAT 16 OCT')]


def try_steps(i):
    """one step count at every time: (problems, script runs, light by day and night)"""
    steps, runs, brightest = STEPS[i], 0, {}
    n = 0 if steps == 'none' else steps
    for j in range(13):
        hm, h24, ticks = TIMES[j], '10'[(i + j) % 2], (i + j) % 3
        day, date = DATES[(i + j) % 8]
        when = '%s %s, %s steps, frame %d' % (day, hm, steps, ticks)
        its, got = run('wf.html', hm, day, steps, h24, ticks)
        runs += 1
        H = int(hm[:2])
        want = ('%02d' % H if h24 == '1' else str(H % 12 or 12)) + hm[3:]
        if clock(its) != want or clock(its, 's') != want:
            problems.add('%s: the time reads %s' % (when, clock(its)))
        if words(its, 'd') != date:
            problems.add('%s: the date reads %r' % (when, words(its, 'd')))
        if words(its, 's') != '{:,}'.format(n):
            problems.add('%s: the steps read %r' % (when, words(its, 's')))
        im = screen('wf.html', got['styles'])
        in_circle(im, when, 233)
        # everything above the time is as in the art (a blend may round by one or two)
        a, b = im.load(), expected(n, hm, ticks).load()
        for y in range(wf.TIME_Y):
            for x in range(466):
                if math.hypot(x - 233, y - 233) < 230 and max(abs(u - v) for u, v in zip(a[x, y], b[x, y])) > 2:
                    problems.add('%s: the picture differs from the art at %d, %d: %s for %s' % (when, x, y, a[x, y], b[x, y]))
                    break
        key = 'night' if not 7 <= H < 19 else 'day'
        brightest[key] = max(brightest.get(key, (0, 0)), light(im))
    its, got = run('wf.html', '12:00', '2026-12-25', steps, '1', 99)
    if got.get('ran') != 12 or not got.get('stopped'):
        problems.add('the animation runs %s steps, stopped: %s' % (got.get('ran'), got.get('stopped')))
    return problems, runs, brightest


runs, brightest = 0, {}
with multiprocessing.get_context('fork').Pool(os.cpu_count()) as pool:
    for bad, r, b in pool.imap_unordered(try_steps, range(len(STEPS))):
        problems |= bad
        runs += r
        for k, v in b.items():
            brightest[k] = max(brightest.get(k, (0, 0)), v)
notes.append('script runs: %d (%d step counts, 13 times, all three frames, 12- and 24-hour)' % (runs, len(STEPS)))
for k, v in brightest.items():
    notes.append('%s view: at most %.2f %% of the light of a white screen, %.1f %% of the pixels on' % ((k,) + v))

# 5. always-on
most = (0, 0)
for i, steps in enumerate(STEPS):
    hm = TIMES[i % 13]
    its, got = run('wf-lowp-q.html', hm, '2026-12-25', steps, '1')
    if clock(its) != hm.replace(':', ''):
        problems.add('always-on at %s reads %s' % (hm, clock(its)))
    k = 0 if steps == 'none' else min(steps // 1000, 10)
    shown = {it['id'][1:] for it in its if it['id'][0] == 'o'}
    if shown != {n for n, (a, b) in wf.OUT_FROM.items() if a <= k < b}:
        problems.add('always-on at %s steps shows %s' % (steps, sorted(shown)))
    move = got['styles'].get('#aodcontent', {})
    if abs(math.hypot(float(move['left'][:-2]), float(move['top'][:-2])) - wf.AOD_MOVE) > 1:
        problems.add('always-on does not move')
    for x, y in ((0, 24), (0, -24), (24, 0), (-24, 0), (17, 17), (-17, 17), (17, -17), (-17, -17)):
        got['styles']['#aodcontent'] = {'left': '%dpx' % x, 'top': '%dpx' % y}
        im = screen('wf-lowp-q.html', got['styles'])
        most = max(most, light(im))
        full = draw.items(os.path.join(ROOT, 'wf-lowp-q.html'), got['styles'])
        for it in full:
            g = draw.lit(it, ROOT)
            box = g and g[0].getbbox()
            if not box:
                problems.add('always-on: %s is visible but shows nothing' % it['id'])
                continue
            for cx in (g[1] + box[0], g[1] + box[2]):
                for cy in (g[2] + box[1], g[2] + box[3]):
                    if math.hypot(cx - 233, cy - 233) > 233:
                        problems.add('always-on: a corner of %s leaves the round screen' % it['id'])
notes.append('always-on: at most %.2f %% of the light of a white screen, %.1f %% of the pixels on' % most)

# 6. drawing, for the record: pixels of every shown window, on a wake and for one animation step
its, _ = run('wf.html', '15:41', '2026-12-25', 10320, '1')
area = lambda keep: sum(g[0].width * g[0].height for g in (draw.lit(i, ROOT) for i in its if keep(i['id'])) if g)
notes.append('%d images, about %d KB unpacked; %d windows, %d of them shown, covering %d px; one animation step redraws '
             '%d px (one full-screen image: 217156 px)' % (len(kinds), size // 1000, html['wf.html'].count('<img '), len(its),
                                                          area(lambda i: True), area(lambda i: re.fullmatch(r'e\dl\d|[ab]f\d', i))))

print('PROBLEMS' if problems else 'No problems found.')
for p in sorted(problems)[:40]:
    print('  - ' + p)
print('Notes:')
for n in notes:
    print('  - ' + n)
sys.exit(1 if problems else 0)

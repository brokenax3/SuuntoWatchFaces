"""Checks the World map face against what is known to break a build or a face on the Race S
(docs/crashes-and-pitfalls.md) and against its own images and readings. Needs Python 3, Pillow and Node.

  python check-face.py

It can't replace building with the SuuntoPlus editor and trying it on the watch."""
import importlib
import json
import math
import os
import random
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

from PIL import Image

import draw
import pixels as px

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
others = {f for d in os.listdir(os.path.dirname(ROOT)) if d != os.path.basename(ROOT) and os.path.isdir(os.path.join(os.path.dirname(ROOT), d))
          for f in os.listdir(os.path.join(os.path.dirname(ROOT), d)) if f.endswith('-q.png')}
if on_disk & others:
    problems.add('image names of another face, which the watch can mix up: %s' % sorted(on_disk & others))
size = 0
for n, kind in kinds.items():
    im = Image.open(os.path.join(ROOT, n)).convert('RGBA')
    size += im.width * im.height // 4
    if kind != 'alpha2bit' or not {v for _, v in im.getchannel('A').getcolors()} <= {0, 85, 170, 255}:
        problems.add('%s has other than the 4 levels of alpha2bit' % n)

# 2. ids
RESERVED = {'si', 'circ-mask', 'c-wf', 'charging-icon', 'syncing-icon', 'dnd-icon', 'btnlock-icon', 'pasc-lock-icon',
            'storm-ind', 'fly-icon', 'nofly-icon'}
for name, h in html.items():
    ids = [i for i in re.findall(r'\bid="([^"]+)"', h) if i != 'circ-mask']
    for i in ids:
        if ids.count(i) > 1 or i in RESERVED:
            problems.add('%s: id %s is used twice or is Suunto\'s own' % (name, i))
    named = set(re.findall(r"'#([a-zA-Z]+)'", h))
    if named - set(ids) - set('swhrduv') - {'sbox'}:
        problems.add('%s: the script names %s, which is not there' % (name, named - set(ids)))

# 3. script: only what Suunto's own faces use, no double quote inside
PATHS = {'/Dev/Time/LocalTime/Min', '/Activity/ActivityMonitor/StepsCount', '/Weather/Current/ValidWeatherData.weatherType',
         '/Weather/Current/ValidWeatherData.temp', '/Outdoor/Sunrise/Today', '/Outdoor/Sunset/Today',
         '/Activity/TrainingLab/StressBalance', '/Device/Power/BatteryLevel',
         '/Device/Measurement/Ohr/HeartRateData.average',   # up to here: seen working on the Race S in other faces
         '/Fusion/Location/GeoCoordinates.latitude', '/Fusion/Location/GeoCoordinates.longitude', '/Weather/Info.latitude', '/Weather/Info.longitude'}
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
    want = {'wf.html': PATHS, 'wf-lowp-q.html': {'/Dev/Time/LocalTime/Min'}}.get(name, set())
    if set(re.findall(r"'(/[A-Z][A-Za-z0-9/._-]*)'", code)) != want:
        problems.add(name + ': data paths other than the known ones')

# 4. run the script with many readings and look at every window
CELL = {'big': art.BW, 'aod': art.BW, 'txt': art.TW, 'ico': art.IW, 'wx-': art.IW, 'moo': art.MOON, 'bar': art.PITCH}


def run(r):
    out = subprocess.run(['node', os.path.join(HERE, 'run-face.js'), ROOT, json.dumps(r)], capture_output=True, text=True)
    if out.returncode:
        problems.add('script error with %s: %s' % (r, out.stderr.strip()[-300:]))
        return [], []
    d = json.loads(out.stdout)
    return draw.items(os.path.join(ROOT, r.get('view', 'wf.html')), d['styles']), d['wakes']


def look(its, when, reach=231.5, polar=False):
    """Whole cells only, and nothing lit outside the round screen but the crosshair's far ends (its dot too, near a pole)."""
    for it in its:
        if -it['left'] % CELL.get(it['src'][len(art.TAG):][:3], 1):
            problems.add('%s: %s shows part of a cell' % (when, it['id']))
        got = draw.lit(it, ROOT)
        if not got:
            problems.add('%s: %s is visible but shows nothing' % (when, it['id']))
            continue
        a, x, y = got
        if it['id'] in ('hl', 'vl') or polar and it['id'] == 'pl':
            continue
        for yy in range(a.height):
            row = [xx for xx in range(a.width) if a.getpixel((xx, yy))]
            for xx in row[:1] + row[-1:]:
                if (x + xx + .5 - 233) ** 2 + (y + yy + .5 - 233) ** 2 > reach ** 2:
                    problems.add('%s: %s lights pixels past the round edge' % (when, it['id'] or it['src']))


def lit_px(its):
    seen = set()
    for it in its:
        got = draw.lit(it, ROOT)
        if got:
            a, x, y = got
            seen |= {(x + i, y + j) for j in range(a.height) for i in range(a.width) if a.getpixel((i, j))}
    return seen


def words(its, pre):
    """What a line reads: its visible windows from left to right."""
    s, last = '', None
    for x, it in sorted((it['win'][0], it) for it in its if re.fullmatch(pre + r'\d+', it['id'])):
        s += ' ' if last is not None and x - last > art.TW else ''
        s += px.CHARS[int(-it['left'] // art.TW)]
        last = x
    return s


def cell(its, iid):
    return next((int(-i['left'] // CELL[i['src'][len(art.TAG):][:3]]) for i in its if i['id'] == iid), None)


def clock(its):
    row = sorted((i['win'][0], int(-i['left'] // art.BW)) for i in its if re.fullmatch('t[HhMm]', i['id']))
    return ''.join(str(c) for _, c in row if c < 10)


def h12(s, h24):
    return s if h24 else '%d:%s' % (int(s[:2]) % 12 or 12, s[3:])


def moon(day):
    """Phase 0-15 by the moon's mean motion from the new moon of 6 Jan 2000, good to about a cell."""
    y, m, d = map(int, day.split('-'))
    import datetime
    age = (datetime.date(y, m, d) - datetime.date(2000, 1, 6)).days + .5 - .76
    return age / 29.530588 % 1 * 16


rnd = random.Random(5)
DAYS = ['2026-12-25', '2027-01-01', '2027-02-28', '2027-05-05', '2028-02-29', '2027-08-31', '2027-09-30', '2027-11-08', '2030-06-15',
        '2026-08-24', '2027-10-16', '2027-07-10', '2027-04-22', '2027-03-20']
HM = ['00:00', '01:11', '04:44', '07:05', '09:59', '10:08', '12:34', '13:20', '16:06', '18:42', '20:47', '23:59']
# places named by their round coordinates: big cities, the corners of the map and beyond, and the date line
PLACES = [(41, -74), (52, 0), (60, 25), (-34, 151), (-23, -46), (1, 104), (36, 140), (64, -150), (-55, -68), (78, 15),
          (89.9, 179.99), (-89.9, -179.99), (0, 179.9), (0, -179.9), (30, 31), (.5, .5)]
CASES = []
for i in range(84):
    lat, lon = PLACES[i % len(PLACES)]
    CASES.append(dict(at=DAYS[i % 14] + ' ' + HM[i % 12], steps=rnd.choice([0, 7, 84, 950, 6420, 10935, 99999, 123456]),
                      hr=rnd.choice([48, 62, 99, 100, 188]), res=rnd.choice([0, .04, .5, .75, 1, 12, 68, 100]),
                      battery=rnd.choice([0, 1, 37, 50, 99, 100]), wx=i % 9, temp=rnd.choice([-12.4, -3, 0, 8.6, 21.5, 38]),
                      rise=rnd.choice(['04:40', '08:06', '11:59']), set=rnd.choice(['15:52', '18:03', '22:47']),
                      lat=round(lat * 1e7), lon=round(lon * 1e7), h24=1 - i % 2))
with ThreadPoolExecutor(8) as pool:
    RUNS = list(pool.map(run, CASES))
WD, MO = 'MON TUE WED THU FRI SAT SUN'.split(), 'JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC'.split()
most_px = 0
for c, (its, wakes) in zip(CASES, RUNS):
    when = json.dumps(c)
    look(its, when, polar=abs(c['lat']) > 8e8)
    day, hm = c['at'].split()
    import datetime
    y, m, d = map(int, day.split('-'))
    want = {'clock': h12(hm, c['h24']).replace(':', ''), 'd': '%s %02d %s %02d' % (WD[datetime.date(y, m, d).weekday()], d, MO[m - 1], y % 100),
            's': str(min(c['steps'], 99999)), 'h': str(c['hr']), 'r': str(round(c['res'] * 100) if c['res'] <= 1 else c['res']),
            'u': h12(c['rise'], c['h24']), 'v': h12(c['set'], c['h24'])}
    got = {k: clock(its) if k == 'clock' else words(its, k) for k in want}
    if got != want:
        problems.add('%s: reads %s, not %s' % (when, got, want))
    t = words(its, 'w')
    if not t.endswith('~C') or abs(int(t[:-2]) - c['temp']) >= 1:
        problems.add('%s: temperature reads %s' % (when, t))
    night = not c['rise'] <= hm < c['set']
    if cell(its, 'wi') != (c['wx'] + 10 if night and c['wx'] < 2 else c['wx']):
        problems.add('%s: weather icon %s' % (when, cell(its, 'wi')))
    k = cell(its, 'mo')
    k = (16 - k) % 16 if c['lat'] < 0 else k
    if abs((moon(day) - k + 8) % 16 - 8) > 1:
        problems.add('%s: moon phase %s, about %.1f expected' % (when, k, moon(day)))
    for iid, v in (('gb', c['battery']), ('gr', int(want['r']))):
        if abs(cell(its, iid) - v * art.DH / 100) > 1 or (v == 0) != (cell(its, iid) == 0) or (v == 100) != (cell(its, iid) == 13) and v > 99:
            problems.add('%s: gauge %s shows %s of %d' % (when, iid, cell(its, iid), art.DH))
    # the crosshair: the dot on the place, both lines through it, the gap round it
    lat, lon = c['lat'] / 1e7, c['lon'] / 1e7
    x = wf.MX + min(lon + 180, art.MW - 1)
    y = wf.MY + min(max(art.NORTH - lat, 1), art.MH - 1)
    dot = lit_px([i for i in its if i['id'] == 'pl'])
    cx, cy = (min(a for a, _ in dot) + max(a for a, _ in dot) + 1) / 2, (min(b for _, b in dot) + max(b for _, b in dot) + 1) / 2
    if abs(cx - x) > 1.5 or abs(cy - y) > 1.5:
        problems.add('%s: the dot is at %s, not %s' % (when, (cx, cy), (x, y)))
    hor, ver = lit_px([i for i in its if i['id'] == 'hl']), lit_px([i for i in its if i['id'] == 'vl'])
    if hor and abs(sum(b + .5 for _, b in hor) / len(hor) - cy) > .1 or ver and abs(sum(a + .5 for a, _ in ver) / len(ver) - cx) > .1:
        problems.add('%s: the lines miss the dot' % when)
    if (hor | ver) & dot:
        problems.add('%s: the lines run into the dot' % when)
    # nothing on top of anything else but the crosshair on the map
    groups = [[i for i in its if re.fullmatch(p, i['id'])] for p in
              (r'wi', r'mo', r'w\d', r'is|s\d', r'ih|h\d', r'ir|r\d', r't[HhMmc]', r'g[br]', r'd\d+', r'[uv]\d')]
    boxes = [[(i['clip']) for i in g] for g in groups] + [[(wf.MX, wf.MY, wf.MX + art.MW, wf.MY + art.MH)]]
    for a in range(len(boxes)):
        for b in range(a):
            if any(p[0] < q[2] and q[0] < p[2] and p[1] < q[3] and q[1] < p[3] for p in boxes[a] for q in boxes[b]):
                problems.add('%s: groups %d and %d overlap' % (when, b, a))
    if wakes[0]['hrOpen']:
        problems.add('%s: the heart rate stays subscribed' % when)
    most_px = max(most_px, sum(g[0].width * g[0].height for g in (draw.lit(i, ROOT) for i in its) if g))
notes.append('script runs: %d readings, 12- and 24-hour, %d places' % (len(CASES), len(PLACES)))

# readings that are missing, and how often each is asked for
FULL = dict(CASES[3], at='2026-12-25 18:42', wakes=3)
its, _ = run(dict(at='2026-12-25 18:42'))
look(its, 'no readings')
if [words(its, k) for k in 'shruvw'] != ['--', '--', '--', '--:--', '--:--', ''] or any(i['id'] in ('hl', 'vl', 'pl', 'wi', 'gb', 'gr') for i in its):
    problems.add('without readings the face shows something it does not know')
for clk in (None, 's', 'odd'):
    for day in ('2026-01-01', '2026-12-31', '2027-01-01', '2028-02-29', '2028-12-31', '2029-01-01', '2030-12-31') + (() if clk == 'odd' else ('2033-01-01', '2041-12-31')):
        its, _ = run(dict(at=day + ' 00:01', clock=clk))
        if words(its, 'd')[-2:] != day[2:4] or abs((moon(day) - cell(its, 'mo') + 8) % 16 - 8) > 1:
            problems.add('clock %s on %s: %s, moon %s' % (clk, day, words(its, 'd'), cell(its, 'mo')))
its, wakes = run(FULL)
if [len(w['asked']) for w in wakes] != [13, 7, 7]:
    problems.add('requests on three wakes in ten minutes: %s' % [len(w['asked']) for w in wakes])
notes.append('requests on a wake: %d the first time and every ten minutes, else %d; style changes then: %d' % (
    len(wakes[0]['asked']), len(wakes[1]['asked']), wakes[1]['calls']))
GEO = [i for i in its if i['id'] == 'pl']
W = dict(FULL, lat=None, lon=None, wlat=FULL['lat'], wlon=FULL['lon'])
for what, r, there in (('no GPS position, but the weather has one', W, 1), ('the same in plain degrees', dict(W, wlat=FULL['lat'] / 1e7, wlon=FULL['lon'] / 1e7), 1),
                       ('an empty position (0, 0)', dict(W, lat=0, lon=0), 1), ('neither', dict(W, wlat=None, wlon=None), 0),
                       ('the watch refuses the position', dict(W, geo='throws', wakes=3), 1), ('it does so on the first wake', dict(W, geo='throws', wakes=1), 0)):
    got = [i for i in run(r)[0] if i['id'] == 'pl']
    if bool(got) != bool(there) or there and got[0]['win'] != GEO[0]['win']:
        problems.add('place wrong when ' + what)
    if clock(run(r)[0]) != '642' and clock(run(r)[0]) != '1842':
        problems.add('time wrong when ' + what)

# 5. always-on: the time, and how much of the screen it lights, shifted the most
most = 0
for hm in HM + ['08:08', '20:08']:
    for h24 in (0, 1):
        its, _ = run(dict(at='2026-12-25 ' + hm, view='wf-lowp-q.html', h24=h24))
        look(its, 'always-on ' + hm)
        if clock(its) != h12(hm, h24).replace(':', ''):
            problems.add('always-on at %s reads %s' % (hm, clock(its)))
        most = max(most, len(lit_px(its)))
notes.append('always-on lights at most %.2f %% of the screen' % (100 * most / (math.pi * 233 ** 2)))
look(draw.items(os.path.join(ROOT, 'wf-preview-q.html'), {}), 'preview')


def light(r, theme):
    """share of a full white screen's light (linear), and of pixels that are fully off"""
    its, _ = run(r)
    im = draw.draw(os.path.join(ROOT, r.get('view', 'wf.html')), json.loads(subprocess.run(
        ['node', os.path.join(HERE, 'run-face.js'), ROOT, json.dumps(r)], capture_output=True, text=True).stdout)['styles'], theme, (0, 0, 0))
    area = math.pi * 233 ** 2
    cols = im.getcolors(999999)
    return (100 * sum(n * (.2126 * (c[0] / 255) ** 2.2 + .7152 * (c[1] / 255) ** 2.2 + .0722 * (c[2] / 255) ** 2.2) for n, c in cols) / area,
            100 - 100 * sum(n for n, c in cols if c != (0, 0, 0)) / area)


notes.append('light, share of a white screen: %.1f %% awake (%.0f %% of pixels off), %.2f %% always-on (%.1f %% off)' % (
    *light(dict(FULL, wakes=1), '#FF6A1F'), *light(dict(at='2026-12-25 20:08', view='wf-lowp-q.html'), '#FF6A1F')))
notes.append('%d images, %d KB unpacked; %d windows; at most %d px drawn on a wake (one full-screen image: 217156 px)' % (
    len(kinds), size // 1000, html['wf.html'].count('<img ') - 1, most_px))

print('PROBLEMS' if problems else 'No problems found.')
for p in sorted(problems)[:40]:
    print('  - ' + p)
print('Notes:')
for n in notes:
    print('  - ' + n)
sys.exit(1 if problems else 0)

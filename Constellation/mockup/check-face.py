"""Checks the Constellation face against what DotMatrix and the Pip-Boy face found the Race S build and watch
accept (docs/crashes-and-pitfalls.md) and against its own images. Needs Python 3, Pillow and Node.

  python check-face.py

It can't replace building with the SuuntoPlus editor and trying it on the watch; it catches the mistakes that are
known to blank or crash a face, windows that would show the wrong cell or fall off the round screen, and the
zodiac dates."""
import json
import os
import re
import subprocess
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
problems, notes = [], []

manifest = json.load(open(os.path.join(ROOT, 'manifest.json')))
html = open(os.path.join(ROOT, 'wf.html'), encoding='utf8').read()

# 1. manifest: templates and images exist, every image used is declared, complications empty
for t in manifest['template']:
    if not os.path.exists(os.path.join(ROOT, t['name'])):
        problems.append('template missing: ' + t['name'])
declared = {i['name'] for i in manifest['image']}
for i in manifest['image']:
    if not os.path.exists(os.path.join(ROOT, i['name'])):
        problems.append('image missing: ' + i['name'])
    if i['type'] != 'alpha2bit':
        problems.append('image not alpha2bit: ' + i['name'])
used = set(re.findall(r'src="([a-z0-9-]+\.png)"', html)) - {'fullscreen-mask.png'}
for u in used - declared:
    problems.append('image used but not in manifest: ' + u)
for u in declared - used:
    problems.append('image in manifest but not used: ' + u)
if manifest.get('complications') != []:
    problems.append('complications should be [] (DotMatrix: an unused one fails the build)')

# 2. ids: unique, not Suunto's own
ids = re.findall(r'\bid="([^"]+)"', html)
dups = {i for i in ids if ids.count(i) > 1}
if dups:
    problems.append('duplicate ids: %s' % sorted(dups))
RESERVED = {'si', 'c-wf', 'charging-icon', 'syncing-icon', 'dnd-icon', 'btnlock-icon', 'pasc-lock-icon',
            'storm-ind', 'fly-icon', 'nofly-icon'}
for i in ids:
    if i in RESERVED:
        problems.append('id clashes with a Suunto part: ' + i)

# 3. JavaScript: only what Suunto's own faces use
code = ''.join(re.findall(r'on(?:Load|Activate|Deactivate)="([^"]*)"', html))
code_nostr = re.sub(r"'[^']*'", "''", code)
code_nostr = re.sub(r'//[^\n]*', '', code_nostr)
for pat, what in ((r'(?<![\w)\]])/[^/*\s][^/\n]*/[gimsuy]*', 'regular expression'),
                  (r'[^&]&[^&]|[^|]\|[^|]|<<|>>|~', 'bitwise operator'),
                  (r'toString\s*\(', 'toString()'), (r'isNaN', 'isNaN'), (r'\btry\b', 'try/catch'),
                  (r'\.fill\s*\(', 'fill()'), (r'getContext', 'canvas')):
    for m in re.finditer(pat, code_nostr):
        if what == 'regular expression' and re.search(r'[\w)\]]\s*$', code_nostr[:m.start()]):
            continue
        problems.append('%s in the script: %r' % (what, code_nostr[max(0, m.start() - 20):m.end() + 5]))
        break

# 4. positions in px only (the build rounds % to 2 decimals)
for m in re.finditer(r'style="([^"]*)"', html):
    if re.search(r'(left|top|width|height)\s*:\s*[\d.]+%', m.group(1)):
        problems.append('percentage position: ' + m.group(1))

# 5. data paths and subscriptions
paths = sorted(set(re.findall(r"'(/[A-Z][A-Za-z0-9/._-]*)'", code)))
subs = len(re.findall(r'\$\.subscribe\(', code))
notes.append('data paths: ' + ', '.join(paths))
notes.append('subscriptions: %d (a sports app hit a limit near 15)' % subs)

# 6. windows: on the round screen, and every strip offset lands on a whole cell inside its strip
win = re.compile(r'<div style="left:(\d+)px; top:(\d+)px; width:(\d+)px; height:(\d+)px;">\s*<img id="([^"]+)"[^>]*src="([^"]+)"')
windows = {m.group(5): (int(m.group(1)), int(m.group(2)), int(m.group(3)), int(m.group(4)), m.group(6))
           for m in win.finditer(html)}
fig = re.search(r'<div style="left:(\d+)px; top:(\d+)px; width:(\d+)px; height:(\d+)px;">\s*<img id="f0"', html)
fx, fy, fw, fh = (int(g) for g in fig.groups())
for i in range(12):
    windows['f%d' % i] = (fx, fy, fw, fh, 'fig%02d-q.png' % i)


def lit_box(src, w, h):
    a = Image.open(os.path.join(ROOT, src)).getchannel('A')
    box = None
    for n in range(max(1, a.width // w)):
        bb = a.crop((n * w, 0, n * w + w, h)).getbbox()
        if bb:
            box = bb if box is None else (min(box[0], bb[0]), min(box[1], bb[1]), max(box[2], bb[2]), max(box[3], bb[3]))
    return box


for wid, (x, y, w, h, src) in windows.items():
    if x < 0 or y < 0 or x + w > 466 or y + h > 466:
        problems.append('window %s goes off the screen' % wid)
    im = Image.open(os.path.join(ROOT, src))
    if im.height != h:
        problems.append('%s is %d px tall, its window %s %d' % (src, im.height, wid, h))
    if src != 'cov-q.png' and im.width % w:
        problems.append('%s is %d px wide, not a whole number of %d px cells' % (src, im.width, w))
    box = lit_box(src, w, h) if src != 'cov-q.png' else None
    if box:
        for cx, cy in ((x + box[0], y + box[1]), (x + box[2], y + box[3]), (x + box[0], y + box[3]), (x + box[2], y + box[1])):
            if (cx - 233) ** 2 + (cy - 233) ** 2 > 230 ** 2:
                problems.append('window %s can light pixels outside the round screen' % wid)
                break

# windows must not overlap (the figure window holds the figures and the cover on purpose)
rects = {}
for wid, (x, y, w, h, src) in windows.items():
    rects.setdefault((x, y, w, h), wid)
items = list(rects.items())
for i in range(len(items)):
    (x1, y1, w1, h1), a = items[i]
    for (x2, y2, w2, h2), b in items[i + 1:]:
        if x1 < x2 + w2 and x2 < x1 + w1 and y1 < y2 + h2 and y2 < y1 + h1:
            problems.append('windows overlap: %s and %s' % (a, b))

# 7. run the script on many times, dates, step counts and body levels
SIGNS = [('2027-01-19', 11), ('2027-01-20', 0), ('2026-02-18', 0), ('2026-02-19', 1), ('2026-03-20', 1),
         ('2026-03-21', 2), ('2026-04-20', 3), ('2026-05-21', 4), ('2026-06-21', 5), ('2026-07-22', 5),
         ('2026-07-23', 6), ('2026-08-23', 7), ('2026-09-23', 8), ('2026-10-23', 9), ('2026-11-21', 9),
         ('2026-11-22', 10), ('2026-12-21', 10), ('2026-12-22', 11), ('2026-12-31', 11)]
bad_offsets = set()
runs = 0
for day, want in SIGNS:
    for hm, steps, body, h24 in (('00:00', 0, '0', '1'), ('09:59', 4321, '0.68', '0'), ('12:34', 10000, '1', '0'),
                                 ('23:59', 99999, 'none', '1'), ('07:05', 123, '55', '1')):
        out = subprocess.run(['node', os.path.join(HERE, 'run-face.js'), ROOT, hm, day, str(steps), body, h24],
                             capture_output=True, text=True)
        runs += 1
        if out.returncode:
            problems.append('script error on %s %s: %s' % (day, hm, out.stderr.strip()[:200]))
            continue
        st = json.loads(out.stdout)['styles']
        vis = [i for i in range(12) if st.get('#f%d' % i, {}).get('visibility') == 'VISIBLE']
        if vis != [want]:
            problems.append('on %s the figure shown is %s, not %d' % (day, vis, want))
        cov = st.get('#cov', {}).get('left')
        p = min(1.0, steps / 10000.0)
        if cov != '%dpx' % round(p * fw):
            problems.append('cover at %s for %d steps' % (cov, steps))
        for sel, props in st.items():
            wid = sel[1:]
            if wid not in windows or wid == 'cov' or wid.startswith('f') and wid[1:].isdigit() or 'left' not in props:
                continue
            x, y, w, h, src = windows[wid]
            off = -float(props['left'][:-2])
            sw = Image.open(os.path.join(ROOT, src)).width
            if not (off >= 0 and off + w <= sw and off % w == 0):
                bad_offsets.add('%s -> %s' % (wid, props['left']))
for b in sorted(bad_offsets):
    problems.append('strip offset outside its strip or between cells: ' + b)
notes.append('script runs: %d (19 dates around every sign change x 5 times, step counts and body levels)' % runs)

# 8. image memory, as alpha2bit (2 bits a pixel)
total = 0
for n in sorted(declared):
    im = Image.open(os.path.join(ROOT, n))
    total += im.width * im.height // 4
notes.append('images as alpha2bit: about %d KB in all, of which one figure (%d KB) is shown at a time; no image '
             'is full-screen (DotMatrix about 50 KB, Race 2 about 67 KB, Pip-Boy about 187 KB)' % (total // 1000, fw * fh // 4000))
notes.append('image windows: %d (DotMatrix 42, Pip-Boy 71)' % len(re.findall(r'<img id=', html)))

print('PROBLEMS' if problems else 'No problems found.')
for p in problems:
    print('  - ' + p)
print('Notes:')
for n in notes:
    print('  - ' + n)
sys.exit(1 if problems else 0)

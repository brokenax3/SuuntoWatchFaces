"""Checks the Fallout Pip-Boy face against what DotMatrix found the Race S build and watch accept (see
../../DotMatrix/README.md) and against its own image strips. Needs Python 3, Pillow and Node.

  python check-face.py

It can't replace building with the SuuntoPlus editor and trying it on the watch; it catches the mistakes that
are known to blank or crash a face, and windows that would show the wrong cell or fall off the round screen."""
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
                  (r'toString\s*\(', 'toString()'), (r'isNaN', 'isNaN'), (r'\btry\b', 'try/catch')):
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
notes.append('data paths: ' + ', '.join(paths) + ' (+ /Weather/Future/0..11.temp)')
notes.append('subscriptions: %d (a sports app hit a limit near 15)' % subs)

# 6. windows: on the round screen, and every strip offset the script sets lands on a whole cell inside its strip
win = re.compile(r'<div style="left:(\d+)px; top:(\d+)px; width:(\d+)px; height:(\d+)px;">\s*<img id="([^"]+)"[^>]*src="([^"]+)"(?: style="([^"]*)")?')
windows, static_left = {}, {}
for m in win.finditer(html):
    windows[m.group(5)] = (int(m.group(1)), int(m.group(2)), int(m.group(3)), int(m.group(4)), m.group(6))
    sl = re.search(r'left:\s*(-?\d+)px', m.group(7) or '')
    static_left[m.group(5)] = -int(sl.group(1)) if sl else 0
for wid, (x, y, w, h, src) in windows.items():
    # every window must sit on the 466 x 466 screen (what it lights must also be on the round screen: see below)
    if x < 0 or y < 0 or x + w > 466 or y + h > 466:
        problems.append('window %s goes off the screen' % wid)
bad_offsets = set()
shown = {}   # window id -> the cell offsets the script set for it
bot_frames_match = re.search(r'var BOT_FRAMES = (\d+);', html)
bot_frames = int(bot_frames_match.group(1)) if bot_frames_match else 1
for p in range(6):
    # The animation shows every frame of every pose in turn; check every cell, not just the first frame.
    if 'bot%d' % p in windows:
        shown['bot%d' % p] = set(range(bot_frames))
runs = [(hm, wx, h24, '62', '4504') for hm in ('00:00', '06:40', '09:59', '11:09', '12:34', '15:02', '19:07', '23:30', '23:59')
        for wx in ('0', '5', '9') for h24 in ('1', '0')]
runs += [('11:09', '1', '1', res, st) for res in ('0', '35', '100')
         for st in ('0', '499', '500', '2500', '2999', '5000', '7499', '7777', '9999', '10000', '25000')]
for hm, wx, h24, res, st in runs:
    out = subprocess.run(['node', os.path.join(HERE, 'run-face.js'), hm, wx, h24, res, st], capture_output=True, text=True)
    if out.returncode:
        problems.append('script error at %s: %s' % (hm, out.stderr.strip()[:200]))
        continue
    styles = json.loads(out.stdout)['styles']
    for sel, props in styles.items():
        wid = sel[1:]
        if wid not in windows or 'left' not in props:
            continue
        x, y, w, h, src = windows[wid]
        if not os.path.exists(os.path.join(ROOT, src)):
            continue   # reported as a missing image above
        off = -float(props['left'][:-2])
        sw = Image.open(os.path.join(ROOT, src)).width
        ok = off >= 0 and off + w <= sw and off % w == 0
        if not ok:
            bad_offsets.add('%s -> %s' % (wid, props['left']))
        else:
            shown.setdefault(wid, set()).add(int(off) // w)
# every lit pixel of the cells a window shows (all its cells if the script never moves it) must fall on the round
# screen; a curved shape's empty box corners don't count, nor the cells of a strip that another window shows
for wid, (x, y, w, h, src) in windows.items():
    if not os.path.exists(os.path.join(ROOT, src)):
        continue   # reported as a missing image above
    a = Image.open(os.path.join(ROOT, src)).getchannel('A')
    px = a.load()
    # offsets in px: the cells the script showed, or, for a window it never moves, the place its HTML sets
    # (a sheet of different-sized pieces, like fix-q.png, is not a strip of equal cells)
    offs = [n * w for n in shown[wid]] if wid in shown else [static_left[wid]]
    for off in offs:
        if off < 0 or off + w > a.width:
            problems.append('window %s shows past the end of %s' % (wid, src))
            break
        if any(px[off + lx, ly] and (x + lx + 0.5 - 233) ** 2 + (y + ly + 0.5 - 233) ** 2 > 233 ** 2
               for ly in range(h) for lx in range(w)):
            problems.append('window %s can light pixels outside the round screen' % wid)
            break
# each mascot image (one per pose) must be bot_frames cells the size of its window
for p in range(6):
    wid = 'bot%d' % p
    if wid not in windows:
        problems.append('mascot window %s is missing' % wid)
        continue
    bw, bh = windows[wid][2], windows[wid][3]
    fn = os.path.join(ROOT, windows[wid][4])
    if not os.path.exists(fn):
        problems.append('%s is missing. Run mockup/make-images.py to draw it' % windows[wid][4])
        bad_offsets = set(b for b in bad_offsets if not b.startswith(wid + ' '))
        continue
    im = Image.open(fn)
    if im.size != (bot_frames * bw, bh):
        problems.append('%s is %d x %d; it needs %d cells of %d x %d (%d x %d in all). '
                        'Run mockup/make-images.py to redraw it' % (windows[wid][4], im.width, im.height, bot_frames,
                                                                   bw, bh, bot_frames * bw, bh))
        bad_offsets = set(b for b in bad_offsets if not b.startswith(wid + ' '))
for b in sorted(bad_offsets):
    problems.append('strip offset outside its strip or between cells: ' + b)

# 7. image memory, as alpha2bit (2 bits a pixel)
total = 0
for n in sorted(declared):
    if not os.path.exists(os.path.join(ROOT, n)):
        continue
    im = Image.open(os.path.join(ROOT, n))
    total += im.width * im.height // 4
notes.append('images as alpha2bit: about %d KB (the built DotMatrix images are about 50 KB, Suunto\'s Race 2 face about 67 KB)' % (total // 1000))
notes.append('image windows: %d (DotMatrix 42)' % len(re.findall(r'<img id=', html)))

print('PROBLEMS' if problems else 'No problems found.')
for p in problems:
    print('  - ' + p)
print('Notes:')
for n in notes:
    print('  - ' + n)
sys.exit(1 if problems else 0)

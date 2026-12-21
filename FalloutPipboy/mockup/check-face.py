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

# 1. manifest: templates and images exist, every image used is declared, every complication is imported
for t in manifest['template']:
    if not os.path.exists(os.path.join(ROOT, t['name'])):
        problems.append('template missing: ' + t['name'])
declared = {i['name'] for i in manifest['image']}
for i in manifest['image']:
    if not os.path.exists(os.path.join(ROOT, i['name'])):
        problems.append('image missing: ' + i['name'])
used = set(n for n in re.findall(r'src="([a-z0-9-]+\.png)"', html) if n != 'fullscreen-mask.png' and not n.startswith('cwf-'))   # the watch's own images
for u in used - declared:
    problems.append('image used but not in manifest: ' + u)
for u in declared - used:
    problems.append('image in manifest but not used: ' + u)
# every declared complication must be imported in wf.html, or the build fails
for n, c in enumerate(manifest.get('complications', [])):
    if '{@WF_COMPL %d}' % n not in html:
        problems.append('complication %d (%s) is declared but wf.html has no <import src="{@WF_COMPL %d}" />' % (n, c.get('name'), n))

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
win = re.compile(r'<div style="left:(\d+)px; top:(\d+)px; width:(\d+)px; height:(\d+)px;">\s*<img id="([^"]+)"[^>]*src="([^"]+)"')
windows = {m.group(5): (int(m.group(1)), int(m.group(2)), int(m.group(3)), int(m.group(4)), m.group(6))
           for m in win.finditer(html)}
for wid, (x, y, w, h, src) in windows.items():
    # every window must sit on the 466 x 466 screen, and whatever any of its cells can light must fall on the
    # round screen (a window's empty corners may hang over the edge)
    if x < 0 or y < 0 or x + w > 466 or y + h > 466:
        problems.append('window %s goes off the screen' % wid)
    a = Image.open(os.path.join(ROOT, src)).getchannel('A')
    box = None
    for n in range(max(1, a.width // w)):
        bb = a.crop((n * w, 0, n * w + w, h)).getbbox()
        if bb:
            box = bb if box is None else (min(box[0], bb[0]), min(box[1], bb[1]), max(box[2], bb[2]), max(box[3], bb[3]))
    if box:
        for cx, cy in ((x + box[0], y + box[1]), (x + box[2], y + box[3]), (x + box[0], y + box[3]), (x + box[2], y + box[1])):
            if (cx - 233) ** 2 + (cy - 233) ** 2 > 233 ** 2:
                problems.append('window %s can light pixels outside the round screen' % wid)
                break
            break
bad_offsets = set()
for hm in ('00:00', '06:40', '09:59', '11:09', '12:34', '15:02', '19:07', '23:30', '23:59'):
    for wx in ('0', '5', '9'):
        for h24 in ('1', '0'):
            out = subprocess.run(['node', os.path.join(HERE, 'run-face.js'), hm, wx, h24], capture_output=True, text=True)
            if out.returncode:
                problems.append('script error at %s: %s' % (hm, out.stderr.strip()[:200]))
                continue
            st = json.loads(out.stdout)['styles']
            for sel, props in st.items():
                wid = sel[1:]
                if wid not in windows or 'left' not in props:
                    continue
                x, y, w, h, src = windows[wid]
                off = -float(props['left'][:-2])
                sw = Image.open(os.path.join(ROOT, src)).width
                ok = off >= 0 and off + w <= sw and off % w == 0
                if not ok:
                    bad_offsets.add('%s -> %s' % (wid, props['left']))
# the mascot strip must be 6 cells the size of its window
if 'bot' in windows:
    bw, bh = windows['bot'][2], windows['bot'][3]
    im = Image.open(os.path.join(ROOT, 'bot-q.png'))
    if im.size != (6 * bw, bh):
        problems.append('bot-q.png is %d x %d; the mascot window needs 6 cells of %d x %d (%d x %d in all). '
                        'Run mockup/make-images.py to redraw it' % (im.width, im.height, bw, bh, 6 * bw, bh))
        bad_offsets = set(b for b in bad_offsets if not b.startswith('bot '))
for b in sorted(bad_offsets):
    problems.append('strip offset outside its strip or between cells: ' + b)

# 7. image memory, as alpha2bit (2 bits a pixel)
total = 0
for n in sorted(declared):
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

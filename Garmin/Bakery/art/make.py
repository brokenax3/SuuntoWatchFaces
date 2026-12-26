#!/usr/bin/env python3
"""Writes the pictures and the glyph tables of the Garmin face: resources/drawables/ and source/Glyphs.mc.

The room, the breads and the lettering are the Suunto face's own (Bakery/art.py and Surprise/kit in this repository),
drawn in squares of 3 px in place of 4. The ducks are in ducks.py. Needs numpy and Pillow. Building the face doesn't
need this script: run it only after changing the art."""
import os
import sys

import numpy as np
from PIL import Image

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
FACE = os.path.dirname(HERE)
REPO = os.path.dirname(os.path.dirname(FACE))
sys.path[:0] = [HERE, os.path.join(REPO, 'Bakery'), os.path.join(REPO, 'Surprise', 'kit')]
import art
import ducks
from pixel import COLON, DIGITS, LETTERS, bits

PX = 3
OUT = os.path.join(FACE, 'resources', 'drawables')
RGB = {k: art.hexa(v[1:]) for k, v in art.COLOURS.items()}
names = []


def save(name, rgba):
    names.append(name)
    Image.fromarray(np.kron(rgba, np.ones((PX, PX, 1), 'uint8')), 'RGBA').save(os.path.join(OUT, name.lower() + '.png'), optimize=True)


def sprite(name, letters):
    a = np.zeros(letters.shape + (4,), 'uint8')
    for k, c in RGB.items():
        a[letters == k] = c + (255,)
    assert (a[..., 3] > 0).sum() == (letters != '.').sum(), name
    save(name, a)


for f in os.listdir(OUT):
    if f.endswith('.png'):
        os.remove(os.path.join(OUT, f))

# the room at day, at dawn and dusk, and at night, cut to the slice
x0, x1 = 11, 105
for i, a in enumerate(art.ROOMS):
    a = np.where(art.inside(0)[..., None], a, 0).astype('uint8')
    assert not a[:, :x0].any() and not a[:, x1:].any()
    save('Room%d' % i, np.dstack([a, np.full(a.shape[:2], 255, 'uint8')])[:, x0:x1])

for i, a in enumerate(art.BREADS):
    sprite('Bread%d' % i, a)
for i, a in enumerate(art.FIRE + [art.EMBERS]):
    sprite('Fire%d' % i, a)
for i, a in enumerate(art.STEAM):
    sprite('Steam%d' % i, a)
for name, a in ('Peel', art.PEEL), ('Dough', art.DOUGH), ('Gold', art.GOLD), ('Heart', art.HEART):
    sprite(name, a)
for state in range(1, 6):
    for night in (0, 1):
        for i, a in enumerate(ducks.frames(state, night)):
            sprite('Duck%d%s%d' % (state, 'dn'[night], i), a)
# asleep, for a night without a Body Battery reading: the Suunto face's own
join = lambda g: ' '.join(''.join(r) for r in g)
for i in (0, 1):
    sprite('Nap%d' % i, ducks.compose([(55, 34, join(art.BAKER['nap'])), (69, 29 - i, join(art.ZZZ))]))

# always-on: the time and the edge of the slice as lines of 2 px, the edge in dashes
def outline(e, colour):
    p = np.pad(e, 2)
    core = p.copy()
    for dy in (-2, 0, 2):
        for dx in (-2, 0, 2):
            core &= np.roll(np.roll(p, dy, 0), dx, 1)
    a = np.zeros(e.shape + (4,), 'uint8')
    a[(p & ~core)[2:-2, 2:-2]] = art.hexa(colour) + (255,)
    return a


def plain(name, a):
    names.append(name)
    Image.fromarray(a, 'RGBA').save(os.path.join(OUT, name.lower() + '.png'), optimize=True)


e = art.inside(0)[:, x0:x1].repeat(PX, 0).repeat(PX, 1)
a = outline(e, '9A5A20')
y, x = np.mgrid[0:e.shape[0], 0:e.shape[1]]
# the dashes run round each corner, not along its slope
round_ = np.where((x < e.shape[1] // 2) == (y < e.shape[0] // 2), x - y, x + y)
a[round_ % 18 >= 8] = 0
plain('Edge', a)
for i, d in enumerate(DIGITS):
    plain('Line%d' % i, outline(d.astype(bool).repeat(4, 0).repeat(4, 1), 'D8B070'))
plain('LineColon', outline(COLON[:, :3].astype(bool).repeat(4, 0).repeat(4, 1), '94703C'))

# launcher icon, 56 x 56: the duck's head
duck = ducks.compose([(58, 36, ducks.CHEF), (56, 41, ' '.join(ducks.BAKE.split()[:8]))])[8:22, 3:15]
a = np.zeros((56, 56, 4), 'uint8')
y, x = np.mgrid[0:56, 0:56]
a[np.hypot(x - 27.5, y - 27.5) < 28] = art.hexa('34508C') + (255,)
g = duck.repeat(3, 0).repeat(3, 1)
oy, ox = (56 - g.shape[0]) // 2, (56 - g.shape[1]) // 2 - 1
for k, c in RGB.items():
    a[oy:oy + g.shape[0], ox:ox + g.shape[1]][g == k] = c + (255,)
Image.fromarray(a, 'RGBA').save(os.path.join(OUT, 'launcher_icon.png'), optimize=True)

with open(os.path.join(OUT, 'drawables.xml'), 'w', newline='\n') as f:
    f.write('<!-- written by art/make.py -->\n<resources>\n    <drawables>\n        <bitmap id="LauncherIcon" filename="launcher_icon.png" />\n')
    for n in names:
        f.write('        <bitmap id="%s" filename="%s.png" dithering="none" packingFormat="png" />\n' % (n, n.lower()))
    f.write('    </drawables>\n</resources>\n')

# a glyph is a list of rows, the leftmost square in the highest bit
CHARS = '0123456789,ADEFHIMNORSTUW'
num = lambda b: '[' + ', '.join(str(int(''.join('1' if v else '0' for v in r), 2)) for r in b) + ']'
letter = lambda c: np.pad(bits(LETTERS[c]), ((0, 6 - len(LETTERS[c].split())), (0, 0)))
with open(os.path.join(FACE, 'source', 'Glyphs.mc'), 'w', newline='\n') as f:
    f.write('// Written by art/make.py: change the art there, not here.\nimport Toybox.Lang;\n\n'
            '// A glyph is a list of rows. The leftmost square of a row is its highest bit.\nmodule Glyphs {\n\n'
            '    // the time: 11 x 16 squares, and the colon, 3 wide\n    const DIGITS = [\n')
    f.write(',\n'.join('        ' + num(d) for d in DIGITS) + '\n    ];\n    const COLON = %s;\n\n' % num(COLON[:, :3]))
    f.write('    // the date and the steps: 4 x 6 squares, in the order of CHARS\n    const CHARS = "%s";\n    const LETTERS = [\n' % CHARS)
    f.write(',\n'.join('        ' + num(letter(c)) for c in CHARS) + '\n    ];\n}\n')
print('%d pictures, %d KB' % (len(names), sum(os.path.getsize(os.path.join(OUT, n.lower() + '.png')) for n in names) // 1024))

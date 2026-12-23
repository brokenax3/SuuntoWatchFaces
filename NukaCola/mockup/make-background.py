"""Builds the Nuka-Cola face's animated colour background from frames of the supplied animation.

Source: mockup/poster-frames/*.png, six frames (640 x 640) of nukacola-animation-2.mp4, evenly spaced through its
5 s loop (frames 1, 26, 51, 76, 101 and 126; the clip's last frame matches its first, so 0 1 2 3 4 5 0 loops).
The camera is still: only the figure, the bubbles in the bottle, the stars and the sparkles move. So the watch
gets one still background (frame 0) and, for frames 1-5, small PATCHES holding only the moving areas. At rest
(frame 0) every patch is hidden and only the background is drawn.

All images share ONE 64-colour palette (made from all six frames): c64 gives each image its own 64 colours,
and a patch whose colours differ from the background's shows as a rectangle. An image that already has at
most 64 colours passes the watch's converter almost unchanged (measured: a few pixels move by up to 13 levels).

The STEPS / BPM / KCAL labels are lettered into every frame (cream with a dark-red outline, like the readings),
so they cost nothing on the watch and patches over them keep them. Their places must match wf.html.

The poster in the clip sits on a paper margin (about 16 px at the top and left, 22 px at the right of the 640 px
frame), which showed as an off-white strip round the top and sides of the watch. ART is the poster without that
margin; the margin is replaced by the art's own outer strip mirrored outward, so red and cream reach the screen
edge and nothing inside moves (the layout in wf.html is unchanged).

Output (all c64 in the manifest):
    bga-q.png, bgb-q.png     frame 0, top half (y 0) and bottom half (y 233), 466 x 233 each
                             (the converter refuses one c64 image much over 120 000 px)
    at<k>-q.png              shared tile images: every patch tile (patch p, frame f = 1..) side by side, tallest
                             first, at most 110 000 px and 1200 px wide per image
The watch takes at most 16 images per face; this script stops if the face would need more.
Generated code, pasted into wf.html between the PATCHES markers (one in onLoad, one in the body):
    NP (number of patches), PE [patch, frame, x in its image] and one window per tile
and the image list in manifest.json is rewritten.
Also mockup/bg-sim.png: frame 0 as the watch shows it, for the mock-up.

Run:  python -I mockup/make-background.py
"""
import json
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
S = 466
HALF = 233

FRAMES = ['f001', 'f026', 'f051', 'f076', 'f101', 'f126']

# Moving areas at 466 px (x0, y0, x1, y1), measured over all 150 frames of the clip (any pixel that ever
# changes by more than 20 levels from the median, grown by 4 px).
# Only the figure and the bottle are animated. The watch log showed the UI blocked for about 675 ms while the face
# drew, and the patches then updated out of step: with the stars and sparkles animated as well, the changed area
# spanned almost the whole screen on every step. The figure and the bottle sit side by side, so the area that
# changes stays within x 104-314, y 86-415. The other moving areas (still now), for reference:
#   (336, 160, 430, 267) big stars right, (22, 272, 128, 351) big star left, (83, 365, 170, 413) slogan banner,
#   (375, 308, 424, 367) sparkle right, (351, 119, 394, 162) small star right, (204, 17, 249, 66) sparkle top
PATCHES = [
    (104, 86, 253, 393),   # 0 figure
    (253, 94, 309, 240),   # 1 bottle neck and shoulder: bubbles
    (234, 337, 314, 415),  # 2 bottle base: bubbles
]
MAX_PX = 110000
MAX_IMAGES = 16
# The poster without its paper margin, in the 640 px source frames: (x0, y0, x1, y1)
ART = (17, 17, 616, 616)
# No dithering: the poster is flat colours and line art, and undithered images compress far better (c64).
DITHER = Image.Dither.NONE
MAX_W = 1200

CREAM = (246, 228, 189)
INK = (59, 7, 7)
FONT = 'C:/Windows/Fonts/impact.ttf'
# Labels lettered into the art: (text, centre x, centre y)
LABELS = [
    ('STEPS', 398, 356),
    ('BPM', 82, 285),
    ('KCAL', 138, 353),
]


def load(name):
    im = Image.open(os.path.join(HERE, 'poster-frames', name + '.png')).convert('RGB')
    w, h = im.size
    x0, y0, x1, y1 = ART
    a = np.asarray(im)[y0:y1, x0:x1]
    a = np.pad(a, ((y0, h - y1), (x0, w - x1), (0, 0)), mode='reflect')
    im = Image.fromarray(a).resize((S, S), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONT, 13)
    for text, cx, cy in LABELS:
        d.text((cx, cy), text, font=f, fill=CREAM, anchor='mm', stroke_width=2, stroke_fill=INK)
    return im


def rgba(im):
    return im.convert('RGB').convert('RGBA')


def build():
    frames = [load(n) for n in FRAMES]

    # one palette for everything, from all frames
    stack = Image.new('RGB', (S, S * len(frames)))
    for i, f in enumerate(frames):
        stack.paste(f, (0, i * S))
    pal = stack.quantize(64, method=Image.Quantize.MEDIANCUT)
    q = [f.quantize(palette=pal, dither=DITHER).convert('RGB') for f in frames]

    # off-screen corners black in the background (one more colour at most; they are never seen)
    mask = Image.new('L', (S, S), 0)
    ImageDraw.Draw(mask).ellipse((-1, -1, S, S), fill=255)
    bg = Image.new('RGB', (S, S), (0, 0, 0))
    bg.paste(q[0], (0, 0), mask)
    rgba(bg.crop((0, 0, S, HALF))).save(os.path.join(ROOT, 'bga-q.png'))
    rgba(bg.crop((0, HALF, S, S))).save(os.path.join(ROOT, 'bgb-q.png'))
    bg.save(os.path.join(HERE, 'bg-sim.png'))
    names = ['bga-q.png', 'bgb-q.png']

    # every tile (patch p, frame f), tallest first, into shared images: one row of tiles per image
    tiles = []
    for p, (x0, y0, x1, y1) in enumerate(PATCHES):
        for f in range(1, len(frames)):
            tiles.append((y1 - y0, x1 - x0, p, f))
    tiles.sort(key=lambda r: (-r[0], r[2], r[3]))
    atlases = []   # [height, width, [(p, f, x)]]
    for h, w, p, f in tiles:
        cur = atlases[-1] if atlases else None
        if cur is None or cur[1] + w > MAX_W or (cur[1] + w) * cur[0] > MAX_PX:
            cur = [h, 0, []]
            atlases.append(cur)
        cur[2].append((p, f, cur[1]))
        cur[1] += w
    pe, html = [], []
    for k, (ah, aw, items) in enumerate(atlases):
        img = Image.new('RGB', (aw, ah), (0, 0, 0))
        name = 'at%d-q.png' % k
        for p, f, x in items:
            x0, y0, x1, y1 = PATCHES[p]
            img.paste(q[f].crop((x0, y0, x1, y1)), (x, 0))
            pe.append([p, f, x])
            html.append('  <div style="left:%dpx; top:%dpx; width:%dpx; height:%dpx;">'
                        '<img id="nkP%df%d" src="%s" style="left:%dpx; top:0px; visibility:hidden;" /></div>'
                        % (x0, y0, x1 - x0, y1 - y0, p, f, name, -x))
        rgba(img).save(os.path.join(ROOT, name))
        names.append(name)
    pe.sort()
    html.sort(key=lambda s: (int(s.split('id="nkP')[1].split('f')[1].split('"')[0]), s))
    px_per_frame = sum((x1 - x0) * (y1 - y0) for x0, y0, x1, y1 in PATCHES)
    total = len(names) + 2   # + the lettering, txt-q.png and txt-o-q.png
    if total > MAX_IMAGES:
        raise SystemExit('%d images: more than the watch takes (%d)' % (total, MAX_IMAGES))

    # paste the generated parts into wf.html and the manifest
    wf_path = os.path.join(ROOT, 'wf.html')
    wf = open(wf_path, encoding='utf-8').read()
    js = '    var NP = %d;\n    var PE = %s;' % (len(PATCHES), json.dumps(pe).replace(' ', ''))
    wf = splice(wf, '    // PATCHES BEGIN (made by mockup/make-background.py: NP patches; PE [patch, frame, x in its image])\n',
                '    // PATCHES END', js + '\n')
    wf = splice(wf, '  <!-- PATCHES BEGIN (made by mockup/make-background.py) -->\n', '  <!-- PATCHES END -->',
                '\n'.join(html) + '\n')
    wf = wf.replace(wf[wf.index('var BG_FRAMES = '):wf.index(';', wf.index('var BG_FRAMES = '))],
                    'var BG_FRAMES = %d' % len(frames))
    open(wf_path, 'w', encoding='utf-8').write(wf)

    man_path = os.path.join(ROOT, 'manifest.json')
    man = json.load(open(man_path, encoding='utf-8'))
    keep = [i for i in man['image'] if i['type'] != 'c64']
    man['image'] = [{'name': n, 'type': 'c64'} for n in names] + keep
    txt = open(man_path, encoding='utf-8').read()
    a = txt.index('  "image": [')
    b = txt.index('  "complications"')
    lines = ',\n'.join('    { "name": "%s", "type": "%s" }' % (i['name'], i['type']) for i in man['image'])
    open(man_path, 'w', encoding='utf-8').write(txt[:a] + '  "image": [\n' + lines + '\n  ],\n' + txt[b:])

    print('background 2 halves, %d patches in %d shared images (%d images with the lettering); '
          '%d px redrawn per animation step' % (len(PATCHES), len(atlases), total, px_per_frame))
    for k, (ah, aw, items) in enumerate(atlases):
        print('  at%d-q.png %d x %d = %d px, %d tiles' % (k, aw, ah, aw * ah, len(items)))


def splice(text, begin, end, body):
    i = text.index(begin) + len(begin)
    j = text.index(end, i)
    return text[:i] + body + text[j:]


if __name__ == '__main__':
    build()

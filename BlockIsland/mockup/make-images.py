"""Draws every PNG of the Block island face from the art in island.py, explorer.py and pixels.py. Needs Python 3 and Pillow.

  python make-images.py

The file names start with blocks.TAG, left out here:

  day-q.png, ngt-q.png    the bare island by day and by night (c64)
  dayp-q.png, ngtp-q.png  what each 1,000 steps adds, cut to small tiles; the waterfall's 3 frames; the sun or moon (c64)
  walk-q.png, fish-q.png, fire-q.png
                          the explorer: 3 frames across, one row for each colour (alpha2bit)
  out-q.png               outlines for always-on, and the lit windows and lamps (alpha2bit)
  big-q.png, bigs-q.png   the time: the white of the digits, and the theme colour under it (0-9, blank, colon; 48 x 75)
  aod-q.png               the digits' outlines, same cells
  txt-q.png               5 x 7 font, cells 18 x 21, in the order of pixels.CHARS

It also writes the list of images in ../manifest.json, and layout.json, the place of every tile, which build-wf.py and
check-face.py read. Images with another tag are deleted."""
import json
import os

from PIL import Image

import explorer as ex
import island as isl
import pixels as px
from blocks import S, TAG

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
COLOURS = 50                                            # in each c64 image: as many as the face compiler keeps
DW, DH, DT = 15, 24, 4                                  # time digits: size and stroke
BW, BH = 16, 25                                         # their cell, with room for the shadow
TW, TH = 6, 7
LAST = len(isl.STAGES) - 1


def save(im, name, scale):
    im.resize((im.width * scale, im.height * scale), Image.NEAREST).save(os.path.join(ROOT, TAG + name), optimize=True)


class Grid:
    """white art pixels at one of the 4 alpha2bit levels"""
    def __init__(self, w, h):
        self.im = Image.new('RGBA', (w, h), (255, 255, 255, 0))

    def put(self, x, y, a):
        self.im.putpixel((x, y), (255, 255, 255, a))


def spots(a, b):
    """small boxes that hold every pixel in which two pictures differ"""
    pa, pb = a.load(), b.load()
    diff = {(x, y) for x in range(a.width) for y in range(a.height) if pa[x, y] != pb[x, y]}
    boxes = []
    while diff:
        todo, x0, y0, x1, y1 = [diff.pop()], 999, 999, 0, 0
        while todo:
            x, y = todo.pop()
            x0, y0, x1, y1 = min(x0, x), min(y0, y), max(x1, x + 1), max(y1, y + 1)
            for i in range(-3, 4):
                for j in range(-3, 4):
                    if (x + i, y + j) in diff:
                        diff.remove((x + i, y + j))
                        todo.append((x + i, y + j))
        boxes.append((x0, y0, x1, y1))
    area = lambda q: (q[2] - q[0]) * (q[3] - q[1])
    again = True
    while again:                                        # join two when one box is hardly bigger
        again = False
        for i in range(len(boxes)):
            for k in range(i):
                p, q = boxes[i], boxes[k]
                u = (min(p[0], q[0]), min(p[1], q[1]), max(p[2], q[2]), max(p[3], q[3]))
                if area(u) <= 1.15 * (area(p) + area(q)):
                    boxes[k] = u
                    del boxes[i]
                    again = True
                    break
            if again:
                break
    return sorted(boxes)


def pack(tiles, width):
    """rows of tiles, tallest first: ({key: (x, y)}, height)"""
    at, x, y, row = {}, 0, 0, 0
    for key in sorted(tiles, key=lambda k: (-tiles[k].height, str(k))):
        w, hh = tiles[key].size
        if x + w > width:
            x, y, row = 0, y + row, 0
        at[key] = (x, y)
        x, row = x + w, max(row, hh)
    return at, y + row


def lab(c):
    """a colour as the eye spaces it (CIE L*a*b*)"""
    r, g, b = [(v / 255 / 12.92 if v <= 10 else ((v / 255 + .055) / 1.055) ** 2.4) for v in c]
    x, y, z = [(q ** (1 / 3) if q > .008856 else 7.787 * q + 16 / 116) for q in (
        (.4124 * r + .3576 * g + .1805 * b) / .9505, .2126 * r + .7152 * g + .0722 * b,
        (.0193 * r + .1192 * g + .9505 * b) / 1.089)]
    return 116 * y - 16, 500 * (x - y), 200 * (y - z)


def shared_colours(pics):
    """one table of colours for a base picture and its tiles, so no tile shows as a rectangle. Black stays black."""
    count = {}
    for im, weight in pics:
        for n, c in im.getcolors(999999):
            if c != (0, 0, 0):
                count[c] = count.get(c, 0) + n * weight
    names = sorted(count)
    pts = [lab(c) for c in names]
    weight = [count[c] ** .45 for c in names]
    gap = lambda p, q: (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 + (p[2] - q[2]) ** 2
    # start from the most used colour, then always the one served worst so far; then settle (k-means)
    mid = [pts[max(range(len(pts)), key=lambda i: weight[i])]]
    worst = [gap(p, mid[0]) for p in pts]
    while len(mid) < min(COLOURS - 1, len(pts)):
        mid.append(pts[max(range(len(pts)), key=lambda i: worst[i] * weight[i])])
        worst = [min(w, gap(p, mid[-1])) for w, p in zip(worst, pts)]
    for _ in range(25):
        own = [min(range(len(mid)), key=lambda k: gap(p, mid[k])) for p in pts]
        for k in range(len(mid)):
            mine = [i for i in range(len(pts)) if own[i] == k]
            if mine:
                w = sum(weight[i] for i in mine)
                mid[k] = tuple(sum(pts[i][j] * weight[i] for i in mine) / w for j in range(3))
    # each group shows as its colour nearest the middle
    show = {k: names[min((i for i in range(len(pts)) if own[i] == k), key=lambda i: gap(pts[i], mid[k]))] for k in set(own)}
    near = {c: show[k] for c, k in zip(names, own)}
    near[0, 0, 0] = (0, 0, 0)
    return near


def recolour(im, near):
    out = Image.new('RGB', im.size)
    out.putdata([near[c] for c in im.get_flattened_data()])
    return out


def island_images(layout):
    refs = {}
    for name, night in (('day', False), ('ngt', True)):
        pics = [isl.picture(k, night) for k in range(LAST + 1)]
        falls = [isl.picture(LAST, night, w) for w in range(3)]
        fall = spots(falls[0], falls[1]) + spots(falls[1], falls[2])
        fall = (min(b[0] for b in fall), min(b[1] for b in fall), max(b[2] for b in fall), max(b[3] for b in fall))
        for k in range(7, LAST + 1):                    # nothing that comes later may touch the waterfall
            assert pics[k].crop(fall).tobytes() == falls[0].crop(fall).tobytes()
        sky = isl.cube(isl.MOON if night else isl.SUN)
        near = shared_colours([(p, 1) for p in pics] + [(p, 1) for p in falls] + [(sky, 25)])
        pics = [recolour(p, near) for p in pics]
        base = pics[0].getbbox()
        tiles, place = {}, {}
        for k in range(1, LAST + 1):
            a, b = pics[k - 1].copy(), pics[k].copy()
            if k == 7:
                for im in (a, b):
                    im.paste((0, 0, 0), fall)
            for i, box in enumerate(spots(a, b)):
                tiles['%d_%d' % (k, i)] = pics[k].crop(box)
                place['%d_%d' % (k, i)] = box
        for w in range(3):
            tiles['f%d' % w] = recolour(falls[w], near).crop(fall)
        tiles['sky'] = recolour(sky, near)
        at, high = pack(tiles, 240)
        sheet = Image.new('RGBA', (240, high), (0, 0, 0, 255))
        for key, im in tiles.items():
            sheet.paste(im, at[key])
        save(pics[0].crop(base).convert('RGBA'), name + '-q.png', S)
        save(sheet, name + 'p-q.png', S)
        layout[name] = dict(base=base, fall=fall, place=place, at=at)
        refs[name] = (pics, [recolour(p, near) for p in falls], recolour(sky, near))
    return refs


def explorer_images(layout):
    """one image for each thing the explorer does, cut to the box the figure needs in its three frames"""
    rows = [None] + [m for m, _ in ex.MATERIALS]        # the first row is the black under the figure
    layout['man'] = {}
    for pose in ex.POSES:
        frames = [ex.frame(pose, f) for f in range(ex.FRAMES)]
        pts = [p for f in frames for p in f]
        x0, y0 = min(x for x, _ in pts), min(y for _, y in pts)
        w, hh = max(x for x, _ in pts) + 1 - x0, max(y for _, y in pts) + 1 - y0
        g = Grid(w * ex.FRAMES, hh * len(rows))
        for f, art in enumerate(frames):
            for (x, y), (m, level) in art.items():
                g.put(f * w + x - x0, y - y0, 255)
                if m:
                    g.put(f * w + x - x0, rows.index(m) * hh + y - y0, 85 * level)
        save(g.im, pose + '-q.png', S)
        mx, my = ex.PLACE[pose]
        layout['man'][pose] = (mx + x0, my + y0, w, hh)


def outlines(layout):
    """always-on: a dotted line round each thing on the island, cut where something hides it"""
    def seen(k, keys, deep=-9):
        v = isl.blocks(k, True)
        im = isl.render({p: ('FFFFFF', 'FFFFFF', 'e') if p in keys else ('000000', '000000', 'e') for p in v if p[2] >= deep},
                        isl.SIZE, isl.ORIGIN, edges=False).load()
        return {(x, y) for x in range(isl.SIZE[0]) for y in range(isl.SIZE[1]) if im[x, y] != (0, 0, 0)}

    def line(on):
        return {(x, y) for x, y in on if (x + y) % 2 == 0 and
                any((x + i, y + j) not in on for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)))}

    vox = [isl.blocks(k, True) for k in range(LAST + 1)]
    new = [set(vox[0])] + [set(vox[k]) - set(vox[k - 1]) for k in range(1, LAST + 1)]
    shapes = {'land': line(seen(0, new[0], 0)), 'tree': line(seen(1, new[1])), 'hut4': line(seen(4, new[4])),
              'hut5': line(seen(5, new[4] | new[5])), 'fall': line(seen(7, new[7])), 'pink': line(seen(8, new[8])),
              'twr9': line(seen(9, new[9])), 'twr10': line(seen(10, new[9] | new[10]))}
    mx, my = ex.PLACE['walk']
    man = {(x + mx, y + my) for x, y in ex.frame('walk', 0)}
    shapes['man'] = {(x, y) for x, y in man if any(q not in man for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))}
    for name, k in (('lit4', 4), ('lit10', 10)):
        shining = {p for p in new[k] if len(vox[k][p]) > 2}
        shapes[name] = {(x, y) for x, y in seen(max(k, 5), shining) if (x + y) % 2 == 0}
    tiles, place = {}, {}
    for name, pts in shapes.items():
        x0, y0 = min(x for x, _ in pts), min(y for _, y in pts)
        x1, y1 = max(x for x, _ in pts) + 1, max(y for _, y in pts) + 1
        g = Grid(x1 - x0, y1 - y0)
        for x, y in pts:
            g.put(x - x0, y - y0, 170 if name != 'man' else 255)
        tiles[name], place[name] = g.im, (x0, y0, x1, y1)
    at, high = pack(tiles, 240)
    sheet = Image.new('RGBA', (240, high), (255, 255, 255, 0))
    for name, im in tiles.items():
        sheet.paste(im, at[name])
    save(sheet, 'out-q.png', S)
    layout['out'] = dict(place=place, at=at)


def lettering():
    colon = {(x, y) for y0 in (7, 15) for x in range(DT) for y in range(y0, y0 + DT)}
    digits = [px.digit(c, DW, DH, DT) for c in '0123456789'] + [set(), colon]
    big, under, aod = Grid(BW * 12, BH), Grid(BW * 12, BH), Grid(BW * 12, BH)
    for n, pts in enumerate(digits):
        for x, y in pts:
            under.put(n * BW + x + 1, y + 1, 85)
        for x, y in pts:
            under.put(n * BW + x, y, 255)
            big.put(n * BW + x, y, 255 if y < 15 else 170 if y < 20 else 85)
        for x, y in px.edge(pts):
            aod.put(n * BW + x, y, 170)
    save(big.im, 'big-q.png', px.P)
    save(under.im, 'bigs-q.png', px.P)
    save(aod.im, 'aod-q.png', px.P)
    g = Grid(TW * len(px.CHARS), TH)
    for n, c in enumerate(px.CHARS):
        for y, r in enumerate(px.FONT[c].split()):
            for x, v in enumerate(r):
                if v == '#':
                    g.put(n * TW + x, y, 255)
    save(g.im, 'txt-q.png', px.P)


def main():
    layout = {}
    island_images(layout)
    explorer_images(layout)
    outlines(layout)
    lettering()
    json.dump(layout, open(os.path.join(HERE, 'layout.json'), 'w'), indent=1, sort_keys=True)
    kinds = {}
    for f in sorted(os.listdir(ROOT)):
        if not f.endswith('-q.png'):
            continue
        if not f.startswith(TAG):
            os.remove(os.path.join(ROOT, f))
            continue
        im = Image.open(os.path.join(ROOT, f)).convert('RGBA')
        kinds[f] = 'c64' if f[len(TAG):].split('-')[0] in ('day', 'dayp', 'ngt', 'ngtp') else 'alpha2bit'
        print(f, im.size, im.width * im.height, 'px,', len(im.getcolors(999999)), 'colours,', kinds[f])
    path = os.path.join(ROOT, 'manifest.json')
    text = open(path, encoding='utf8').read()
    a, b = text.index('"image": ['), text.index('"complications"')
    rows = ',\n'.join('    { "name": "%s", "type": "%s" }' % kv for kv in kinds.items())
    open(path, 'w', encoding='utf8').write(text[:a] + '"image": [\n' + rows + '\n  ],\n  ' + text[b:])


if __name__ == '__main__':
    main()

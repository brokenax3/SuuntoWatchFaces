"""Isometric blocks for the Block island face. One art pixel is 2 x 2 px on the watch. Needs Pillow."""
import zlib

from PIL import Image

# Every image's file name starts with this. The watch once showed the Pip-Boy face's big-q.png in place of this face's image
# of the same name, so names must differ from every other face's. Change the number with every version that changes an image.
# 'isp' is the optimised version's: its images are cut differently, so they can't share names with the normal version's either.
TAG = 'isp3'
S = 2                                                   # screen px per art pixel
W, H = 12, 7                                            # a block on screen: width of its top, height of its sides
ROW = [(4, 8), (2, 10), (0, 12), (2, 10), (4, 8)]       # the top, row by row: these tile without gaps
LOW = [2, 2, 3, 3, 4, 4, 4, 4, 3, 3, 2, 2]              # lowest row of the top in each column


def rgb(c):
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def mul(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c)


def noise(*k):
    """0..1, always the same for the same place"""
    return (zlib.crc32(repr(k).encode()) >> 4) % 1000 / 1000


def render(vox, size, origin, light=1.0, glow=(), fade=None, left=.66, right=.42, edges=True, lift=0):
    """Blocks {(x, y, z): (top colour, side colour[, 'e' for one that shines])} on black. x runs down to the right, y down
    to the left, z up; origin is where block 0, 0, 0 goes. glow: (x, y, z, reach, colour) lights. fade(z) dims a layer.
    lift raises the darkest shades, which the watch shows as black."""
    im = Image.new('RGB', size)
    px = im.load()

    def put(x, y, c):
        if 0 <= x < size[0] and 0 <= y < size[1]:
            px[x, y] = c

    for x, y, z in sorted(vox, key=lambda p: (p[0] + p[1], p[2], p[0])):
        v = vox[x, y, z]
        top, side, shines = rgb(v[0]), rgb(v[1]), len(v) > 2
        sx, sy = origin[0] + (x - y) * 6, origin[1] + (x + y) * 3 - z * H
        k = 1 if shines else light * (fade(z) if fade else 1)

        def shade(c, m):
            c = mul(c, k * m)
            if not shines:
                c = tuple(int(q + lift * k / light * (1 - q / 255)) for q in c)
                for gx, gy, gz, reach, gc in glow:
                    d = ((x - gx) ** 2 + (y - gy) ** 2 + (z - gz) ** 2) ** .5
                    if d < reach:
                        c = tuple(min(255, int(a + b * (1 - d / reach) * m * .75)) for a, b in zip(c, rgb(gc)))
            return c

        for face, cols, m0, near in (('l', range(6), left, (x, y + 1, z)), ('r', range(6, 12), right, (x + 1, y, z))):
            if near in vox:
                continue
            if shines:
                m0 = 1 if face == 'l' else .8
            for i in cols:
                for j in range(1, H + 1):
                    n = noise(x, y, z, i // 2, j // 2, face)
                    put(sx + i, sy + LOW[i] + j, shade(side, m0 * (1.16 if n > .8 else .84 if n < .2 else 1)))
        if (x, y, z + 1) in vox:
            continue
        for j, (a, b) in enumerate(ROW):
            for i in range(a, b):
                n = noise(x, y, z, i // 2, j, 't')
                put(sx + i, sy + j, shade(top, 1.14 if n > .82 else .86 if n < .18 else 1))
        if edges:                                       # a bright rim where the top ends in the air
            for cols, m, near in ((range(6), 1.3, (x, y + 1)), (range(6, 12), 1.12, (x + 1, y))):
                if near + (z,) not in vox and near + (z + 1,) not in vox:
                    for i in cols:
                        put(sx + i, sy + LOW[i], shade(top, m))
    return im

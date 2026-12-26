"""The sandwich, its ten fillings, and the mouse, in 4 px squares. A picture is an array of colours, '.' where it's empty."""
import math
import os
import sys
import zlib

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'Surprise', 'kit'))
from pixel import grid

WIDE, DEEP = 60, 9                                # a filling's picture; it lies on row 5, so drips hang below
FLOOR = 5
# from the bottom up, with the rows each one adds
FILLINGS = [('lettuce', 4), ('tomato', 3), ('cheese', 3), ('ham', 4), ('egg', 4), ('cucumber', 3), ('onion', 3), ('swiss', 4), ('bacon', 4), ('avocado', 3)]
rnd = lambda *k: zlib.crc32(repr(k).encode()) / 2 ** 32


def filling(kind):
    a = np.full((DEEP, WIDE), '.', '<U7')

    def put(x, up, c):
        if c:
            a[FLOOR - up, x] = '#' + c
    for x in range(2, WIDE - 2):
        i, end = x - 2, min(x - 2, WIDE - 3 - x)
        if kind == 'lettuce':
            w = round(1.2 * math.sin(i * .9))
            put(x, 0, '2E7A2E')
            put(x, 3, '3E9A3A')
            for j in range(4):
                put(x, j - (w < 0) + (w > 0 and j == 3), ('3E9A3A', '58BC48', '7EDC5C', 'A8F07C')[j])
            if w > 0:
                put(x, 3, '7EDC5C')
        elif kind == 'tomato' and end:
            m = i % 14
            for j in range(3):
                put(x, j, '8A2420' if m == 13 else ('B82A2A', 'EE4438', 'FF7A5C')[j])
            if m in (4, 8):
                put(x, 1, 'FFD27A')
        elif kind == 'cheese':
            for j in range(3):
                put(x, j, ('E8A020', 'FFC82E', 'FFE468')[j])
            for j in range(4 - abs(9 - i % 19)):
                put(x, -j, 'FFC82E')
        elif kind == 'ham':
            up = i // 5 % 2
            for j in range(4 if end else 3):
                put(x, j, ('B84A60', 'F088A0', 'FFB0C0', 'F088A0')[j] if not up else ('C85A6E', 'C85A6E', 'F088A0', 'FFB0C0')[j])
        elif kind == 'egg' and end > 1:
            d = abs(i - 27.5)
            for j in range(4):
                put(x, j, ('B8BED4', 'FFFFFF', 'FFFFFF', 'DCE0F0')[j])
            if d < 9:
                for j in range(4 if d < 7 else 3):
                    put(x, j, ('F09A1E', 'FFB82E', 'FFD24A', 'FFE88A')[j])
        elif kind == 'cucumber' and end:
            m = i % 11
            for j in range(3):
                put(x, j, '1E6A2E' if m == 10 else '2E9A3E' if m in (0, 9) or j == 0 else 'B8E89A' if m % 3 else 'E4FAC8')
        elif kind == 'onion' and end:
            up = i // 4 % 2
            for j in range(3):
                put(x, j + up, ('A848A8', 'F0C8F0', 'C060C0')[j])
            if up:
                put(x, 0, '7A2A7A')
        elif kind == 'swiss':
            for j in range(4):
                put(x, j, 'C8A040' if (i % 13 in (3, 4, 5) and j in (1, 2)) or (i % 13 == 9 and j == 2) else 'E8D078' if j == 0 else 'FFF0A8')
        elif kind == 'bacon':
            up = i // 4 % 2
            for j in range(4):
                put(x, j + up, ('8A2A1C', 'C8442E', 'FFC8A0', 'C8442E')[j])
            if up:
                put(x, 0, '8A2A1C')
        elif kind == 'avocado':
            for j in range(3):
                put(x, j, ('5A8A2A', 'B4D85A', 'DCF08A')[j])
    return a


def bun(top):
    r = 9 if top else 6
    a = np.full((r, WIDE), '.', '<U7')
    for x in range(WIDE):
        d = min(x, WIDE - 1 - x)
        high = r - max(0, (6 if top else 3) - d)
        low = max(0, 2 - d) if not top else 0
        for j in range(low, high):
            c = ('FFE2AC', 'B4661F', 'C87428', 'D88A34', 'E09A3E', 'E8A548', 'F2B65A', 'FCD288', 'FFE2AC')[j] if top else ('8A4618', 'B4661F', 'D88E36', 'FFE2AC', 'FFE2AC', 'FFF0CC')[j]
            a[r - 1 - j, x] = '#' + c
    if top:
        for x, j in ((8, 6), (14, 4), (19, 7), (26, 5), (32, 7), (38, 4), (43, 6), (51, 5), (6, 3), (30, 2), (47, 2), (21, 2)):
            a[r - 1 - j, x:x + 2] = '#FFF8E4'
    return a


def letters(rows, pal):
    g = grid(rows)
    a = np.full(g.shape, '.', '<U7')
    for k, c in pal.items():
        a[g == k] = '#' + c
    return a


PLATE = np.full((3, 88), '.', '<U7')
PLATE[0], PLATE[1, 3:-3], PLATE[2, 12:-12] = '#F4F6FF', '#A4AED4', '#6A74A0'
OLIVE = letters('.ggggg. gGgggrr ggggrrr .ggggg. ...s... ...s... ...s... ...s...', dict(g='6A9A2E', G='B4D86A', r='EE4438', s='F0D0A0'))
MP = dict(g='A8AEC8', G='7E86A8', p='F0A0B0', k='2A1A28', n='F07088', w='E8EAF8', W='FFFFFF')
SIT = """.ggg....ggg. gpppg..gpppg gpppggggpppg .gggggggggg. ..gkggggkg.. ..gkggggkg.. ..gggnnggg.. ...gwwwwg... ..gggggggg.. .gggwwwwggg. gg.gwwwwg.gg ...gwwwwg... ..ppp..ppp.."""
UP = """.ggg....ggg. gpppg..gpppg gpppggggpppg .gggggggggg. ggggkgggkggg gg.gkgggk.gg .gggggnggg.. ..ggwwwwgg.. ...gggggg... ...gwwwwg... ...gwwwwg... ...gwwwwg... ..ppp..ppp.."""
MOUSE = {'sit': letters(SIT, MP), 'wink': letters(SIT.replace('..gkggggkg.. ..gkggggkg..', '..gggggggg.. ..gkggggkg..'), MP), 'up': letters(UP, MP),
         'nap': letters('.............. .............. .............. .............. .............. .............. ...ggggg.ggg.. ..ggggggpppg.. .gGgggggpppgg. ggGgggggggkkg. gggGgggggggggg gggggggggwwwnn pppppppp.gggg.', MP)}
HEART = letters('.R.R. RRRRR RRRRR .RRR. ..R..', dict(R='EE3340'))
ZZZ = letters('zzzz.... ..z..... .z...... zzzz.... .....zzz ......z. .....zzz', dict(z='B8C4FF'))

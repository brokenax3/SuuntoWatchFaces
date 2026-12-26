"""The bakery inside a slice of bread: the room, the breads, the baker, in 4 px squares."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'Surprise', 'kit'))
from pixel import grid, line

hexa = lambda c: tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
COLOURS = {'k': '#2A1210', 'o': '#5E2A12', 'r': '#A85A1E', 'c': '#EBA548', 'w': '#FFE7B4', 'p': '#F47CA8', 'W': '#FFFFFF', 'e': '#B9C2DA', 'y': '#FFD23E', 'Y': '#F0A41E',
           'O': '#FF7A1E', 'R': '#EE3340', 'd': '#F3DDB4', 'D': '#C9A878', 'n': '#C98A4C', 'f': '#FF4A1C', 'F': '#FFA41E', 'G': '#FFF0A0', 'b': '#6C8CF0', 'B': '#4460C0', 'z': '#B8C4FF'}
# one for every 1,000 steps, 15 x 7
BREADS = [grid(t) for t in (
    '....oooooo..... ..oocccwccoo... .occcwwwcccco.. .occcccwccccro. .orcccwwwccrro. ..orrrrrrrro... ...oooooooo....',      # roll with a cross
    '...........ooo. ........ooocwo. .....ooocwcrco. ..ooocwcrccoo.. .ocwcrccooo.... .ocrccoo....... ..ooo..........',      # baguette
    '..oooo..oooo... .orccroorccro.. .orooroorooro.. .orowrrrrworo.. ..orrwoowrro... ...orroorro.... ....oo..oo.....',   # pretzel
    '.....ooooo..... ...oocwowcoo... ..ocwoccwocco.. .ocwoccccwocco. .occorrrrrocco. .oco.ooooo.oco. ..o.........o..',      # croissant
    '...oooooooooo.. ..occcwccwcccoo .ocwccwccwccco. .occcccccccccro .orccccccccrro. ..orrrrrrrrro.. ...ooooooooo...',      # loaf
    '....ooooo...... ..oocwcwcoo.... .ocwcoooccwo... .occo...occo... .orccooocwro... ..oorcccroo.... ....ooooo......',      # bagel
    '..ooo.ooo.ooo.. .ocwcocwcocwco. .occrccccrccco. .orccwrccwrcco. .ocwccrwccrcro. .orrcorrcorrco. ..ooo.ooo.ooo..',      # plait
    '....ooooo...... ..ooppppwoo.... .opppooopppo... .oppo...oppo... .ocpppoppwco... ..oocccccoo.... ....ooooo......',      # doughnut
    '....oooooo..... ..oorrrrrroo... .orwwwwwwwrro.. .orwrrrrrwrro.. .orwrwwrwwrro.. ..orrwwwrroo... ...oooooooo....',      # cinnamon roll
    '....ooooo...... ..oocwcwcoo.... .ocwcwcwcwco... .owcwcwcwcwo... .ocwcwcwcwco... .orrrrrrrrro... ..ooooooooo....')]      # melon pan
DUCK = """....WWWWWW........ ...WWWWWWWW....... ...WWWWWWWW....... ....WWWWWW........ ....eeeeee........ ....yyyyyy........ ...yyyyyyyy....... ...ykyyyyyy....... .OOykyyyyyy.......
          OOOyyppyyyy....... ...yyyyyyyy....... ....RRRRRR........ ....yyyyyyyy...y.. ...WWyyyyyyyy.yy.. ..WWWyyyyyyyyyyy.. ..WWWyyYYYYYyyyy.. ..WWWyyyYYYYyyyy.. ..WWWWyyyYYYyyy...
          ...WWWyyyyyyyy.... ....WWyyyyyyy..... .....OO..OO....... ....OOO.OOO......."""
NIGHT = """.................. .....bbbbb........ ....bbbbbbbb...... ...bbbbbbbbbbb.... ...WWWWWWWW.bbWW.. ....yyyyyy...WWW.. ...yyyyyyyy...W... ...yyyyyyyy....... .OOkkyyyyyy......."""
rows = DUCK.split()
BAKER = {'duck': grid(DUCK), 'wink': grid(' '.join(r if i != 7 else '...yyyyyyyy.......' for i, r in enumerate(rows))),
         'nap': grid(' '.join(NIGHT.split() + rows[9:20] + ['..................', '..................']))}
PEEL = grid('nnnnnnnnnnnnnnnnnnnn nnnnnnn.............')
DOUGH = grid('..ddd.. .ddddd. dddddDD')
GOLD = grid('..www.. .cwcwc. ccccrrr')
FIRE = [grid(t) for t in ('....f..... ..f.ff..f. ..fffF.ff. .ffFFFfFf. .fFFGFFFFf fFFGGGFGFf fFGGGGGGFf',
                          '..f....... ..ff..f... .fff.fff.. .fFFffFf.. .fFFFfFFff fFGGFFGGFf fFGGGGGGFf',
                          '......f... .f...ff... .ff.fFf.f. ..fFFFfff. .fFFGFFFf. fFFGGFGFFf fFGGGGGGFf')]
EMBERS = grid('.......... .......... .......... .......... ..f...f... .fFf.fFff. ffFffFfFff')
STEAM = [grid(t) for t in ('.W...W. W...W.. .W...W. ..W.W..', 'W...W.. .W...W. ..W.W.. .W...W.')]
HEART = grid('.R.R. RRRRR RRRRR .RRR. ..R..')
ZZZ = grid('zzzz.... ..z..... .z...... zzzz.... .....zzz ......z. .....zzz')

W, H = 116, 64
SHELF = (15, 26)                                  # the first row of each board; the breads stand on it
SHELF_X = [18 + 16 * i for i in range(5)]
FLOOR = 55
MOUTH = (34, 49)                                  # middle and spring line of the oven's mouth


def inside(n):
    """the slice of bread, n squares in from its edge"""
    y, x = np.mgrid[0:H, 0:W]
    a = np.zeros((H, W), bool)
    top, sh, r = n, 47 - n, 12 - n * .6             # two round shoulders, 94 wide, on a body 86 wide
    d = np.abs(x + .5 - 58)
    a |= (y >= top) & (y < 26 - n * .4) & (d < sh) & ~((y + .5 < top + r) & (d > sh - r) & (np.hypot(d - (sh - r), y + .5 - top - r) > r))
    low = 26 - n * .4
    bulge = np.clip(1 - ((y + .5 - low) / 4), 0, 1)
    body = 43 - n + 4 * np.where(y >= low, bulge ** 1.6, 0)
    foot, q = H - n, 6 - n * .6
    a |= (y >= low) & (y < foot) & (d < body) & ~((y + .5 > foot - q) & (d > body - q) & (np.hypot(d - (body - q), y + .5 - foot + q) > q))
    return a


def room(light):
    pick = lambda *c: hexa(c[('day', 'dusk', 'night').index(light)])
    y, x = np.mgrid[0:H, 0:W]
    a = np.zeros((H, W, 3), 'uint8') + 1
    s = [inside(n) for n in range(6)]
    # crust: dark rim, brown, then a light line of crumb
    a[s[0]] = hexa('7A3614')
    a[s[1]] = hexa('C8772A')
    a[s[1] & (y < 9)] = hexa('E89C42')
    a[s[1] & (y > 52)] = hexa('A85A1E')
    a[s[2] & (y < 8)] = hexa('D88A34')
    a[s[3]] = pick('FFE2A8', 'FFD694', 'D8AE78')
    a[s[4]] = hexa('3A1E1C')
    room = s[5]
    wall, tile, low = pick('34508C', '3E3F80', '20264E'), pick('3E5E9E', '4A4A90', '272E5C'), pick('2A4078', '33346E', '1A1F42')
    a[room] = wall
    a[room & (y % 6 == 2) & ((x + (y // 6 % 2) * 6) % 12 < 5)] = tile
    a[room & (y >= 28)] = low
    a[room & (y >= 28) & (y % 5 == 3)] = wall
    a[room & (y >= 28) & (y % 5 != 3) & ((x + (y // 5 % 2) * 4) % 8 == 0)] = wall
    frame = a.copy()
    # shelves, with the shape of each bread that is still to come
    for j in SHELF:
        a[j:j + 2][room[j:j + 2]] = np.array(pick('D89A58', 'D89A58', 'A87040'))
        a[j + 1][room[j + 1]] = pick('8E5428', '8E5428', '6A3E22')
    for i in range(10):
        g = BREADS[i]
        for yy, xx in zip(*np.where(g != '.')):
            a[SHELF[1 - i // 5] - 7 + yy, SHELF_X[i % 5] + xx] = pick('263C70', '2E2E66', '181C3C')
    # window
    wx, wy = 78, 31
    a[wy:wy + 12, wx:wx + 15] = pick('D89A58', 'D89A58', 'A87040')
    sky = [pick('5CB4F4', 'FF8C54', '10143A'), pick('8CD2FA', 'FFB45C', '181E4C'), pick('BCE8FF', 'FFD87C', '222A60')]
    for j in range(10):
        a[wy + 1 + j, wx + 1:wx + 14] = sky[min(2, j // 4)]
    if light == 'night':
        for sy, sx in ((33, 81), (36, 90), (39, 83), (34, 87)):
            a[sy, sx] = hexa('FFF0B4')
        a[37:40, 88:90] = hexa('FFF0B4')
    else:
        a[38:41, 79:92] = pick('5CB850', '6A4A78', '000000')
        a[37, 81:85] = a[38, 79]
        a[33:36, 80:83] = pick('FFE46A', 'FFF0A8', '000000')
        a[35, 87:91] = pick('FFFFFF', 'FFD0A0', '000000')
    a[wy + 1:wy + 11, wx + 7] = pick('D89A58', 'D89A58', 'A87040')
    # floor
    f = room & (y >= FLOOR)
    a[f] = pick('9A5A34', '8A4A34', '5E3428')
    a[f & (y == FLOOR)] = pick('B87040', 'A65C3C', '744230')
    a[f & (y > FLOOR) & ((x + y * 3) % 13 == 0)] = pick('7C4428', '6E3A2A', '4A2A22')
    # oven: bricks round an arch
    cx, cy = MOUTH
    brick = [pick('C2553A', 'B84E38', '8E3E30'), pick('A8432E', 'A03E2E', '7A3228'), pick('D46A48', 'C85E44', 'A04A38')]
    mortar = pick('5C2A24', '56261F', '40201C')
    for j in range(30, FLOOR + 1):
        for i in range(17, 53):
            if not room[j, i]:
                continue
            d = math.hypot(i + .5 - cx - .5, (j + .5 - cy) * 1.05) if j < cy else abs(i + .5 - cx - .5)
            if d >= 17.6:
                continue
            if d >= 11:
                if j < cy:
                    k = math.degrees(math.atan2(cy - j - .5, i - cx)) / 180 * 11
                    a[j, i] = mortar if (k % 1) * math.pi * d / 11 < 1 else brick[int(k) % 3]
                    if d > 16.4 and (k % 1) * math.pi * d / 11 >= 1:
                        a[j, i] = pick('F08A5C', 'E07C54', 'B45A44')
                else:
                    a[j, i] = mortar if (j - cy) % 3 == 0 else brick[(j // 3 + (i > cx)) % 3]
                if d < 11.8:
                    a[j, i] = mortar
            else:
                g = math.hypot((i - cx + 5) * .8, j - FLOOR + 1) / 12
                a[j, i] = [hexa(c) for c in ('B8390F', '8A260C', '5C160A', '34100A')][min(3, int(g * 3.2))] if light != 'night' else [hexa(c) for c in ('7A2A10', '4E180C', '34100A')][min(2, int(g * 3.4))]
    a[FLOOR - 1, 16:53] = pick('D8CBB8', 'CDB8A6', '9A8C84')
    a[FLOOR, 16:53] = pick('94867C', '8C7A70', '6A5E5A')
    # table with a sack of flour, a rolling pin and a jar
    a[47:49, 77:97] = pick('E8AC68', 'DDA060', 'B07C48')
    a[49, 77:97] = pick('8E5428', '8E5428', '6A3E22')
    for i in (78, 93):
        a[50:FLOOR + 1, i:i + 2] = pick('A8683A', '9C5E36', '7A4A2C')
    sack, shade = pick('F0E0C0', 'E8CEA8', 'B09A84'), pick('C8B08C', 'C09C7C', '86705E')
    a[50:FLOOR + 1, 82:91] = sack
    a[50:FLOOR + 1, 89:91] = shade
    a[50, 84:89] = shade
    a[52:54, 84:88] = pick('EE3340', 'DD3040', 'A02A36')
    a[45:47, 85:93] = pick('C98A4C', 'BC7E48', '8E6038')
    a[46, 84:94] = pick('8E5428', '8E5428', '6A3E22')
    a[42:47, 79:83] = pick('BCE8FF', 'D8C0E0', '7C88B8')
    a[44:47, 79:83] = pick('FFD23E', 'FFC23E', 'C09030')
    a[41, 79:83] = pick('EE3340', 'DD3040', 'A02A36')
    a[~room] = frame[~room]
    return a


ROOMS = [room('day'), room('dusk'), room('night')]


def outline():
    """the slice's edge for always-on: dashes of 2 px"""
    e = line(inside(0) * 1.)
    y, x = np.mgrid[0:H * 4, 0:W * 4]
    return e * ((x // 2 + y // 2) % 8 < 4)

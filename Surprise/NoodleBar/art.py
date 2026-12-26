"""The stall, its cook and its guests, in 4 px squares."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from pixel import BAYER, grid

COLOURS = {'k': '#010101', 'w': '#FFF6E4', 'r': '#EE3340', 'o': '#FF8A2C', 'y': '#FFD23C', 'g': '#6CDC58', 'G': '#2C9A50', 'b': '#3C86F0', 'B': '#34508C',
           'n': '#A8623A', 'N': '#6E3C2C', 's': '#F4C898', 'e': '#B4BCD0', 'E': '#6C7490', 'm': '#FF7CA0', 'p': '#9A64E8', 'c': '#7CE4F0'}
STOOL = ' .rrrrrrr ...EEEEE ......EE ......EE ......EE ....EEEE'
GUESTS = {
    'fox': grid("""..N..... ..NN.... ..NoN... .Noooooo .ooooooo .ooooooo .ooooooo .ooooooo ..oooooo ..GGGGGG ..GGGGGG .ooooooo oooooooo oooooooo oooooooo oo.ooooo .ooooooo""" + STOOL, True,
                [(5, 11, '..NNN. .NwwwN NwwwoN NwooN. NoooN. .NNN..')]),
    'rabbit': grid("""...ww... ...wmw.. ...wmw.. ...wmw.. ...wwwww ..wwwwww ..wwwwww ..wwwwww ..wwwwww ...wwwww ..bbbbbb .bbbbbbb bbbbbbbb bbbbbbbb wbbbbbbb wbbbbbbb .bbbbbbb""" + STOOL, True,
                   [(6, 14, '.ww. wwww .ww.')]),
    'frog': grid("""........ ........ ..ggg... .ggggg.. .ggggggg .ggggggg gggggggg gggggggg .ggggggg ..yyyyyy .yyyyyyy yyyyyyyy yyyyyyyy yyyyyyyy gyyyyyyy gyyyyyyy .yyyyyyy""" + STOOL, True),
    'penguin': grid("""........ ........ ....BBBB ...BBBBB ..BBBBBB ..BBBBBB ..BBBBBB ..BBBBBB ..rrrrrr ..rrrrrr .BBBBBBB BBBBBBBB BBBBBBBB BB.BBBBB BB.BBBBB ...BBBBB ...BBBBB""" + STOOL, True,
                    [(11, 9, 'rr rr .r .r')]),
    'owl': grid("""........ .e...... .ee..... .eeeeeee .eeeeeee .eEeeEee .eeeeeee .eeEeeEe ..eeeeee .EEeeeee EEEeeeee EEEeeEee EEEEeeee EEEeeeEe .EEeEeee ...eeeee ....eeee""" + STOOL, True),
    'panda': grid("""........ .EE..... EEEwwwww EEwwwwww .wwwwwww .wwwwwww .wwwwwww .wwwwwww ..wwwwww ..mmmmmm .mmmmmmm Emmmmmmm Emmmmmmm Emmmmmmm Emmmmmmm Emmmmmmm .mmmmmmm""" + STOOL, True)}
COOK = """..nnn..... .nnnnnnnnn .nssnnnnnn .nsnnnnnnn ..wwwwwwww ..wwwwwwrr ..nnnnnnnn ..nnkknnnn ..nnkknnss ..nnnnnssk ..nmmnnsss ..nnnnnssk ...nnnnnnn ..bbbbbwww .bbbbbbwww bbbbbbbwww
          bbbbbbbwww bbbbbbbwww bbbbbbbwww"""
COOKS = {'cook': grid(COOK, True), 'nap': grid(COOK.replace('nnkknnnn', 'nnnnnnnn', 1), True)}
LADLE = {'up': grid('..ee ..ee ..e. ..e. ..e. .nn. nnn. bbn. bbb. .bb.'), 'down': grid('.... .... .... .bb. bbbn .bnn ..e. ..e. .eee .eee')}
POT = grid('....yyyy .eeeeeee eeeeeeee Eeeeeeee Eeeeeeee .Eeeeeee .EEEEEEE', True)
STEAM = [grid(t) for t in ('...w.... ..w..... ..w...w. ...w.w.. ...w.w.. ..w...w. ..w...w. ........', '..w..... ..w...w. ...w.w.. ..w..w.. ..w...w. ...w..w. ...w.w.. ........',
                           '.....w.. ..w..w.. .w....w. .w....w. ..w..w.. ..w..w.. .w....w. ........')]
ZZZ = grid('cccc.... ..c..... .c...... cccc.... .....ccc ......c. .....ccc')
LANTERN = grid('.EE. oooo yyyy yyyy oooo .rr.')
CUP = grid('.rrrr. wwwwww wwwwww .wwww. ..ww..')
W, H = 116, 56
y, x = np.mgrid[0:H, 0:W]
DITHER = np.tile(BAYER, (H // 4 + 1, W // 4))[:H, :W]
X0, X1 = 15, 101                                  # the stall's sides
COUNTER = 33


def blend(stops, t):
    return np.array(stops)[np.clip(np.floor(t * (len(stops) - 1) + DITHER), 0, len(stops) - 1).astype(int)]


def stall(light):
    pick = lambda *c: c[('day', 'dusk', 'night').index(light)]
    sky = pick([(140, 220, 255), (56, 150, 245), (40, 84, 190), (1, 1, 1)], [(255, 180, 70), (255, 92, 84), (170, 48, 150), (1, 1, 1)], [(56, 48, 150), (40, 40, 100), (1, 1, 1), (1, 1, 1)])
    a = blend(sky, (48 - y) / 46).astype('uint8')
    r = np.random.RandomState(4)
    if light == 'night':
        for i, (sx, sy) in enumerate(zip(r.permutation(W)[:50], r.rand(50) * 26)):
            a[int(sy), sx] = [(250, 250, 255), (150, 160, 220), (255, 226, 150)][i % 3]
    # the houses of the street
    house, roof, glass = pick(((108, 120, 170), (76, 84, 136), (190, 232, 255)), ((120, 44, 110), (84, 30, 90), (255, 214, 90)), ((54, 52, 100), (76, 74, 138), (255, 220, 96)))
    for hx, hw, hh in ((-2, 10, 22), (8, 9, 30), (100, 8, 28), (108, 10, 20)):
        a[48 - hh:48, max(0, hx):hx + hw] = house
        a[48 - hh:50 - hh, max(0, hx - 1):hx + hw + 1] = roof
        for wy in range(52 - hh, 46, 5):
            for wx in range(hx + 2, hx + hw - 2, 3):
                if wx >= 0:
                    a[wy:wy + 2, wx] = glass if r.rand() < .7 else roof
    # the street, with the lanterns' light on it
    for j in range(48, H):
        t = (j - 48) / 8
        warm = np.clip(1 - abs(x[j] - 58) / 56, 0, 1) * (1 - t)
        a[j] = np.where((warm > DITHER[j])[:, None], (150, 74, 44), np.where(((1 - t) * .8 > DITHER[j])[:, None], pick((96, 96, 130), (96, 44, 96), (52, 50, 96)), (1, 1, 1)))
    # the room behind the counter
    wood, dark, beam = (34, 104, 112), (24, 66, 84), (200, 120, 60)
    a[4:COUNTER + 4, X0 + 2:X1 - 2] = dark
    lit = np.clip(1.15 - np.hypot((x - 58) / 40, (y - 20) / 17), 0, 1)
    a[(y >= 4) & (y < COUNTER + 4) & (x >= X0 + 2) & (x < X1 - 2) & (lit > DITHER)] = wood
    for j, side in ((18, (82, 97)), (27, (82, 97))):                 # shelves with bowls and bottles
        a[j:j + 1, side[0]:side[1]] = beam
        i = side[0] + 1
        while i < side[1] - 4:
            c = [(236, 64, 72), (92, 200, 220), (255, 240, 214), (108, 200, 96), (255, 200, 70)][r.randint(5)]
            if r.rand() < .5:
                a[j - 2:j, i + 1:i + 3] = c
                a[j - 3, i:i + 4] = c
                i += 5
            else:
                a[j - 4:j, i:i + 2] = c
                a[j - 5, i:i + 1] = (255, 240, 214)
                i += 3
    for i, c in ((22, (255, 240, 214)), (27, (255, 214, 120)), (32, (255, 240, 214))):          # the menu on strips of paper
        a[17:28, i:i + 4] = c
        for j in range(18, 27, 2):
            a[j, i + 1:i + 3] = (190, 50, 60)
    # posts, and the counter
    for px in (X0, X1 - 3):
        a[4:48, px:px + 3] = beam
        a[4:48, px + 2] = (140, 76, 44)
    a[COUNTER:COUNTER + 3, X0 - 2:X1 + 2] = (236, 160, 84)
    a[COUNTER + 2, X0 - 2:X1 + 2] = beam
    a[COUNTER + 3:48, X0:X1] = (84, 42, 36)
    for i in range(X0, X1, 6):
        a[COUNTER + 3:48, i:i + 5] = (126, 64, 40)
        a[COUNTER + 3, i:i + 5] = (84, 42, 36)
    # the awning
    for i in range(X0 - 4, X1 + 4):
        k = (i - X0 + 4) // 6
        c, s = ((238, 60, 66), (180, 34, 54)) if k % 2 == 0 else ((255, 244, 224), (222, 190, 170))
        for j in range(0, 8):
            if i >= X0 - 4 + max(0, 3 - j) and i < X1 + 4 - max(0, 3 - j):
                a[j, i] = c if j < 6 else s
        if (i - X0 + 4) % 6 in (1, 2, 3, 4):
            a[8, i] = s
    return a


STALLS = [stall('day'), stall('dusk'), stall('night')]

"""The hero, the twelve monsters and the places of Quest, in 4 px squares."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from pixel import BAYER, grid

COLOURS = {'k': '#010101', 'w': '#FFFFFF', 'r': '#EE3340', 'o': '#FF8C2E', 'y': '#FFD23C', 'g': '#5CDC5A', 'G': '#23934C', 'b': '#3C86F0', 'B': '#2A4AA8',
           'p': '#B06CF0', 'P': '#6A34B0', 'n': '#A8602C', 's': '#FFC890', 'e': '#B4BCD0', 'E': '#707A98', 'c': '#5CE8F0', 'm': '#FF7CA0'}


def snail():
    a = np.full((17, 23), '.')
    y, x = np.mgrid[0:17, 0:23]
    a[13:17, 3:22] = 's'
    a[16, 3:23] = 'o'
    a[6:16, 2:7] = 's'
    a[2:6, 2] = a[2:6, 6] = 's'
    a[1:3, 1:3] = a[1:3, 6:8] = 'w'
    a[2, 1] = a[2, 6] = 'k'
    a[10, 2:4] = 'k'
    q, t = np.hypot(x - 13.5, y - 7.5), np.arctan2(y - 7.5, x - 13.5)
    a[q < 7.4] = 'p'
    a[(q < 6.6) & ((q - t * .62 + 1) % 3.9 < 1.5)] = 'P'
    a[(q < 7.4) & (q > 6.4) & (t < -.6) & (t > -2.4)] = 'm'
    return a


MONSTERS = [
    ('BLOB', grid(""".......ggg .....ggggg ....gggggg ...ggggggg ..gggggggg ..gwwwgggg .ggwkwgggg .ggwkwgggg gggggggggk ggggggggkk gggggggggg gGgggggggg GGGGGGGGGG .GGGGGGGGG""", True,
                   [(6, 2, 'ww w.')])),
    ('SNAIL', snail()),
    ('FUNGUS', grid(""".....rrrrr ...rrrrwww ..rrrrrwww .rwwrrrrrr .wwwrrrrrr rwwwrrrrrr rrrrrrrwwr rrrrrrrwwr .rrrrrrrrr ...sssssss ...skkssss ...skkssss ...sssssss
                      ...msssskk ...sssssss ...sssssss ....oooooo""", True)),
    ('BEE', grid(""".......wwww......... ......wccccw..wwww.. ......wcccccwwcccw.. .......wccccwcccw... ..yyyy..wcccwccw.... .yyyyyy.kywwkyywk... yyyyyyykkyyykkyyykk.
                  yykyyyykkyyykkyyykkk yyyyyyykkyyykkyyykk. .kkyyy.kkyyykkyyk... ..yyy...kyyykky..... ......k..k...k...... .....k..k...k.......""")),
    ('BAT', grid("""pp.........P. pppp......PPP ppppppp..PPPP pppppppppPyyP Pppppppppryyr PpppppppPPPPP P.pPppPpPPPPw P..P.pPpPPPPP .....P.pPPPPP ........PPPPP ..........PPP""", True)),
    ('BONES', grid("""...wwwwww ..wwwwwww .wwwwwwww .wwkkkwww .wwkrkwww .wwkkkwwk ..wwwwwwk ...wwwwww ...wkwkwk ...wwwwww ........e ...wwwwww ..ww..eww .ww.wwwww .ww...eww
                   .ww..wwww .......ww .....wwww ....ww... ....ww... ...www...""", True)),
    ('CHEST', grid("""..nnnnnnnnn .nnnnnnnnnn nnynnnnnnnn nnynnnnnnnn yyyyyyyyyyy nwkwwkwwkwk nkkkkkkkkkk nkkyyykkkkk nkkyryKkkkk nkkkkkkkkmm nkwkwwkwkmm nwwwwwwwwmm yyyyyyyyymm nnynnnnnnmm
                    nnynnnnnnrm nnynnnnnnnn nnnnnnnnnnn""".replace('K', 'k'), True)),
    ('GHOST', grid(""".....wwww ...wwwwww ..wwwwwww .wwwwwwww .wwwkkkww wwwwkkkww wwwwkkkww wwwwwwwww wwmmwwwkk wwwwwwwkk wwwwwwwkk wwwwwwwww wwwwwwwww .wwwwwwww .ccwwccww ..cc..ccw
                   ...c...cc""", True)),
    ('OGRE', grid(""".....yy....... ....yy...bbbb ....y..bbbbbb .....bbbbbbbb ....bbbbkkbbb ....bbbbwkbbb ....bbbbbbbbm .....bbbkkkkk .....bwbkkkkk .....bbbbbbbb ..bbbbnnnnnnn
                  .bbbbbnnnnnnn bbbbbnnnnnnnn bbb.bbnnnnnnn bbb..byyyyyyy bbbb.bnnnnnnK .bbb..nnnnnnn ......bbbb... .....bbbbb... ....nnnnnn...""".replace('K', 'n'), True)),
    ('TITAN', grid(""".......EEeee ......Eeeeee ......Eeccee ......Eecwee ......Eeeeee ...EEE.EEEEE ..Eeeee.eeee .Eeeeeeeeeec .Eeeee.eeecw .Eeee..eeecc Eeeee..Eeeec Eeeee..Eeeee EEeee...EEEE
                   EEeee.Eeeee. .EEE..Eeee.. ......Eeeee. .....Eeeeee. .....EEEEEE.""", True)),
    ('DRAGON', grid("""......................PP...... ...................PPPPPP..... ..y..y...........PPPppPPPP.... ..yy.yy........PPPpPppPppPP... ..gggggg......PPppPppPpppPPP..
                    .gggggggg....PPpppPppPppppPPP. ggwkgggggg..PPppppPppPpppppPP. ggkkgggggg..PPppppPpppPppp.PP. gggggggggG..PpppppPpppP.pp..P. wgwgwggggG..PppPppPppP..P.....
                    .rrr.ggggG.GPpP.PpP.PP........ gggggggggGgggggggPP........... .....ggggggggggggggggg........ ......yyygggggggggggggggg..... ......yyyygggggggggggggggg....
                    .....yyyyygggggggggggggggggg.g .....yyyyygggggggggggggggggggg .....yyyyyyggggGGggggggGgggggG ......yyyygggggGGGgggggGG.GGG. ......yyyygggggG..ggggggG.....
                    .......gggggGG.....gggggG..... ......gggggG......gggggG...... ......wgwgw.......wgwgw.......""")),
    ('TREASURE', grid("""..........r. ......y..yyy ......yy.yyy ......yyyyyy ......yyyyyy ......orocro ......oooooo ............ ........yyyy .....yyyyoyy ...yyyoyyyyy ..yoyyyybbyy .yyyyyyybbyo
                      yyyyrryyyyyy yoyyrryyyoyy yyyyyyoyyyyy""".replace('c', 'b'), True))]

HERO = grid("""....rrr......... ...rrrrr........ ..rrr.eeeee..... ..r..eeeeeee.... ....eeeeeeee.... ....eEEEkkkk.... ....eEssksks.... ....eEssssss.... .....eeeeee..... ...bbbbbbbb.....
               ..bbbbbbbbbb.... ..eebbbbbbbee... .nnnnbbbbbbeee.. nyyynbbbbbb.ss.. nyrynyyyyyy..... nyyynbbbbbb..... .nnn.BBBBBB..... .....eee.eee.... .....eee.eee.... ....nnnn.nnnn...""")
SWORD = grid("""..ww ..ww .www .ww. .ww. .ww. www. yyyy .n.. .n..""")
STRIKE = grid("""......cc........ ........cccc.... ..........cccc.. ...........ccccc ............cccc y............ccc yeewwwwwwwwwwwwc nyyewwwwwwwwwww. y..........cccc. ..........cccc..
                 ........cccc....""")
HEART = grid('.rr.rr. rwrrrrr rrrrrrr .rrrrr. ..rrr.. ...r...')
W, H = 116, 45
y, x = np.mgrid[0:H, 0:W]
DITHER = np.tile(BAYER, (H // 4 + 1, W // 4))[:H, :W]
FLOOR = 37                                       # the row that feet stand on


def blend(stops, t):
    """dithered bands of colour; t from 0"""
    return np.array(stops)[np.clip(np.floor(t * (len(stops) - 1) + DITHER), 0, len(stops) - 1).astype(int)]


def ground(a, near, tip, seed):
    """a floor that fades to black towards the box"""
    for j in range(FLOOR - 3, H):
        t = (j - FLOOR + 3) / (H - FLOOR + 3)
        a[j] = np.where((1 - t * 1.05 > DITHER[j])[:, None], near, (1, 1, 1))
    r = np.random.RandomState(seed)
    for _ in range(26):
        i, j = r.randint(2, W - 3), r.randint(FLOOR - 2, H - 3)
        a[j, i:i + r.randint(1, 4)] = tip


def field(light):
    sky = {'day': [(140, 220, 255), (56, 150, 245), (40, 84, 190), (1, 1, 1)], 'dusk': [(255, 180, 70), (255, 92, 84), (170, 48, 150), (1, 1, 1)],
           'night': [(48, 52, 140), (1, 1, 1), (1, 1, 1), (1, 1, 1)]}[light]
    a = blend(sky, (FLOOR - y) / 36).astype('uint8')
    pick = lambda *c: c[('day', 'dusk', 'night').index(light)]
    r = np.random.RandomState(3)
    if light == 'night':
        for i, (sx, sy) in enumerate(zip(r.permutation(W)[:40], r.rand(40) * 22)):
            a[int(sy), sx] = [(250, 250, 255), (150, 160, 220), (255, 226, 150)][i % 3]
        a[np.hypot(x - 58, y - 8) < 5] = (226, 230, 246)
        a[np.hypot(x - 60.5, y - 6.5) < 4.2] = (1, 1, 1)
    elif light == 'dusk':
        a[np.hypot(x - 58, y - 30) < 11] = (255, 226, 96)
    else:
        a[np.hypot(x - 58, y - 9) < 4.6] = (255, 226, 70)
        for cx, cy, w in ((32, 8, 13), (76, 13, 15)):
            a[cy:cy + 2, cx:cx + w] = (250, 252, 255)
            a[cy - 1, cx + 2:cx + w - 4] = (250, 252, 255)
            a[cy + 2, cx + 1:cx + w - 2] = (178, 214, 246)
    far, mid, near, tip = pick(((70, 160, 190), (54, 140, 96), (60, 186, 74), (150, 236, 110)), ((150, 50, 120), (100, 40, 100), (120, 74, 70), (255, 160, 90)),
                               ((44, 56, 110), (40, 74, 90), (36, 100, 72), (80, 160, 110)))
    top = FLOOR - 9 - 6 * np.abs(np.sin(np.arange(W) / 13 + 1)) - 2 * np.sin(np.arange(W) / 5)
    a[y >= top[None, :]] = far
    # a castle, far off
    cs = pick((90, 116, 170), (84, 30, 96), (62, 66, 128))
    for cx, cy, w in ((52, 21, 3), (56, 17, 4), (61, 21, 3), (52, 25, 12)):
        a[cy:32, cx:cx + w] = cs
        a[cy - 1, cx:cx + w:2] = cs
    a[19:21, 57:59] = a[27, 55:62:3] = pick((255, 240, 150), (255, 226, 96), (255, 226, 96))
    # trees at the sides
    tree, lit, trunk = pick(((24, 110, 70), (70, 190, 90), (120, 76, 48)), ((66, 30, 84), (230, 90, 90), (50, 24, 60)), ((28, 70, 76), (54, 120, 104), (60, 50, 80)))
    for cx, h in ((5, 24), (14, 17), (22, 13), (99, 14), (106, 19), (114, 25)):
        for j in range(h):
            w = 1 + (j % 6) + j // 6
            a[FLOOR - 4 - h + j, max(0, cx - w):cx + w + 1] = tree
            a[FLOOR - 4 - h + j, max(0, cx - w):max(0, cx - w + 1 + (j % 6) // 3)] = lit
        a[FLOOR - 4:FLOOR - 1, max(0, cx - 1):cx + 1] = trunk
    ground(a, near, tip, 5)
    return a


def dungeon():
    a = np.ones((H, W, 3), 'uint8')
    stone, edge, joint = (62, 58, 104), (92, 88, 148), (1, 1, 1)
    glow = np.maximum(1 - np.hypot(x - 41, y - 13) / 30, 1 - np.hypot(x - 75, y - 13) / 30)
    for j in range(FLOOR):
        for i in range(W):
            bx, by = (i + (j // 5 % 2) * 5) % 10, j % 5
            c = joint if by == 4 or bx == 9 else edge if by == 0 else stone
            if c != joint and glow[j, i] > DITHER[j, i] * .85:
                c = (156, 96, 84) if by == 0 else (112, 66, 80)
            elif c != joint and glow[j, i] < -.25:
                c = c if DITHER[j, i] > .55 else joint
            a[j, i] = c
    # an arch in the middle, and beyond it the dark
    q = (abs(x - 58) < 8) & (y > 14) | (np.hypot(x - 58, y - 15) < 8)
    ring = (abs(x - 58) < 10) & (y > 14) | (np.hypot(x - 58, y - 15) < 10)
    a[ring & (y < FLOOR)] = (120, 112, 170)
    a[q & (y < FLOOR)] = (1, 1, 1)
    for i in range(52, 66, 4):
        a[8:FLOOR - 3, i] = np.where(q[8:FLOOR - 3, i][:, None], (84, 84, 110), a[8:FLOOR - 3, i])
    for cx in (41, 75):
        a[17:23, cx - 1:cx + 2] = (120, 76, 48)
        a[16, cx - 2:cx + 3] = (180, 188, 208)
        for j, w in enumerate((0, 1, 1, 2, 2, 2, 1)):
            a[9 + j, cx - w:cx + w + 1] = (255, 140, 46)
        for j, w in enumerate((0, 0, 1, 1, 0)):
            a[11 + j, cx - w:cx + w + 1] = (255, 226, 96)
    for cx in (10, 104):                                     # chains
        for j in range(0, 22, 3):
            a[j:j + 2, cx] = (150, 156, 180)
            a[j + 2, cx + 1] = (150, 156, 180)
    ground(a, (84, 80, 130), (130, 124, 184), 6)
    return a


def lair():
    glow = np.clip(1.2 - (FLOOR - y) / 26 - abs(x - 58) / 150, 0, 1)
    a = blend([(1, 1, 1), (92, 24, 40), (170, 40, 40), (255, 110, 40)], glow * .92).astype('uint8')
    r = np.random.RandomState(9)
    # a mountain of fire in the middle
    for j in range(24):
        w = 4 + int(j * 1.05)
        a[FLOOR - 24 + j, 58 - w:58 + w + 1] = (70, 34, 56)
        a[FLOOR - 24 + j, 58 - w:58 - w + 2] = (120, 50, 60)
    for px, d in ((58, 0), (55, 1), (62, -1)):
        q = px
        for j in range(24):
            q += (r.randint(0, 3) - 1) - (d if j % 3 == 0 else 0)
            a[FLOOR - 24 + j, q:q + 2] = (255, 200, 60) if j < 9 else (255, 110, 40)
    a[FLOOR - 25, 54:63] = (255, 226, 96)
    for _ in range(26):
        i, j = r.randint(40, 77), r.randint(1, 12)
        a[j, i] = [(255, 200, 60), (255, 110, 40)][r.randint(2)]
    # rock at the sides, hanging and standing
    rock, lit = (66, 40, 66), (120, 60, 74)
    for cx, h, w in ((3, 26, 7), (14, 15, 5), (24, 9, 4), (92, 9, 4), (102, 16, 5), (113, 27, 7)):
        for j in range(h):
            k = int(w * (1 - j / h) + .5)
            a[j, max(0, cx - k):cx + k + 1] = rock
            a[j, max(0, cx - k)] = lit
    for cx, h, w in ((8, 12, 7), (20, 7, 5), (98, 7, 5), (110, 13, 7)):
        for j in range(h):
            k = int(w * (j + 1) / h + .5)
            a[FLOOR - 3 - h + j, max(0, cx - k):cx + k + 1] = rock
            a[FLOOR - 3 - h + j, max(0, cx - k)] = lit
    ground(a, (150, 56, 48), (255, 140, 60), 7)
    return a


PLACES = [field('day'), field('dusk'), field('night'), dungeon(), lair()]

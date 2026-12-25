"""The island: a bare piece of land that gains one thing with every 1,000 steps. All art drawn for this face."""
from blocks import noise, render

SIZE, ORIGIN = (150, 134), (69, 42)                     # the picture, and where block 0, 0, 0 goes in it
GRASS, SOIL = ('4FA86E', '7E4A58'), ('7E4A58', '7E4A58')
ROCK, ROCK2 = ('8D93A3', '747A8C'), ('6A7084', '5A6076')
WATER, SAND = ('3FA9E0', '2F86C4'), ('E6CF8E', 'CDB273')
LOG, PLANK, LEAF, PINK = ('A9713F', '8A5A30'), ('D9A25E', 'BF8748'), ('3E9A4A', '2F7F3E'), ('F59AC0', 'D9709C')
ROOF, WHITE, SLATE = ('D9583F', 'B8432F'), ('F0EEE6', 'D4D2CC'), ('6E88B8', '5A74A6')
DOOR, PANE, LIT_PANE = ('4A3040', '4A3040'), ('4A7FA6', '3B6C90'), ('FFD66B', 'FFC84A', 'e')
CROP, EARTH, LAMP = ('E8C24A', 'C9A032'), ('5A3440', '5A3440'), ('FFF2B0', 'FFD968', 'e')
FALL = [('8AD8FC', '8AD8FC'), ('59B8EC', '59B8EC'), ('B8ECFF', 'B8ECFF')]
STAGES = ['bare land', 'tree', 'flowers', 'path', 'hut walls', 'hut roof', 'crops', 'waterfall', 'blossom tree', 'tower',
          'tower lamp']
POND = [(9, 5), (9, 6), (8, 5), (8, 6), (8, 7), (9, 4)]
FALL_Y, FALL_DEEP = (5, 6), 5
FIRE = (6, 9)                                           # the campfire's place, for its glow
SUN, MOON = ('FFE27A', 'FFC23C', 'e'), ('C9D6F2', 'A9B8DC', 'e')


def far(x, y):
    return ((x - 5) ** 2 + (y - 5) ** 2) ** .5


def land():
    v = {}
    for x in range(11):
        for y in range(11):
            if far(x, y) + (noise(x, y, 'edge') - .5) * 1.2 >= 5.6 and (x, y) not in POND:
                continue
            top = 2 if x + y <= 5 else 1 if x + y <= 6 or (x + y == 7 and noise(x, y, 'step') > .5) else 0
            for z in range(-1, top):
                v[x, y, z] = SOIL
            v[x, y, top] = GRASS
            for z in range(2, int((6 - far(x, y)) * 1.05 + noise(x, y, 'deep') * 1.6) + 1):
                v[x, y, -z] = ROCK if noise(x, y, z) > .4 else ROCK2
    for x, y in POND:
        v[x, y, 0] = WATER
    return v


def tree(v, x, y, leaf, trunk, small=False):
    z0 = max(z for z in range(4) if (x, y, z) in v) + 1
    for k in range(trunk):
        v[x, y, z0 + k] = LOG
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            if not (small and a and b):
                v[x + a, y + b, z0 + trunk - 1] = leaf
            if not (a and b):
                v[x + a, y + b, z0 + trunk] = leaf
    if not small:
        v[x, y, z0 + trunk + 1] = leaf


def fall_edge(v, y):
    x = 9
    while (x + 1, y, 0) in v:
        x += 1
    return x


def blocks(stage, night=False, water=0):
    """the island after `stage` thousand steps; water: which of the waterfall's three frames"""
    v = land()
    if stage >= 1:
        tree(v, 2, 6, LEAF, 3)
    if stage >= 2:
        for x, y, c in ((6, 8, 'FF7A6B'), (8, 8, 'FFE27A'), (4, 9, 'F6F2FF'), (7, 9, 'F6F2FF'), (9, 7, 'FF7A6B'),
                        (4, 5, 'FFE27A'), (3, 10, 'FF7A6B')):
            if (x, y, 0) in v and (x, y, 1) not in v:
                v[x, y, 0] = (c, v[x, y, 0][1])
    if stage >= 3:
        for x, y in ((6, 5), (6, 6), (5, 6), (5, 7), (5, 8), (5, 9), (5, 10)):
            if (x, y, 0) in v:
                v[x, y, 0] = SAND
    if stage >= 4:
        for x in (5, 6, 7):
            for y in (2, 3, 4):
                v[x, y, 0] = ROCK
                for z in (1, 2):
                    v[x, y, z] = LOG if (x, y) in ((7, 2), (5, 4), (7, 4)) else PLANK
        v[6, 4, 1] = DOOR
        v[7, 3, 2] = v[6, 4, 2] = LIT_PANE if night else PANE
    if stage >= 5:
        for y in (2, 3, 4):
            for x in (5, 6, 7):
                v[x, y, 3] = ROOF
            v[6, y, 4] = ROOF
    if stage >= 6:
        for x in (2, 3):
            for y in (8, 9):
                if (x, y, 0) in v:
                    v[x, y, 0], v[x, y, 1] = EARTH, CROP
    if stage >= 7:
        for y in FALL_Y:
            x = fall_edge(v, y)
            v[x, y, 0] = WATER
            for z in range(0, -FALL_DEEP, -1):
                v[x + 1, y, z] = FALL[(z + y + water) % 3]
    if stage >= 8:
        tree(v, 9, 2, PINK, 2, True)
    if stage >= 9:
        for x in (2, 3):
            for y in (2, 3):
                for z in range(1, 6):
                    v[x, y, z] = WHITE if z % 2 else SLATE
    if stage >= 10:
        for x in (2, 3):
            for y in (2, 3):
                v[x, y, 6], v[x, y, 7] = LAMP, SLATE
    return v


def fade(z):
    """the rock melts into the black underneath, which also spares the screen"""
    return 1 if z >= 0 else max(.08, 1 + .18 * z)


def picture(stage, night=False, water=0):
    glow = []
    if night:
        glow.append(FIRE + (1, 4.2, 'E07A28'))
        if stage >= 4:
            glow.append((7, 5, 1, 3.0, 'E08030'))
        if stage >= 10:
            glow.append((3, 3, 6, 4.2, 'E09838'))
    if night:
        return render(blocks(stage, night, water), SIZE, ORIGIN, .42, glow, fade, .92, .66, lift=26)
    return render(blocks(stage, night, water), SIZE, ORIGIN, .92, glow, fade, lift=14)


def cube(kind):
    return render({(0, 0, 0): kind}, (12, 13), (0, 0))

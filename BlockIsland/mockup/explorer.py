"""The explorer who lives on the island: a small figure of our own, built from tiny blocks (4 art pixels wide, 2 high).
Wide straw hat, red scarf, violet coat and an orange backpack. Three things to do, three frames each."""
CW, CH = 34, 32                                         # one frame, in art pixels
FOOT = (13, 25)                                         # where block 0, 0, 0 of the figure's middle stands in it
# a material is one colour; its three shades are the three levels of an alpha2bit image over black
MATERIALS = [('hat', '#FFDC82'), ('coat', '#9C86FF'), ('skin', '#D9986A'), ('scarf', '#FF4F45'), ('pack', '#FF9A3C'),
             ('pale', '#E8F4FF')]
POSES = ['walk', 'fish', 'fire']
PLACE = {'walk': (38, 66), 'fish': (58, 64), 'fire': (34, 66)}    # where the frame goes in the island's picture
FRAMES = 3


def body(legs=(0, 0), arm=0, sit=False, blink=False):
    """facing y+ (down to the left): {(x, y, z): material}, x across the shoulders"""
    v = {}
    z = 0 if sit else 2
    if sit:
        for x in (0, 2):
            for y in (1, 2, 3):
                v[x, y, 0] = 'pack' if y == 3 else 'coat'
    else:
        for x, up in ((0, legs[0]), (2, legs[1])):
            v[x, 1 + up, 0] = 'pack'
            v[x, 1 + (up > 0), 1] = 'coat'
    for x in range(3):
        for y in (0, 1):
            for k in range(3):
                v[x, y, z + k] = 'coat'
    for x in range(3):                                  # backpack
        for k in range(1, 3):
            v[x, -1, z + k] = 'pack'
    for x in range(3):                                  # scarf, with one end hanging in front
        for y in (0, 1):
            v[x, y, z + 3] = 'scarf'
    v[2, 2, z + 2] = 'scarf'
    v[2, 2, z + 3] = 'scarf'
    for x in range(3):                                  # head
        for y in range(-1, 2):
            for k in (4, 5):
                v[x, y, z + k] = 'skin'
    for x in range(-1, 4):                              # hat
        for y in range(-2, 3):
            if (x, y) not in ((-1, -2), (3, -2), (-1, 2), (3, 2)):
                v[x, y, z + 6] = 'hat'
    for x in range(3):
        for y in range(-1, 2):
            v[x, y, z + 7] = 'hat'
    if arm == 0:
        v[-1, 1, z + 1] = v[-1, 1, z + 2] = 'coat'
        v[-1, 1, z] = 'skin'
    elif arm == 1:                                      # out to the side
        v[-1, 1, z + 2] = v[-2, 1, z + 2] = 'coat'
        v[-3, 1, z + 2] = 'skin'
    else:                                               # up, waving
        v[-1, 1, z + 2] = v[-2, 1, z + 3] = 'coat'
        v[-3, 1, z + 4] = 'skin'
    eyes = [] if blink else [(0, 1, z + 4), (2, 1, z + 4)]
    return v, eyes


def turn(v):
    """face the other way, down to the right"""
    return {(y, x, z): m for (x, y, z), m in v.items()}


def paint(v, eyes, side, lift=0):
    """{(px, py): (material, level 1-3)} and the set of black pixels"""
    out = {}
    ox, oy = FOOT
    for x, y, z in sorted(v, key=lambda p: (p[0] + p[1], p[2], p[0])):
        m = v[x, y, z]
        sx, sy = ox + (x - y) * 2, oy + (x + y) - z * 2 - lift
        for i in range(4):
            out[sx + i, sy] = (m, 3)
            for j in (1, 2):
                if (x, y + 1, z) not in v and i < 2:
                    out[sx + i, sy + j] = (m, 3 if m == 'skin' else 2)
                if (x + 1, y, z) not in v and i > 1:
                    out[sx + i, sy + j] = (m, 2 if m == 'skin' else 1)
    for x, y, z in eyes:
        sx, sy = ox + (x - y) * 2, oy + (x + y) - z * 2 - lift
        i = 1 if side == 'l' else 2
        out[sx + i, sy + 1] = out[sx + i, sy + 2] = (None, 0)
    return out


FLAMES = [['...y....', '..yo..o.', '..yyo.o.', '.oyyyoo.', '.oyyyyo.', '..oyyo..'],
          ['.....y..', '.o..yy..', '.oo.yo..', '.oyyyoo.', '.oyyyyo.', '..oyyo..'],
          ['..o.....', '..oy..y.', '.ooyy.o.', '.oyyyyo.', '.oyyyyo.', '..oyyo..']]


def frame(pose, f):
    """one frame as {(x, y): (material or None for black, level)}"""
    if pose == 'walk':                                  # two steps on the spot, then a wave
        v, e = body(((0, 0), (1, -1), (0, 0))[f], (0, 0, 2)[f])
        return paint(v, e, 'l', 0)
    if pose == 'fish':
        v, e = body(arm=0)
        v, e = turn(v), [(y, x, z) for x, y, z in e]
        p = paint(v, e, 'r')
        tip = ((31, 8), (31, 9), (31, 10))[f]           # the rod dips when something bites
        hx, hy = 19, 21
        for i in range(hx, tip[0] + 1):
            y = hy + round((tip[1] - hy) * (i - hx) / (tip[0] - hx))
            p[i, y] = ('hat', 3)
        for y in range(tip[1] + 1, 24):
            if y % 2 == 0:
                p[tip[0], y] = ('pale', 2)
        fy = (23, 23, 24)[f]
        p[tip[0], fy] = p[tip[0] - 1, fy] = ('scarf', 3)
        if f:
            for i in (-3, 2):
                p[tip[0] + i, 24] = ('pale', 3 if f == 2 else 1)
        return p
    v, e = body(arm=0, sit=True, blink=f == 2)
    v, e = turn(v), [(y, x, z) for x, y, z in e]
    p = paint(v, e, 'r', 2)
    for j, r in enumerate(FLAMES[f]):
        for i, ch in enumerate(r):
            if ch != '.':
                p[25 + i, 22 + j] = ('hat' if ch == 'y' else 'pack', 3)
    for i in range(24, 34):                             # two logs under the flames
        p[i, 28] = ('skin', 2)
        p[i, 29] = ('skin', 1)
    return p

"""The six places on the road, each by day, at dusk and by night, and the car: all in 4 px squares."""
import numpy as np

W, H = 116, 21                                   # a view in squares: from above the horizon down to it
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 + 1 / 32
Y, X = np.mgrid[0:H, 0:W]
DITHER = np.tile(BAYER, (H // 4 + 1, W // 4))[:H, :W]
SKY = {'day': [(120, 210, 255), (52, 150, 245), (40, 84, 190), (1, 1, 1)],
       'dusk': [(255, 176, 60), (255, 92, 84), (170, 48, 150), (1, 1, 1)],
       'night': [(48, 52, 140), (1, 1, 1), (1, 1, 1), (1, 1, 1)]}


class View:
    def __init__(self, light, reach=1.0):
        self.light, self.a = light, np.ones((H, W, 3), 'uint8')
        c = np.array(SKY[light])
        t = (H - 1 - Y) / (H * reach) * 3.7
        i = np.clip(np.floor(t + DITHER - .5), 0, 3).astype(int)
        self.a[:] = c[i]

    def pick(self, day, dusk, night):
        return {'day': day, 'dusk': dusk, 'night': night}[self.light]

    def fill(self, mask, colour):
        self.a[mask] = colour

    def box(self, x, y, w, h, colour):
        self.a[max(0, y):max(0, y + h), max(0, x):max(0, x + w)] = colour

    def rows(self, x, y, art, colours):
        for j, r in enumerate(art):
            for i, c in enumerate(r):
                if c in colours and 0 <= y + j < H and 0 <= x + i < W:
                    self.a[y + j, x + i] = colours[c]

    def sun(self, x, y=None):
        if self.light == 'day':
            self.disc(x, 6 if y is None else y, 4.6, (255, 226, 70))
        elif self.light == 'dusk':
            m = np.hypot(X - x, Y - 20) < 14.6
            band = np.where(Y < 10, 0, np.where(Y < 14, 1, 2))
            for k, c in enumerate(((255, 236, 110), (255, 196, 60), (255, 130, 60))):
                self.fill(m & (band == k), c)
            self.fill(m & ((Y == 12) | (Y == 15) | (Y == 17) | (Y == 19)), (170, 48, 150))
        else:
            self.disc(x, 6 if y is None else y, 4.6, (226, 230, 246))
            q = 6 if y is None else y
            self.box(x - 2, q - 2, 2, 2, (160, 168, 200))
            self.box(x + 1, q + 1, 2, 1, (160, 168, 200))
            self.box(x - 1, q + 2, 1, 1, (160, 168, 200))

    def disc(self, x, y, r, colour):
        self.fill(np.hypot(X - x, Y - y) < r, colour)

    def cloud(self, x, y, w):
        c, d = self.pick(((250, 252, 255), (178, 214, 246)), ((255, 178, 150), (214, 84, 124)), (None, None))
        if c is None:
            return
        self.box(x, y, w, 2, c)
        self.box(x + 2, y - 1, w - 5, 1, c)
        self.box(x + 4, y - 2, w // 3, 1, c)
        self.box(x + 1, y + 2, w - 3, 1, d)

    def stars(self, seed, n=26, low=12):
        if self.light != 'night':
            return
        r = np.random.RandomState(seed)
        for i, (x, y) in enumerate(zip(r.permutation(W)[:n], r.rand(n) * low)):
            self.a[int(y), x] = [(250, 250, 255), (150, 160, 220), (255, 226, 150)][i % 3]

    def hills(self, f, colour, edge=None):
        top = np.array([H - f(x) for x in range(W)])
        self.fill(Y >= np.round(top)[None, :], colour)
        if edge is not None:
            self.fill(Y == np.round(top)[None, :], edge)


def city(light):
    v = View(light)
    v.stars(1)
    v.sun(58, 8 if light != 'dusk' else None)
    v.cloud(70, 5, 14)
    r = np.random.RandomState(8)
    back = v.pick((62, 116, 190), (128, 40, 118), (54, 54, 118))
    front, side = v.pick(((44, 70, 128), (72, 104, 168)), ((70, 26, 92), (112, 40, 120)), ((44, 42, 84), (66, 62, 118)))
    lit, off = v.pick(((176, 226, 255), (106, 150, 210)), ((255, 214, 90), (128, 40, 118)), ((255, 220, 96), (66, 62, 118)))
    x = 0
    while x < W:
        w = r.randint(4, 8)
        v.box(x, H - r.randint(7, 13), w, 20, back)
        x += w
    x = -2
    while x < W:
        w = r.randint(3, 6) * 2 + 1
        mid = abs(x + w / 2 - W / 2)
        h = r.randint(8, 13) + (5 if 14 < mid < 34 else 0) - (4 if mid < 12 else 0)
        v.box(x, H - h, w, h, front)
        v.box(x, H - h, 1, h, side)
        if h > 14:
            v.box(x + w // 2, H - h - 2, 1, 2, side)
        for yy in range(H - h + 2, H - 1, 2):
            for xx in range(x + 2, x + w - 1, 2):
                v.box(xx, yy, 1, 1, lit if r.rand() < .62 else off)
        x += w + r.randint(0, 3)
    return v


def farm(light):
    v = View(light)
    v.stars(2)
    v.sun(84)
    v.cloud(16, 6, 16)
    v.cloud(48, 3, 12)
    far = v.pick((60, 160, 120), (130, 52, 110), (40, 70, 96))
    mid = v.pick((64, 184, 72), (110, 60, 90), (36, 92, 80))
    near, tip = v.pick(((44, 150, 58), (120, 220, 90)), ((74, 74, 70), (255, 150, 80)), ((30, 82, 58), (64, 140, 96)))
    v.hills(lambda x: 7 + 3 * np.sin(x / 9 + 1) + 1.5 * np.sin(x / 4.3), far)
    v.hills(lambda x: 4.6 + 2.2 * np.sin(x / 13 + 3.4), mid, tip)
    red, roof, white = v.pick(((226, 60, 48), (120, 36, 36), (255, 250, 236)), ((190, 44, 64), (92, 26, 66), (255, 206, 160)), ((150, 44, 60), (74, 34, 58), (255, 220, 96)))
    # a barn and its silo
    v.box(20, 11, 13, 8, red)
    for i in range(4):
        v.box(20 + i - 1, 10 - i, 15 - 2 * i, 1, roof)
    v.box(25, 14, 3, 5, white)
    v.box(35, 8, 4, 11, v.pick((190, 200, 214), (214, 130, 130), (96, 104, 140)))
    v.box(35, 7, 4, 1, roof)
    # a windmill
    v.box(96, 9, 3, 11, white if light != 'night' else (150, 150, 190))
    s = v.pick((120, 80, 60), (92, 26, 66), (96, 104, 140))
    for i in range(1, 7):
        for dx, dy in ((i, -i), (-i, i), (i, i), (-i, -i)):
            v.box(97 + dx, 9 + dy, 1, 1, s)
    v.box(97, 9, 1, 1, (255, 220, 96))
    for x in (6, 12, 46, 70, 78, 108):
        for i, w in enumerate((1, 3, 5, 5, 3)):
            v.box(x - w // 2, 14 + i, w, 1, near)
        v.box(x - 1, 15, 1, 2, tip)
        v.box(x, 19, 1, 2, roof)
    v.box(0, 20, W, 1, near)
    return v


def desert(light):
    v = View(light)
    v.stars(3, 34)
    v.sun(58)
    v.cloud(36, 4, 12)
    far = v.pick((236, 150, 96), (178, 52, 104), (74, 52, 110))
    a, b, c = v.pick(((214, 92, 48), (244, 138, 72), (158, 58, 40)), ((132, 34, 88), (226, 72, 80), (92, 24, 76)), ((62, 44, 96), (98, 72, 140), (46, 34, 76)))
    for x, w, h in ((10, 14, 7), (64, 20, 6), (100, 14, 8)):
        v.box(x, H - h, w, h, far)
    for x, w, h in ((-4, 24, 14), (24, 9, 16), (84, 11, 17), (99, 22, 12)):
        for j in range(h):
            grow = max(0, j - h + 6) if j > h - 6 else 0
            col = (b, a, a, c, a)[j % 5]
            v.box(x - grow, H - h + j, w + 2 * grow, 1, col)
        v.box(x + w - 2, H - h + 1, 2, h - 1, c)
    g, l = v.pick(((40, 150, 84), (104, 210, 110)), ((60, 40, 84), (255, 140, 80)), ((40, 96, 90), (80, 150, 130)))
    art = ['..gl...', '..gl.gl', 'gl.l.gl', 'glglggl', 'gggl.g.', '..gggg.', '..gl...', '..gl...', '..gl...', '..gl...']
    for x, y in ((40, 11), (70, 11), (48, 14)):
        v.rows(x, y, art, {'g': g, 'l': l})
    v.box(0, 20, W, 1, c)
    return v


def coast(light):
    v = View(light)
    v.stars(4, 24, 9)
    v.sun(58)
    v.cloud(20, 5, 14)
    v.cloud(80, 7, 16)
    sea, wave = v.pick(((24, 118, 214), (130, 220, 255)), ((120, 40, 130), (255, 150, 90)), ((36, 48, 130), (150, 166, 236)))
    v.box(0, 14, W, 7, sea)
    r = np.random.RandomState(5)
    for _ in range(46):
        v.box(r.randint(0, W), r.randint(15, 20), r.randint(2, 5), 1, wave if r.rand() < .55 else sea)
    glint = v.pick((255, 240, 150), (255, 214, 96), (226, 230, 246))
    for j, w in ((14, 13), (15, 9), (16, 11), (17, 6), (18, 8), (19, 4)):
        v.box(58 - w // 2 + (j % 3) - 1, j, w, 1, glint)
    # a boat, and a lighthouse
    sail, hull = v.pick(((255, 250, 240), (226, 60, 48)), ((255, 190, 160), (74, 28, 80)), ((170, 176, 220), (150, 44, 70)))
    for i in range(6):
        v.box(80, 8 + i, 1 + i, 1, sail)
        v.box(78 - i // 2, 8 + i, i // 2 + 1, 1, sail)
    v.box(75, 14, 12, 1, hull)
    v.box(76, 15, 10, 1, hull)
    t1, t2 = v.pick(((255, 250, 240), (226, 60, 48)), ((255, 190, 160), (170, 40, 90)), ((170, 176, 220), (150, 44, 70)))
    for j in range(14):
        v.box(30 - (j > 8), 6 + j, 5 + 2 * (j > 8), 1, t1 if j // 3 % 2 else t2)
    v.box(30, 3, 5, 3, (255, 226, 70))
    v.box(29, 2, 7, 1, t2)
    if light == 'night':
        for i in range(1, 19):
            v.box(35 + i, 4 - i // 10, 1, 1 + i // 6, (150, 140, 90))
            if i < 22:
                v.box(29 - i, 4 - i // 10, 1, 1 + i // 6, (150, 140, 90))
    v.box(22, 18, 22, 3, v.pick((120, 104, 96), (74, 28, 80), (60, 56, 96)))
    trunk, leaf, hi = v.pick(((150, 96, 54), (36, 160, 78), (120, 220, 90)), ((74, 26, 74), (74, 26, 74), (190, 60, 90)), ((60, 56, 96), (36, 96, 84), (80, 160, 120)))
    for x, y in ((9, 6), (103, 5), (112, 9)):
        for j in range(y, 21):
            v.box(x + (1 if j > y + 6 else 0), j, 2, 1, trunk)
        for i in range(1, 8):
            d = (0, -1, -2, -2, -1, 0, 1, 3)[i]
            v.box(x + i, y + d, 1, 2, leaf)
            v.box(x + 1 - i, y + d, 1, 2, leaf)
            if i < 6:
                v.box(x + i, y + d, 1, 1, hi)
            v.box(x + i // 2 + 1, y + i // 2, 1, 2, leaf)
            v.box(x - i // 2, y + i // 2, 1, 2, leaf)
    v.box(0, 20, W, 1, v.pick((255, 240, 150), (190, 60, 90), (130, 130, 190)))
    return v


def mountains(light):
    v = View(light)
    v.stars(6)
    v.sun(26 if light != 'dusk' else 44)
    v.cloud(84, 4, 14)
    if light == 'night':                                      # northern lights
        for x in range(46, W):
            t = 5 + 2.2 * np.sin(x / 7) + 1.2 * np.sin(x / 3.1)
            for j in range(6):
                if DITHER[int(t + j) % H, x] < (1 - j / 6):
                    v.box(x, int(t + j), 1, 1, ((90, 255, 170), (60, 200, 170), (70, 110, 190))[j // 2])
    rock, dark, snow, shade = v.pick(((96, 120, 170), (66, 86, 138), (255, 255, 255), (184, 210, 244)), ((120, 48, 124), (84, 32, 104), (255, 190, 170), (226, 100, 130)),
                                     ((62, 70, 130), (44, 48, 98), (214, 224, 255), (120, 134, 206)))
    for px, h, s in ((12, 13, 1.25), (98, 15, 1.2), (40, 11, 1.4), (70, 18, 1.05), (116, 11, 1.2)):
        for j in range(h):
            w = int((j + 1) * s)
            y = H - h + j
            for x in range(px - w, px + w + 1):
                zig = (x * 7 % 5) // 2
                left = x < px - (j % 3) + 1
                if j < h * .42 + zig:
                    c = snow if left else shade
                else:
                    c = rock if left else dark
                v.box(x, y, 1, 1, c)
    tree, tip = v.pick(((24, 108, 84), (240, 250, 255)), ((62, 28, 84), (255, 150, 140)), ((36, 74, 92), (170, 190, 246)))
    for x in range(2, W, 7):
        x += (x * 5) % 4
        h = 6 + (x * 3) % 4
        for j in range(h):
            w = (j % 3) + j // 3
            v.box(x - w, H - h + j, 2 * w + 1, 1, tree)
            if j % 3 == 2 and w:
                v.box(x - w, H - h + j, 2, 1, tip)
        v.box(x, H - h, 1, 1, tip)
    v.box(0, 20, W, 1, v.pick((226, 240, 255), (226, 100, 130), (120, 134, 206)))
    return v


def moon(light):
    v = View('night')
    v.a[:] = 1
    v.light = light
    r = np.random.RandomState(12)
    for i, (sx, sy) in enumerate(zip(r.permutation(W)[:58], r.rand(58) * 15)):
        v.a[int(sy), sx] = [(250, 250, 255), (150, 160, 220), (255, 226, 150)][i % 3]
    # the earth, lit from the side that the hour gives
    ex, ey = 82, 9
    q = np.hypot(X - ex, Y - ey) < 8.6
    v.fill(q, (38, 120, 236))
    land = (np.hypot((X - ex + 3) / 1.3, Y - ey + 3) < 3) | (np.hypot(X - ex + 1, (Y - ey - 4) / 1.4) < 2.4) | (np.hypot(X - ex - 6, Y - ey - 1) < 2.6)
    v.fill(q & land, (70, 200, 100))
    v.fill(q & (((Y - ey) == -7) | ((Y == ey + 1) & (X > ex - 7) & (X < ex)) | ((Y == ey - 4) & (X > ex + 1) & (X < ex + 6))), (240, 250, 255))
    dx = {'day': 0, 'dusk': 5, 'night': -6}[light]
    if dx:
        dark = q & (np.hypot(X - ex + dx, Y - ey + 2) > 8.8)
        v.a[dark] = (v.a[dark] * .34).astype('uint8')
    a, b, c = (176, 178, 196), (118, 120, 146), (226, 228, 240)
    v.hills(lambda x: 4 + 1.8 * np.sin(x / 11) + 1.2 * np.sin(x / 5 + 2), b, a)
    v.hills(lambda x: 1.6 + 1.2 * np.sin(x / 17 + 2), a, c)
    # a rocket on its legs, with a flag
    v.rows(24, 5, ['...r...', '..rrr..', '..www..', '.wwwdd.', '.wbbwd.', '.wbbwd.', '.wwwwd.', '.wwwwd.', '.rwwdr.', 'rrwwdrr', 'r.wwd.r', 'r.ooo.r', 'g.....g'],
           {'r': (232, 56, 60), 'w': (246, 248, 255), 'd': (178, 184, 212), 'b': (60, 160, 250), 'o': (255, 176, 60), 'g': (118, 120, 146)})
    v.rows(42, 9, ['paaaa', 'paoaa', 'paaaa', 'p....', 'p....', 'p....', 'p....', 'p....', 'p....'], {'p': (246, 248, 255), 'a': (255, 120, 40), 'o': (255, 226, 70)})
    for x, y in ((8, 19), (58, 18), (100, 19)):
        v.box(x, y, 6, 1, b)
        v.box(x + 1, y + 1, 4, 1, (90, 92, 116))
    return v


PLACES = [city, farm, desert, coast, mountains, moon]
GROUND = [('#5A6284', '#4A4E78'), ('#2F9E3E', '#1F6E54'), ('#D9702E', '#6E4078'), ('#D9A84E', '#66608E'), ('#8FB2E8', '#5F70BC'), ('#8C8FA8', '#8C8FA8')]


def picture(k):
    """a place by day, at dusk and by night, one above the other, in pixels"""
    a = np.vstack([PLACES[k](l).a for l in ('day', 'dusk', 'night')])
    a = np.maximum(a, 1)
    # The converter stores a row that comes back further down only once, in a way that no face known to work has. So such a row
    # gets another colour in a square at the rim, the nearest one that makes it different.
    colours = np.unique(a.reshape(-1, 3), axis=0).astype(int)
    seen, last = set(), None
    for row in a:
        if row.tobytes() == last:
            continue
        for x in (0, W - 1, 1, W - 2):
            keep = row[x].copy()
            for c in sorted(colours, key=lambda c: abs(c - keep.astype(int)).sum()):
                if row.tobytes() in seen:
                    row[x] = c
            if row.tobytes() not in seen:
                break
            row[x] = keep
        last = row.tobytes()
        assert last not in seen
        seen.add(last)
    return np.kron(a, np.ones((4, 4, 1), 'uint8'))


# ---------- the car from behind, with a driver, and a dog that looks back at you ----------
CW, CH = 44, 34
COLOURS = {'red': '#EE2F3C', 'dark': '#9C1830', 'pink': '#FF8A80', 'grey': '#A8B0C4', 'tyre': '#50546A', 'lamp': '#FFC24A', 'plate': '#FFF6DC', 'fur': '#F0A848',
           'ear': '#9A5426', 'hair': '#8A5236', 'scarf': '#28D0C0', 'cap': '#3C78E8', 'black': '#010101'}
WHOLE = ('grey', 'dark', 'red', 'pink', 'plate', 'black')      # colours that keep to one window


def car(pose=0):
    """a grid of colour names; ears, tongue and scarf have two poses"""
    a = np.full((CH, CW), '', dtype=object)
    def bar(y, half, c, h=1):
        a[y:y + h, CW // 2 - half:CW // 2 + half] = c
    def box(x, y, w, h, c):
        a[y:y + h, x:x + w] = c
    def rows(x, y, art, key):
        for j, r in enumerate(art):
            for i, c in enumerate(r):
                if c in key:
                    a[y + j, x + i] = key[c]
    # windscreen frame, seats
    bar(7, 13, 'grey')
    for y in range(8, 16):
        bar(y, 13 + (y - 6) // 3, 'grey')
        bar(y, 12 + (y - 6) // 3, 'black')
    for x in (9, 25):
        rows(x, 12, ['.dddddddd.', 'dddddddddd', 'dddddddddd', 'dddddddddd'], {'d': 'dark'})
    # the driver, in a cap
    rows(26, 2, ['..cccc..', '.cccccc.', 'cccccccc', 'cccccccc', 'hhhhhhhh', 'hhhhhhhh', '.hhhhhh.', '..hhhh..', '.ssssss.', 'ssssssss', 'ssssssss'],
         {'h': 'hair', 's': 'scarf', 'c': 'cap'})
    rows(34, 9, [['..ss..ss', 'ssssssss', 'ss..ss..'], ['ss..ss..', 'ssssssss', '..ss..ss']][pose], {'s': 'scarf'})
    # the dog
    rows(8, 1, ['...ffffff...', '..ffffffff..', '..ffffffff..', '..fkffffkf..', '..fkffffkf..', '..ffwwwwff..', '..fwwkkwwf..', '..fwwwwwwf..', '...wwppww...',
                ['....wppw....', '....wwww....'][pose], '...ffffff...', '..ffffffff..', '..ffffffff..', '..ffffffff..'], {'f': 'fur', 'k': 'black', 'w': 'plate', 'p': 'pink'})
    rows(6, 2, [['...e', '..ee', '.eee', '.eee', 'eee.', 'eee.', 'ee..'], ['e...', 'eeee', 'eeee', '.eee', '....', '....', '....']][pose], {'e': 'ear'})
    rows(18, 2, [['e...', 'ee..', 'eee.', 'eee.', '.eee', '.eee', '..ee'], ['...e', 'eeee', 'eeee', 'eee.', '....', '....', '....']][pose], {'e': 'ear'})
    # the body
    bar(15, 16, 'pink')
    bar(16, 18, 'red')
    bar(17, 19, 'red')
    bar(18, 20, 'red', 8)
    bar(18, 20, 'pink')
    bar(25, 20, 'dark', 2)
    for x in (3, CW - 9):
        box(x, 20, 6, 4, 'lamp')
        box(x + 1, 21, 4, 2, 'pink')
    bar(19, 13, 'dark', 7)
    bar(19, 12, 'plate', 7)
    bar(27, 21, 'grey')
    bar(28, 21, 'tyre')
    for x in (4, CW - 11):
        box(x, 29, 7, 4, 'tyre')
        box(x + 1, 30, 5, 3, 'black')
        box(x + 2, 30, 3, 3, 'tyre')
    return a


LETTERS = {
    '0': '01110 10001 10011 10101 11001 10001 01110', '1': '00100 01100 00100 00100 00100 00100 01110', '2': '01110 10001 00001 00110 01000 10000 11111',
    '3': '11110 00001 00001 01110 00001 00001 11110', '4': '00010 00110 01010 10010 11111 00010 00010', '5': '11111 10000 11110 00001 00001 10001 01110',
    '6': '00110 01000 10000 11110 10001 10001 01110', '7': '11111 00001 00010 00100 01000 01000 01000', '8': '01110 10001 10001 01110 10001 10001 01110',
    '9': '01110 10001 10001 01111 00001 00010 01100', 'A': '01110 10001 10001 11111 10001 10001 10001', 'D': '11110 10001 10001 10001 10001 10001 11110',
    'E': '11111 10000 10000 11110 10000 10000 11111', 'F': '11111 10000 10000 11110 10000 10000 10000', 'H': '10001 10001 10001 11111 10001 10001 10001',
    'I': '01110 00100 00100 00100 00100 00100 01110', 'M': '10001 11011 10101 10101 10001 10001 10001', 'N': '10001 11001 10101 10011 10001 10001 10001',
    'O': '01110 10001 10001 10001 10001 10001 01110', 'R': '11110 10001 10001 11110 10100 10010 10001', 'S': '01111 10000 10000 01110 00001 00001 11110',
    'T': '11111 00100 00100 00100 00100 00100 00100', 'U': '10001 10001 10001 10001 10001 10001 01110', 'W': '10001 10001 10001 10101 10101 11011 10001'}
SMALL = ['111 101 101 101 111', '010 110 010 010 111', '111 001 111 100 111', '111 001 111 001 111', '101 101 111 001 001', '111 100 111 001 111', '111 100 111 101 111',
         '111 001 010 010 010', '111 101 111 101 111', '111 101 111 001 111']
bits = lambda s: np.array([[int(c) for c in r] for r in s.split()])
# the time: 11 x 16 squares, strokes three wide
BIG = [
    '..#######.. .#########. ########### ####...#### ###.....### ###.....### ###.....### ###.....### ###.....### ###.....### ###.....### ###.....### ####...#### ########### .#########. ..#######..',
    '....###.... ...####.... ..#####.... .######.... .######.... ....###.... ....###.... ....###.... ....###.... ....###.... ....###.... ....###.... ....###.... .#########. .#########. .#########.',
    '..#######.. .#########. ########### ####...#### ###.....### ........### .......#### ......####. .....####.. ....####... ...####.... ..####..... .####...... ########### ########### ###########',
    '..#######.. .#########. ########### ###.....### ........### ........### ....######. ....#####.. ....######. ........### ........### ###.....### ####...#### ########### .#########. ..#######..',
    '......####. .....#####. ....######. ....######. ...###.###. ..###..###. ..###..###. .###...###. ###....###. ########### ########### ########### .......###. .......###. .......###. .......###.',
    '########### ########### ########### ###........ ###........ ########... ##########. ##########. ###....#### ........### ........### ###.....### ####...#### ########### .#########. ..#######..',
    '...#####... ..######... .#####..... ####....... ###........ ########... ##########. ########### ####...#### ###.....### ###.....### ###.....### ####...#### ########### .#########. ..#######..',
    '########### ########### ########### ........### .......#### .......###. ......####. ......###.. .....####.. .....###... ....####... ....###.... ....###.... ...####.... ...###..... ...###.....',
    '..#######.. .#########. ####...#### ###.....### ###.....### ####...#### .#########. ..#######.. .#########. ####...#### ###.....### ###.....### ####...#### ########### .#########. ..#######..',
    None]
BIG = [None if b is None else np.array([[c == '#' for c in r] for r in b.split()]) * 1 for b in BIG]
BIG[9] = BIG[6][::-1, ::-1]
assert all(b.shape == (16, 11) for b in BIG)

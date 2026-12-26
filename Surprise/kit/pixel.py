"""Pixel art for the faces: everything in squares of 4 px, sprites written as letters, one letter to a colour."""
import numpy as np

from kit import Img, Paint, Sheet, Strip, Win

PX = 4
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 + 1 / 32
big = lambda a: np.kron(np.asarray(a, float), np.ones((PX, PX)))
bits = lambda t: np.array([[c == '#' for c in r] for r in t.split()]) * 1.0
rgb = lambda c: tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
AWAY = 600                                       # px to the left: a sprite there is hidden

# the time: 11 x 16 squares, strokes three wide
DIGITS = [bits(d) for d in (
    '..#######.. .#########. ########### ####...#### ###.....### ###.....### ###.....### ###.....### ###.....### ###.....### ###.....### ###.....### ####...#### ########### .#########. ..#######..',
    '....###.... ...####.... ..#####.... .######.... .######.... ....###.... ....###.... ....###.... ....###.... ....###.... ....###.... ....###.... ....###.... .#########. .#########. .#########.',
    '..#######.. .#########. ########### ####...#### ###.....### ........### .......#### ......####. .....####.. ....####... ...####.... ..####..... .####...... ########### ########### ###########',
    '..#######.. .#########. ########### ###.....### ........### ........### ....######. ....#####.. ....######. ........### ........### ###.....### ####...#### ########### .#########. ..#######..',
    '......####. .....#####. ....######. ....######. ...###.###. ..###..###. ..###..###. .###...###. ###....###. ########### ########### ########### .......###. .......###. .......###. .......###.',
    '########### ########### ########### ###........ ###........ ########... ##########. ##########. ###....#### ........### ........### ###.....### ####...#### ########### .#########. ..#######..',
    '...#####... ..######... .#####..... ####....... ###........ ########... ##########. ########### ####...#### ###.....### ###.....### ###.....### ####...#### ########### .#########. ..#######..',
    '########### ########### ########### ........### .......#### .......###. ......####. ......###.. .....####.. .....###... ....####... ....###.... ....###.... ...####.... ...###..... ...###.....',
    '..#######.. .#########. ####...#### ###.....### ###.....### ####...#### .#########. ..#######.. .#########. ####...#### ###.....### ###.....### ####...#### ########### .#########. ..#######..')]
DIGITS.append(DIGITS[6][::-1, ::-1])
COLON = np.zeros((16, 11))
COLON[4:7, :3] = COLON[10:13, :3] = 1

LETTERS = {
    '0': '#### #..# #..# #..# ####', '1': '.#.. ##.. .#.. .#.. ###.', '2': '#### ...# #### #... ####', '3': '#### ...# .### ...# ####',
    '4': '#..# #..# #### ...# ...#', '5': '#### #... #### ...# ####', '6': '#### #... #### #..# ####', '7': '#### ...# ..#. .#.. .#..',
    '8': '#### #..# #### #..# ####', '9': '#### #..# #### ...# ####', ',': '.... .... .... .... .##. ..#.', 'A': '.##. #..# #### #..# #..#',
    'B': '###. #..# ###. #..# ###.', 'C': '.### #... #... #... .###', 'D': '###. #..# #..# #..# ###.', 'E': '#### #... ###. #... ####',
    'F': '#### #... ###. #... #...', 'G': '.### #... #.## #..# .###', 'H': '#..# #..# #### #..# #..#', 'I': '###. .#.. .#.. .#.. ###.',
    'K': '#..# #.#. ##.. #.#. #..#', 'L': '#... #... #... #... ####', 'M': '#..# #### #### #..# #..#', 'N': '#..# ##.# #.## #..# #..#',
    'O': '.##. #..# #..# #..# .##.', 'P': '###. #..# ###. #... #...', 'R': '###. #..# ###. #.#. #..#', 'S': '.### #... .##. ...# ###.',
    'T': '###. .#.. .#.. .#.. .#..', 'U': '#..# #..# #..# #..# .##.', 'V': '#..# #..# #..# .##. .##.', 'W': '#..# #..# #### #### #..#',
    'X': '#..# .##. .##. .##. #..#', 'Y': '#.#. #.#. .#.. .#.. .#..', 'Z': '#### ..#. .#.. #... ####'}


class Text(Strip):
    """4 x 5 lettering; line() is a row of windows that txt() in the script fills and centres on mid + 2"""

    def __init__(self, face, name, chars):
        self.chars = chars
        super().__init__(face, name, [big(np.pad(bits(LETTERS[c]), ((0, 6 - len(LETTERS[c].split())), (0, 1)))) for c in chars])

    def line(self, pre, n, mid, y, colour):
        return Win(mid - n * self.w // 2, y, n * self.w, self.h,
                   [Win(i * self.w, 0, self.w, self.h, self.img(0, '%s%d' % (pre, i), colour, True)) for i in range(n)], id=pre + 'box')


def line(b):
    """a line of 2 px round a digit, for always-on"""
    a = np.pad(big(b), 2)
    keep = a.copy()
    for dx in (-2, 0, 2):
        for dy in (-2, 0, 2):
            keep = np.minimum(keep, np.roll(np.roll(a, dx, 1), dy, 0))
    return (a - keep)[2:-2, 2:-2]


def grid(rows, mirror=False, patches=()):
    """letters as an array; mirror: the rows are the left half; patches: (x, y, rows) drawn over it"""
    rows = rows.split() if isinstance(rows, str) else rows
    w = max(map(len, rows))
    a = np.array([list(r.rjust(w, '.') if mirror else r.ljust(w, '.')) for r in rows])
    if mirror:
        a = np.hstack([a, a[:, ::-1]])
    for x, y, p in patches:
        for j, r in enumerate(p.split()):
            for i, c in enumerate(r):
                if c != '.':
                    a[y + j, x + i] = '.' if c == '_' else c
    return a


class Sprites:
    """sprites in one alpha2bit image, a window for each colour, laid over each other in a box that the script moves"""

    def __init__(self, face, name, colours, width=480):
        self.sheet, self.colours, self.of = Sheet(face, name, width), colours, {}

    def add(self, key, a):
        self.of[key] = (a.shape, [])
        for c in dict.fromkeys(a.ravel()):
            if c == '.':
                continue
            ys, xs = np.where(a == c)
            x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
            k = self.sheet.add(key + c, big(a[y0:y1, x0:x1] == c))
            self.of[key][1].append((k, c, x0, y0, x1 - x0, y1 - y0))

    def win(self, key, x, y, id='', hidden=False):
        """x, y in px"""
        (h, w), parts = self.of[key]
        return Win(x - (AWAY if hidden else 0), y, w * PX, h * PX,
                   [Win(a * PX, b * PX, c * PX, d * PX, self.sheet.img(k, '', self.colours[n])) for k, n, a, b, c, d in parts], id=id)


def paint(face, name, a):
    """A picture in full colour, given in squares. The converter stores a row that comes back further down only once, in a way
    that no face known to work has. So such a row gets another colour in a square at its end, the nearest one that makes it
    different."""
    a = np.maximum(a, 1).astype('uint8')
    w = a.shape[1]
    # fewer than 13 colours haven't run on the watch either: the rest go into the top corner, outside the round screen
    for k in range(13 - len(np.unique(a.reshape(-1, 3), axis=0))):
        a[0, k + 2] = (70, 60 + 14 * k, 90)
    colours = np.unique(a.reshape(-1, 3), axis=0).astype(int)
    seen, last = set(), None
    for row in a:
        if row.tobytes() == last:
            continue
        for x in (0, w - 1, 1, w - 2):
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
    return Paint(face, name, np.kron(a, np.ones((PX, PX, 1), 'uint8')))

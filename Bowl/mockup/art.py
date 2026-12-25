"""The art of the Bowl face: the pile, its colours, the time digits and the lettering."""

# Every image's file name starts with this. The watch can show another face's image that has the same name, so use one
# that no other face has, and a new number for every version that changes an image.
TAG = 'bwl2o'

C, COLS, ROWS = 22, 20, 9                   # one square, px; the pile's grid
PX, PY = 13, 258                            # its top left corner on the screen
PIECES, EACH = 40, 250                      # a piece for each 250 steps

# The full pile, seen from the front: each letter is one piece of 2, 3 or 5 squares, landing in the order A-Z, a-n. In
# this order every piece can drop straight down and lies flat on what is under it (check-face.py makes sure).
PILE = '''
lllhhbgggdnnafjkeemm
.WXhhbbggddaafjkeec.
.WXXhbbVYYYZZfiieNc.
..QQQLVVVSTTTUUJNN..
..QPQLFVSSHRRUJJNN..
...PMLFFOOHIIJJGG...
....MFFAKKCEIDDG....
......AABBCEED......
.........BC.........'''.split()
ORDER = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmn'
CELLS = [sorted((x, y) for y, r in enumerate(PILE) for x, v in enumerate(r) if v == c) for c in ORDER]
REGION = {q for p in CELLS for q in p}
BASE = [max(y for x, y in REGION if x == a) for a in range(COLS)]   # lowest row of each column

# the dark pieces show a third of these: less than about 40 of 255 is black on the watch
COLOURS = ['#FF8060', '#54E2B4', '#FFB656', '#8C9CFF', '#F86E9A']


def colours():
    """a colour for each piece, unlike those it touches"""
    own, out = {}, []
    for i, p in enumerate(CELLS):
        near = [own.get(q) for x, y in p for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))]
        c = min(range(5), key=lambda k: (near.count(k), (k - i) % 5))
        for q in p:
            own[q] = c
        out.append(c)
    return out


def shape(i):
    """a piece's squares from its own top left corner, that corner, and its size in squares"""
    x0, y0 = min(x for x, y in CELLS[i]), min(y for x, y in CELLS[i])
    s = tuple(sorted((x - x0, y - y0) for x, y in CELLS[i]))
    return s, x0, y0, max(x for x, y in s) + 1, max(y for x, y in s) + 1


SHAPES = sorted({shape(i)[0] for i in range(PIECES)})
CELL = 3 * C                                # an image cell holds any piece: at most 3 x 3 squares

WHITE, GREY, AMBER = '#F4F4F6', '#8A8C98', '#FFB65C'
AOD_TIME, AOD_PILE = '#6A7276', '#2C765C'

P = 3                                       # lettering and time: 3 px to a dot
DW, DH, DT = 15, 25, 4                      # time digits: size and stroke, in dots
BW, BH = 16, 25                             # their cell
SEG = {'0': 'abcdef', '2': 'abged', '3': 'abgcd', '4': 'fgbc', '5': 'afgcd', '6': 'afgedc', '8': 'abcdefg', '9': 'abcdfg'}


def digit(ch, w=DW, hh=DH, t=DT):
    """a chunky digit as a set of dots, strokes t thick, outer corners cut"""
    m = (hh - t) // 2
    if ch == '1':
        cx = w // 2 - t // 2
        return ({(x, y) for y in range(hh) for x in range(cx, cx + t)} | {(cx - k, k + y) for k in range(t + 1) for y in range(t)} |
                {(x, y) for x in range(cx - t, cx + 2 * t) for y in range(hh - t, hh)})
    if ch == '7':
        p = {(x, y) for x in range(w) for y in range(t)}
        for y in range(t, hh):
            x0 = w - t - round((y - t) / (hh - t) * (w - t) * .55)
            p |= {(x, y) for x in range(x0, x0 + t)}
        return p
    box = {'a': (0, 0, w, t), 'g': (0, m, w, m + t), 'd': (0, hh - t, w, hh), 'f': (0, 0, t, m + t), 'e': (0, m, t, hh),
           'b': (w - t, 0, w, m + t), 'c': (w - t, m, w, hh)}
    p = {(x, y) for s in SEG[ch] for x in range(box[s][0], box[s][2]) for y in range(box[s][1], box[s][3])}
    for k in {'2': 'abd', '4': '', '5': 'cd'}.get(ch, 'abcd'):      # a top left, b top right, c bottom right, d bottom left
        for i in range(t - 1):
            for j in range(t - 1 - i):
                p.discard({'a': (i, j), 'b': (w - 1 - i, j), 'c': (w - 1 - i, hh - 1 - j), 'd': (i, hh - 1 - j)}[k])
    return p


def edge(p):
    return {(x, y) for x, y in p if not {(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)} <= p}


CHARS = '0123456789,ABCDEFGHIJLMNOPRSTUVWY'
FONT = {
 '0': '.###. #...# #..## #.#.# ##..# #...# .###.', '1': '..#.. .##.. ..#.. ..#.. ..#.. ..#.. .###.',
 '2': '.###. #...# ....# ..##. .#... #.... #####', '3': '.###. #...# ....# ..##. ....# #...# .###.',
 '4': '...#. ..##. .#.#. #..#. ##### ...#. ...#.', '5': '##### #.... ####. ....# ....# #...# .###.',
 '6': '.###. #.... #.... ####. #...# #...# .###.', '7': '##### ....# ...#. ...#. ..#.. ..#.. ..#..',
 '8': '.###. #...# #...# .###. #...# #...# .###.', '9': '.###. #...# #...# .#### ....# ....# .###.',
 ',': '..... ..... ..... ..... ..##. ..##. ..#..', 'A': '.###. #...# #...# ##### #...# #...# #...#',
 'B': '####. #...# #...# ####. #...# #...# ####.', 'C': '.###. #...# #.... #.... #.... #...# .###.',
 'D': '####. #...# #...# #...# #...# #...# ####.', 'E': '##### #.... #.... ####. #.... #.... #####',
 'F': '##### #.... #.... ####. #.... #.... #....', 'G': '.###. #...# #.... #.### #...# #...# .###.',
 'H': '#...# #...# #...# ##### #...# #...# #...#', 'I': '.###. ..#.. ..#.. ..#.. ..#.. ..#.. .###.',
 'J': '..### ...#. ...#. ...#. ...#. #..#. .##..', 'L': '#.... #.... #.... #.... #.... #.... #####',
 'M': '#...# ##.## #.#.# #.#.# #...# #...# #...#', 'N': '#...# ##..# ##..# #.#.# #..## #..## #...#',
 'O': '.###. #...# #...# #...# #...# #...# .###.', 'P': '####. #...# #...# ####. #.... #.... #....',
 'R': '####. #...# #...# ####. #.#.. #..#. #...#', 'S': '.#### #.... #.... .###. ....# ....# ####.',
 'T': '##### ..#.. ..#.. ..#.. ..#.. ..#.. ..#..', 'U': '#...# #...# #...# #...# #...# #...# .###.',
 'V': '#...# #...# #...# #...# #...# .#.#. ..#..', 'W': '#...# #...# #...# #.#.# #.#.# ##.## #...#',
 'Y': '#...# #...# .#.#. ..#.. ..#.. ..#.. ..#..'}
TW, TH = 18, 21                             # lettering cells of 6 x 7 dots

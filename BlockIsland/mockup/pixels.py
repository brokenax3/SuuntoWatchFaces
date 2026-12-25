"""The Deep dive face's 5 x 7 font and time digits, and small tools to draw on the pixel grid. All of it was drawn for
this face and Constellation. One art pixel is 3 x 3 px on the 466 x 466 screen."""

P = 3                                                   # px to an art pixel
CHARS = '0123456789ABCDEFGHIJKLMNOPRSTUVWY ,'

BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
FONT = {
 '0': '.###. #...# #..## #.#.# ##..# #...# .###.', '1': '..#.. .##.. ..#.. ..#.. ..#.. ..#.. .###.',
 '2': '.###. #...# ....# ..##. .#... #.... #####', '3': '.###. #...# ....# ..##. ....# #...# .###.',
 '4': '...#. ..##. .#.#. #..#. ##### ...#. ...#.', '5': '##### #.... ####. ....# ....# #...# .###.',
 '6': '.###. #.... #.... ####. #...# #...# .###.', '7': '##### ....# ...#. ...#. ..#.. ..#.. ..#..',
 '8': '.###. #...# #...# .###. #...# #...# .###.', '9': '.###. #...# #...# .#### ....# ....# .###.',
 'A': '.###. #...# #...# ##### #...# #...# #...#', 'B': '####. #...# #...# ####. #...# #...# ####.',
 'C': '.###. #...# #.... #.... #.... #...# .###.', 'D': '####. #...# #...# #...# #...# #...# ####.',
 'E': '##### #.... #.... ####. #.... #.... #####', 'F': '##### #.... #.... ####. #.... #.... #....',
 'G': '.###. #...# #.... #.### #...# #...# .###.', 'H': '#...# #...# #...# ##### #...# #...# #...#',
 'I': '.###. ..#.. ..#.. ..#.. ..#.. ..#.. .###.', 'J': '..### ...#. ...#. ...#. ...#. #..#. .##..',
 'K': '#...# #..#. #.#.. ##... #.#.. #..#. #...#', 'L': '#.... #.... #.... #.... #.... #.... #####',
 'M': '#...# ##.## #.#.# #.#.# #...# #...# #...#', 'N': '#...# ##..# ##..# #.#.# #..## #..## #...#',
 'O': '.###. #...# #...# #...# #...# #...# .###.', 'P': '####. #...# #...# ####. #.... #.... #....',
 'R': '####. #...# #...# ####. #.#.. #..#. #...#', 'S': '.#### #.... #.... .###. ....# ....# ####.',
 'T': '##### ..#.. ..#.. ..#.. ..#.. ..#.. ..#..', 'U': '#...# #...# #...# #...# #...# #...# .###.',
 'V': '#...# #...# #...# #...# #...# .#.#. ..#..', 'W': '#...# #...# #...# #.#.# #.#.# ##.## #...#',
 'Y': '#...# #...# .#.#. ..#.. ..#.. ..#.. ..#..', ' ': '..... ..... ..... ..... ..... ..... .....',
 ',': '..... ..... ..... ..... ..##. ..##. ..#..', '~': '.##.. #..#. #..#. .##.. ..... ..... .....',
 ':': '..... ..#.. ..#.. ..... ..#.. ..#.. .....', '-': '..... ..... ..... .###. ..... ..... .....'}

def h(c):
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))

def put(im, x, y, c):
    if 0 <= x < im.width and 0 <= y < im.height:
        im.putpixel((int(x), int(y)), c)

SEG = {'0': 'abcdef', '1': 'bc', '2': 'abged', '3': 'abgcd', '4': 'fgbc', '5': 'afgcd', '6': 'afgedc', '7': 'abc',
       '8': 'abcdefg', '9': 'abcdfg'}

def digit(ch, w, hh, t):
    """a chunky pixel digit as a set of points, w x hh, strokes t thick, outer corners cut"""
    m = (hh - t) // 2
    box = {'a': (0, 0, w, t), 'g': (0, m, w, m + t), 'd': (0, hh - t, w, hh), 'f': (0, 0, t, m + t), 'e': (0, m, t, hh),
           'b': (w - t, 0, w, m + t), 'c': (w - t, m, w, hh)}
    p = set()
    if ch == '1':
        cx = w // 2 - t // 2
        for y in range(hh):
            for x in range(cx, cx + t):
                p.add((x, y))
        for k in range(t + 1):                      # flag
            for y in range(t):
                p.add((cx - k, k + y))
        for x in range(cx - t, cx + 2 * t):
            for y in range(hh - t, hh):
                p.add((x, y))
        return p
    for s in SEG[ch]:
        x0, y0, x1, y1 = box[s]
        p |= {(x, y) for x in range(x0, x1) for y in range(y0, y1)}
    if ch == '7':
        p = {(x, y) for x, y in p if y < t}
        for y in range(t, hh):
            x0 = w - t - round((y - t) / (hh - t) * (w - t) * .55)
            p |= {(x, y) for x in range(x0, x0 + t)}
    cut = {'0': 'abcd', '2': 'abd', '3': 'abcd', '4': '', '5': 'cd', '6': 'abcd', '7': '', '8': 'abcd', '9': 'abcd'}[ch]
    n = max(1, t - 1)
    for k in cut:                                   # a: top left, b: top right, c: bottom right, d: bottom left
        for i in range(n):
            for j in range(n - i):
                x, y = {'a': (i, j), 'b': (w - 1 - i, j), 'c': (w - 1 - i, hh - 1 - j), 'd': (i, hh - 1 - j)}[k]
                p.discard((x, y))
    return p

def edge(p):
    return {(x, y) for x, y in p if not {(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)} <= p}

def ramp(im, x, y, v, pal):
    """v 0..1 to a colour of pal, ordered dither"""
    v = max(0, min(.9999, v)) * (len(pal) - 1)
    k = int(v)
    f = (v - k - .5) * 2.4 + .5                      # dither only near the step between two colours
    if f > (BAYER[int(y) % 4][int(x) % 4] + .5) / 16:
        k += 1
    put(im, x, y, pal[k])

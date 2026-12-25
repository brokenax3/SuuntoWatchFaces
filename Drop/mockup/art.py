"""The art of the Drop face: the digits, how each splits into three pieces, the lettering and the colours."""

# Every image's file name starts with this. The watch can show another face's image that has the same name, so use one
# that no other face has, and a new number for every version that changes an image.
TAG = 'drp2o'

C = 30                                      # one square of a digit, px
DW, DH = 3 * C, 5 * C                       # a digit

# Each digit is three pieces of 2, 3 or 5 squares, landing in the order a, b, c. In this order every piece can drop
# straight down onto the ones before it (check-face.py makes sure).
DIGITS = ['ccc c.b c.b a.b abb', '.c. cc. .b. .b. aaa', 'ccc ..b abb a.. aaa', 'ccc ..b bbb ..b aaa', 'c.b c.b bbb ..a ..a',
          'ccc b.. bba ..a aaa', 'ccc c.. cbb a.b abb', 'ccb ..b ..b ..a ..a', 'ccb c.b abb a.b aaa', 'ccc c.c bba ..a aaa']


def cells(n, piece=None):
    """squares (column, row) of digit n, or of one of its pieces"""
    return {(x, y) for y, r in enumerate(DIGITS[n].split()) for x, v in enumerate(r) if v != '.' and piece in (None, v)}


# Colours of the pieces a, b, c in each of the four places. The images hold two darker shades of them for the foot and
# the stud. Warm for the hours, cool for the minutes.
CORAL, AMBER, ROSE = '#E06C50', '#DE9C48', '#CC5A7E'
MINT, IRIS, SKY = '#46BE98', '#7686E8', '#50A8CC'
PLACES = {'H': (CORAL, ROSE, AMBER), 'h': (ROSE, AMBER, CORAL), 'M': (IRIS, SKY, MINT), 'm': (MINT, IRIS, SKY)}
AOD = {'H': '#9C6836', 'h': '#9C6836', 'M': '#348570', 'm': '#348570'}
OFF, WHITE, GREY = '#3E3E48', '#F4F4F6', '#8A8C98'

CHARS = '0123456789,ADEFHIMNORSTUW'
FONT = {
 '0': '.###. #...# #..## #.#.# ##..# #...# .###.', '1': '..#.. .##.. ..#.. ..#.. ..#.. ..#.. .###.',
 '2': '.###. #...# ....# ..##. .#... #.... #####', '3': '.###. #...# ....# ..##. ....# #...# .###.',
 '4': '...#. ..##. .#.#. #..#. ##### ...#. ...#.', '5': '##### #.... ####. ....# ....# #...# .###.',
 '6': '.###. #.... #.... ####. #...# #...# .###.', '7': '##### ....# ...#. ...#. ..#.. ..#.. ..#..',
 '8': '.###. #...# #...# .###. #...# #...# .###.', '9': '.###. #...# #...# .#### ....# ....# .###.',
 'A': '.###. #...# #...# ##### #...# #...# #...#', 'D': '####. #...# #...# #...# #...# #...# ####.',
 'E': '##### #.... #.... ####. #.... #.... #####', 'F': '##### #.... #.... ####. #.... #.... #....',
 'H': '#...# #...# #...# ##### #...# #...# #...#', 'I': '.###. ..#.. ..#.. ..#.. ..#.. ..#.. .###.',
 'M': '#...# ##.## #.#.# #.#.# #...# #...# #...#', 'N': '#...# ##..# ##..# #.#.# #..## #..## #...#',
 'O': '.###. #...# #...# #...# #...# #...# .###.', 'R': '####. #...# #...# ####. #.#.. #..#. #...#',
 'S': '.#### #.... #.... .###. ....# ....# ####.', 'T': '##### ..#.. ..#.. ..#.. ..#.. ..#.. ..#..',
 'U': '#...# #...# #...# #...# #...# #...# .###.', 'W': '#...# #...# #...# #.#.# #.#.# ##.## #...#',
 ',': '..... ..... ..... ..... ..##. ..##. ..#..'}
P, TW, TH = 3, 18, 21                       # lettering: 3 px to a dot, cells of 6 x 7 dots

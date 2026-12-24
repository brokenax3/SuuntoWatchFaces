"""Draws every image strip of the Binary face and writes ../wf.html and ../wf-lowp-q.html, all from the sizes below, so
the cells, windows and slide steps always agree. Needs Python 3 and Pillow. Run check-face.py afterwards.

  python build.py"""
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FONT = os.path.join(HERE, 'fonts', 'JetBrainsMono-Bold.woff')

SQ, GAP, LINE = 54, 12, 3           # a square, the space between squares, its outline
PITCH = SQ + GAP
GX, GY = 107, 72                    # top left corner of the 4 x 4 grid, which is 252 px wide
CW, CH = 15, 26                     # text cell
FONT_PX = 25.6                      # makes JetBrains Mono's letters 15.4 px apart, drawn in 15 px cells
TX = GX - 1                         # the letters start 1 px into their cells: this lines them up with the squares
DATE_Y, STEP_Y = 341, 371
BW, BH = 54, 26                     # battery cell
CHARS = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ '
BLANK = CHARS.index(' ')
# rows of the grid, top to bottom: (bits, class). Bits are right-aligned, the ones bit in the last column.
ROWS = [(2, 't-color'), (4, 't-color'), (3, 't-base'), (4, 't-base')]

# always-on view: the same rows as small squares, each ending in its ordinary digit; the minute rows light grey
AX, AY = 118, 115                   # top left corner of the first row's (empty) 8 square
AQ, ADOT = 16, 6                    # a lit square, an unlit one's dot
APX, APY = 40, 62                   # from square to square, from row to row
NW, NH, NPX = 38, 46, 60            # digit cell, font size
NX = AX + 4 * APX + 19              # digits' left edge
AMOVE = 24                          # how far everything moves each minute; more than AQ, so no pixel stays lit


def save(im, name):
    # alpha2bit keeps 4 opacity levels: round to them here so the mock-up shows what the watch gets
    a = im.getchannel('A').point(lambda v: round(v / 85) * 85)
    out = Image.new('RGBA', im.size, (255, 255, 255, 0))
    out.putalpha(a)
    out.save(os.path.join(ROOT, name), optimize=True)


def images():
    # bit-q.png: cell 0 = off (outline at 2/3 opacity), cell 1 = on (solid)
    im = Image.new('RGBA', (SQ * 2, SQ), (255, 255, 255, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, SQ - 1, SQ - 1], outline=(255, 255, 255, 170), width=LINE)
    d.rectangle([SQ, 0, SQ * 2 - 1, SQ - 1], fill=(255, 255, 255, 255))
    save(im, 'bit-q.png')

    # txt-q.png: the characters of CHARS; stp-q.png: the word STEPS
    def write(text, name, w=CW, h=CH, size=FONT_PX, below=4):
        font = ImageFont.truetype(FONT, size)
        im = Image.new('L', (w * len(text), h), 0)
        for i, ch in enumerate(text):
            cell = Image.new('L', (w, h), 0)
            ImageDraw.Draw(cell).text((w / 2, h - below), ch, font=font, fill=255, anchor='ms')
            im.paste(cell, (i * w, 0))
        out = Image.new('RGBA', im.size, (255, 255, 255, 0))
        out.putalpha(im)
        save(out, name)
    write(CHARS, 'txt-q.png')
    write('STEPS', 'stp-q.png')

    # bat-q.png: battery outline with 0-10 tenths filled
    im = Image.new('RGBA', (BW * 11, BH), (255, 255, 255, 0))
    d = ImageDraw.Draw(im)
    for n in range(11):
        x = n * BW
        d.rectangle([x, 0, x + BW - 6, BH - 1], outline=(255, 255, 255, 255), width=LINE)
        d.rectangle([x + BW - 4, 8, x + BW - 1, BH - 9], fill=(255, 255, 255, 255))
        if n:
            d.rectangle([x + 5, 5, x + 5 + round(38 * n / 10), BH - 6], fill=(255, 255, 255, 255))
    save(im, 'bat-q.png')

    # abt-q.png: the always-on squares, cell 0 = off (a dot at 2/3 opacity), cell 1 = on
    im = Image.new('RGBA', (AQ * 2, AQ), (255, 255, 255, 0))
    d = ImageDraw.Draw(im)
    o = (AQ - ADOT) // 2
    d.rectangle([o, o, o + ADOT - 1, o + ADOT - 1], fill=(255, 255, 255, 170))
    d.rectangle([AQ, 0, AQ * 2 - 1, AQ - 1], fill=(255, 255, 255, 255))
    save(im, 'abt-q.png')
    write('0123456789', 'adg-q.png', NW, NH, NPX, 1)


def win(x, y, w, h, id_, cls, src, left, hidden=False):
    return ('  <div style="left:%dpx; top:%dpx; width:%dpx; height:%dpx;"><img id="%s" class="%s" src="%s" '
            'style="left:%dpx;%s" /></div>\n' % (x, y, w, h, id_, cls, src, left, ' visibility:hidden;' if hidden else ''))


def page():
    names = [[], [], [], []]
    grid = ''
    for r, (bits, cls) in enumerate(ROWS):
        for b in range(bits):       # b = 0 is the ones bit
            names[r].append('b%d%d' % (r, b))
        for b in reversed(range(bits)):
            grid += win(GX + (3 - b) * PITCH, GY + r * PITCH, SQ, SQ, 'b%d%d' % (r, b), cls, 'bit-q.png', 0, True)
    allbits = ', '.join('#' + n for row in names for n in row)

    # THU 24 DEC: columns 0-2, 4-5, 7-9 (the gaps have no window). Steps: 5 digits after the word and a space.
    date = ''.join(win(TX + c * CW, DATE_Y, CW, CH, 'd%d' % i, 't-color' if i < 3 else 't-base', 'txt-q.png', -CW * BLANK)
                   for i, c in enumerate((0, 1, 2, 4, 5, 7, 8, 9)))
    steps = win(TX, STEP_Y, CW * 5, CH, 'sw', 'c-lightgrey', 'stp-q.png', 0)
    steps += ''.join(win(TX + (6 + i) * CW, STEP_Y, CW, CH, 's%d' % i, 't-color', 'txt-q.png', -CW * BLANK)
                     for i in range(5))
    battery = win(GX, GY, BW, BH, 'bat', 'c-lightgrey', 'bat-q.png', 0, True)

    fill('template.html', 'wf.html', SQ=SQ, CW=CW, CH=CH, BW=BW, BH=BH, BLANK=BLANK, ALLBITS=allbits, GRID=grid, DATE=date,
         STEPS=steps, BATTERY=battery)


def always_on():
    rows, names = '', []
    for r, (bits, cls) in enumerate(ROWS):
        cls = cls if cls == 't-color' else 'c-lightgrey'
        y = AY + r * APY
        for b in reversed(range(bits)):
            names.append('b%d%d' % (r, b))
            rows += '  ' + win(AX + (3 - b) * APX, y, AQ, AQ, names[-1], cls, 'abt-q.png', 0, True)
        names.append('n%d' % r)
        rows += '  ' + win(NX, y + AQ // 2 - NH // 2, NW, NH, names[-1], cls, 'adg-q.png', 0, True)
    fill('template-lowp.html', 'wf-lowp-q.html', AQ=AQ, NW=NW, NH=NH, AMOVE=AMOVE, ALL=', '.join('#' + n for n in names), ROWS=rows)


def fill(template, out, **values):
    html = open(os.path.join(HERE, template), encoding='utf8').read()
    for key, val in values.items():
        html = html.replace('[[%s]]' % key, str(val).rstrip('\n'))
    assert '[[' not in html
    open(os.path.join(ROOT, out), 'w', encoding='utf8', newline='\n').write(html)


if __name__ == '__main__':
    images()
    page()
    always_on()
    print('wrote the images, wf.html and wf-lowp-q.html')

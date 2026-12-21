"""Draws a mock-up of the Fallout Pip-Boy face as a PNG, from the windows in ../wf.html and the styles that
run-face.js gets by running the face's own code on sample data.

  node run-face.js 11:09 1 1 > styles.json      (time, weather type 0-8, 24 h clock 1 or 0)
  python make-mockup.py styles.json preview.png [theme colour, e.g. 66FF3D]

Images have class t-color, so they are tinted with the theme colour given (the accent colour picked on the watch;
default a phosphor green). Needs Python 3 and Pillow."""
import json
import os
import re
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
S = 466
THEME = '#66FF3D'


def px(style, prop):
    m = re.search(r'(?:^|[;\s])' + prop + r'\s*:\s*(-?[\d.]+)px', style)
    return float(m.group(1)) if m else 0.0


def colour(style, default='#FFFFFF'):
    m = re.search(r'(?:^|[;\s])(?:background-)?color\s*:\s*(#[0-9A-Fa-f]{6})', style)
    return m.group(1) if m else default


def main(styles_path, out_path):
    st = json.load(open(styles_path))['styles']
    html = open(os.path.join(ROOT, 'wf.html'), encoding='utf8').read()
    body = html[html.index('<import src="#c-helper" />'):]
    img = Image.new('RGB', (S, S), (0, 0, 0))
    strips = {}

    def strip(name):
        if name not in strips:
            strips[name] = Image.open(os.path.join(ROOT, name)).convert('RGBA')
        return strips[name]

    def draw(sid, src, style, x, y, w, h, own_pos=False):
        s = st.get('#' + sid, {}) if sid else {}
        vis = s.get('visibility', 'HIDDEN' if 'visibility:hidden' in style.replace(' ', '') else 'VISIBLE')
        if vis.upper() == 'HIDDEN' or src.startswith('cwf-'):   # cwf-: the watch's own customize-mode images
            return
        # inside a window, left is the strip offset; a standalone image's own left is its position
        left = float(s['left'][:-2]) if 'left' in s else (0.0 if own_pos else px(style, 'left'))
        im = strip(src)
        if w is None:
            w, h = im.size
        crop = im.crop((int(-left), 0, int(-left) + w, h))
        tint = Image.new('RGB', (w, h), colour(style, THEME))
        img.paste(tint, (int(x), int(y)), crop.getchannel('A'))

    # windows (div + img), plain images and background divs, in document order
    pat = re.compile(r'<div style="([^"]*)"[^>]*>\s*<img id="([^"]+)"[^>]*src="([^"]+)" style="([^"]*)"\s*/>\s*</div>'
                     r'|<img id="([^"]+)"[^>]*src="([^"]+)" style="([^"]*)"\s*/>'
                     r'|<div style="([^"]*background-color[^"]*)"></div>')
    for m in pat.finditer(body):
        if m.group(1):
            ds = m.group(1)
            draw(m.group(2), m.group(3), m.group(4), px(ds, 'left'), px(ds, 'top'), int(px(ds, 'width')), int(px(ds, 'height')))
        elif m.group(5):
            if m.group(5) == 'circ-mask':
                continue
            s = m.group(7)
            draw(m.group(5), m.group(6), s, px(s, 'left'), px(s, 'top'), None, None, own_pos=True)
        else:
            s = m.group(8)
            d = ImageDraw.Draw(img)
            x, y = px(s, 'left'), px(s, 'top')
            d.rectangle([x, y, x + px(s, 'width') - 1, y + px(s, 'height') - 1], fill=colour(s))
    # status icon placeholder and the round screen
    d = ImageDraw.Draw(img)
    d.rectangle([224, 26, 242, 44], outline=(90, 90, 90))
    mask = Image.new('L', (S, S), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, S - 1, S - 1], fill=255)
    out = Image.new('RGB', (S, S), (34, 34, 34))
    out.paste(img, (0, 0), mask)
    out.save(out_path)
    print('wrote', out_path)


if __name__ == '__main__':
    if len(sys.argv) > 3:
        THEME = '#' + sys.argv[3].lstrip('#')
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'styles.json'),
         sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'preview.png'))

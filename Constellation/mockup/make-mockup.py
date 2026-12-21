"""The Constellation copy of docs/tools/draw-face.py: the same drawing, except that c-black images (the dimming cover)
are drawn in black, so the mock-up shows the step cover. Draws a mock-up PNG of the face from wf.html, its images
and the styles that run-face.js prints.

  node run-face.js .. 18:15 2026-12-22 6420 0.68 > styles.json
  python make-mockup.py .. styles.json sample.png [theme colour, e.g. 8AB4FF]

Windows (a <div> with a position and size holding one or more <img>), images placed on their own, and <div>s with
a background colour are drawn in document order. Images take their inline colour, else the colour of their class:
t-color the theme colour, t-base white, c-lightgrey and c-grey greys. Needs Python 3 and Pillow."""
import json
import os
import re
import sys

from PIL import Image, ImageDraw

S = 466
CLASS = {'t-base': '#FFFFFF', 'c-lightgrey': '#BDBDBD', 'c-grey': '#808080', 'c-black': '#000000'}


def px(style, prop):
    m = re.search(r'(?:^|[;\s])' + prop + r'\s*:\s*(-?[\d.]+)px', style)
    return float(m.group(1)) if m else 0.0


def main(face, styles_path, out_path, theme='#F57F3F'):
    st = json.load(open(styles_path))['styles']
    html = open(os.path.join(face, 'wf.html'), encoding='utf8').read()
    body = html[html.find('</import>') if '</import>' in html else html.index('<import'):]
    img = Image.new('RGB', (S, S), (0, 0, 0))
    strips = {}

    def colour(tag):
        m = re.search(r'(?:^|[;\s"])color\s*:\s*(#[0-9A-Fa-f]{6})', tag)
        if m:
            return m.group(1)
        cls = re.search(r'class="([^"]*)"', tag)
        for c in (cls.group(1).split() if cls else []):
            if c == 't-color':
                return theme
            if c in CLASS:
                return CLASS[c]
        return '#FFFFFF'

    def draw(tag, x, y, w, h, in_window):
        if 'fullscreen-mask' in tag:
            return
        idm = re.search(r'id="([^"]+)"', tag)
        s = st.get('#' + idm.group(1), {}) if idm else {}
        style = (re.search(r'style="([^"]*)"', tag) or re.search(r'()', '')).group(1)
        vis = s.get('visibility', 'HIDDEN' if 'visibility:hidden' in style.replace(' ', '') else 'VISIBLE')
        if str(vis).upper() == 'HIDDEN':
            return
        src = re.search(r'src="([^"]+)"', tag).group(1).split('/')[-1]
        if src not in strips:
            strips[src] = Image.open(os.path.join(face, src)).convert('RGBA')
        im = strips[src]
        if in_window:
            left = float(s['left'][:-2]) if 'left' in s else px(style, 'left')
            top = float(s['top'][:-2]) if 'top' in s else px(style, 'top')
        else:
            left = top = 0.0
            x = float(s['left'][:-2]) if 'left' in s else px(style, 'left')
            y = float(s['top'][:-2]) if 'top' in s else px(style, 'top')
            w, h = im.size
        crop = im.crop((int(-left), int(-top), int(-left) + int(w), int(-top) + int(h)))
        tint = Image.new('RGB', crop.size, colour(tag))
        img.paste(tint, (int(x), int(y)), crop.getchannel('A'))

    pos = 0
    tok = re.compile(r'<div style="([^"]*)"[^>]*>|</div>|<img [^>]*/>')
    stack = []
    for m in tok.finditer(body):
        t = m.group(0)
        if t.startswith('<div'):
            ds = m.group(1)
            if 'background-color' in ds:
                bc = re.search(r'background-color\s*:\s*(#[0-9A-Fa-f]{6})', ds).group(1)
                x, y = px(ds, 'left'), px(ds, 'top')
                ImageDraw.Draw(img).rectangle([x, y, x + px(ds, 'width') - 1, y + px(ds, 'height') - 1], fill=bc)
            stack.append(ds)
        elif t == '</div>':
            if stack:
                stack.pop()
        else:
            if stack and 'width' in stack[-1]:
                ds = stack[-1]
                draw(t, px(ds, 'left'), px(ds, 'top'), px(ds, 'width'), px(ds, 'height'), True)
            else:
                draw(t, 0, 0, 0, 0, False)
    mask = Image.new('L', (S, S), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, S - 1, S - 1], fill=255)
    out = Image.new('RGB', (S, S), (34, 34, 34))
    out.paste(img, (0, 0), mask)
    out.save(out_path)
    print('wrote', out_path)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3], '#' + sys.argv[4].lstrip('#') if len(sys.argv) > 4 else '#F57F3F')

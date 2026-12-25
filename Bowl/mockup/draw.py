"""Draws a mock-up PNG of a view (wf.html, wf-lowp-q.html or wf-preview-q.html) from its own windows and images and the
styles run-face.js prints. Windows can sit inside windows, and each one clips what is in it, as on the watch.

  node run-face.js .. 18:42 2026-12-25 6420 > styles.json
  python draw.py ../wf.html styles.json sample.png [theme colour, e.g. 8AB4FF]

Images take their inline colour, else their class's: t-color the theme colour, t-base white, c-lightgrey and c-grey
greys. An image without a class or colour is a c64 one and keeps its own colours. Needs Python 3 and Pillow."""
import json
import os
import re
import sys

from PIL import Image, ImageDraw

S = 466
CLASS = {'t-base': '#FFFFFF', 'c-lightgrey': '#BDBDBD', 'c-grey': '#808080'}
TOKEN = re.compile(r'<!--.*?-->|<div ([^>]*)>|</div>|<img ([^>]*)/>', re.S)
_cache = {}


def strip_image(path):
    if path not in _cache:
        _cache[path] = Image.open(path).convert('RGBA').getchannel('A')
    return _cache[path]


def attr(tag, name):
    m = re.search(r'\b' + name + r'="([^"]*)"', tag)
    return m.group(1) if m else ''


def items(html_path, styles):
    """Every visible image in drawing order: dict(id, src, cls, colour, win=(x, y, w, h) on screen, clip, left, top)."""
    html = open(html_path, encoding='utf8').read()
    html = html[html.index('</import>') if '</import>' in html else html.index('/>'
                if '<import' not in html else '<import'):] if 'preview' not in html_path else html[html.index('<uiView'):]
    stack = [(0, 0, S, S, (0, 0, S, S))]
    out = []
    for m in TOKEN.finditer(html):
        t = m.group(0)
        if t.startswith('<!--'):
            continue
        if t == '</div>':
            stack.pop()
            continue
        tag = m.group(1) or m.group(2)
        st = styles.get('#' + attr(tag, 'id'), {})
        css = attr(tag, 'style')

        def num(prop, default=0):
            if prop in st:
                return float(st[prop][:-2])
            v = re.search(r'(?:^|[;\s])' + prop + r'\s*:\s*(-?[\d.]+)px', css)
            return float(v.group(1)) if v else default
        px, py, pw, ph, clip = stack[-1]
        x, y = px + num('left'), py + num('top')
        if t.startswith('<div'):
            w, h = num('width', pw), num('height', ph)
            c = (max(clip[0], x), max(clip[1], y), min(clip[2], x + w), min(clip[3], y + h))
            stack.append((x, y, w, h, c))
            continue
        src = attr(tag, 'src')
        hidden = st.get('visibility', 'HIDDEN' if 'visibility:hidden' in css.replace(' ', '') else 'VISIBLE')
        if src == 'fullscreen-mask.png' or hidden == 'HIDDEN':
            continue
        col = re.search(r'(?:^|[;\s])color\s*:\s*(#[0-9A-Fa-f]{6})', css)
        out.append(dict(id=attr(tag, 'id'), src=src, cls=attr(tag, 'class'), colour=col.group(1) if col else None,
                        win=(px, py, pw, ph), clip=clip, x=x, y=y, left=num('left'), top=num('top')))
    assert len(stack) == 1, 'unbalanced <div>s'
    return out


def lit(item, folder):
    """(alpha crop, x, y) of the part of an image that shows, or None."""
    im = strip_image(os.path.join(folder, item['src']))
    x0, y0 = max(item['clip'][0], item['x']), max(item['clip'][1], item['y'])
    x1, y1 = min(item['clip'][2], item['x'] + im.width), min(item['clip'][3], item['y'] + im.height)
    if x1 <= x0 or y1 <= y0:
        return None
    box = (int(x0 - item['x']), int(y0 - item['y']), int(x1 - item['x']), int(y1 - item['y']))
    return im.crop(box), int(x0), int(y0)


def draw(html_path, styles, theme='#8AB4FF', corner=(34, 34, 34)):
    img = Image.new('RGB', (S, S), (0, 0, 0))
    folder = os.path.dirname(os.path.abspath(html_path))
    for it in items(html_path, styles):
        got = lit(it, folder)
        if got:
            a, x, y = got
            if not it['cls'] and not it['colour']:
                im = Image.open(os.path.join(folder, it['src'])).convert('RGB')
                cx, cy = int(x - it['x']), int(y - it['y'])
                img.paste(im.crop((cx, cy, cx + a.width, cy + a.height)), (x, y))
                continue
            col = it['colour'] or (theme if 't-color' in it['cls'] else CLASS.get(it['cls'], '#FFFFFF'))
            img.paste(Image.new('RGB', a.size, col), (x, y), a)
    mask = Image.new('L', (S, S), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, S - 1, S - 1], fill=255)
    out = Image.new('RGB', (S, S), corner)
    out.paste(img, (0, 0), mask)
    return out


if __name__ == '__main__':
    st = json.load(open(sys.argv[2]))['styles'] if sys.argv[2] != '-' else {}
    draw(sys.argv[1], st, '#' + sys.argv[4].lstrip('#') if len(sys.argv) > 4 else '#8AB4FF').save(sys.argv[3])

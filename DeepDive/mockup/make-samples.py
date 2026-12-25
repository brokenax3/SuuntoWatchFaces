"""Draws sample.png and creatures.png for the README from the face's own code. Needs Python 3, Pillow and Node.

  python make-samples.py"""
import json
import os
import subprocess

from PIL import Image, ImageDraw

import creatures as cr
import draw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def face(hm, steps, theme='#63F2E4', view='wf.html'):
    out = subprocess.run(['node', os.path.join(HERE, 'run-face.js'), ROOT, hm, '2026-12-25', str(steps), '1', view],
                         capture_output=True, text=True, check=True).stdout
    return draw.draw(os.path.join(ROOT, view), json.loads(out)['styles'], theme)


def sheet(pics, cols, name, w=466):
    rows = (len(pics) + cols - 1) // cols
    im = Image.new('RGB', (cols * (w + 14) + 14, rows * (w + 14) + 14), (34, 34, 34))
    for i, p in enumerate(pics):
        im.paste(p.resize((w, w), Image.LANCZOS), (14 + i % cols * (w + 14), 14 + i // cols * (w + 14)))
    im.save(os.path.join(HERE, name), optimize=True)


if __name__ == '__main__':
    sheet([face('18:42', 6420), face('18:42', 6420, view='wf-lowp-q.html')], 2, 'sample.png')
    themes = ['#63F2E4', '#8AB4FF', '#FF9A3C', '#7CE07C']
    sheet([face('%02d:%02d' % (7 + i, i * 13 % 60), c[0] + 370 + 37 * i, themes[i % 4]) for i, c in enumerate(cr.CREATURES)],
          3, 'creatures.png', 300)

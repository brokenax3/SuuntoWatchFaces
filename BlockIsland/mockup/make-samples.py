"""Draws sample.png, stages.png and moving.gif for the README from the face's own code. Needs Python 3, Pillow and Node.

  python make-samples.py"""
import json
import os
import subprocess

from PIL import Image

import draw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
GREEN = '#7CE07C'


def face(hm, steps, theme=GREEN, view='wf.html', ticks=0, date='2026-12-25'):
    out = subprocess.run(['node', os.path.join(HERE, 'run-face.js'), ROOT, hm, date, str(steps), '1', view, str(ticks)],
                         capture_output=True, text=True, check=True).stdout
    return draw.draw(os.path.join(ROOT, view), json.loads(out)['styles'], theme)


def sheet(pics, cols, w=466):
    rows = (len(pics) + cols - 1) // cols
    im = Image.new('RGB', (cols * (w + 14) + 14, rows * (w + 14) + 14), (34, 34, 34))
    for i, p in enumerate(pics):
        im.paste(p.resize((w, w), Image.LANCZOS), (14 + i % cols * (w + 14), 14 + i // cols * (w + 14)))
    return im


if __name__ == '__main__':
    sheet([face('15:41', 7240), face('21:15', 10320), face('21:15', 10320, view='wf-lowp-q.html')], 3).save(
        os.path.join(HERE, 'sample.png'), optimize=True)
    sheet([face('%02d:%02d' % (8 + i, i * 13 % 60), 1000 * i + 137) for i in range(11)] + [face('05:30', 412)], 4, 300).save(
        os.path.join(HERE, 'stages.png'), optimize=True)
    times = [('09:41', 7240), ('15:41', 8510), ('21:15', 10320)]
    frames = [sheet([face(t, n, ticks=f) for t, n in times], 3) for f in range(3)]
    every = Image.new('RGB', (frames[0].width, frames[0].height * 3))
    for i, f in enumerate(frames):
        every.paste(f, (0, i * f.height))
    key = every.quantize(256, Image.Quantize.MAXCOVERAGE)
    gif = [f.quantize(palette=key, dither=Image.Dither.NONE) for f in frames]
    gif[0].save(os.path.join(HERE, 'moving.gif'), save_all=True, append_images=gif[1:], duration=300, loop=0)

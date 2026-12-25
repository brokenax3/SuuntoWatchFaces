"""Draws sample.png for the README from the face's own code. The place marked is made up. Needs Python 3, Pillow and Node.

  python make-samples.py"""
import json
import os
import subprocess

from PIL import Image

import draw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
R = dict(at='2026-08-24 10:23', steps=9999, hr=87, res=.75, battery=90, wx=1, temp=18, rise='05:58', set='20:07',
         lat=484000000, lon=23000000)


def face(theme='#FF6A1F', **more):
    r = dict(R, **more)
    out = subprocess.run(['node', os.path.join(HERE, 'run-face.js'), ROOT, json.dumps(r)], capture_output=True, text=True,
                         check=True).stdout
    return draw.draw(os.path.join(ROOT, r.get('view', 'wf.html')), json.loads(out)['styles'], theme)


if __name__ == '__main__':
    pics = [face(), face(view='wf-lowp-q.html')]
    im = Image.new('RGB', (974, 494), (34, 34, 34))
    for i, p in enumerate(pics):
        im.paste(p, (14 + 480 * i, 14))
    im.save(os.path.join(HERE, 'sample.png'), optimize=True)

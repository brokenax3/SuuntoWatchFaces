"""Draws sample.png for the README from the face's own code. Needs Python 3, Pillow and Node.

  python make-samples.py"""
import json
import os
import subprocess

from PIL import Image

import draw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def face(view, *steps):
    out = subprocess.run(['node', os.path.join(HERE, 'run-face.js'), ROOT], input=json.dumps([dict(view=view, steps=steps)]),
                         capture_output=True, text=True, check=True).stdout
    return draw.draw(os.path.join(ROOT, view), json.loads(out)[0][-1]['styles'])


if __name__ == '__main__':
    pics = [face('wf.html', ['wake', '2026-12-25 09:42', 3240], ['frame'], ['frame'], ['frame']),
            face('wf.html', ['wake', '2026-12-25 21:58', 9400], ['settle']),
            face('wf-lowp-q.html', ['wake', '2026-12-25 21:58', 9400])]
    im = Image.new('RGB', (3 * 480 + 14, 494), (34, 34, 34))
    for i, p in enumerate(pics):
        im.paste(p, (14 + 480 * i, 14))
    im.save(os.path.join(HERE, 'sample.png'), optimize=True)

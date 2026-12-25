"""Writes map.txt, the dotted land map, from Natural Earth's 1:110m land outlines (public domain, naturalearthdata.com).
Only needed to change the map's size: map.txt is in the repository and can be edited by hand.

  python make-map.py ne_110m_land.geojson

The file is geojson/ne_110m_land.geojson of github.com/nvkelso/natural-earth-vector."""
import json
import os
import sys

from PIL import Image, ImageDraw

COLS, ROWS, NORTH, STEP = 60, 23, 81, 6                 # degrees to a dot; the first row is centred on 78 N
Z = 10                                                  # drawing pixels to a degree
SHARE = .24                                             # a dot is land from this share of its square on


def main():
    im = Image.new('L', (360 * Z, 180 * Z))
    d = ImageDraw.Draw(im)
    for f in json.load(open(sys.argv[1], encoding='utf8'))['features']:
        g = f['geometry']
        for poly in g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]:
            for k, ring in enumerate(poly):
                d.polygon([((x + 180) * Z, (90 - y) * Z) for x, y, *_ in ring], fill=0 if k else 255)
    rows = []
    for r in range(ROWS):
        s = ''
        for c in range(COLS):
            y = (90 - NORTH + r * STEP) * Z
            box = im.crop((c * STEP * Z, y, (c + 1) * STEP * Z, y + STEP * Z))
            s += '#' if box.histogram()[255] >= SHARE * (STEP * Z) ** 2 else '.'
        rows.append(s)
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'map.txt'), 'w').write('\n'.join(rows) + '\n')
    print('\n'.join(rows))


if __name__ == '__main__':
    main()

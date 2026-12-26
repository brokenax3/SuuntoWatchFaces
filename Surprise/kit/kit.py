"""What the five faces share: sheets of pictures, windows onto them, the three screens, the common part of the script.

A face is a folder with a face.py that makes a Face, fills it and calls write(). See ../README.md."""
import json
import os
import re
import subprocess

import numpy as np
from PIL import Image

import ink

HERE = os.path.dirname(os.path.abspath(__file__))
COMPILER = os.path.abspath(os.environ.get('FACE_COMPILER', os.path.join(HERE, '..', '..', '..', 'suunto-face-compiler')))


def kind(sheet):
    return getattr(sheet, 'kind', 'alpha2bit')


class Img:
    def __init__(self, src, x=0, y=0, id='', colour='', hidden=False):
        self.src, self.x, self.y, self.id, self.colour, self.hidden = src, x, y, id, colour, hidden

    def html(self, styles=None, colour=''):
        st = (styles or {}).get(self.id, {}) if styles is not None else {}
        hidden = st.get('visibility', 'HIDDEN' if self.hidden else 'VISIBLE') == 'HIDDEN'
        if styles is not None and hidden:
            return ''
        x, y = st.get('left', '%dpx' % -self.x), st.get('top', '%dpx' % -self.y)
        cls = self.colour and self.colour[0] != '#'
        return '<img %s%ssrc="%s" style="left:%s; top:%s;%s%s" />' % (
            'id="%s" ' % self.id if self.id and styles is None else '', 'class="%s" ' % self.colour if cls else '', self.src, x, y,
            ' color:%s;' % self.colour if self.colour and not cls else '', ' visibility:hidden;' if hidden else '')


class Win:
    """a window: whatever is in it shows only inside it"""

    def __init__(self, x, y, w, h, inner=(), id='', tap=''):
        self.x, self.y, self.w, self.h, self.id, self.tap = int(x), int(y), int(w), int(h), id, tap
        self.inner = list(inner) if isinstance(inner, (list, tuple)) else [inner]

    def html(self, styles=None, pad='  '):
        st = styles.get(self.id, {}) if styles is not None else {}
        if self.tap and styles is not None:
            return ''
        parts = [i.html(styles, pad + '  ') if isinstance(i, Win) else i.html(styles) for i in self.inner]
        parts = [p for p in parts if p]
        if styles is not None and (not parts or st.get('visibility') == 'HIDDEN'):
            return ''
        deep = any(isinstance(i, Win) for i in self.inner)
        return '%s<div %sstyle="left:%s; top:%s; width:%dpx; height:%dpx;"%s>%s</div>%s' % (
            pad, 'id="%s" ' % self.id if self.id and styles is None else '', st.get('left', '%dpx' % self.x),
            st.get('top', '%dpx' % self.y), self.w, self.h, ' onTap="%s"' % self.tap if self.tap else '',
            '\n' + '\n'.join(p.strip('\n') for p in parts) + '\n' + pad if deep else ''.join(parts), '')


class Sheet:
    """many small pictures in one image"""

    def __init__(self, face, name, width=480):
        self.face, self.name, self.width = face, name, width
        self.src = face.picture(name)
        self.items, self.at, self.done = [], {}, False
        face.sheets.append(self)

    def add(self, key, a):
        assert not self.done
        self.items.append((key, a))
        return key

    def column(self, arrays):
        """pictures of one size under each other"""
        self.sheet, self.done = np.vstack(arrays), True
        return self

    def pack(self):
        """each picture as high up as it fits; of a few widths and orders, the one with the least empty space"""
        best = None
        wide = max(a.shape[1] for _, a in self.items)
        for width in range(wide, self.width + 1, max(8, (self.width - wide) // 12)):
            for order in (lambda i: (-i[1].shape[0], -i[1].shape[1]), lambda i: (-i[1].shape[1], -i[1].shape[0]), lambda i: -i[1].size):
                sky, at = [0] * width, {}
                for key, a in sorted(self.items, key=order):
                    h, w = a.shape
                    y, x = min((max(sky[x:x + w]), x) for x in range(0, width - w + 1, 2))
                    at[key] = (x, y, w, h)
                    sky[x:x + w] = [y + h] * w
                size = max(q[0] + q[2] for q in at.values()) * max(sky)
                if best is None or size < best[0]:
                    best = (size, at)
        self.at = best[1]
        sheet = np.zeros((max(q[1] + q[3] for q in self.at.values()), max(q[0] + q[2] for q in self.at.values())))
        for key, a in self.items:
            X, Y, w, h = self.at[key]
            sheet[Y:Y + h, X:X + w] = a
        self.sheet, self.done = sheet, True
        return self

    def img(self, key, id='', colour='', hidden=False):
        x, y, _, _ = self.at[key]
        return Img(self.src, x, y, id, colour, hidden)


class Strip:
    """cells of one size in one row: the script slides it to show cell n"""

    def __init__(self, face, name, cells):
        self.src = face.picture(name)
        self.h, self.w = cells[0].shape
        assert all(c.shape == (self.h, self.w) for c in cells)
        self.sheet = np.hstack(cells)
        self.n = len(cells)
        face.sheets.append(self)

    def img(self, n, id='', colour='', hidden=False):
        return Img(self.src, self.w * n, 0, id, colour, hidden)

    def win(self, x, y, n, id='', colour='', hidden=False):
        return Win(x, y, self.w, self.h, self.img(n, id, colour, hidden))


class Paint:
    """a picture in full colour (c64): opaque, so whatever it covers is gone. rgb: height x width x 3.
    Between 13 and 50 colours: that is what images that work on the watch have."""
    kind = 'c64'

    def __init__(self, face, name, rgb):
        self.src, self.sheet = face.picture(name), np.asarray(rgb, 'uint8')
        n = len(np.unique(self.sheet.reshape(-1, 3), axis=0))
        assert 13 <= n <= 50 and self.sheet.shape[1] <= 480 and self.sheet.shape[0] * self.sheet.shape[1] <= 120000, (name, n, self.sheet.shape)
        face.sheets.append(self)

    def img(self, x=0, y=0, id='', hidden=False):
        return Img(self.src, x, y, id, '', hidden)


class Font(Strip):
    def __init__(self, face, name, chars, w, h, cell, pen, p=2.6, foot=0, narrow=()):
        g = ink.glyphs(p)
        g['I'] = [[(.5, 0), (.5, 1)], [(.16, 0), (.84, 0)], [(.16, 1), (.84, 1)]]      # wide, as every letter takes one cell
        self.chars, self.cell = chars, cell
        pad = int(np.ceil(pen / 2)) + 1
        out = []
        for c in chars:
            out.append(ink.stroke(ink.place(g[c], (cell - w) / 2, pad, w, h, step=2), cell, h + 2 * pad + foot, pen))
        self.pad = pad
        super().__init__(face, name, out)

    def line(self, pre, n, mid, y, colour):
        """n letter windows in a box, which txt() in the script centres on mid"""
        return Win(mid - n * self.w // 2, y, n * self.w, self.h,
                   [Win(i * self.w, 0, self.w, self.h, self.img(0, '%s%d' % (pre, i), colour, True)) for i in range(n)], id=pre + 'box')


class Face:
    def __init__(self, folder, id, tag, name, about, theme='orange'):
        self.folder, self.id, self.tag, self.name, self.about, self.theme = folder, id, tag, name, about, theme
        self.sheets, self.awake, self.asleep = [], [], []
        self.js, self.on, self.off, self.asleep_js, self.asleep_time = '', '', '', '', ''
        self.values = {}

    def picture(self, name):
        """The watch keeps all faces' images by name, and can show another face's image of the same name. So every name starts
        with the face's own tag: change its number whenever an image changes."""
        src = self.tag + name + '-q.png'
        assert len(src) <= 14, 'the editor takes at most 10 characters before .png'
        return src

    def fill(self, text):
        for k, v in self.values.items():
            text = text.replace('[[%s]]' % k, str(v))
        assert '[[' not in re.sub(r'\[\[\d|\[\[\'|\[\[-', '', text), re.findall(r'\[\[[A-Z]\w*', text)
        return text

    def write(self, sample=(10, 9, 7240)):
        f = self.folder
        for old in os.listdir(f):
            if old.endswith('-q.png') or old.endswith('.wfa'):
                os.remove(os.path.join(f, old))
        for s in self.sheets:
            if kind(s) == 'c64':
                Image.fromarray(s.sheet).save(os.path.join(f, s.src), optimize=True)
            else:
                ink.png(s.sheet, os.path.join(f, s.src))
        head = '<!-- WATCH FACE%s : %s\n     Written by face.py: change that, not this file. -->\n'
        common = open(os.path.join(HERE, 'common.js'), encoding='utf8').read()
        wf = head % ('', self.name.upper()) + (
            '<uiView id="wf" class="t-base css-cc" style="performance:high;postpone-rendering:true;"\n  onLoad="\n' + self.fill(common + self.js) +
            '\n  "\n  onActivate="\n' + self.fill(self.on) +
            "\n    // time first, so that a failing request can't blank it\n"
            "    $.get('/Dev/Time/LocalTime/Min', onTime);\n    $.subscribe('/Dev/Time/LocalTime/Min', onTime);\n"
            "    if (STEPS < 0) onSteps(0);\n"
            "    $.get('/Activity/ActivityMonitor/StepsCount', onSteps);\n    $.subscribe('/Activity/ActivityMonitor/StepsCount', onSteps);\n" +
            ''.join("    $.get('%s', %s);\n    $.subscribe('%s', %s);\n" % (p, g, p, g) for p, g in getattr(self, 'asks', ())) +
            '  "\n  onDeactivate="\n    animEnd();\n' + self.fill(self.off) + '\n  ">\n\n  <import src="#c-helper" />\n\n' +
            '\n'.join(w.html() for w in self.awake) +
            '\n\n  <:statusIcons style="#positionStyle{top:%dpx;left:%dpx;}" />\n' % getattr(self, 'icons', (6, 218)) +
            '  <img src="fullscreen-mask.png" id="circ-mask" class="c-black" style="visibility:hidden;" />\n</uiView>\n')
        lowp = head % (' ALWAYS-ON', self.name.upper()) + (
            '<uiView id="wf-lowp" class="t-base" touchEnabled="false" triggerBacklight="false" crownEnabled="false"\n  onLoad="\n' +
            self.fill(open(os.path.join(HERE, 'asleep.js'), encoding='utf8').read() + self.asleep_js) +
            '\n  "\n  onActivate="\n    $.subscribe(\'/Dev/Time/LocalTime/Min\', function(v) {\n      if (!v) return;\n      onTime(v);\n      move();\n%s' % ('      ' + self.asleep_time + '\n' if self.asleep_time else '') + '    });\n' +
            '  ">\n\n  <import src="#c-helper-lowp" />\n\n  <div id="aodcontent" style="width:100%;height:100%;">\n' +
            '\n'.join(w.html(pad='    ') for w in self.asleep) +
            '\n    <:statusIcons aod="true" style="#positionStyle{top:%dpx;left:%dpx;}" />\n  </div>\n</uiView>\n' % getattr(self, 'icons_asleep', (400, 218)))
        write = lambda n, t: open(os.path.join(f, n), 'w', encoding='utf8').write(t)
        write('wf.html', wf)
        write('wf-lowp-q.html', lowp)
        preview = lambda styles: head % (' PICKER', self.name.upper()) + (
            '<uiView id="wf-preview" class="t-base" style="performance:high;postpone-rendering:true;">\n' +
            '\n'.join(p for p in (w.html(styles) for w in self.awake) if p) + '\n</uiView>\n')
        write('wf-preview-q.html', preview({}))
        write('main.js', open(os.path.join(HERE, 'main.js')).read())
        json.dump({'dial_name': self.name, 'dial_description': self.about}, open(os.path.join(f, 'en.json'), 'w'), indent=2)
        manifest = {
            'name': '{{dial_name}}', 'version': '1.0', 'author': 'Me', 'description': '{{dial_description}}',
            'type': 'watchface', 'usage': 'watchface',
            'watchface': {'id': self.id, 'buildTarget': [{'variant': v, 'isDefault': v == 'Ulsan'} for v in ('Porvoo', 'Tianjin', 'Ulsan', 'Wismar')]},
            'modificationTime': 1798217000,
            'template': [{'name': n, 'displays': ['q']} for n in ('wf.html', 'wf-lowp-q.html', 'wf-preview-q.html')],
            'image': [{'name': s.src, 'type': kind(s)} for s in self.sheets],
            'complications': [], 'capabilityRequirements': ['feat_zappwf_v5'], 'defaultTheme': self.theme}
        json.dump(manifest, open(os.path.join(f, 'manifest.json'), 'w'), indent=2)
        # the picker shows the face as its own script leaves it at a sample time
        out = subprocess.run(['node', os.path.join(HERE, 'styles.js'), f, *map(str, sample)], capture_output=True, text=True,
                             env={**os.environ, 'FACE_COMPILER': COMPILER})
        assert not out.returncode, out.stderr[-3000:]
        write('wf-preview-q.html', preview(json.loads(out.stdout)))
        px = sum(s.sheet.size for s in self.sheets if kind(s) != 'c64')
        print('%s: %d images, %d KB, %d windows' % (self.name, len(self.sheets), px // 4000, wf.count('<img ')))

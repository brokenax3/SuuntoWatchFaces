# Suunto watch faces: documentation

These notes cover making custom SuuntoPlus watch faces for a **Suunto Race S** (466 × 466 AMOLED,
display id `q`). Everything in them was confirmed on a real watch while building `DotMatrix/`.

| Document | Read it when |
| --- | --- |
| [enabling-watch-faces.md](enabling-watch-faces.md) | Setting up a machine, or after the SuuntoPlus Editor updates. Covers the editor change and the project files needed before a face shows up at all. |
| [crashes-and-pitfalls.md](crashes-and-pitfalls.md) | A face crashes the watch, shows a blank screen, shows garbled characters, or feels laggy. |
| [ai-agent-guide.md](ai-agent-guide.md) | Before asking an AI agent to create or change a watch face. Give the agent this file first. |
| [tags.md](tags.md) | Adding a face. Covers the tags a face can have and where they go. |

`DotMatrix/README.md` documents that face in detail: its layout, images and data paths.
`DotMatrix/` is also the best starting point for a new face, because every technique in it has been
tested on the watch.

## Mock-up pictures

`docs/tools/` draws a PNG of any face in this repository from its own `wf.html`, its image strips and sample
data, the way the README pictures are made (Node and Python 3 with Pillow):

```
node docs/tools/run-face.js DotMatrix 23:18 > styles.json
python docs/tools/draw-face.py DotMatrix styles.json DotMatrix/mockup/sample.png F57F3F
```

The last argument is the theme colour that `t-color` images take. The sample data is in `run-face.js`; add a
path there when a face reads one that isn't listed.


# Block island watch face (Suunto Race S)

A small island built from blocks for the Suunto Race S (466 × 466 AMOLED, display id `q`). It starts as bare land each
day, and every 1,000 steps adds something. An explorer lives on it.

![The explorer walking at 9:41, fishing at 15:41 and by the campfire at 21:15](mockup/moving.gif)

*Mock-ups drawn by `mockup/draw.py` from the face's own code and sample data, not photos of the watch. On the watch the
movement plays for about 3.6 seconds after a wake or a tap, then stops.*

- **The island** gains a tree, flowers, a path, hut walls, the roof, crops, a waterfall, a blossom tree, a tower and the
  tower's lamp, one for each 1,000 steps up to 10,000.
- **The explorer** walks and waves from 7:00, fishes from 13:00 and sits by the campfire from 19:00 to 7:00.
- **The sky:** a sun block crosses from 7:00 to 19:00, a moon block from 19:00 to 7:00. At night the land is dark and the
  windows and the lamp are lit.
- **Time**, **date** and **steps**, the steps and the foot of the time in the theme colour.
- **Always-on display:** the time and the island as dotted outlines, nothing moving, shifted to a new spot each minute.

![The eleven stages, and an early morning](mockup/stages.png)

All the art was drawn for this face.

Watch face id and app id `zwisle01`, its own, so it replaces nothing. A sync with the Suunto phone app may remove it.

## Made for the OLED screen

A black pixel gives off no light, so the background is pure black and the rock under the island fades into it.
Highest values from `mockup/check-face.py`, green theme:

| View | Light, of an all-white screen | Pixels on |
| --- | --- | --- |
| Day | 7.9 % | 28 % |
| Night | 7.3 % | 28 % |
| Always-on | 0.65 % | 3.7 % |

These are counts from the pictures, not battery measurements.

## Files

| File | What it is |
| --- | --- |
| `manifest.json` | App type `watchface`, templates, 4 `c64` and 8 `alpha2bit` images, an empty `complications` list |
| `main.js` | Chooses the view: `wf`, `wf-lowp-q` (always-on) or `wf-preview-q` (face picker) |
| `wf.html`, `wf-lowp-q.html`, `wf-preview-q.html` | The three views, written by `mockup/build-wf.py`: don't edit them |
| `en.json` | Name and description |
| `zwisle01-q-en.wfa` | The built face, ready to send to the watch |
| `*-q.png` | The images, listed at the top of `mockup/make-images.py` |
| `mockup/island.py` | The island and what each stage adds. Change the land here |
| `mockup/explorer.py` | The explorer: figure, colours, three things to do with three frames each, and where |
| `mockup/blocks.py`, `mockup/pixels.py` | Draw the blocks; the font and the time digits (from Deep dive) |
| `mockup/make-images.py`, `mockup/build-wf.py`, `mockup/template-*.html` | Draw the images; write the views from the script and layout. `layout.json` passes the place of each tile from the first to the second |
| `mockup/check-face.py` | Checks the face against the known Race S limits, and its picture against the art in 325 situations |
| `mockup/run-face.js`, `mockup/draw.py`, `mockup/make-samples.py` | Run a view with sample data, draw it, draw this page's pictures |

After changing the art or layout:

```
cd mockup
python make-images.py
python build-wf.py
python check-face.py
python make-samples.py
```

## How it's drawn

- **The island** is one picture of the bare land and small tiles for what each 1,000 steps adds, a set for day and one for
  night. No full-screen image or fill.
- **A tile holds its own background**, so the base and the tiles of a set share one table of 60 colours. With separate
  ones, a tile would show as a rectangle.
- **The explorer** has to be see-through round the edges, which `c64` images here aren't. So it's an `alpha2bit` image with
  a row for each colour, shown by seven windows on top of each other: black first, then hat, coat, skin, scarf, pack and
  pale. The three levels of `alpha2bit` over the black give the three shades of a block.
- **The movement** changes only the explorer and, from 7,000 steps, the waterfall: 12 steps, 300 ms apart, with the timer
  code of the Pip-Boy face's mascot.

- **File names of its own:** every image starts with `isl2` (`TAG` in `mockup/blocks.py`). On the watch, the first version
  showed the Pip-Boy face's `big-q.png` in place of its own image of the same name: other digits over the time. Give the
  tag a new number with every version that changes an image.
- **Dark shades:** in a photo of the watch at night, anything under about 40 of 255 showed as black, and the soil was
  gone. So `lift` in `mockup/blocks.py` raises the darkest shades of the land.

It asks for two readings only, `/Dev/Time/LocalTime/Min` and `/Activity/ActivityMonitor/StepsCount`.

## Tried on the watch

The first version ran on the watch on 26 Dec 2026: the island, explorer, moon, date and steps showed as drawn, but the time
had the wrong digits (see File names above). This version isn't tried yet. Look for:

1. **The time:** white digits with a coloured edge, the same shapes in both.
2. **Wake and animation:** no stutter, and it stops after a few seconds.
3. **The tiles:** no rectangles round the hut, tree or tower.
4. **Always-on:** the island's outline has as many parts as your steps have earned.

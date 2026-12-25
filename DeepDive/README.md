# Deep dive watch face (Suunto Race S)

A pixel-art dive for the Suunto Race S (466 × 466 AMOLED, display id `q`). Every step takes you one metre deeper, and
every 1,000 m brings a new sea creature, down to the sea floor at 10,000.

![Mock-up on 25 Dec at 18:42 with 6,420 steps: the octopus, the depth scale and the time, with the always-on view beside it](mockup/sample.png)

*Mock-ups drawn by `mockup/draw.py` from the face's own code and sample data, not photos of the watch.*

- **The creature** changes at each 1,000 steps. All were drawn for this face, and each one's kind has been found at the
  depth where it first appears.
- **The depth scale** on the left runs from 0 to 10,000 m, with a mark every 200 m and a long one every 1,000 m. It lights
  down to the pointer in the theme colour.
- **Time**, **date**, **depth** (your steps, in metres) and the creature's **name** under it.
- **Always-on display:** the time and the creature as outlines in the theme colour, moved to a new spot each minute.
- Past 10,000 steps the sea cucumber stays and the number goes on counting.

![All eleven creatures at different step counts and theme colours](mockup/creatures.png)

| From (steps = m) | Creature | Known depth of its kind |
| --- | --- | --- |
| 0 | Turtle | surface |
| 1,000 | Jellyfish | crown jellyfish *Atolla*, 1,000–4,000 m ([WHOI](https://www.whoi.edu/ocean-learning-hub/ocean-facts/atolla-jellyfish)) |
| 2,000 | Anglerfish | humpback anglerfish, 100–4,500 m ([FishBase](https://fishbase.se/summary/2292)) |
| 3,000 | Gulper eel | 500–7,625 m, mostly shallower ([FishBase](https://www.fishbase.se/summary/4526)) |
| 4,000 | Tripodfish | 878–4,720 m ([FishBase](https://www.fishbase.se/summary/9136)) |
| 5,000 | Sea pig | *Scotoplanes*, 1,200–5,000 m ([Wikipedia](https://www.wikiwand.com/en/articles/Scotoplanes)) |
| 6,000 | Octopus | *Grimpoteuthis*, filmed at 6,957 m ([Phys.org](https://phys.org/news/2020-06-footage-captured-cephalopod-deepest-ocean.html)) |
| 7,000 | Shrimp | *Benthesicymus crenatus*, filmed at 7,703 m ([Guinness World Records](https://www.guinnessworldrecords.com/world-records/626036-deepest-decapod)) |
| 8,000 | Snailfish | filmed at 8,336 m ([Natural History Museum](https://nhm.ac.uk/discover/news/2023/april/deepest-ever-fish-filmed-depth-8336-metres.html)) |
| 9,000 | Amphipod | seen in the Challenger Deep, about 11,000 m ([Phys.org](https://phys.org/news/2013-02-vibrant-marine-life-extreme-ocean.pdf)) |
| 10,000 | Sea cucumber | seen in the Challenger Deep, about 11,000 m (same report) |

Watch face id and app id `zwxa3h01`, the official Race 2 face's, so it **replaces whatever is installed under that id**:
Race 2, Dot Matrix or Fallout Pip-Boy (see [Phone sync](#phone-sync)).

## Files

| File | What it is |
| --- | --- |
| `manifest.json` | App type `watchface`, templates, 6 `c64` and 8 `alpha2bit` images, an empty `complications` list |
| `main.js` | Chooses the view: `wf`, `wf-lowp-q` (always-on) or `wf-preview-q` (face picker) |
| `wf.html`, `wf-lowp-q.html`, `wf-preview-q.html` | The three views, written by `mockup/build-wf.py`: don't edit them |
| `en.json` | Name and description |
| `zwxa3h01-q-en.wfa` | The built face, ready to send to the watch |
| `*-q.png` | The images, listed at the top of `mockup/make-images.py` |
| `mockup/creatures.py` | The creatures, their order and names. Change one here |
| `mockup/pixels.py` | The font, the time digits and the drawing tools |
| `mockup/make-images.py`, `mockup/build-wf.py`, `mockup/template-*.html` | Draw the images; write the views from the script and layout |
| `mockup/check-face.py` | Checks the face against the known Race S limits and runs it on 96 mixes of time, date and steps |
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

Image strips in small clipping windows, as in the other faces: no canvas, no full-screen image or fill, no animation.

- **Creatures** are full-colour `c64` images like Nuka-Cola's, two to an image, 240 × 159 px each, one shown at a time.
- **Time** is two layers: the digit in the theme colour, and over it the white one, which gets see-through towards the foot.
- **Scale:** one image seen through ten windows in the theme colour for the finished thousands, dim ones for the rest, and
  five small windows moved into place for the current one.

It asks for two readings only, `/Dev/Time/LocalTime/Min` and `/Activity/ActivityMonitor/StepsCount`, both used by the
other faces.

## Not yet tried on the watch

Built on 25 Dec 2026 and checked with `mockup/check-face.py`, but not yet run on the watch. When you first install it,
look for:

1. **The scale:** the lit marks should sit exactly on the dim ones, with the pointer at the last lit one.
2. **Always-on:** no other face here reads the steps in that view. If the watch doesn't answer there, the time still
   shows and the creature's outline is missing.
3. **Speed** when waking and when the creature changes.

## Building and installing

As DotMatrix (see `../DotMatrix/README.md` and `../docs/enabling-watch-faces.md`), with app id `zwxa3h01`, so the
file gets the name Face Sender looks for:

```
--appID zwxa3h01 --input <this folder> --output <build folder>
```

### Phone sync

The Suunto phone app removes side-loaded faces with their own id on the next sync. Built under the official Race 2 id,
as Dot Matrix is, the face should stay (see `../DotMatrix/README.md`); that hasn't been tried with this face yet. Only one
face can hold the id at a time. The official Race 2 bundle is in `../Race2/zwxa3h01.wfa`.

**Remove the face installed under this id from the watch before sending this one:** installing over it doesn't refresh it
in place. Face Sender does that itself.

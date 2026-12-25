# Bowl watch face (Suunto Race S)

Your steps pile up as falling blocks in the bowl of the round screen, for the Suunto Race S (466 × 466 AMOLED, display id
`q`).

![Mock-ups: a piece falling at 3,240 steps, the pile at 9,400, and the always-on view](mockup/sample.png)

*Mock-ups drawn by `mockup/draw.py` from the face's own code and sample data, not photos of the watch.*

- **The pile:** a piece for each 250 steps. The 40th, at 10,000 steps, fills the bowl. The newest three are bright, the
  others dark with a light top.
- **The fall:** the newest piece drops in on a wake, and each new one when you earn it while the screen is on. A tap on the
  pile drops the newest three again. A piece takes about 0.4 s. The time is there at once.
- **Above it:** date, time and steps.
- **Always-on display:** the time as thin, dim outlines and the top line of the pile, moved to a new spot each minute.

The pieces (2, 3 and 5 squares), their colours and the lettering were drawn for this face.

Watch face id and app id `zwbowl01`, its own, so it replaces nothing. A sync with the Suunto phone app can remove it (see
[enabling-watch-faces.md](../docs/enabling-watch-faces.md)).

This is the optimised version: same look, less drawn. See [OPTIMISED.md](../OPTIMISED.md) for how it's built.

## Files

| File | What it is |
| --- | --- |
| `manifest.json`, `main.js`, `en.json` | App type `watchface`, the choice of view, name and description |
| `wf.html`, `wf-lowp-q.html`, `wf-preview-q.html` | The three views, written by `mockup/build-wf.py`: don't edit them |
| `zwbowl01-q-en.wfa` | The built face, ready to send to the watch |
| `bwl2o*-q.png` | The images, listed at the top of `mockup/make-images.py` |
| `mockup/art.py` | The pile and the order its pieces land in, the colours, the digits. Change them here |
| `mockup/make-images.py`, `mockup/build-wf.py`, `mockup/template-*.html` | Draw the images; write the views from the script and layout |
| `mockup/check-face.py` | Checks the face against the known Race S limits, and runs it on every minute of a day and every pile |
| `mockup/run-face.js`, `mockup/draw.py`, `mockup/make-samples.py` | Run a view with sample data, draw it, draw this page's picture |

After changing the art or layout, in `mockup`: `python make-images.py`, `python build-wf.py`, `python check-face.py`,
`python make-samples.py`.

## How it's drawn

- One window for each piece, all on one image that holds every shape twice, dark and bright. A falling piece is its window
  moved, one or two pieces a frame.
- The pile only changes when a piece is earned. A later wake sets about ten styles; the first one sets up the whole pile.
- No canvas, no full-screen image or fill. The background is the black screen itself.
- It asks for two readings only, `/Dev/Time/LocalTime/Min` and `/Activity/ActivityMonitor/StepsCount`.

Light, worked out from the mock-ups as a share of a fully white screen: 3 to 5 % at 0 steps and 6 to 8 % at 10,000 awake,
about 0.5 % always-on.

Every image name starts with `bwl2o` (`TAG` in `mockup/art.py`). The watch can show another face's image that has the same
name, as Block island showed on 25 Dec 2026, so `check-face.py` fails on a name that any other face uses. Give `TAG` a new number whenever an image changes.

## Not yet tried on the watch

Checked with `mockup/check-face.py` only. When you first install it, look for the fall (smooth, ending flat on the pile), the
first wake (it sets up as many as 40 pieces), and the top line of the pile in always-on: no face has read the steps in that
view on the watch yet, and without them only the line would be missing.

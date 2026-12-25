# Drop watch face (Suunto Race S)

The time built from falling blocks, for the Suunto Race S (466 × 466 AMOLED, display id `q`).

![Mock-up at 18:42 with 6,420 steps: the last digit falling in, the finished time, and the always-on view](mockup/sample.png)

*Mock-ups drawn by `mockup/draw.py` from the face's own code and sample data, not photos of the watch.*

- **Time:** hours over minutes. Each digit is three pieces that drop in one after the other.
- **The fall** takes about 0.6 s: the last digit on a wake, the digits that change when the minute does, and all four when
  you tap the time. The first three digits are there at once on a wake.
- **Left:** weekday and day of the month. **Right:** steps, and ten squares, one for each 1,000 steps.
- **Always-on display:** the digits as thin, dim outlines, moved to a new spot each minute. Nothing else is lit.

The pieces (2, 3 and 5 squares), their colours and the lettering were drawn for this face.

Watch face id and app id `zwdrop01`, its own, so it replaces nothing. A sync with the Suunto phone app can remove it (see
[enabling-watch-faces.md](../docs/enabling-watch-faces.md)).

This is the optimised version: same look, less drawn. See [OPTIMISED.md](../OPTIMISED.md) for how it's built.

## Files

| File | What it is |
| --- | --- |
| `manifest.json`, `main.js`, `en.json` | App type `watchface`, the choice of view, name and description |
| `wf.html`, `wf-lowp-q.html`, `wf-preview-q.html` | The three views, written by `mockup/build-wf.py`: don't edit them |
| `zwdrop01-q-en.wfa` | The built face, ready to send to the watch |
| `drp2o*-q.png` | The images, listed at the top of `mockup/make-images.py` |
| `mockup/art.py` | The digits and their pieces, the colours, the lettering. Change them here |
| `mockup/make-images.py`, `mockup/build-wf.py`, `mockup/template-*.html` | Draw the images; write the views from the script and layout |
| `mockup/check-face.py` | Checks the face against the known Race S limits, and runs it on every minute of a day |
| `mockup/run-face.js`, `mockup/draw.py`, `mockup/make-samples.py` | Run a view with sample data, draw it, draw this page's picture |

After changing the art or layout, in `mockup`: `python make-images.py`, `python build-wf.py`, `python check-face.py`,
`python make-samples.py`.

## How it's drawn

- Each place has a window for each piece of each digit that it can show, only as large as that piece. Three of them are
  shown at a time. Moving a window down drops its piece, so the fall moves one or two windows a frame (eight after a tap).
- No canvas, no full-screen image or fill. The background is the black screen itself.
- White `alpha2bit` images, coloured in the views.
- It asks for two readings only, `/Dev/Time/LocalTime/Min` and `/Activity/ActivityMonitor/StepsCount`.

Light, worked out from the mock-ups at 10,320 steps as a share of a fully white screen: 6 to 9 % awake, about 0.5 % always-on.

Every image name starts with `drp2o` (`TAG` in `mockup/art.py`). The watch can show another face's image that has the same
name, as Block island showed on 25 Dec 2026, so `check-face.py` fails on a name that any other face uses. Give `TAG` a new number whenever an image changes.

## Not yet tried on the watch

Checked with `mockup/check-face.py` only. When you first install it, look for the fall (smooth, and always ending in a whole
digit), the outlines in always-on (bright enough to read), and the step squares.

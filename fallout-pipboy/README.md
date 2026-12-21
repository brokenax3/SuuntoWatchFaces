# Fallout Pip-Boy watch face (Suunto Race S)

A SuuntoPlus watch face for the Suunto Race S (466 × 466 AMOLED, display id `q`) that looks like an old
CRT wrist computer in the accent colour you pick on the watch (green gives the phosphor look): glowing terminal type with scan lines, a screen that glows in the middle and fades
at the edges, and a Vault Boy mascot in the middle whose pose follows your body resources, drawn in the accent
colour like everything else. The right-hand readings sit straight on the screen, and the sun times in a dark
framed panel below everything.

![Mock-ups at body resources 95 %, 68 %, 45 %, 22 %, 8 % and 0 %: the mascot flexing, giving a thumbs up, hands on hips, slumped, bandaged and finally a gravestone](mockup/sample.png)

*Mock-up drawn by `mockup/make-mockup.py` from the face's own code and sample data, not a photo of the watch.*

- **Left edge:** a column of scale ticks
- **Top:** system status icons, the date (`MON 21.12`), then the clock mode (`24H` / `12H`) on the left and
  heart rate on the right (experimental, see below), above a thin header line
- **Left:** steps, then the time in tall block digits, hours above minutes
- **Middle:** the Vault Boy mascot, centred on the screen in a 200 × 252 window (x 133–333, between the header
  line and the sun times), whose pose follows your body resources: flexing at 88 % or more, a thumbs up at
  62–87 %, hands on hips at 37–61 %, slumped at 18–36 %, bandaged at 5–17 %, and a gravestone under 5 %. The
  thresholds sit between the labels on the source art (100 / 75 / 50 / 25 / 10 / 0 %). Without a resources
  reading it cycles normal / high / low. A tap shows the next pose until the minute changes.
- **Right:** weather icon with today's high and low, `TEMP`, and `GOAL` (% of your daily step target) with a bar
- **Bottom:** sunrise (arrow up) and sunset (arrow down) side by side in a framed panel below the clock, the mascot
  and the readings, then a continuous `RES` bar for your body resources in a thin frame. A small Vault-Tec mark
  (a lightning bolt in a circle) sits below the clock, centred under the `24H` label
- **Always-on display:** plain time in the theme colour and the watch's own font, moved a little each minute (as DotMatrix)

Package id `zwphos01`, app id `phosph01`, its own ids rather than an official face's, so it doesn't replace
anything on the watch. That also means the phone app removes it on sync; see
[DotMatrix's notes](../DotMatrix/README.md#surviving-a-phone-sync) for the official-id workaround.

The face was renamed from *Phosphor* (folder `fallout-pipboy`); the package and app ids are unchanged, so it
still installs and updates as before.

## Files

| File | What it is |
| --- | --- |
| `manifest.json` | App type `watchface`, templates, images (all `alpha2bit`), empty `complications`, default theme green |
| `main.js` | Chooses the view (same as DotMatrix) |
| `wf.html` | The face |
| `wf-lowp-q.html` | Always-on view |
| `wf-preview-q.html` | Thumbnail in the face picker |
| `en.json` | Name and description |
| `*-q.png` | Image strips, made by `mockup/make-images.py` (don't edit by hand) |
| `mockup/make-images.py` | Draws every strip (Python 3 + Pillow) |
| `mockup/mascot-strip.jpeg` | The supplied Vault Boy sprite strip the mascot is cut from |
| `mockup/fonts/` | Monofonto, Typodermic Desktop EULA (the PDF is next to it), as on a Pip-Boy terminal |
| `mockup/run-face.js` | Runs `wf.html`'s own JavaScript in Node with sample data and prints the styles it sets |
| `mockup/make-mockup.py` | Draws a mock-up PNG from `wf.html`'s windows and those styles |
| `mockup/check-face.py` | Checks the face against what DotMatrix found the build and watch accept (see below) |

To preview after a change:

```
cd mockup
python make-images.py
node run-face.js 11:09 1 1 62 > styles.json  (time, weather type 0-8, 24 h clock 1/0, body resources %)
python make-mockup.py styles.json preview.png
```

### Images

All white on transparent, with only 4 opacity levels so `alpha2bit` loses nothing. Levels are rounded rather
than dithered (a dotted dither pattern looked grainy on the watch); only the screen glow spreads its in-between
levels over whole pixel rows. The glow round type is kept thin and the time digits have no scan lines: on the
watch a wide glow rounded to the dimmest level showed as a hard outline, and the stripes made the digits look soft. The whole layout is 8 % larger than the first version, scaled about the centre and moved up 6 px so the gaps above and below match. The blocks around the mascot then move out until what they can light is 7 px from the round screen's edge (the generator works this out from the images), each block on its own, so the right-hand column follows the curve of the bezel: the clock 13 px left (and 6 up), steps 7 px left, TEMP and GOAL 21 px right, the goal bar 17 px right, the sun times and RES row 16 px down. The date, header and weather row were already at the edge. A window's empty corners may hang over the edge; `check-face.py` checks the lit part. Type is anti-aliased and gets a soft glow; the time digits and the screen also get
scan lines (every third pixel row dimmer).

| Image | Cells | Used for |
| --- | --- | --- |
| `bg-q.png` | 466 × 466 | The screen: faint scan lines (every 4th pixel row in the middle, every 8th further out, none at the edge) at opacity 1/3, with every fixed dim part baked in one level below the bright text: header line, scale ticks, sun frame, RES frame, the `TEMP`, `GOAL` and `RES` labels and the walking figure. Their places are in `mockup/screen-layout.json`, written with `wf.html` |
| `big-q.png` | 10 × (69 × 103) | Time digits 0–9 (Monofonto, thin glow, no scan lines) |
| `med-q.png` | 49 × (22 × 35) | Steps, heart rate, temperature, goal % (Monofonto, wide glyphs squeezed to the cell) |
| `sml-q.png` | 49 × (16 × 26) | Date, today's high, sun times (Monofonto) |
| `sml-d-q.png` | 49 × (16 × 26) | `sml-q.png` one alpha level dimmer, for `24H`/`12H` and today's low |
| `wx-q.png` | 10 × (37 × 37) | Weather types 0–8 (same drawings as DotMatrix), 9 = no data |
| `bat-q.png` | 220 × 24 | Body resources bar: a full 110 px bar, then 110 px of nothing. It slides in a 110 px window (left = −(110 − resources px)), so the bar grows continuously, 1.1 px per %. The RES row is centred and narrower than the sun row, since the circle narrows there |
| `goal-q.png` | 6 × (82 × 16) | Step goal bar, 0–5 lit segments, one per 20 % |
| `bot-q.png` | 6 × (200 × 252) | The Vault Boy mascot, cut from `mockup/mascot-strip.jpeg` by `make-images.py`: full, high, normal, low, critical, dead |

`med-q.png` and `sml-q.png` cells: 0–9 digits, 10–35 A–Z, 36 `:`, 37 blank, 38 `-`, 39 degree sign, 40 `%`,
41 `/`, 42 `>`, 43 `.`, 44 arrow up, 45 arrow down, 46 heart, 47 walking figure, 48 block, 49 Vault-Tec mark.
In `wf.html` strings the symbols are written `~` degree, `^` arrow up, `_` arrow down, `*` heart, `@` walking
figure, `#` block, `!` Vault-Tec.

**Size:** stored as alpha2bit the images take about 159 KB, about three times DotMatrix's; the screen image alone is
54 KB. If the face is slow or runs out of memory, delete the `<img id="crt" ...>` line in `wf.html` (and
`bg-q.png` from the manifest) first: the face still works on the plain dark background.

### Colour

Every image has class `t-color` and no colour of its own, so the accent colour you pick for the face on the watch
colours all of it (green gives the phosphor look; the default theme is green). The images are white, so a part
can't take a second colour: the dim parts are dim in the images instead. Fixed ones (lines, frames, ticks, labels,
the walking figure) are baked into `bg-q.png`, and changing dim text uses `sml-d-q.png`. The only `<div>` with a
colour is the black background. Preview it in another colour with
`python make-mockup.py styles.json preview.png FF8A1F`.

The mascot is white on transparent like everything else, so it takes the accent colour too. Its dark suit, blonde
hair and yellow trim were drawn in different colours in the source art; those become different opacity levels, so
the mascot still reads as shaded rather than a flat silhouette.

## Data

| Path | Used for | Seen working in |
| --- | --- | --- |
| `/Dev/Time/LocalTime/Min` | Time, date, mascot's pose | DotMatrix |
| `/Activity/ActivityMonitor/StepsCount` | Steps, goal % | DotMatrix |
| `/Settings/User/Target/Steps` | Daily step target, for the goal % and bar | Grid WF |
| `/Weather/Current/ValidWeatherData.weatherType` / `.temp` | Weather icon, temperature | DotMatrix |
| `/Weather/Future/0` … `11.temp` | Today's high / low (with the current temperature), refreshed each hour, one request at a time | A community face (Grid WF for the Vertical 2) |
| `/Outdoor/Sunrise/Today`, `/Outdoor/Sunset/Today` | Today's sunrise and sunset | Grid WF |
| `/Activity/TrainingLab/StressBalance` | Body resources (0–1 or 0–100): the `RES` bar and the mascot's pose | Grid WF, which labels it RES |
| `/Hrv/RecoveryData` (`recovery`) | Fallback for body resources | Grid WF |
| `/Activity/Move/-1/HeartRate/Current` | Heart rate | Sports apps during exercise only. **On the Race S face it shows `--`**: it doesn't work here |

**Heart rate:** no watch face seen so far reads heart rate, and DotMatrix found that an unknown data path can
stop the rest of `onActivate`. So it is requested **last**: if the watch rejects it, only the heart rate stays at
`--`. To leave it out, set `HR_ON = 0` at the top of `wf.html`'s `onLoad`. If the watch reports something
other than Hz (values under 5 are taken as Hz and multiplied by 60), adjust `onHr`.

**Not available:** a UV index. No data path for it has turned up, so the face doesn't show one.

## Power

On AMOLED, only lit pixels draw power, roughly in proportion to their light. Measured on the mock-up, the screen
glow (`bg-q.png`) was about **23 %** of the face's light at its first strength. It was dimmed to about half, and the scan lines were
later spaced out to every 4th row (every 8th further out), which roughly halves its light again. The
full face only shows for the seconds after you raise your wrist; the always-on view is plain dim time either way.
So removing the glow altogether would cut the display's light-dependent draw by roughly another eighth while the face is up, which
over a day is likely too small to notice. The scan lines in the type *remove* light, so dropping them
would use slightly more power, not less.

## Building and installing

The same as DotMatrix (see its README for the editor patch and the command line), with app id `phosph01`:

```
"%LOCALAPPDATA%\Programs\Microsoft VS Code\Code.exe" "%USERPROFILE%\.vscode\extensions\suunto.suuntoplus-editor-1.45.0\node_modules\@suunto-internal\suuntoplus-tools\bin\build-app.js" --appID phosph01 --input <this folder> --output <build folder>
```

(with `set ELECTRON_RUN_AS_NODE=1` first). Push it to the watch from VS Code.

## Checks

`python mockup/check-face.py` checks what can be checked without the watch, using DotMatrix's findings: manifest
images and templates match the files, `complications` is `[]`, ids are unique and don't clash with Suunto's parts,
the script has no regular expressions, bitwise operators, `toString()` or `isNaN`, every position is in px, every
window sits on the round screen, and every strip offset the script sets (at many times of day, both clock modes,
several weather types) lands on a whole cell inside its strip. It also lists the data paths, the number of
subscriptions (10) and the image memory.

## Tried on the watch (Race S, 21 Dec 2026)

It builds and runs. The inline green colours, the screen glow, date, steps, weather and today's high/low, step
goal, sunrise/sunset and body resources all show. Heart rate shows `--`, so that path doesn't work in a face.

## Not tried on the watch yet

- This larger version (about 159 KB of images)
- The accent colour on every part (before, the colours were fixed in the face)
- The mascot tinted with the accent colour (it used to be a full-colour `c64` image). Its shading comes from
  luminance, so a very dark accent could make the dark suit hard to see; the fallback is to lighten the mascot's
  cut-out (`lo`/`hi` in `mascot_cells()`)
- The status icons moved to the top (`top:20px`)

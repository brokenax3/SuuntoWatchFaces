# Fallout Pip-Boy watch face (Suunto Race S)

A SuuntoPlus watch face for the Suunto Race S (466 × 466 AMOLED, display id `q`) that looks like an old
CRT wrist computer in the accent colour you pick on the watch (green gives the phosphor look): glowing terminal type with scan lines, a screen that glows in the middle and fades
at the edges, and an animated Vault Boy mascot in the middle whose pose follows your body resources, drawn in
the accent colour like everything else. The right-hand readings sit straight on the screen, and the sun times
in a dark framed panel below everything.

![Mock-ups at body resources 95 %, 80 %, 62 %, 45 %, 22 % and 8 %: the mascot flexing, giving a thumbs up, hands on hips, slumped, bandaged and finally an angel rising from his body](mockup/sample.png)

*Mock-up drawn by `mockup/make-mockup.py` from the face's own code and sample data, not a photo of the watch.*

- **Left edge:** a column of scale ticks
- **Top:** an arc over the date that fills from left to right with your steps, 20 pieces of 5 % of your daily
  step target each; system status icons; the date (`MON 21.12`); then `[24H]` / `[12H]` on the left, the
  Vault-Tec emblem (the winged circle, from `mockup/vault-tec-logo.png`) in the middle and heart rate on the
  right (experimental, see below), all three on one line, over a divider
- **Left:** steps, then the time in tall block digits, hours above minutes
- **Middle:** the Vault Boy mascot, centred on the screen in a 200 × 252 window (x 133–333, between the header line and the sun times; draw each pose centred in its 200 px cell), whose pose follows your body resources: flexing at 90 % or more, a thumbs up at 70–89 %, hands on hips at
  50–69 %, a hand to the head at 30–49 %, bandaged at 10–29 %, and under 10 % an angel with a halo rising from his body lying below. Without a resources
  reading it cycles normal / high / low. A tap shows the next pose until the minute changes. Each pose has three
  animation frames, played for about 3.6 s (12 frames, 300 ms apart) when the face wakes and after each tap, then
  it rests on the first frame. If the watch has no `setInterval` or `setTimeout`, it plays one round of the three
  frames, one a second, from the `/Dev/Time/LocalTime` feed instead.
- **Right:** three readings stacked down one column, centred on the same axis, with short divider lines between
  them: the filled weather icon with today's high (▲) and low (▼) at the top (the icon is as tall as the two
  small temperature rows together), `TEMP` in the middle, then `NOTIF`, your notification count, at the bottom.
  `NOTIF` is the number in the watch's notification history (see Data)
- **Bottom:** sunrise (arrow up) and sunset (arrow down) side by side in a dark box edged with corner brackets,
  then the `RES` bar for your body resources: 10 segments, one per 10 %, in a thin frame
- **Always-on display:** plain time in the theme colour and the watch's own font, moved a little each minute (as DotMatrix)

Package id `zwxa3h01`, app id `zwxa3h01`: it is built under the **official Race 2 face id**, the same trick
DotMatrix uses, so the Suunto phone app **keeps it on a sync** instead of removing it as a side-loaded face. See
[Surviving a phone sync](#surviving-a-phone-sync).

The face was renamed from *Phosphor* (folder `FalloutPipboy`). **It shares the Race 2 id with DotMatrix**, so
only one of the two can be installed at a time: deploying this one replaces DotMatrix on the watch (and vice
versa). A copy of the original official Race 2 bundle is in `../Race2/zwxa3h01.wfa`; the official Modern analog
face (`zw6qqp01`) is kept in `../ModernAnalog/`.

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
| `mockup/mascot-anim-strip.jpeg` | Source animation frames for the mascot, a 6 × 4 grid (6 poses, 4 frames each); `MASCOT_COLS` in `make-images.py` picks 3 of the 4 |
| `mockup/mascot-anim/` | The six original clips the animation strip is cut from (`full`, `high`, `normal`, `low`, `critical`, `dead`) |
| `mockup/mascot-angel.gif`, `mascot-angel.jpeg` | The clip (and a still of it) the last pose, an angel rising from the body, is cut from; it replaced the grid's gravestone (24 Dec 2026) |
| `mockup/vault-tec-logo.png` | The supplied Vault-Tec logo; `make-images.py` cuts the emblem (not the wordmark) from it |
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
watch a wide glow rounded to the dimmest level showed as a hard outline, and the stripes made the digits look soft. The whole layout is 8 % larger than the first version, scaled about the centre and moved up 6 px so the gaps above and below match. The blocks around the mascot then move out until what they can light is 7 px from the round screen's edge (the generator works this out from the images), each block on its own, so the right-hand column follows the curve of the bezel: the clock 13 px left (and 6 up), steps 7 px left, the right-hand column 21 px right, the sun times and RES row 16 px down. The date, header and weather row were already at the edge. A window's empty corners may hang over the edge; `check-face.py` checks the lit part. Type is anti-aliased and gets a soft glow; the time digits and the screen also get
scan lines (every third pixel row dimmer). The scan lines run right across the screen; the mascot is fully
opaque, so none show through it.

| Image | Cells | Used for |
| --- | --- | --- |
| `scan-q.png` | 466 × 1 | The faint CRT scan lines (a line at opacity 1/3), shown in 49 windows 1 px tall made by `scan_lines()` in `make-images.py` (the lines between the `SCAN LINES` comments in `wf.html`, written to `mockup/scan-windows.html`): the same rule and look as `bg-q.png`'s lines, about 15 000 px drawn instead of 217 000 |
| `fix-q.png` | 23 pieces, 1343 × 32 in all | Every fixed dim part (the unlit step arc and its end ticks, lines, frames, scale ticks, TEMP/NOTIF/RES labels), cut by `fixed_parts()` in `make-images.py` into 23 small windows (the lines between the `FIXED PARTS` comments in `wf.html`, written to `mockup/fixed-windows.html`). About 23 000 px drawn on a wake instead of 217 000 |
| `bg-q.png` | 466 × 466 | **Not used at the moment** (kept for going back). The screen as one image: faint scan lines (every 8th pixel row in the middle, every 16th further out, none at the edge) at opacity 1/3, running right across, with every fixed part baked in: the dim step arc and its end ticks, the `[24H]` brackets, the dividers, the sun box's corner brackets, the `RES` frame, the scale ticks and the `TEMP`, `NOTIF` and `RES` labels. Their places are in `mockup/screen-layout.json`, written with `wf.html` | Drawing it on every wake, with a black 466 × 466 div under it, was 78 % of all the pixels the face drew; without them the face is smoother |
| `big-q.png` | 10 × (69 × 103) | Time digits 0–9 (Monofonto, thin glow, no scan lines) |
| `med-q.png` | 51 × (22 × 35) | Steps, heart rate, high/low, temperature, notifications (Monofonto, wide glyphs squeezed to the cell) |
| `sml-q.png` | 51 × (16 × 26) | Date, sun times, labels (Monofonto) |
| `sml-d-q.png` | 51 × (16 × 26) | `sml-q.png` one alpha level dimmer, for `[24H]`/`[12H]` |
| `wx-q.png` | 10 × (52 × 52) | Filled weather icons, types 0–8 (sun, sun behind a cloud, cloud, two clouds, shower, rain, storm, snow, mist), 9 = no data. 52 px tall, the two small temperature rows together |
| `bat-q.png` | 11 × (110 × 24) | Body resources bar: 0–10 of 10 segments lit, the rest as dim blocks |
| `arc-q.png` | 20 × (24 × 24) | The step arc's bright pieces; each window sits on its piece of the arc (places in `mockup/screen-layout.json`) and is shown or hidden. Merging them into 4 windows of 5 (70 × 43 and 78 × 19 cells) made the face clearly laggier on the watch, so they stay as 20 small windows |
| `vt-q.png` | 1 × (108 × 36) | The Vault-Tec emblem (the winged circle, no wordmark) in the header, cut from `mockup/vault-tec-logo.png` by `make-images.py` |
| `bot0-q.png` … `bot5-q.png` | 3 frames each, cropped to the figure (149 × 218, 143 × 213, 120 × 226, 127 × 220, 122 × 231, 173 × 209) | The animated Vault Boy mascot, one image per pose (full, high, normal, low, critical, dead), three frames each, cut from `mockup/mascot-anim-strip.jpeg` by `make-images.py`; the dead pose from `mockup/mascot-angel.gif` (`angel_cells()`). Each sits in its own window and only the current pose's is shown. `mascot_strips()` crops each pose to the box its figure covers in any frame (the rest of the old 200 × 252 cell was empty but still stored and drawn: at most 32 600 px a frame instead of 50 400) and places its window so the figure stays where it was; it writes the windows to `mockup/mascot-windows.html`, to paste between the `MASCOT` comments in `wf.html`, with the widths for `BOT_W`. One strip of every pose and frame (3600 or 4800 px wide) left the mascot blank on the watch while everything else showed; the old 6-pose strip, 1200 px wide, worked. `bot-q.png` is no longer used |

`med-q.png` and `sml-q.png` cells: 0–9 digits, 10–35 A–Z, 36 `:`, 37 blank, 38 `-`, 39 degree sign, 40 `%`,
41 `/`, 42 `>`, 43 `.`, 44 arrow up, 45 arrow down, 46 heart, 47 walking figure, 48 block, 49 triangle up, 50 triangle down.
In `wf.html` strings the symbols are written `~` degree, `^` arrow up, `_` arrow down, `*` heart,
`@` walking figure, `#` block, `{` triangle up, `}` triangle down.

**Size:** stored as alpha2bit the images take about 201 KB (293 KB before the mascot was cropped), about four times DotMatrix's; the six mascot
images were about 37 KB each, 221 KB in all (302 KB with 4 frames a pose); cropped to the figure they are about 20 KB each,
about 128 KB in all (24 Dec 2026), and the built package went from 352 KB to 260 KB. If the face is still slow or runs out
of memory, 2 frames a pose (`MASCOT_COLS = (0, 2)` in `make-images.py`, `BOT_FRAMES = 2` in `wf.html`) is the
next step; `bg-q.png` is already unused.

### Colour

Every image has class `t-color` and no colour of its own, so the accent colour you pick for the face on the watch
colours all of it (green gives the phosphor look; the default theme is green). The images are white, so a part
can't take a second colour: the dim parts are dim in the images instead. Fixed ones (lines, frames, ticks, labels,
the step arc) are baked into `bg-q.png`, and changing dim text uses `sml-d-q.png`. The only `<div>` with a
colour is the black background. Preview it in another colour with
`python make-mockup.py styles.json preview.png FF8A1F`.

The mascot is white on transparent like everything else, so it takes the accent colour too. It is cut out fully
opaque (the dark line art of the source becomes transparent, so the outlines show as dark), which keeps the
screen's scan lines from showing through it. The dead pose (an angel rising from the body, `angel_cells()`) comes from its own clip, `mascot-angel.gif`, frames 0, 10
and 20. It uses a high cut above the body, so the glowing ghost doesn't turn into a blob, and the usual low cut on the dark
body. The lying body makes it wider than the other poses: it is at most 176 px wide and sits at the right of the
mascot area (x 158-331), so it clears the clock's minutes. The three frames per pose are ordered
full 0–2, high 0–2, normal 0–2, low 0–2, critical 0–2, dead 0–2 (columns 0, 1 and 3 of the source grid).

`mascot-anim-strip.jpeg` is a 6 × 4 grid built from the clips in `mockup/mascot-anim/`: frames 0, 7, 15 and 22
of each 30-frame clip, cropped to 360 × 580 from y 20 of the 360 × 640 source, in the pose order above.

## Data

| Path | Used for | Seen working in |
| --- | --- | --- |
| `/Dev/Time/LocalTime/Min` | Time, date, mascot's pose | DotMatrix |
| `/Activity/ActivityMonitor/StepsCount` | Steps, and the step arc | DotMatrix |
| `/Settings/User/Target/Steps` | Daily step target, for the step arc | Grid WF |
| `/Weather/Current/ValidWeatherData.weatherType` / `.temp` | Weather icon, temperature | DotMatrix |
| `/Weather/Future/0` … `11.temp` | Today's high / low (with the current temperature), refreshed each hour, one request at a time | A community face (Grid WF for the Vertical 2) |
| `/Outdoor/Sunrise/Today`, `/Outdoor/Sunset/Today` | Today's sunrise and sunset | Grid WF |
| `/Activity/TrainingLab/StressBalance` | Body resources (0–1 or 0–100): the `RES` bar and the mascot's pose | Grid WF, which labels it RES |
| `/Hrv/RecoveryData` (`recovery`) | Not requested | Grid WF. **On the Race S it answers 404**, and the failed `$.get` throws and stops the rest of `onActivate` (the heart rate after it was never requested) |
| `/Device/Measurement/Ohr/HeartRateData.average` | Heart rate, through `formatValue(..., 'HeartRate_Fourdigits')` | The Nuka-Cola face. Works on the Race S (22 Dec 2026). Subscribed on wake and unsubscribed after the first real reading: a one-off `$.get` alone gives `--`, and staying subscribed sends about one reading a second. Not read each minute (that stalled the watch, see below). The earlier path, `/Activity/Move/-1/HeartRate/Current`, only answers during a recorded exercise and showed `--` on the Race S |
| `/Message/History/Size` | Notification count, `NOTIF` | Suunto's own notification complications (`cc-s-notif.html` in the editor). Requested last, so if the watch rejects it only the count is lost. Not yet tried on the watch |

**Heart rate:** no watch face seen so far reads heart rate, and DotMatrix found that an unknown data path can
stop the rest of `onActivate`. So it is requested **last**: if the watch rejects it, only the heart rate stays at
`--`. To leave it out, set `HR_ON = 0` at the top of `wf.html`'s `onLoad`. `onHr` keeps only the digits of
`formatValue`'s answer (at most 3). Outside an exercise the wrist sensor measures only now and then, so the value
is a recent average, not a live reading.

**Not available:** a UV index. No data path for it has turned up, so the face doesn't show one.

## Power

On AMOLED, only lit pixels draw power, roughly in proportion to their light. Measured on the mock-up, the screen
glow (`bg-q.png`) was about **23 %** of the face's light at its first strength. It was dimmed to about half, and the scan lines were
later spaced out to every 8th row (every 16th further out), about a quarter of its light before that. The
full face only shows for the seconds after you raise your wrist; the always-on view is plain dim time either way.
So removing the glow altogether would cut the display's light-dependent draw by roughly another eighth while the face is up, which
over a day is likely too small to notice. The scan lines in the type *remove* light, so dropping them
would use slightly more power, not less.

## Building and installing

The same as DotMatrix (see its README for the editor patch and the command line), with app id `zwxa3h01`:

```
"%LOCALAPPDATA%\Programs\Microsoft VS Code\Code.exe" "%USERPROFILE%\.vscode\extensions\suunto.suuntoplus-editor-1.45.0\node_modules\@suunto-internal\suuntoplus-tools\bin\build-app.js" --appID zwxa3h01 --input <this folder> --output <build folder>
```

(with `set ELECTRON_RUN_AS_NODE=1` first). The output is `zwxa3h01-q-en.wfa`. Push it to the watch from VS Code.

## Surviving a phone sync

A side-loaded face with its own id is removed by the Suunto phone app on the next sync. The watch reports its
installed packages to the app with `id`, `modifiedTime`, `state`, `type` and `interestValue` only; `type: 8` is a
watch face, and the app keeps the ids it knows as official faces. So this face is built under the official
Race 2 id, exactly as DotMatrix is:

- `manifest.json` has `watchface.id: "zwxa3h01"` and `capabilityRequirements: ["feat_zappwf_v5"]`.
- The build app id (the first 8 characters of the `.wfa` file name, and so the id installed on the watch) is
  `zwxa3h01`. The editor's `apps.json` entry for this folder must match.
- On deploy, VS Code sets `/Settings/Zapp/Watchface/Id` to `zwxa3h01`, which the phone app accepts as official.

Two things follow from using an official id:

- **Installing this replaces the official Race 2 face**, and also DotMatrix (it uses the same id). A copy of the
  original Race 2 bundle is in `../Race2/zwxa3h01.wfa`; restore it with VS Code's **Add SuuntoPlus Binary to
  Watch**.
- **Redeploying over a cloned id does not refresh the face in place.** Uninstall the `zwxa3h01` package first
  (the editor's watch tree delete button, or `Plugin/Uninstall`), then deploy the new build. DotMatrix found the
  same behaviour.

To go back to a private id, set `watchface.id` and the build app id back to `zwphos01` / `phosph01` and restore
the `apps.json` entry. To use the Modern analog slot instead, use `zw6qqp01` (see `../ModernAnalog/`).

## Checks

`python mockup/check-face.py` checks what can be checked without the watch, using DotMatrix's findings: manifest
images and templates match the files, `complications` is `[]`, ids are unique and don't clash with Suunto's parts,
the script has no regular expressions, bitwise operators, `toString()` or `isNaN`, every position is in px, every
window sits on the round screen, and every strip offset the script sets (at many times of day, both clock modes,
several weather types) lands on a whole cell inside its strip. It also lists the data paths, the number of
subscriptions (10) and the image memory. It also checks every animation frame of the mascot.

## Tried on the watch (Race S, 21 Dec 2026)

It builds and runs. The inline green colours, the screen glow, date, steps, weather and today's high/low, step
goal, sunrise/sunset and body resources all show. Heart rate showed `--` with `/Activity/Move/-1/HeartRate/Current` (exercise only); with Nuka-Cola's
`/Device/Measurement/Ohr/HeartRateData.average` it works (22 Dec 2026, once `/Hrv/RecoveryData` was no longer requested).
Subscribed, it updated about every second. Reading it with a one-off `$.get` once a minute instead made the face lag: the watch log showed
`ERR WBMAIN ... *1: mea 884 DPC` with `app` and `ui` waiting 872, the measurement thread holding up the whole watch for about
0.9 s. It was then subscribed again with the display updated once a minute, but the subscription kept the sensor
sending a reading every second. Reading it only once per wake with `$.get` then showed `--`: the sensor
only measures while something is subscribed. It is now subscribed on wake and unsubscribed (`$.unsubscribe`) as soon as
the first real reading is drawn, so the number shown is the one taken just after the screen woke (24 Dec 2026).

## Not tried on the watch yet

- This larger version (about 293 KB of images, including the 18-frame mascot animation)
- The mascot animation itself: 3 frames per pose, 300 ms apart for about 3.6 s after a wake or a tap, started
  last in `onActivate` and stopped in `onDeactivate`. No Suunto face we've seen uses `setInterval` or
  `setTimeout`, so the face checks for both before using them: calling a missing one would throw and stop
  everything after it. Without either, it steps one frame a second from `/Dev/Time/LocalTime`, the feed Modern
  Analog's seconds hand uses. Which of the three ways the watch takes isn't known yet
- The accent colour on every part (before, the colours were fixed in the face)
- The mascot tinted with the accent colour (it used to be a full-colour `c64` image). Its shading comes from
  luminance, so a very dark accent could make the dark suit hard to see; the fallback is to lighten the mascot's
  cut-out (`cut` in `mascot_cells()`)
- The status icons moved to the top (`top:20px`)

## Possible improvements

- **Scan lines fade out at low screen brightness.** `scan-q.png` is all at the lowest `alpha2bit` level (1/3 of the
  accent colour), so once the screen is dimmed the lines (and the unlit step arc, also mostly at 1/3) drop below what
  the display shows; at higher brightness they come back. This is expected, not a bug (the old full-screen
  `bg-q.png` was the same). Options:
  1. Store `scan-q.png` as `alpha8bit` at about 45-50 % opacity (`scan_lines()` in `make-images.py` and its manifest
     entry): visible at more brightness levels without getting much stronger. The image is only 466 x 1, so the
     size doesn't matter and the pixels drawn don't change. Not known yet: whether the watch tints `alpha8bit`
     images with the accent colour the same way.
  2. Draw them at the 2/3 level: visible at every brightness, but clearly stronger at full brightness.
- **Scan lines inside the bright parts as well**, at no drawing cost: `finish()` in `make-images.py` can put scan lines
  into the digits, text and mascot (its `scan` argument, now `False` for all of them), changing only the images.

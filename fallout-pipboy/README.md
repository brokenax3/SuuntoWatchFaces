# Fallout Pip-Boy watch face (Suunto Race S)

A SuuntoPlus watch face for the Suunto Race S (466 × 466 AMOLED, display id `q`) that looks like an old
green CRT wrist computer: glowing lime-green condensed type with scan lines, a screen that glows in the middle and fades
at the edges, and a Vault Boy mascot in the middle whose pose follows your body resources. The right-hand
readings sit straight on the screen, and the sun times in a dark framed panel below everything.

![Mock-ups at body resources 95 %, 68 %, 45 %, 22 %, 8 % and 0 %: the mascot flexing, giving a thumbs up, hands on hips, slumped, bandaged and finally a gravestone](mockup/sample.png)

*Mock-up drawn by `mockup/make-mockup.py` from the face's own code and sample data, not a photo of the watch.*

- **Left edge:** a column of scale ticks
- **Top:** system status icons, the date (`MON 21.12`), then the clock mode (`24H` / `12H`) on the left and
  heart rate on the right (experimental, see below), above a thin header line
- **Left:** steps, then the time in tall block digits, hours above minutes
- **Middle:** the Vault Boy mascot, whose pose follows your body resources: flexing at 88 % or more, a thumbs up
  at 62–87 %, hands on hips at 37–61 %, slumped at 18–36 %, bandaged at 5–17 %, and a gravestone under 5 %.
  The thresholds sit between the labels on the source art (100 / 75 / 50 / 25 / 10 / 0 %). Without a resources
  reading it cycles normal / high / low. A tap shows the next pose until the minute changes.
- **Right:** weather icon with today's high and low, `TEMP`, and `GOAL` (% of your daily step target) with a bar
- **Bottom:** sunrise (arrow up) and sunset (arrow down) side by side in a framed panel below the clock, the mascot
  and the readings, then a continuous `RES` bar for your body resources in a thin frame
- **Always-on display:** plain dim green time in the watch's own font, moved a little each minute (as DotMatrix)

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
| `mockup/fonts/` | Oswald, SIL Open Font License (licence next to it) |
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

All white on transparent, with only 4 opacity levels so `alpha2bit` loses nothing; the soft parts (glow,
screen) are dithered. Type is anti-aliased and gets a soft glow; the time digits and the screen also get
scan lines (every third pixel row dimmer).

| Image | Cells | Used for |
| --- | --- | --- |
| `bg-q.png` | 466 × 466 | The screen: glow in the middle fading to the edges, with scan lines (at most opacity 170) |
| `big-q.png` | 10 × (64 × 95) | Time digits 0–9 (Oswald SemiBold, strong glow) |
| `med-q.png` | 49 × (20 × 32) | Steps, heart rate, temperature, goal % (Oswald Medium, wide glyphs squeezed to the cell) |
| `sml-q.png` | 49 × (15 × 24) | Date, labels, high/low, sun times (Oswald Regular) |
| `wx-q.png` | 10 × (34 × 34) | Weather types 0–8 (same drawings as DotMatrix), 9 = no data |
| `bat-q.png` | 320 × 22 | Body resources bar: a full 160 px bar, then 160 px of nothing. It slides in a 160 px window (left = −(160 − resources px)), so the bar grows continuously, 1.6 px per % |
| `goal-q.png` | 11 × (102 × 16) | Step goal bar, 0–10 lit segments |
| `bot-q.png` | 6 × (166 × 209) | The Vault Boy mascot, cut from `mockup/mascot-strip.jpeg`: full, high, normal, low, critical, dead |

`med-q.png` and `sml-q.png` cells: 0–9 digits, 10–35 A–Z, 36 `:`, 37 blank, 38 `-`, 39 degree sign, 40 `%`,
41 `/`, 42 `>`, 43 `.`, 44 arrow up, 45 arrow down, 46 heart, 47 walking figure, 48 block. In `wf.html` strings
the symbols are written `~` degree, `^` arrow up, `_` arrow down, `*` heart, `@` walking figure, `#` block.

**Size:** stored as alpha2bit the images take about 142 KB, about two and a half times DotMatrix's; the screen image alone is
54 KB. If the face is slow or runs out of memory, delete the `<img id="crt" ...>` line in `wf.html` (and
`bg-q.png` from the manifest) first: the face still works on the plain dark background.

### Colour

Every image has an inline colour: bright `#66FF3D`, dim `#2F9E22`, screen glow `#1F5910`. Suunto's own Race 2
face sets a colour on an image this way, but it hasn't been tried in this repo. As a fallback the images also
have class `t-color` (the theme colour, so choose the green theme), and the screen image `c-grey`. The base
background, frame lines and panels (`#041203` with `#1E6A16` edges) are `<div>`s with `background-color`.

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
| `/Activity/Move/-1/HeartRate/Current` | Heart rate | **Only in sports apps during exercise.** Experimental here |

**Heart rate:** no watch face seen so far reads heart rate, and DotMatrix found that an unknown data path can
stop the rest of `onActivate`. So it is requested **last**: if the watch rejects it, only the heart rate stays at
`--`. To leave it out, set `HR_ON = 0` at the top of `wf.html`'s `onLoad`. If the watch reports something
other than Hz (values under 5 are taken as Hz and multiplied by 60), adjust `onHr`.

**Not available:** a UV index. No data path for it has turned up, so the face doesn't show one.

## Power

On AMOLED, only lit pixels draw power, roughly in proportion to their light. Measured on the mock-up, the screen
glow (`bg-q.png`) was about **23 %** of the face's light at its first strength. It is now dimmed to half its light (each colour
channel × 0.73) (about 12 % less light for the whole face). The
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

## Not tried on the watch yet

- That the build accepts it, and whether the watch has room and speed for it: 71 image windows against DotMatrix's
  42, and about 142 KB of images against about 50 KB for DotMatrix and 67 KB for Suunto's own Race 2 face
- Inline colours on images, the full-screen screen image and background `<div>`
- The heart rate path, and the forecast / sunrise / sunset / body resources paths on the Race S (seen working on a
  Vertical 2 face). Body resources are requested after everything but heart rate, so if the watch rejects them,
  only the bar stays empty and the mascot falls back to cycling normal / high / low
- The status icons moved to the top (`top:20px`)

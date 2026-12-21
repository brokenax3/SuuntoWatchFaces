# Fallout Pip-Boy watch face (Suunto Race S)

A SuuntoPlus watch face for the Suunto Race S (466 × 466 AMOLED, display id `q`) that looks like an old
CRT wrist computer in the accent colour you pick on the watch (green gives the phosphor look): glowing terminal type with scan lines, a screen that glows in the middle and fades
at the edges, and a Vault Boy mascot in the middle whose pose follows your body resources, drawn in the accent
colour like everything else. The right-hand readings sit straight on the screen, and the sun times in a dark
framed panel below everything.

![Mock-ups at body resources 95 %, 68 %, 45 %, 22 %, 8 % and 0 %: the mascot flexing, giving a thumbs up, hands on hips, slumped, bandaged and finally a gravestone](mockup/sample.png)

*Mock-up drawn by `mockup/make-mockup.py` from the face's own code and sample data, not a photo of the watch.*

- **Left edge:** a column of scale ticks
- **Top:** an arc over the date that fills from left to right with your steps, 20 pieces of 5 % of your daily
  step target each; system status icons; the date (`MON 21.12`); then `[24H]` / `[12H]` on the left, the
  Vault-Tec emblem (the winged circle, from `mockup/vault-tec-logo.png`) in the middle and a complication slot on the
  right for heart rate (see below), all three on one line, over a divider
- **Left:** steps, then the time in tall block digits, hours above minutes
- **Middle:** the Vault Boy mascot, centred on the screen in a 200 × 252 window (x 133–333, between the header line and the sun times; draw each pose centred in its 200 px cell), whose pose follows your body resources: flexing at 90 % or more, a thumbs up at 70–89 %, hands on hips at
  50–69 %, a hand to the head at 30–49 %, bandaged at 10–29 %, and a gravestone under 10 %. Without a resources
  reading it cycles normal / high / low. A tap shows the next pose until the minute changes.
- **Right:** three readings stacked down one column, centred on the same axis, with short divider lines between
  them: the filled weather icon with today's high (▲) and low (▼) at the top (the icon is as tall as the two
  small temperature rows together), `TEMP` in the middle, then `NOTIF`, your notification count, at the bottom.
  `NOTIF` shows `--` until a data path for it is known (see Data)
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
| `manifest.json` | App type `watchface`, templates, images (all `alpha2bit`), one `w6` complication (heart rate, picked on the watch), default theme green |
| `main.js` | Chooses the view (same as DotMatrix) |
| `wf.html` | The face |
| `wf-lowp-q.html` | Always-on view |
| `wf-preview-q.html` | Thumbnail in the face picker |
| `en.json` | Name and description |
| `*-q.png` | Image strips, made by `mockup/make-images.py` (don't edit by hand) |
| `mockup/make-images.py` | Draws every strip (Python 3 + Pillow) |
| `mockup/mascot-strip.jpeg` | The supplied Vault Boy sprite strip the mascot is cut from |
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
| `bg-q.png` | 466 × 466 | The screen: faint scan lines (every 8th pixel row in the middle, every 16th further out, none at the edge) at opacity 1/3, running right across, with every fixed part baked in: the dim step arc and its end ticks, the `[24H]` brackets, the dividers, the sun box's corner brackets, the `RES` frame, the scale ticks and the `TEMP`, `NOTIF` and `RES` labels. Their places are in `mockup/screen-layout.json`, written with `wf.html` |
| `big-q.png` | 10 × (69 × 103) | Time digits 0–9 (Monofonto, thin glow, no scan lines) |
| `med-q.png` | 51 × (22 × 35) | Steps, heart rate, high/low, temperature, notifications (Monofonto, wide glyphs squeezed to the cell) |
| `sml-q.png` | 51 × (16 × 26) | Date, sun times, labels (Monofonto) |
| `sml-d-q.png` | 51 × (16 × 26) | `sml-q.png` one alpha level dimmer, for `[24H]`/`[12H]` |
| `wx-q.png` | 10 × (52 × 52) | Filled weather icons, types 0–8 (sun, sun behind a cloud, cloud, two clouds, shower, rain, storm, snow, mist), 9 = no data. 52 px tall, the two small temperature rows together |
| `bat-q.png` | 11 × (110 × 24) | Body resources bar: 0–10 of 10 segments lit, the rest as dim blocks |
| `arc-q.png` | 20 × (24 × 24) | The step arc's bright pieces; each window sits on its piece of the arc (places in `mockup/screen-layout.json`) and is shown or hidden |
| `vt-q.png` | 1 × (108 × 36) | The Vault-Tec emblem (the winged circle, no wordmark) in the header, cut from `mockup/vault-tec-logo.png` by `make-images.py` |
| `bot-q.png` | 6 × (200 × 252) | The Vault Boy mascot, cut from `mockup/mascot-strip.jpeg` by `make-images.py`: full, high, normal, low, critical, dead |

`med-q.png` and `sml-q.png` cells: 0–9 digits, 10–35 A–Z, 36 `:`, 37 blank, 38 `-`, 39 degree sign, 40 `%`,
41 `/`, 42 `>`, 43 `.`, 44 arrow up, 45 arrow down, 46 heart, 47 walking figure, 48 block, 49 triangle up, 50 triangle down.
In `wf.html` strings the symbols are written `~` degree, `^` arrow up, `_` arrow down, `*` heart,
`@` walking figure, `#` block, `{` triangle up, `}` triangle down.

**Size:** stored as alpha2bit the images take about 159 KB, about three times DotMatrix's; the screen image alone is
54 KB. If the face is slow or runs out of memory, delete the `<img id="crt" ...>` line in `wf.html` (and
`bg-q.png` from the manifest) first: the face still works on the plain dark background.

### Colour

Every image has class `t-color` and no colour of its own, so the accent colour you pick for the face on the watch
colours all of it (green gives the phosphor look; the default theme is green). The images are white, so a part
can't take a second colour: the dim parts are dim in the images instead. Fixed ones (lines, frames, ticks, labels,
the step arc) are baked into `bg-q.png`, and changing dim text uses `sml-d-q.png`. The only `<div>` with a
colour is the black background. Preview it in another colour with
`python make-mockup.py styles.json preview.png FF8A1F`.

The mascot is white on transparent like everything else, so it takes the accent colour too. It is cut out fully
opaque (the dark line art of the source becomes transparent, so the outlines show as dark), which keeps the
screen's scan lines from showing through it. The gravestone pose uses a higher cut (`mascot_cells()`), so the
small lettering on the stone stays legible once it is scaled to the cell.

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
| `/Hrv/RecoveryData` (`recovery`) | Fallback for body resources | Grid WF |
| `/Activity/Move/-1/HeartRate/Current` | (not used) | Sports apps during exercise only. **On the Race S face it showed `--`**, so heart rate is now a complication |
| (not known yet) | Notification count, `NOTIF` | No path for it has turned up in working faces. Set `NOTIF_PATH` at the top of the script in `wf.html` if you find one; it is requested last, so a wrong path only loses the count |

**Heart rate:** a watch face's script can't read heart rate: the sports-app path only ever gave `--` here, and
Suunto's own faces (Race 2, Modern analog) read no such data either. They show readings in **complications**,
slots the watch fills and draws itself, which you choose on the watch. This face has one `w6` slot (the type
Race 2 uses) where the heart rate was, declared in `manifest.json` and imported with
`<import src="{@WF_COMPL 0}" />` in `wf.html`. It starts as `tsb` (a name Suunto's own manifests use, so the
build accepts it); on the watch choose **Customize > Complications**, tap the slot and pick heart rate. The watch
draws it in its own style, not the face's font. It doesn't show in the mock-up.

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
images and templates match the files, every complication is imported in `wf.html`, ids are unique and don't clash with Suunto's parts,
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
  cut-out (`cut` in `mascot_cells()`)
- The status icons moved to the top (`top:20px`)

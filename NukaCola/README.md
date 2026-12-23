# Nuka-Cola watch face (Suunto Race S)

A Fallout Nuka-Cola inspired SuuntoPlus watch face for the Suunto Race S (466 × 466 AMOLED, display id `q`),
with the supplied poster animation (`nukacola-animation-2.mp4`) as its full-colour background.

![Mock-up at 10:42: the poster with the time stacked right of the bottle, the date, weather and heart rate left of the figure, battery at the top, steps and KCAL on the cream band](mockup/sample.png)

*Mock-up drawn by `mockup/make-mockup.ps1` from the face's own code and sample data, not a photo of the watch.*

## What is on the face

- **Background: the poster animation** (six frames evenly through the clip's 5 s loop) in full colour, to the
  edge of the screen. The camera is still, so frame 0 is one still picture and only the figure and the bottle's
  bubbles are animated, as 3 patches (the figure in 3 bands), each tile cropped to what changes. After each wake, and on a tap on the bottle, it plays one loop (6 frames,
  0.6 s each) and then rests on frame 0 with every patch hidden. Same timer handling as the Pip-Boy mascot.
- Every reading is lettered like the poster: cream (or gold) with a dark-red outline, readable on red, on cream
  and over stars, with no panel behind it
- Time right of the bottle, hours over minutes, AM/PM under them (blank in 24-hour mode)
- Battery % at the top, between the logo's two words
- Left of the figure: weekday, month and day, weather icon + temperature, heart rate + BPM
- Steps (bottom right) and KCAL (bottom left, above the slogan banner) on the cream band
- No seconds: a per-second redraw over a full-screen colour picture would cost far more than it does on black

The STEPS / BPM / KCAL labels are lettered into the background pictures.

Package/app id `zwnuka01`, watchface id `zwnuka01`, default theme `red`.

## Files

| File | What it is |
| --- | --- |
| `manifest.json` | App type `watchface`, templates, 6 `c64` images + 2 `alpha2bit` (8; the watch allows 16), no complications |
| `main.js` | Chooses `wf`, `wf-lowp-q` (always-on) or `wf-preview-q` (face picker) |
| `wf.html` | The face. Its header comment lists the layout, images and watch rules |
| `wf-lowp-q.html` | Always-on display: grey time only, moves a few px each minute |
| `wf-preview-q.html` | Picker thumbnail: the still background and a sample time |
| `en.json` | Name and description |
| `mockup/poster-frames/` | The six source frames (640 x 640) taken from the animation |
| `mockup/sample.png` | The mock-up picture above |
| `mockup/make-background.py` | Background halves and patch tiles from those frames (one shared 64-colour palette, paper margin replaced, labels); writes the tile table and windows into `wf.html` and the image list into the manifest |
| `mockup/make-assets.ps1` | Weather icons `wx-q.png` (a source for `make-text.py`, not in the manifest) |
| `mockup/make-text.py` | The lettering: `txt-q.png` and its outline `txt-o-q.png` |
| `mockup/make-mockup.ps1` | Renders a browser mock-up screenshot from the real `wf.html` code |
| `mockup/template.html` | Mock-up harness (the still background as the watch shows it, simulated data) |
| `bga-q.png`, `bgb-q.png` | Still background (frame 0): top half (y 0) and bottom half (y 233), 466 x 233 each, `c64` |
| `at0-q.png` .. `at3-q.png` | Animation tiles (part p, frame 1–5), each cropped to what changes from frame 0, packed side by side, tallest first, at most 512 px wide, `c64`. Each tile has its own window `#nkP<p>f<f>` |
| `txt-q.png`, `txt-o-q.png` | Lettering fill and outline, 810 x 136, three rows: time digits (y 0, cells 44 x 80), small text (y 80, cells 18 x 26: 0–9, A–Z, `:`, blank, `.`, `%`, `-`, `/`, degree, bullet, `,`), weather icons (y 106, cells 30 x 30) |

Why it is built this way:
- The watch's converter (`bitmapConv -t c64`) refuses one `c64` image much over 120 000 px, so the background is
  two halves and the tiles are spread over several images.
- `c64` gives each image its own 64 colours; a patch with other colours than the background shows as a rectangle.
  So every image uses one palette made from all six frames, without dithering (smaller, and no visible change).
- The watch takes at most 16 images per face, so the lettering is one stacked image (plus its outline).
- A frame step is two `setStyle` calls, each naming every tile of a frame: hide the shown frame's tiles, show the
  next frame's. Changing the patches one by one (up to 18 calls) let parts of the picture lag behind others.
- Only the figure and the bottle move. Drawing this face blocks the watch's UI for about 0.7 s (`ui 675 Wait` in
  the watch log); with stars and sparkles animated too, the changed area spanned nearly the whole screen on every
  step and steps piled up. The figure and bottle sit side by side (x 104–314, y 86–415), and a step every 0.6 s
  leaves time to draw it.
- Each tile only covers what differs from frame 0. The clip's compression makes faint differences everywhere, which
  stretched every tile to its whole patch, so differences of at most 32 levels and lone specks count as no change,
  and the figure, which sways as a whole, is cut into 3 bands, each cropped on its own. At most 42 000 px of tiles a
  frame (30 000 on average) instead of 60 000, and 371 KB down to 284 KB. 48 levels lost most of frame 5's movement.
- No tile image is wider than 512 px: `bitmapConv -t c64` crashed (no message, build error) on 1011 x 102 and from
  768 px wide.
- A character cell with nothing in it (AM/PM in 24-hour mode, unused digit places) is hidden, not drawn blank.
- The clip's poster sits on a paper margin, which showed as an off-white strip round the top and sides. The
  margin is replaced by the poster's own outer strip mirrored outward.

## Data used (all documented paths)

| Path | Used for |
| --- | --- |
| `/Dev/Time/LocalTime/Min` | Time and date (`formatValue` with `time HHmm`, `time ddd`, `time dd`, `time MM`) |
| `/Dev/Time/LocalTime` | Only if the watch has no timers: steps the animation once a second |
| `/Activity/ActivityMonitor/StepsCount` | Steps |
| `/Device/Power/BatteryLevel` | Battery percentage |
| `/Activity/TrainingLab/Daily/ActiveEnergy` | KCAL (`Energy_Fivedigits`) |
| `/Device/Measurement/Ohr/HeartRateData.average` | Heart rate (`HeartRate_Fourdigits`, falls back to `--`). Subscribed on wake and unsubscribed after the first real reading (a one-off `$.get` alone gives `--`) |
| `/Weather/Current/ValidWeatherData.weatherType` | Weather icon |
| `/Weather/Current/ValidWeatherData.temp` | Temperature (`Temperature_Fourdigits`) |

Time and steps are requested first in `onActivate`; battery, kcal, HR and weather follow, and the animation starts last.
`/Dev/Time/LocalTime` (per second) is only subscribed if the watch has no `setInterval`/`setTimeout`, to step the animation.
Every strip position is set from JavaScript, and `sty()` only calls `setStyle()` when a value changes.

## Watch caveats respected

- **No canvases, no `fill()`, no regex, no `toString(16)`, no bitwise operators** — only simple JS found in
  Suunto's own templates.
- **No CSS `transform`/`zoom`** — all scaling is baked into the PNG cell sizes.
- **Exact px positions** — no percentage-rounded windows.
- **Element ids** use the `nk...` prefix and avoid Suunto's reserved ids.
- **`complications: []`** and the three required template views are present.
- **Documented data paths only**; time and steps are requested first.
- **`alpha2bit` strips and `c64` background halves**, generated from scripts, never edited by hand.
- **Timers are checked before use** (`typeof setInterval`), and the animation plays in short bursts, as in the Pip-Boy face.

## Building and testing

Regenerate assets (only needed after changing a generator), in this order:

```powershell
python -I mockup\make-background.py
powershell -ExecutionPolicy Bypass -File mockup\make-assets.ps1
python -I mockup\make-text.py
```

Render a mock-up screenshot and look at it:

```powershell
powershell -ExecutionPolicy Bypass -File mockup\make-mockup.ps1 -Screenshot mockup\sample.png
```

Build from the command line:

```powershell
$env:ELECTRON_RUN_AS_NODE = '1'
& "$env:LOCALAPPDATA\Programs\Microsoft VS Code\Code.exe" `
  "$env:USERPROFILE\.vscode\extensions\suunto.suuntoplus-editor-1.45.0\node_modules\@suunto-internal\suuntoplus-tools\bin\build-app.js" `
  --appID zwnuka01 --input "$env:USERPROFILE\Suunto\NukaCola" --output "$env:USERPROFILE\Suunto\NukaCola"
```

Expected output: `zwnuka01-q-en.wfa`, about 284 KB. The build finishes with `Build successful` and no warnings.
**Check that the `.wfa` was actually rewritten:** with more than 16 images the build prints
`DisplayId q has N images exceeding the maximum of 16`, still says `Build successful`, and writes nothing.

## Installing and phone sync caveat

Deploy the built app from VS Code (`Add SuuntoPlus Binary to Watch` / editor deploy) and select it on the
watch. It uses its own id `zwnuka01`, so it does **not** overwrite Dot Matrix or an official face. However,
as documented in `docs/enabling-watch-faces.md`, **a side-loaded face with its own id is removed by the
Suunto phone app on sync**. To make it survive phone sync, clone an official face id that is not already
used by another face on the watch (Dot Matrix uses `zwxa3h01`), and update `manifest.json`, `main.js`
template filenames if needed, the editor `apps.json` entry, and the build `--appID`. Do not reuse an id that
is already installed.

## Status

**Works on the watch** (23 Dec 2026): the poster fills the screen, the readings show, and the figure and
bottle animate smoothly after a wake.

How it got there:
- Four full-screen frames of the first clip (`nukacola-animation.mp4`, a slow zoom) with darkened panels behind
  the readings: ran, but the panels showed as dark boxes, the readings didn't match the poster, and the weekday and
  date never came back after the first wake.
- The still-camera clip with 9 patches and outlined lettering: looked right, but the animation lagged and parts
  moved out of step, and the poster's paper margin showed at the top and sides.
- 3 patches (figure and bottle) swapped in two calls a step, 0.6 s a step, margin replaced: works on the watch.
- Now (24 Dec 2026): the same, with each tile cropped to what changes and blank cells hidden; not yet tried on the watch.

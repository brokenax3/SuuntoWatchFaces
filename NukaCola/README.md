# Nuka-Cola watch face (Suunto Race S)

A Fallout Nuka-Cola inspired SuuntoPlus watch face for the Suunto Race S (466 × 466 AMOLED, display id `q`),
based on `NukaCola/NukaColaDesign.jpeg`.

## What is on the face

- Red enamel background with a cream double ring, tick marks, hazard symbols and gold sparkles
- Top **FUSION CORE** battery pill with the live battery percentage
- Gold **Nuka-Cola** script logo and `EST. 2044  ICE COLD`
- Simple Vault Boy line art holding a Nuka-Cola bottle on the left
- Large cream time with a gold-ish drop shadow, small seconds and AM/PM (AM/PM hidden in 24-hour mode)
- Cream date ribbon, e.g. `THU DEC 17`
- Vertical side gauges: **AP STEPS** on the left and **HR BPM** on the right
- Bottom **KCAL** value, weather icon + temperature (instead of the reference image's altitude), and
  **ZAP YOUR THIRST!** slogan ribbon

Package/app id `zwnuka01`, watchface id `zwnuka01`, default theme `red`.

## Files

| File | What it is |
| --- | --- |
| `manifest.json` | App type `watchface`, templates, 8 `alpha2bit` images, no complications |
| `main.js` | Chooses `wf`, `wf-lowp-q` (always-on) or `wf-preview-q` (face picker) |
| `wf.html` | The face. Its header comment lists the strip sizes and watch rules |
| `wf-lowp-q.html` | Always-on display: grey time only, moves a few px each minute |
| `wf-preview-q.html` | Static picker thumbnail |
| `en.json` | Name and description |
| `mockup/make-assets.ps1` | Generates every PNG from code (`base`, `ink`, `gold` static layers + strips) |
| `mockup/make-mockup.ps1` | Renders a browser mock-up screenshot from the real `wf.html` code |
| `mockup/template.html` | Mock-up harness (loads the generated images and simulates data) |
| `base-q.png` | Cream static art layer, 466 × 466 (border, ticks, ribbons, labels, Vault Boy fill) |
| `ink-q.png` | Dark red static art layer, 466 × 466 (outlines, ribbon text, logo shadow) |
| `gold-q.png` | Gold static art layer, 466 × 466 (logo, stars, hair, bottle label) |
| `big-q.png` | Time digits 0–9, cells 44 × 80 |
| `col-q.png` | Time colon, 13 × 80 |
| `small-q.png` | Small text cells 18 × 26: 0–9, A–Z, `:`, blank, `.`, `%`, `-`, `/`, degree, bullet, `,` |
| `vnum-q.png` | Rotated vertical digits for side gauges, cells 24 × 18: 0–9, blank, `-` |
| `wx-q.png` | Weather icons 0–8 + no data, cells 30 × 30 |

All static art is white on transparent and tinted with inline CSS color (`#A61B1B` background,
`#F6E4BD` cream, `#3B0707` ink, `#F2BE4A` gold). There are no canvases.

## Data used (all documented paths)

| Path | Used for |
| --- | --- |
| `/Dev/Time/LocalTime/Min` | Time and date (`formatValue` with `time HHmm`, `time ddd`, `time dd`, `time MM`) |
| `/Dev/Time/LocalTime` | Seconds only (`time ss`) |
| `/Activity/ActivityMonitor/StepsCount` | Left vertical steps gauge |
| `/Device/Power/BatteryLevel` | Fusion core percentage |
| `/Activity/TrainingLab/Daily/ActiveEnergy` | KCAL (`Energy_Fivedigits`) |
| `/Device/Measurement/Ohr/HeartRateData.average` | Right vertical HR gauge (`HeartRate_Fourdigits`, falls back to `--`) |
| `/Weather/Current/ValidWeatherData.weatherType` | Weather icon |
| `/Weather/Current/ValidWeatherData.temp` | Temperature (`Temperature_Fourdigits`) |

Time, seconds, and steps are requested first in `onActivate`; battery, kcal, HR, and weather follow.
Every strip position is set from JavaScript, and `sty()` only calls `setStyle()` when a value changes.

## Watch caveats respected

- **No canvases, no `fill()`, no regex, no `toString(16)`, no bitwise operators** — only simple JS found in
  Suunto's own templates.
- **No CSS `transform`/`zoom`** — all scaling is baked into the PNG cell sizes.
- **Exact px positions** — no percentage-rounded windows.
- **Element ids** use the `nk...` prefix and avoid Suunto's reserved ids.
- **`complications: []`** and the three required template views are present.
- **Documented data paths only**; time and steps are requested first.
- **`alpha2bit` images**, generated from a script, never edited by hand.

## Building and testing

Regenerate assets (only needed after changing `make-assets.ps1`):

```powershell
powershell -ExecutionPolicy Bypass -File mockup\make-assets.ps1
```

Render a mock-up screenshot and look at it:

```powershell
powershell -ExecutionPolicy Bypass -File mockup\make-mockup.ps1 -Screenshot mockup\preview.png
```

Build from the command line:

```powershell
$env:ELECTRON_RUN_AS_NODE = '1'
& "$env:LOCALAPPDATA\Programs\Microsoft VS Code\Code.exe" `
  "$env:USERPROFILE\.vscode\extensions\suunto.suuntoplus-editor-1.45.0\node_modules\@suunto-internal\suuntoplus-tools\bin\build-app.js" `
  --appID zwnuka01 --input "$env:USERPROFILE\Suunto\NukaCola" --output "$env:USERPROFILE\Suunto\NukaCola"
```

Expected output: `zwnuka01-q-en.wfa` (about 208 KB uncompressed-equivalent with the three full-screen
static layers). The build finishes with `Build successful` and no warnings.

## Installing and phone sync caveat

Deploy the built app from VS Code (`Add SuuntoPlus Binary to Watch` / editor deploy) and select it on the
watch. It uses its own id `zwnuka01`, so it does **not** overwrite Dot Matrix or an official face. However,
as documented in `docs/enabling-watch-faces.md`, **a side-loaded face with its own id is removed by the
Suunto phone app on sync**. To make it survive phone sync, clone an official face id that is not already
used by another face on the watch (Dot Matrix uses `zwxa3h01`), and update `manifest.json`, `main.js`
template filenames if needed, the editor `apps.json` entry, and the build `--appID`. Do not reuse an id that
is already installed.

## Status

- Generated assets, browser mock-up, and command-line build were verified locally.
- **Not yet tested on the physical watch.** The 3 full-screen `alpha2bit` art layers make this bundle much
  larger than DotMatrix (~208 KB vs ~72 KB). If the watch rejects it, is slow, or goes blank, the first
  fallback is to split/crop the static art layers or reduce them to fewer layers; deploy and send a photo
  before treating the watch rendering as verified.

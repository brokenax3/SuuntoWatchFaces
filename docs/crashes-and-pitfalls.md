# Crashes and pitfalls (Suunto Race S)

Everything here happened on the real watch while building DotMatrix. The simulator and the browser
mock-up did **not** catch most of it, so test every risky change on the watch, one change per deploy.

## The watch restarts "to a safe state"

This is a crash: the watch reboots, drops the face and shows a message that it's being restored to a
safe state. The first DotMatrix build did this as soon as it was deployed. That build used all of the
following at once, so any of them could have been the trigger:

| Cause | Why it is suspect | Instead |
| --- | --- | --- |
| Two **full-screen canvases** drawing about **1100 arcs** | Far beyond what later worked (one canvas with about 108 strokes already drew nothing) | Image strips: no runtime drawing |
| **`fill()`** on canvas paths | Not used by any Suunto face | Stroked lines, or images |
| **Regular expressions** (`/.../`, `.replace(re)`, `.test`) | Not used by any Suunto face | `substr`, comparisons |
| **`Number.toString(16)`** (building colour strings) | Not used by any Suunto face | Use colour classes (`t-color` and so on) |

The rebuilt face avoided all four and never crashed again. Rule: **use only JavaScript and canvas
features that appear in Suunto's own templates.** Those templates are in
`...\suuntoplus-tools\html\ui2\` and `...\templates\New-SuuntoPlus-Watch-Face\`.

## Blank screen, no crash

| What happened | Cause |
| --- | --- |
| A canvas drew nothing | Full 360° arcs (`arc(..., 0, 2*Math.PI)`) aren't drawn |
| Round dots drew nothing | Near-zero-length lines with round caps aren't drawn |
| Dots drew nothing | Half arcs stroked as solid discs aren't drawn |
| A whole digit vanished | **About 108 strokes on one canvas draws nothing**; about 54 worked |
| Time, date and steps never appeared, but the chart did | An **undocumented data path** (`/Activity/History/Total/-4/Duration`) stopped the rest of `onActivate` |

What did draw on canvas: straight stroked lines with real length and butt caps, and plus shapes made of
two crossing lines. Even so, canvases were slow (see Lag).

**Data-path rule:** only request paths in Suunto's documented list (`schema/html-data.json` in the
extension) or used in Suunto's own templates. `Total/1..7` quietly returned nothing; `Total/-4..-7`
stopped the script. Past weeks use **negative** indices, and only `0`, `-1`, `-2`, `-3` are documented.
Make the time and clock requests first in `onActivate`, so a failing request later can't blank the clock.

## Garbled or misaligned characters

Characters are drawn by sliding an image strip inside a small clipping window. Four related bugs looked like this:

1. **Percentages are rounded by the build.** Positions written as percentages are rounded to 2 decimals
   (14.592% became 15%). That made windows 70 px instead of 68, and slivers of the next digit showed.
   **Use exact `px` for every window and offset.**
2. **The strip numbers don't agree.** For each strip, all of these must match: the cell size in the PNG,
   the window `<div>` width and height, the slide multiplier in JS (`-cellWidth * n`), any static offset
   in the HTML (for example a blank cell), and the x positions. Scaling the face changes all of them together.
   **Telltale sign:** the leftmost or `0` character is clean, and the drift gets worse with each cell index.
3. **An old package is still on the watch.** After one deploy the watch kept showing the previous build's
   assets, even though the editor reported success, so the code and images didn't match. **If a deploy
   looks wrong but the mock-up is right, delete the face from the watch (the editor's watch tree, or on the
   watch), then deploy again.** Check the bundle size in the editor log against your build.
4. **A static `left` in the HTML was ignored.** A window positioned only by its HTML `style` showed cell
   0. Set every strip position from JavaScript in `onActivate`.

## An element never shows

Element ids share one namespace with Suunto's imported parts. **`si` is the status-icon set**
(`<:statusIcons>`, and `first('#si')` in `#c-helper`), so a step icon given the id `si` was overwritten.
Don't use these ids: `si`, `circ-mask`, `c-wf`, `charging-icon`, `syncing-icon`, `dnd-icon`,
`btnlock-icon`, `pasc-lock-icon`, `storm-ind`, `fly-icon`, `nofly-icon`.

## The build fails

| Message | Cause |
| --- | --- |
| `The number 1 of manifests and the number 0 of HTML templates do not match` | A complication is declared in `manifest.json` but `wf.html` has no `<import src="{@WF_COMPL 0}"/>`. Use `"complications": []` |
| `'' must have required property 'complications'` (a warning) | The `complications` key was removed. Keep it, even if empty |
| `DisplayId q has 19 images exceeding the maximum of 16`, then `Build successful` | More than 16 images in the manifest for one display. **Nothing is written**: the old `.wfa` stays, so check its time. Combine strips into one image with rows (the Nuka-Cola lettering) |

## Lag

| Cause | Fix |
| --- | --- |
| 13 canvases with about 250 strokes, redrawn every minute | Image strips (Suunto's own method): nothing is drawn at runtime |
| `setStyle` called for every window on every update, even when unchanged | Cache values and call `setStyle` only on change (`sty()` in DotMatrix) |
| Chart redrawn after each of 9 data requests on wake (about 270 updates) | Fetch one path at a time and draw once at the end |
| `alpha8bit` images | `alpha2bit`, like Suunto's own digit fonts: about 4× smaller, and the same look for dots |
| Every wake re-ran 13 forecast requests and reset every reading to `--` before the real values came back (about 23 requests and 46 `setStyle` calls per wake in the Pip-Boy face) | Write placeholders on the first wake only, fetch slow-changing data (the day's high and low) once and then hourly, and keep the last values on screen until new ones arrive: 9 requests and 4 `setStyle` calls per wake |
| A data path that never answers in a face (heart rate) requested on every wake | Leave it out |
| A full-screen fill (`<div>` with `background-color:#000000`) and a full-screen 466 × 466 glow image drawn on every wake: 78 % of all the pixels the Pip-Boy face drew | Leave out the fill (the screen is black already); cut fixed parts into small windows that hold only their own pixels |
| Faint full-width scan lines wanted back without the full-screen image | 1 px tall windows onto a 466 × 1 line image, one per line (49 in the Pip-Boy face, about 15 000 px): same look, and smooth on the watch |
| The step arc's 20 small windows (24 × 24, hidden when unlit) merged into 4 larger windows of 5 (70 × 43 and 78 × 19, always shown, a cell per number of lit pieces): 32 fewer elements, but the Pip-Boy face was clearly laggier on the watch | Keep many small windows that are hidden when unused; fewer elements is not worth bigger always-drawn images |
| A sensor value (heart rate) read with a one-off `$.get` every minute: the measurement thread blocked the watch for about 0.9 s (`ERR WBMAIN ... *1: mea 884 DPC` in the watch log, with `app` and `ui` waiting) | Subscribe in `onActivate`, draw the first real reading and `$.unsubscribe` the token returned by `$.subscribe`. A one-off `$.get` alone gives nothing (the sensor only measures while subscribed), and staying subscribed sends about one reading a second |
| A path that answers 404 (`/Hrv/RecoveryData` on the Race S): `$.get` throws (`ERR DUKTAPE : WB:get` in the watch log) and nothing after it in `onActivate` runs | Leave the path out; check the watch log for `WBAPI ... 404` lines |
| `bitmapConv -t c64` crashed (segmentation fault, `Build error: ... bitmapConv converter failed`) on Nuka-Cola tile images 1011 x 102 and 952 x 89, and on crops of them from 768 px wide; 736 px converted | Keep `c64` images at most 512 px wide (as every earlier one was); spread tiles over more images instead |
| An animation of 9 colour patches spread over the screen (Nuka-Cola): each step changed every patch with its own `setStyle` calls, and drawing took about 0.7 s (`ERR WBMAIN ... ui 675 Wait` in the watch log) against a 0.4 s step, so steps piled up and parts of the picture moved out of step | Give every (patch, frame) tile its own window and swap a whole frame with two `setStyle` calls on comma-joined ids (hide the shown frame, show the next); animate only areas next to each other, so the changed area stays small; and step no faster than the watch can draw (0.6 s) |

## Script inside HTML attributes

| Cause | Fix |
| --- | --- |
| A double quote (`"`) anywhere in `onLoad`, `onActivate` or `onDeactivate`, even in a `//` comment, ends the attribute there: the rest of the script is cut off (the Pip-Boy mock-up failed with `sml is not defined`) | Use only single quotes in the script and its comments. `run-face.js` / `check-face.py` show it as a script error |

## Platform limits (not bugs)

- Per-sport training history doesn't exist: only the current week per sport (`CurrentWeek/0..3`).
- Weekly totals only go back 4 weeks (this week plus 3).
- Watch faces receive taps (`<div onTap=...>`), but there are no documented gestures beyond that.
- The editor's simulator and the mock-up don't reproduce the watch's crash or blank-screen limits.

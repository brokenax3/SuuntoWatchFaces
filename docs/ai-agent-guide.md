# Guide for AI agents creating or changing a watch face

You are working on custom SuuntoPlus watch faces for a **Suunto Race S** (466 × 466 AMOLED, display
`q`). The watch crashes or goes blank on things the simulator accepts, and every test costs the user a
deploy and a photo of their wrist. Follow these rules; each one exists because breaking it failed on the
real watch. Read [crashes-and-pitfalls.md](crashes-and-pitfalls.md) for the details.

## Before you start

1. Read `docs/enabling-watch-faces.md`. Check that the editor change is still in place
   (`function $(){return!0}` in the extension's `out\out.js`). If the extension was updated, tell the user;
   don't silently patch it again.
2. **Start from `DotMatrix/`, not from scratch.** Copy the folder, then change the face. Its structure
   (`main.js`, the three templates, `#c-helper` imports, `sty()`, the image generator and the mock-up) is
   proven on the watch.
3. Give the new face its own `watchface.id` (`zw` + 6 characters) and its own app id. Never reuse the id of
   a face already on the watch.
4. Give it a `mockup/tags.json`, with tags from [tags.md](tags.md).
5. Use git: commit each working step, so a broken deploy is one command away from a working one.

## Hard rules

### JavaScript
- Use only what Suunto's own templates use: `var`, functions, `substr`, `Math.*`, simple arrays and
  objects, `formatValue`, `$.get`, `$.subscribe`, `setStyle`, `getStyle`, `translate`.
- **Never:** regular expressions, `toString(16)`, bitwise operators, `fill()`, or many canvas arcs.
- Prefer `substr` over `charAt`. Prefer `==` checks against `null` (be careful with `0 == ''`).

### Drawing
- **Draw with image strips, not canvases.** Put a PNG of cells inside a clipping
  `<div style="left:Xpx; top:Ypx; width:Wpx; height:Hpx;">` and pick a cell with
  `setStyle('#img', 'left', (-W * n) + 'px')`.
- Make images white on transparent and colour them by class: `t-base` (white), `t-color` (theme colour),
  `c-lightgrey`, `c-grey`. Use `alpha2bit`.
- **Use px only for positions.** The build rounds percentages to 2 decimals.
- **Set strip positions from JavaScript** (`onActivate`), not only in the HTML `style`.
- Generate the images from a script (like `DotMatrix/mockup/make-digits.ps1`). Never edit them by hand.

### The five numbers per strip
Changing any of these for a strip means checking all of them together:
1. the cell width and height in the PNG;
2. the window `<div>` width and height;
3. the JS slide multiplier (`-W * n`);
4. the static offsets in the HTML (for example a blank cell `-W * blankIndex`);
5. the x positions, so windows don't overlap and stay inside the round screen.

After regenerating images, measure the PNG sizes and compare them with the code before you build.

### Ids and imports
- Don't use these element ids: `si`, `circ-mask`, `c-wf`, `charging-icon`, `syncing-icon`, `dnd-icon`,
  `btnlock-icon`, `pasc-lock-icon`, `storm-ind`, `fly-icon`, `nofly-icon`.
- Keep `<import src="#c-helper" />` in `wf.html` and `<import src="#c-helper-lowp" />` in the low-power view.

### Data
- Only use documented data paths (`schema/html-data.json` in the extension, or Suunto's templates). An
  undocumented path can stop the whole `onActivate`.
- Put time and steps first in `onActivate`; slow or optional data comes after.
- Fetch multi-value data one request at a time and redraw once at the end.
- Use `sty()`-style caching so `setStyle` runs only when a value changes. Clear the cache for anything
  `onDeactivate` hides.

### Manifest
- Keep `"complications": []` if there are none. Every declared complication must be imported in `wf.html`.
- List every image with its format.

## Workflow for each change

1. **Make one change at a time.** Never combine a risky change (new data path, new image size, new JS
   feature) with others in the same deploy.
2. **Regenerate the images** if the generator changed, then **measure them**.
3. **Render the mock-up** (`mockup/make-mockup.ps1 -Screenshot <png> -Theme <hex>-<page>-<weather>`) and
   look at it.
4. **Build from the command line** and check for `Build successful`. Compare the `.wfa` size with the
   previous build; a big unexpected jump means something changed that you didn't intend.
5. **Ask the user to deploy and send a photo.** Say exactly what to look for.
6. **Read the photo carefully** before you claim success: check every row. If it doesn't match the
   mock-up, see "Garbled or misaligned characters" in the pitfalls doc. Ask the user to delete the face from
   the watch and deploy again before you assume the code is wrong.
7. **Commit** once the user confirms it works on the watch.

## Talking to the user

- Say plainly what changed, what to check on the watch, and what you couldn't verify.
- Don't claim something works on the watch based on the simulator or the mock-up alone.
- If the watch crashes ("restoring to a safe state"), go back to the last committed working version
  first, then bring changes back one at a time.
- Don't change `out.js` or other editor files without asking, and don't push to remote repositories
  unless asked.

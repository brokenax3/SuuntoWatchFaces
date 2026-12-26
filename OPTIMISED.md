# Optimised faces

This branch holds versions of the faces that look the same as on `main` but give the watch less to do. It's a test of how
much can be saved for speed and battery life. `main` keeps the normal versions.

**Tried on the watch so far: Pip-Boy** (25 Dec 2026), which is smooth and works as intended, and a build of **Block
island** that draws the same as the one here (26 Dec 2026). The numbers are counts from a simulated watch. They show how
much work a face asks for, not how many milliseconds or how much battery that is. Only the watch can show those.

| Face | Pixels drawn on a wake | | Style calls, first wake | Later wakes | Always-on, drawn a minute |
| --- | --- | --- | --- | --- | --- |
| Drop | 128,484 to 36,822 | -71% | 82 to 43 | 15, the same | -4% |
| Constellation | 168,435 to 90,999 | -46% | 299 to 192 | 8, the same | -17% |
| World map | 103,880 to 58,555 | -44% | 132 to 96 | 4, the same | -42% |
| Deep dive | 119,889 to 74,763 | -38% | 148 to 87 | 8, the same | -7% |
| Pip-Boy | 137,026 to 88,087 | -36% | 120 to 87 | 4, the same | the same |
| Dot Matrix | 84,720 to 64,288 | -24% | 70 to 48 | 15 to 5 | the same |
| Bowl | 65,710 to 54,771 | -17% | 149 to 150 | 5, the same | -8% |
| Block island | 120,176 to 101,220 | -16% | 161 to 62 | 8, the same | -4% |
| Binary | 46,332 to 44,066 | -5% | 38 to 37 | 1, the same | -14% |
| Nuka-Cola | 268,644 to 258,564 | -4% | 286 to 120 | 120 to 8 | the same |

A style call is one `setStyle`: one change that the script asks the watch for. The first wake is the one after a face loads.

The light that each face gives off is unchanged, always-on included. On an AMOLED screen that light is most of what a face
costs in always-on, so don't expect much from this branch there. Less light would need a view that looks different.

## Do they look the same?

Each face was drawn next to the version on `main` in 3,200 situations (times, dates, readings, taps, sleep and wake,
always-on), and every pixel was the same. The exception is Pip-Boy, which now keeps a value where it used to show `--`
or 0: it was the same in 1,134 situations in which every reading was there. For Nuka-Cola, Deep dive and Block island both
sides came from the same compiler, because Suunto's editor picks slightly different colours for colour images. The built
files here can differ from the ones on `main` by those shades.

## What to look for on the watch

The start is in the file now, and the script no longer repeats it. Should the watch ignore part of it, a wrong letter,
digit or dash would show where a blank belongs, right after the face loads. Pip-Boy's and Nuka-Cola's labels on `main`
already rely on the same thing, so it isn't expected, but an early Dot Matrix build did once ignore such a position
(`docs/crashes-and-pitfalls.md`, "A static `left` in the HTML was ignored").

## What was changed

- **Every face:** built with `--fast`. It leaves out the edges of images that never show anything, fits each window to what
  it shows itself, and puts the blanks and dashes that a face starts with in the file, so the script needn't set them.
  That happens in the built file only. The PNGs in the folders are as they were, the mascot's included.
- **Constellation:** each figure's lines have a window of their own size, the dim lines are no longer drawn under the lit
  ones, and the stars' windows are as small as the stars. The largest stars come first, so the last windows only hold small
  ones. `dot-q.png` has its stars in the corners of its cells.
- **Deep dive:** each creature has a window of its own size, and the scale is drawn in pieces, lit or dim, not both.
- **World map:** the map is 49 small windows, one for each stretch of land in a row of dots, instead of one large one, so the
  black sea and the gaps between the rows aren't drawn. Its image names differ from the ones on `main` (`wm4`, not `wm3`),
  because the images in the built file do too.
- **Dot Matrix:** blank digits and empty bars are hidden, and the placeholders are set on the first wake only.
- **Pip-Boy, Binary:** blank letters are hidden instead of drawn.
- **Pip-Boy** is built with `--strips` as well: big pictures, the mascot above all, are cut into strips that fit what they
  show. Its animation draws 26% less for it (325,440 to 240,408 pixels on each wake). On the watch it works, but doesn't
  feel much different from the version without strips.
- **Pip-Boy** also asks the watch for less: 5 readings on most wakes, not 19. The step target, weather, temperature, sun
  times and body resources are asked for again every ten minutes and on a new day. The time, steps, notifications and heart
  rate still come on every wake. Every value stays on screen until a newer one arrives, and `--` only shows for a reading
  that the watch hasn't given within about 3 seconds, or has answered with none three times in a row.
- **Block island** is built with `--strips` too. Its animation draws 36% less (243,600 to 154,896 pixels on each wake). Its
  images have names of their own, because the watch once showed another face's image of the same name. It keeps all 60
  colours of the drawing, where Suunto's editor keeps 48 and 45 of them in the normal version's two largest colour images.
- **Drop:** each piece of each digit has a window of its own size, instead of three windows as large as a whole digit. Its
  animation draws 89% less (114,930 to 13,020 pixels on each wake). `--strips` would draw a little less still, for a larger
  file and more windows, so it's left out.
- **Bowl** is built with `--strips` too. Its pieces already had windows of their own size on `main`, so there was less to
  save. Its animation draws 11% less (38,236 to 34,116 pixels).
- **Drop, Bowl:** their image names differ from the ones on `main` (`drp2o` and `bwl2o`), for the same reason as World map's.
- **Nuka-Cola:** its pictures keep up to 64 colours, all that the format has room for, so they're closer to the drawings
  than on `main`. The picture strips are put in place on the first wake only, not on each one.

## Trying one, and going back

Each optimised face has the same id as on `main`, so sending it replaces that one on the watch. In Face Sender, choose this
branch to send an optimised face, and `main` to go back.

## Building

These are built with the face compiler, not with Suunto's editor:

```
node bin/face.js build ../SuuntoWatchFaces/Constellation --fast --out ../SuuntoWatchFaces/Constellation
node bin/face.js build ../SuuntoWatchFaces/FalloutPipboy --fast --strips --out ../SuuntoWatchFaces/FalloutPipboy
node bin/face.js build ../SuuntoWatchFaces/BlockIsland --fast --strips --out ../SuuntoWatchFaces/BlockIsland
node bin/face.js build ../SuuntoWatchFaces/Bowl --fast --strips --out ../SuuntoWatchFaces/Bowl
node bin/face.js cost <the folder on main> <the folder here> --fast
```

`build` tests the face and refuses to write one that fails. `cost` gives the counts above. The folders can still be
built with Suunto's editor, without the cropping.

World map asks for the watch's position, which no face has been seen to get yet. The compiler refuses such readings, so for this
one `/Fusion/Location/GeoCoordinates.latitude`, `.longitude`, `/Weather/Info.latitude` and `.longitude` were added to the
readings in `src/check.js` and `src/simulate.js` of a copy of it.

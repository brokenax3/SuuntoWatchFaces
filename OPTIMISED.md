# Optimised faces

This branch holds versions of the faces that look the same as on `main` but give the watch less to do. It's a test of how
much can be saved for speed and battery life. `main` keeps the normal versions.

**None of these has been on the watch yet.** The numbers are counts from a simulated watch. They show how much work a face
asks for, not how many milliseconds or how much battery that is. Only the watch can show those.

| Face | Pixels drawn on a wake | | Always-on, drawn a minute | What else changed |
| --- | --- | --- | --- | --- |
| Constellation | 168,435 to 100,557 | -40% | -15% | |
| Deep dive | 119,889 to 75,330 | -37% | -6% | 61 more style calls on the first wake |
| Dot Matrix | 84,720 to 65,152 | -23% | the same | Later wakes make 5 style calls, not 15. 10 more on the first |
| Pip-Boy | 137,026 to 113,020 | -18% | the same | 4 more style calls on the first wake |
| Binary | 46,332 to 44,568 | -4% | -14% | 8 more style calls on the first wake |
| Nuka-Cola | 268,644 to 265,364 | -1% | the same | Later wakes make 8 style calls, not 120 |

The light that each face gives off is unchanged, always-on included. On an AMOLED screen that light is most of what a face
costs in always-on, so don't expect much from this branch there. Less light would need a view that looks different.

## Do they look the same?

Each face was drawn next to the version on `main` in 3,200 situations (times, dates, readings, taps, sleep and wake,
always-on), and every pixel was the same. For Nuka-Cola and Deep dive both sides came from the same compiler, because
Suunto's editor picks slightly different colours for colour images. The built files here can differ from the ones on `main`
by those shades.

## What was changed

- **Every face:** built with `--crop`, which leaves out the edges of images that never show anything. That happens in the
  built file only. The PNGs in the folders are as they were, the mascot's included.
- **Constellation:** each figure's lines have a window of their own size, the dim lines are no longer drawn under the lit
  ones, and a background star's window is as small as the star. `dot-q.png` has its stars in the corners of its cells.
- **Deep dive:** each creature has a window of its own size, and the scale is drawn in pieces, lit or dim, not both.
- **Dot Matrix:** blank digits and empty bars are hidden, and the placeholders are set on the first wake only.
- **Pip-Boy, Binary:** blank letters are hidden instead of drawn.
- **Nuka-Cola:** the picture strips are put in place on the first wake only, not on each one.

## Trying one, and going back

Each optimised face has the same id as on `main`, so sending it replaces that one on the watch. In Face Sender, choose this
branch to send an optimised face, and `main` to go back.

## Building

These are built with the face compiler, not with Suunto's editor:

```
node bin/face.js build ../SuuntoWatchFaces/Constellation --crop --out ../SuuntoWatchFaces/Constellation
node bin/face.js cost <the folder on main> <the folder here> --crop
```

The first tests the face and refuses to write one that fails. The second gives the counts above. The folders can still be
built with Suunto's editor, without the cropping.

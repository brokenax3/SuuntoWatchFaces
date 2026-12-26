# Sandwich watch face (Suunto Race S)

A sandwich in 4 px squares for the Suunto Race S (466 × 466 AMOLED, display id `q`). It gets one more filling for every
1,000 steps, and a mouse waits beside it.

![At 9:41 with 4,240 steps, at 23:15 with 10,320, and always-on](mockup/sample.png)
![A tap builds the sandwich again](mockup/tap.gif)

*Drawn from the built face in a simulated watch, not photos.*

- **The fillings**, from the bottom: lettuce, tomato, cheese, ham, egg, cucumber, onion, Swiss cheese, bacon and avocado.
  An olive on a stick goes on top at 10,000 steps.
- **The mouse** sleeps from 22:00 to 6:00.
- **A wake or a tap** builds the sandwich again, filling by filling. The mouse hops, and at 10,000 steps it's in love. A tap
  wakes it up at night.
- **Time**, **date** and **steps**. **Always-on:** the time over the layers as dotted waves, at a new spot each minute.

All the art was drawn for this face. Id `zwsand01`, its own, so it replaces nothing. A sync with the Suunto phone app may
remove it.

## For the OLED screen

Pure black background, no full-screen picture. Highest values from `Surprise/kit/check.js` at 12,000 steps, as a share of the
light of an all-white screen: 18.0 % awake, 0.80 % always-on. These are counts from the pictures, not battery measurements.

## Changing it

`art.py` draws the sandwich and the mouse. `face.py` has the layout and the script, and writes the images, screens and
manifest: change these two, not the files they write. The rest comes from [Surprise/kit](../Surprise/README.md#making-them),
which says what it needs.

```
python face.py
sh ../Surprise/kit/build.sh <editor>/extension "$PWD"
node ../Surprise/kit/check.js "$PWD"
node mockup/check.js
```

`mockup/check.js` checks the fillings and the mouse at every hour, the sandwich at each moment of a tap, and that a tap leaves
nothing behind. When an image changes, raise the number in the tag `snd1` in `face.py`: the watch can show another face's
image of the same name.

## Not yet tried on the watch

Built on 26 Dec 2026 and tested without a watch. Look for smooth movement on a wake, wrong or repeated pieces, and whether
the always-on lines are bright enough.

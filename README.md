# Suunto Race S watch faces

[![Donate via PayPal](https://img.shields.io/badge/Buy%20Me%20Coffee-grey?style=for-the-badge&logo=paypal)](https://www.paypal.com/paypalme/brokenax3)

Custom SuuntoPlus watch faces for the **Suunto Race S** (466 × 466 AMOLED, display id `q`), built and tested on
the real watch. Each folder is one face; its README covers the layout, images, data and how to build it.

The pictures are mock-ups drawn from each face's own code and sample data, not photos of the watch.

## Dot Matrix

Everything drawn as round LED-style dots: weather and steps on top, the date, a large dot-matrix time and a
4-week training chart you can tap through. → [DotMatrix/README.md](DotMatrix/README.md)

![Dot Matrix mock-up at 23:18 with the orange theme](DotMatrix/mockup/sample.png)

## Fallout Pip-Boy

An old CRT wrist computer in the accent colour you pick (green gives the phosphor look), with scan lines, a step
arc, weather, sun times and an animated mascot whose pose follows your body resources.
→ [FalloutPipboy/README.md](FalloutPipboy/README.md)

![Fallout Pip-Boy mock-ups at six levels of body resources](FalloutPipboy/mockup/sample.png)

## Nuka-Cola

The supplied poster animation as a full-colour background, the figure and the bottle's bubbles moving after each
wake, with the readings lettered like the poster round the logo, figure and bottle.
→ [NukaCola/README.md](NukaCola/README.md)

![Nuka-Cola mock-up at 10:42](NukaCola/mockup/sample.png)

## Backups of official faces

| Folder | What it is |
| --- | --- |
| [ModernAnalog/](ModernAnalog/README.md) | The official Modern analog face (`zw6qqp01.wfa`), downloaded from the watch |
| `Race2/` | The official Race 2 face (`zwxa3h01.wfa`); Dot Matrix and Fallout Pip-Boy build under its id |

The official faces can't be downloaded again from Suunto, so keep these before building a face under their ids.

## Documentation

Start with [docs/README.md](docs/README.md): setting up the editor, what crashes or slows the watch, and a guide
to give an AI agent before it changes a face.
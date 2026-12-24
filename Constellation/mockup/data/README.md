# Star data

`zodiac.json` holds the twelve zodiac stick figures and the magnitude and colour (B-V) of each star in them, cut down from the
`constellations.lines.json` and `stars.6.json` files of [d3-celestial](https://github.com/ofrohn/d3-celestial) by
Olaf Frohn (BSD 3-Clause licence, in `LICENSE-d3-celestial.txt`). The star positions are Hipparcos positions in
degrees (right ascension, declination). `../make-images.py` draws the figures from this file.

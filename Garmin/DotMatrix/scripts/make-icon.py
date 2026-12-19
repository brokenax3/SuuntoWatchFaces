#!/usr/bin/env python3
"""Draws resources/drawables/launcher_icon.png (56 x 56): a dot-matrix "D" in orange on black.
Needs Pillow (pip install pillow)."""
from pathlib import Path
from PIL import Image, ImageDraw

D = [28, 18, 17, 17, 17, 18, 28]   # 'D' from Glyphs.mc
SIZE, SCALE = 56, 4                 # draw 4x larger, then shrink for smooth dots
out = Path(__file__).resolve().parent.parent / "resources" / "drawables" / "launcher_icon.png"

img = Image.new("RGBA", (SIZE * SCALE, SIZE * SCALE), (0, 0, 0, 0))
g = ImageDraw.Draw(img)
g.ellipse([0, 0, SIZE * SCALE - 1, SIZE * SCALE - 1], fill=(0, 0, 0, 255))
pitch, dot = 6.0 * SCALE, 4.6 * SCALE
x0 = SIZE * SCALE / 2 - 2 * pitch
y0 = SIZE * SCALE / 2 - 3 * pitch
for row, v in enumerate(D):
    for col in range(5):
        if v & (16 >> col):
            cx, cy = x0 + col * pitch, y0 + row * pitch
            g.ellipse([cx - dot / 2, cy - dot / 2, cx + dot / 2, cy + dot / 2], fill=(255, 122, 0, 255))
img.resize((SIZE, SIZE), Image.LANCZOS).save(out)
print(f"wrote {out}")

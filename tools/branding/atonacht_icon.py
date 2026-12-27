#!/usr/bin/env python3
"""Atonacht's app icon, drawn from Atonacht's own mark.

    python3 tools/branding/atonacht_icon.py   # writes app-icon.png / .ico and -352.png

The mark is the task note on the blue tile the three apps share: a rounded tile washed
from #8BD3FF at the top to #3F8FE8 at the bottom, a white note sheet with two lines cut
out of it and a thick tick cut out below them. `android_icons.py` imports `mark()` so
the phone launcher and splash art are the same drawing.

Needs Pillow. Everything is drawn at 4x the target side and reduced with LANCZOS, so
the tile edge and the tick stay smooth at 16 px and at 1024.
"""
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
BRAND = ROOT / "assets" / "branding"
SIZE = 1024
SS = 4                                     # supersampling factor on top of the target side

TOP = (139, 211, 255)                      # #8BD3FF — the tile's top of the wash
BOTTOM = (63, 143, 232)                    # #3F8FE8 — the tile's bottom of the wash
WHITE = (255, 255, 255, 255)
ICO_SIZES = [16, 24, 32, 48, 64, 128, 256]

# The note (white sheet) and its cut-outs, in the 512-unit tile.
NOTE = (150, 116, 362, 396, 44)
LINE_LONG = (190, 166, 322, 188, 11)
LINE_SHORT = (190, 212, 282, 234, 11)
TICK_WIDTH = 36
TICK = [(200, 300), (234, 334), (304, 254)]


def gradient(side: int) -> Image.Image:
    col = Image.new("RGB", (1, side))
    for y in range(side):
        t = y / max(1, side - 1)
        col.putpixel((0, y), tuple(round(a + (b - a) * t) for a, b in zip(TOP, BOTTOM)))
    return col.resize((side, side))


def tile(side: int) -> Image.Image:
    mask = Image.new("L", (side, side), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, side - 1, side - 1], radius=round(116 * side / 512), fill=255)
    img = gradient(side)
    img.putalpha(mask)
    return img


def mark(side: int) -> Image.Image:
    """The task-note tile at `side` px, supersampled, on a transparent canvas."""
    s = side * SS
    k = s / 512.0
    icon = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    icon.alpha_composite(tile(s))

    d = ImageDraw.Draw(icon)
    d.rounded_rectangle([NOTE[0] * k, NOTE[1] * k, NOTE[2] * k, NOTE[3] * k], radius=NOTE[4] * k, fill=WHITE)

    # The lines and the tick are cut out of the sheet: the tile's own wash shows through.
    cut = Image.new("L", (s, s), 0)
    cd = ImageDraw.Draw(cut)
    for box in (LINE_LONG, LINE_SHORT):
        cd.rounded_rectangle([box[0] * k, box[1] * k, box[2] * k, box[3] * k], radius=box[4] * k, fill=255)
    width = round(TICK_WIDTH * k)
    pts = [(x * k, y * k) for x, y in TICK]
    cd.line(pts, fill=255, width=width, joint="curve")
    for px, py in pts:
        cd.ellipse([px - width / 2, py - width / 2, px + width / 2, py + width / 2], fill=255)
    icon.paste(gradient(s), (0, 0), cut)
    return icon.resize((side, side), Image.Resampling.LANCZOS)


def main():
    icon = mark(SIZE)
    icon.save(BRAND / "app-icon.png", optimize=True)
    print((BRAND / "app-icon.png").relative_to(ROOT))

    icon.save(BRAND / "app-icon.ico", sizes=[(s, s) for s in ICO_SIZES])
    print((BRAND / "app-icon.ico").relative_to(ROOT))

    # The 352px copy embedded in the binary (About page, tray, macOS bare binary).
    icon.resize((352, 352), Image.Resampling.LANCZOS).save(BRAND / "app-icon-352.png", optimize=True)
    print((BRAND / "app-icon-352.png").relative_to(ROOT))


if __name__ == "__main__":
    main()

"""Makes every icon Keel needs from one square picture, 1024 pixels or larger.

    pip install pillow numpy
    python3 tools/icons.py picture.png [room]

room is how much to grow the picture's edges, as a share of its width, for the
versions a phone crops to its own shape. Everything that matters has to stay
inside the middle 80%. Leave it at 0 if the picture already does.
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

art = Image.open(sys.argv[1]).convert("RGB")
room = round(float(sys.argv[2] if len(sys.argv) > 2 else 0) * art.width)
out = Path(__file__).parent.parent / "icons"
out.mkdir(exist_ok=True)
wide = Image.fromarray(np.pad(np.asarray(art), ((room, room), (room, room), (0, 0)), mode="reflect"))


def size(im, s):
    return im.resize((s, s), Image.LANCZOS)


for s in (48, 192, 512):  # rounded corners, shown as they are
    mask = Image.new("L", (s * 4, s * 4), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, s * 4 - 1, s * 4 - 1), int(s * 0.88), fill=255)
    im = size(art, s).convert("RGBA")
    im.putalpha(size(mask, s))
    im.save(out / f"icon-{s}.png", optimize=True)
for s in (192, 512):  # full squares, which Android cuts to its own shape
    size(wide, s).save(out / f"maskable-{s}.png", optimize=True)
size(wide, 180).save(out / "apple-touch-icon.png", optimize=True)

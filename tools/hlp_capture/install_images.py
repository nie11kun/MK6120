"""Install captured screenshots into HMI/hlp/<lng>/UserGuide/resources/img.

- source: tools/hlp_capture/raw[/<lng>]/<name>.png (800x600 HMI captures)
- optional highlight frames (HMI pixel coords) & masks for sensitive/random data
- palette-quantized PNG to keep the help folder compact
Usage: python tools/hlp_capture/install_images.py [--lng chs|eng|rus] [name ...]
"""
import glob
import os
import re
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
import inventory  # noqa: E402

RAW = os.path.join(HERE, "raw") if inventory.LANG == "chs" else os.path.join(HERE, "raw", inventory.LANG)
DST = os.path.join(inventory.ROOT, "HMI", "hlp", inventory.LANG, "UserGuide", "resources", "img")
UG = os.path.dirname(os.path.dirname(DST))

MASKS = {}
FRAMES = {
    "welcome_main": [(700, 42, 799, 545), (600, 552, 699, 599)],
    "dress_main": [(10, 74, 694, 292)],
    "proc_rake_root": [(35, 130, 660, 428)],
}
RED = (230, 30, 30)


def install(name):
    src = os.path.join(RAW, name + ".png")
    if not os.path.exists(src):
        return False
    im = Image.open(src).convert("RGB")
    d = ImageDraw.Draw(im)
    for box in MASKS.get(name, []):
        d.rectangle(box, fill=im.getpixel((box[0] - 5, box[1] + 5)))
    for x0, y0, x1, y1 in FRAMES.get(name, []):
        d.rounded_rectangle((x0 + 1, y0 + 1, x1 - 2, y1 - 2), radius=6, outline=RED, width=3)
    os.makedirs(DST, exist_ok=True)
    im = im.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    im.save(os.path.join(DST, name + ".png"), optimize=True)
    return True


def referenced():
    names = set()
    for fp in glob.glob(os.path.join(UG, "*.html")):
        names |= set(re.findall(r'resources/img/([^"]+)\.png', open(fp, encoding="utf-8-sig").read()))
    return sorted(names)


if __name__ == "__main__":
    names = sys.argv[1:] or referenced()
    missing = [n for n in names if not install(n)]
    print(f"[{inventory.LANG}] installed {len(names) - len(missing)}, missing raw: {missing}")

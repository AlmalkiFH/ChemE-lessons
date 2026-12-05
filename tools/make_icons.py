"""Draw the Daily ChE icon: 'CHe' spelled with two periodic-table tiles, carbon (6) and helium (2).

Each tile takes a full half of the icon, edge to edge: carbon in ink on paper (left), helium in paper on ink
(right), set in EB Garamond like the site, with the atomic numbers in the top corners (rubric red on the
paper tile). The classic design's icons are kept on the design-classic branch.
Run: python3 tools/make_icons.py   (needs Pillow and fontTools; reads assets/fonts/eb-garamond.woff2)
"""
import io
from pathlib import Path

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
PAPER, INK, RED = "#F5EFDF", "#1E1A14", "#8E2B1F"


_CACHE = {}


def garamond(px, weight):
    """EB Garamond at a fixed weight: a static instance cut from the site's variable woff2."""
    if weight not in _CACHE:
        from fontTools.varLib.instancer import instantiateVariableFont
        f = TTFont(ROOT / "assets/fonts/eb-garamond.woff2")
        f.flavor = None
        f = instantiateVariableFont(f, {"wght": weight})
        buf = io.BytesIO(); f.save(buf)
        _CACHE[weight] = buf.getvalue()
    return ImageFont.truetype(io.BytesIO(_CACHE[weight]), int(px))


def centred(d, text, font, cx, cy, fill):
    b = d.textbbox((0, 0), text, font=font)
    d.text((cx - (b[0] + b[2]) / 2, cy - (b[1] + b[3]) / 2), text, font=font, fill=fill)


def icon(size, path, safe=0.0, numbers=True):
    """safe: inset (fraction of the side) for corner details, for maskable icons that are cropped to a circle."""
    S = size * 4
    im = Image.new("RGB", (S, S), PAPER)
    d = ImageDraw.Draw(im)
    d.rectangle([S // 2, 0, S, S], fill=INK)
    sym = garamond(S * 0.50, 640)
    # scale "He" to fit its half with a comfortable margin, then use the same size for "C"
    w = d.textbbox((0, 0), "He", font=sym)[2]
    fit = S * (0.355 - 0.6 * safe)
    if w > fit:
        sym = garamond(S * 0.50 * fit / w, 640)
    cy = S * 0.535
    centred(d, "C", sym, S * 0.25, cy, INK)
    centred(d, "He", sym, S * 0.75, cy, PAPER)
    if numbers:
        num = garamond(S * 0.115, 700)
        inset_x, inset_y = S * (0.10 + safe), S * (0.075 + safe)
        d.text((inset_x, inset_y), "6", font=num, fill=RED)
        d.text((S / 2 + inset_x - S * 0.02, inset_y), "2", font=num, fill=PAPER)
    im.resize((size, size), Image.LANCZOS).save(path, optimize=True)


if __name__ == "__main__":
    a = ROOT / "assets"
    icon(192, a / "icon-192.png")
    icon(512, a / "icon-512.png")
    icon(180, a / "apple-touch-icon.png")
    icon(512, a / "icon-maskable-512.png", safe=0.10)
    icon(64, a / "favicon-64.png", numbers=False)
    icon(128, a / "brand-128.png")
    icon(1400, "/tmp/cover.png")
    from PIL import Image as _I
    _I.open("/tmp/cover.png").convert("RGB").save(a / "podcast-cover.jpg", quality=90)
    print("icons written")

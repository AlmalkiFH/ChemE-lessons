"""Draw the ChemE Fieldbook icon: 'CHe' spelled with two periodic-table tiles, carbon (6) and helium (2)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
R = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
PAPER, INK, PETROL, RED = "#F4F1E6", "#1F1D1A", "#0B5E6B", "#B03A2E"
TILES = [("C", "6", "12.011", "Carbon", PAPER, INK), ("He", "2", "4.0026", "Helium", PETROL, PAPER)]


def tiles(d, x0, y0, tw, th, detail=True, line=None):
    line = line or max(3, int(tw * 0.03))
    for i, (sym, z, mass, name, bg, fg) in enumerate(TILES):
        x = x0 + i * tw
        d.rectangle([x, y0, x + tw, y0 + th], fill=bg, outline=INK, width=line)
        fs = ImageFont.truetype(B, int(th * 0.46))
        b = d.textbbox((0, 0), sym, font=fs)
        d.text((x + (tw - (b[2] - b[0])) / 2 - b[0], y0 + th * 0.50 - (b[3] - b[1]) / 2 - b[1]), sym, font=fs, fill=fg)
        fz = ImageFont.truetype(B, int(th * 0.15))
        d.text((x + tw * 0.09, y0 + th * 0.06), z, font=fz, fill=fg)
        if detail:
            fm = ImageFont.truetype(R, int(th * 0.085))
            bm = d.textbbox((0, 0), name, font=fm)
            d.text((x + (tw - (bm[2] - bm[0])) / 2, y0 + th * 0.80), name, font=fm, fill=fg)


def icon(size, path, pad=0.0, tight=False):
    S = size * 4
    im = Image.new("RGB", (S, S), PAPER)
    d = ImageDraw.Draw(im)
    detail = size >= 120
    inner = S * (1 - 2 * pad)
    tw = inner * (0.5 if tight else 0.43)
    th = tw * 1.18
    x0 = (S - 2 * tw) / 2
    y0 = (S - th) / 2 - S * 0.02
    tiles(d, x0, y0, tw, th, detail)
    if not tight:
        d.rectangle([x0, y0 + th + S * 0.05, x0 + tw * 0.8, y0 + th + S * 0.075], fill=RED)
    im.resize((size, size), Image.LANCZOS).save(path, optimize=True)


if __name__ == "__main__":
    a = ROOT / "assets"
    icon(192, a / "icon-192.png")
    icon(512, a / "icon-512.png")
    icon(180, a / "apple-touch-icon.png")
    icon(512, a / "icon-maskable-512.png", pad=0.1)
    icon(64, a / "favicon-64.png", tight=True)
    icon(128, a / "brand-128.png", tight=True)

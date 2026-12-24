"""Draw the ChE Mētis icon: the home page in one picture. A red sun, a distillation column with its overhead line, a ruled sky.

app   the full picture (phone home screens, link previews, alerts)
mask  the same picture with everything important inside the circle that Android may crop to
tab   fewer, bolder shapes for browser tabs
badge a white outline on nothing, for the Android status bar
The C and He tiles stay as the logo in the top bar; they are HTML, not a picture. brand-128.png and podcast-cover.jpg still
show the tiles and are not drawn here.
Run: python3 tools/make_icons.py   (needs Playwright with Chromium). The build stamps the pages' icon links by itself; raise
?v= in manifest.webmanifest and sw.js by hand when the picture changes.
"""
from pathlib import Path

A = Path(__file__).resolve().parent.parent / "assets"
PAPER, INK, RED, LINE, SOIL = "#F5EFDF", "#1F1B14", "#8A2A1C", "#C9BD9C", "#C7B48A"
SHELL = "M182 436V166a60 60 0 0 1 120 0V436Z"
PIPE = "M242 112V72H384V436"


def rules(step, w, x0=-200, x1=712, y0=-200):
    return f'<path stroke="{LINE}" stroke-width="{w}" d="' + "".join(f"M{x0} {y}H{x1}" for y in range(y0 + (16 - y0) % step, 430, step)) + '"/>'


def ground(h):
    return f'<rect x="-200" y="436" width="912" height="400" fill="{SOIL}"/><rect x="-200" y="{436 - h // 2}" width="912" height="{h}" fill="{INK}"/>'


def scene():
    trays = "".join(f'<path d="M{188 if i % 2 == 0 else 296} {y}H{262 if i % 2 == 0 else 222}v36" fill="none" stroke="{INK}" stroke-width="13"/>'
                    for i, y in enumerate((190, 250, 310)))
    return (rules(24, 4) + f'<circle cx="196" cy="222" r="148" fill="{RED}"/>'
            f'<path d="{PIPE}" fill="none" stroke="{INK}" stroke-width="34" stroke-linejoin="round"/>'
            f'<path d="{PIPE}" fill="none" stroke="{PAPER}" stroke-width="8" stroke-linejoin="round"/>'
            f'<path d="{SHELL}" fill="{PAPER}" stroke="{INK}" stroke-width="16"/><path d="M190 372h104v60h-104z" fill="{SOIL}"/>' + trays + ground(16))


def tab():
    return (f'<circle cx="184" cy="214" r="184" fill="{RED}"/>'
            f'<path d="M272 100V52H440V436" fill="none" stroke="{INK}" stroke-width="36"/>'
            f'<path d="M196 440V174a76 76 0 0 1 152 0V440Z" fill="{PAPER}" stroke="{INK}" stroke-width="36"/>'
            f'<rect x="214" y="318" width="116" height="110" fill="{SOIL}"/>' + ground(36))


def svg(body, view="0 0 512 512", bg=PAPER, r=0):
    x, y, w, h = view.split()
    back = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{bg}"/>' if bg else ""
    clip = f'<clipPath id="c"><rect width="512" height="512" rx="{r}"/></clipPath><g clip-path="url(#c)">' if r else "<g>"
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{view}">{clip}{back}{body}</g></svg>'


BADGE = ('<g fill="none" stroke="#fff" stroke-width="40"><path d="M250 100V56H420V470"/><path d="M170 470V176a80 80 0 0 1 160 0V470Z"/>'
         '<path d="M170 270H270M330 370H230"/><path d="M50 470H470"/></g>')

if __name__ == "__main__":
    from playwright.sync_api import sync_playwright
    app, mask = svg(scene()), svg(scene(), "-73 -76 640 640")
    small = svg(tab(), r=96)
    (A / "favicon.svg").write_text(small)
    with sync_playwright() as p:
        b = p.chromium.launch()
        for s, size, name in ((app, 512, "icon-512"), (app, 192, "icon-192"), (app, 180, "apple-touch-icon"), (mask, 512, "icon-maskable-512"),
                              (small, 64, "favicon-64"), (svg(BADGE, bg=None), 96, "badge-96")):
            g = b.new_page(viewport={"width": size, "height": size})
            g.set_content(f'<style>body{{margin:0}}svg{{display:block;width:{size}px;height:{size}px}}</style>{s}')
            g.screenshot(path=str(A / f"{name}.png"), omit_background=True)
            g.close()
        b.close()
    print("icons written")

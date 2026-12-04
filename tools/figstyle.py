"""Shared chart style for ChemE Fieldbook site figures (sharp SVG, real text)."""
import matplotlib
matplotlib.use("Agg")
import logging
import matplotlib.pyplot as plt
logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)
WEB_FONTS = "'Helvetica Neue', Helvetica, Arial, sans-serif"

PETROL, PETROL_L, RED, AMBER, GREY, INK, MUTED = "#0B5E6B", "#6FA3AA", "#B03A2E", "#D9822B", "#4A5561", "#1F1D1A", "#6A665C"


def apply():
    plt.rcParams.update({
        "svg.fonttype": "none", "font.family": "DejaVu Sans",
        "font.size": 11, "axes.labelsize": 11.5, "axes.titlesize": 12, "xtick.labelsize": 10.5, "ytick.labelsize": 10.5,
        "axes.edgecolor": GREY, "axes.labelcolor": INK, "xtick.color": GREY, "ytick.color": GREY, "text.color": INK,
        "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": 0.9,
        "axes.grid": True, "grid.color": "#E4E1D6", "grid.linewidth": 0.7, "axes.axisbelow": True,
        "lines.linewidth": 2.2, "legend.frameon": False, "legend.fontsize": 10.5,
        "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white",
    })


def fig(w=7.2, h=3.9, **kw):
    apply()
    return plt.subplots(figsize=(w, h), **kw)


def save(f, path):
    f.tight_layout(rect=getattr(f, "_rect", None))
    f.savefig(path, format="svg", bbox_inches="tight", pad_inches=0.12)
    plt.close(f)
    import re
    t = open(path).read()
    t = re.sub(r"font-family:\s*'?DejaVu Sans'?", "font-family: " + WEB_FONTS, t)
    t = t.replace("font-family=\"DejaVu Sans\"", "font-family=\"" + WEB_FONTS.replace("'", "") + "\"")
    open(path, "w").write(t)

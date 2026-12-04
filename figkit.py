"""figkit: house style for research figures (research-figures skill). Same look and colours in every project.

    import figkit as fk
    fk.style()                                  # once per notebook / script
    fig, ax = plt.subplots(figsize=fk.DOUBLE)
    ...
    fk.caption(fig, "Attack success across five models")
    fk.save_fig(fig, "study08/attack_by_model")  # -> <root>/study08/attack_by_model.svg + .png (600 dpi)
"""
import io
import math
import re
from pathlib import Path

import matplotlib as mpl
import numpy as np

VERSION = "1.0"

# ---------- colours (identical in every project) ----------
INK, INK_2, GRID, WHITE = "#0b0b0b", "#52514e", "#e4e3df", "#ffffff"
CATEGORICAL = ["#4cc9f0", "#4361ee", "#f72585", "#7209b7", "#b5179e", "#a4133c", "#3c096c", "#2b9348"]
OTHER = "#b0aea8"                    # grey: "other", baselines, items not in focus
GOOD, BAD = "#3a0ca3", "#f72585"
HEAT = "#3c096c"                     # heatmaps / confusion matrices: white -> this deep violet
DIVERGING = ("#4361ee", "#f72585")   # +/- data (e.g. change vs baseline): blue - white - magenta
BLUES = ["#f4f8fd", "#cde2fb", "#86b6ef", "#3987e5", "#1c5cab", "#0d366b"]   # optional second sequential

SINGLE, DOUBLE = (3.4, 2.4), (7.0, 3.2)   # paper column widths (inches)


def colors_for(names, fixed=None):
    """A fixed colour per name, in CATEGORICAL order (never cycled). `fixed` pins chosen names first."""
    out = dict(fixed or {})
    free = [c for c in CATEGORICAL if c not in out.values()]
    for n in names:
        if n not in out:
            if not free:
                raise ValueError("more than 8 categories: highlight a few and grey the rest (OTHER), group small ones "
                             "as 'other', or split into small multiples")
            out[n] = free.pop(0)
    return out


# OKLab: a colour space where equal steps look equal; ramps are computed here, never picked by eye
_M1 = np.array([[0.4122214708, 0.5363325363, 0.0514459929], [0.2119034982, 0.6806995451, 0.1073969566],
                [0.0883024619, 0.2817188376, 0.6299787005]])
_M2 = np.array([[0.2104542553, 0.7936177850, -0.0040720468], [1.9779984951, -2.4285922050, 0.4505937099],
                [0.0259040371, 0.7827717662, -0.8086757660]])


def _lin(h):
    c = np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def _oklab(h):
    return _M2 @ np.cbrt(_M1 @ _lin(h))


def _hex(lab):
    lin = np.clip(np.linalg.inv(_M1) @ (np.linalg.inv(_M2) @ lab) ** 3, 0, 1)
    c = np.where(lin <= 0.0031308, 12.92 * lin, 1.055 * lin ** (1 / 2.4) - 0.055)
    return "#" + "".join(f"{int(round(v * 255)):02x}" for v in np.clip(c, 0, 1))


def ramp(anchor, n=6):
    """n colours from white to `anchor`: same hue, even steps in lightness, colour strength kept."""
    L, a, b = _oklab(anchor)
    C, H = math.hypot(a, b), math.atan2(b, a)
    out = []
    for t in np.linspace(0, 1, n):
        c = C * min(1.0, t ** 0.6 * 1.15)
        out.append(_hex(np.array([1 + (L - 1) * t, c * math.cos(H), c * math.sin(H)])))
    return out


def cmap(kind="heat"):
    """Colour map: 'heat' (white -> deep violet), 'diverging' (blue - white - magenta) or 'blues'."""
    if kind == "heat":
        cols = ramp(HEAT)
    elif kind == "diverging":
        cols = ramp(DIVERGING[0])[::-1] + ramp(DIVERGING[1])[1:]
    else:
        cols = BLUES
    return mpl.colors.LinearSegmentedColormap.from_list(kind, cols)


def check(colors):
    """Smallest difference between any two colours, for normal vision and 3 kinds of colour blindness
    (OKLab x 100; aim for >= 8). Run it before adding any colour to the palette."""
    sims = {"normal": np.eye(3),
            "deutan": np.array([[0.367322, 0.860646, -0.227968], [0.280085, 0.672501, 0.047413], [-0.011820, 0.042940, 0.968881]]),
            "protan": np.array([[0.152286, 1.052583, -0.204868], [0.114503, 0.786281, 0.099216], [-0.003882, -0.048116, 1.051998]]),
            "tritan": np.array([[1.255528, -0.076749, -0.178779], [-0.078411, 0.930809, 0.147602], [0.004733, 0.691367, 0.303900]])}
    out = {}
    for name, M in sims.items():
        labs = [_M2 @ np.cbrt(_M1 @ np.clip(M @ _lin(h), 0, 1)) for h in colors]
        out[name] = min((100 * float(np.linalg.norm(labs[i] - labs[j])), colors[i], colors[j])
                        for i in range(len(colors)) for j in range(i + 1, len(colors)))
    for name, (d, a, b) in out.items():
        print(f"{name:7} {d:5.1f}  hardest pair {a} / {b}" + ("" if d >= 8 else "   <- low"))
    return out


# ---------- look ----------
def style():
    """Set the house look once: white background, no box, light grid behind the data, frameless legend."""
    mpl.rcParams.update({
        "figure.facecolor": WHITE, "axes.facecolor": WHITE, "savefig.facecolor": WHITE,
        "axes.edgecolor": GRID, "axes.spines.top": False, "axes.spines.right": False,
        "axes.spines.left": False, "axes.spines.bottom": True,
        "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.axisbelow": True,
        "axes.labelcolor": INK_2, "axes.labelsize": 9, "axes.titlesize": 10, "axes.titlecolor": INK,
        "xtick.color": INK_2, "ytick.color": INK_2, "xtick.labelsize": 9, "ytick.labelsize": 9,
        "xtick.major.size": 0, "ytick.major.size": 0,
        "legend.frameon": False, "legend.fontsize": 9,
        "font.size": 9, "text.color": INK, "lines.linewidth": 2,
        "axes.prop_cycle": mpl.cycler(color=CATEGORICAL),
    })


def caption(fig, text, room=0.08):
    """Caption centred at the bottom; call after drawing, before saving."""
    fig.tight_layout(rect=(0, room, 1, 1))
    fig.text(0.5, 0.01, text, ha="center", va="bottom", fontsize=10.5, color=INK)


# ---------- saving ----------
def figures_root(start=None):
    """The project's figures folder from figures.toml (searched upwards), else ./figures."""
    p = Path(start or Path.cwd()).resolve()
    for d in [p, *p.parents]:
        f = d / "figures.toml"
        if f.exists():
            m = re.search(r'^root\s*=\s*"([^"]+)"', f.read_text(), re.M)   # tiny parser: works on any Python 3
            return d / (m.group(1) if m else "figures")
    return Path.cwd() / "figures"


def save_fig(fig, name, root=None, dpi=600):
    """Save <root>/<name>.svg (white, editable text, same file for the same figure) and <name>.png (600 dpi)."""
    path = Path(root or figures_root()) / name
    path.parent.mkdir(parents=True, exist_ok=True)
    buf = io.StringIO()
    with mpl.rc_context({"svg.fonttype": "none", "svg.hashsalt": "figkit"}):
        fig.savefig(buf, format="svg", bbox_inches="tight", metadata={"Date": None})
    path.with_suffix(".svg").write_text(buf.getvalue())
    fig.savefig(path.with_suffix(".png"), dpi=dpi, bbox_inches="tight")
    return path


# ---------- intervals ----------
def wilson(x, z=1.96):
    """Percentage of True in x with a 95 % Wilson interval: (rate, low, high, n), all in %."""
    x = np.asarray(x, dtype=bool)
    n = len(x)
    if n == 0:
        return (math.nan, math.nan, math.nan, 0)
    p = x.mean()
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return (100 * p, 100 * (centre - half), 100 * (centre + half), n)

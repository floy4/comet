#!/usr/bin/env python3
"""Result charts for the project page, in the visual language of the demo deck
(COMET_V13_editable.pptx): deep-navy page, teal for COMET, blue for in-domain,
amber for out-of-domain, pastel series colours, transparent background.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "assets", "charts")
os.makedirs(OUT, exist_ok=True)

# --- palette lifted from the demo deck -------------------------------------
FG = "#EDF4F5"
SOFT = "#A1B4C1"
GRID = "#24384E"
TEAL = "#58DFC0"     # COMET
BLUE = "#90B2FF"     # in-domain
AMBER = "#FFBF70"    # out-of-domain
VIOLET = "#D5B4FF"
SAND = "#E5C28E"
SAGE = "#93C3C0"
ROSE = "#F0A2A5"
STEEL = "#B3C1D4"
MAUVE = "#E5A9CE"
GREY = "#A4B6C5"

plt.rcParams["font.family"] = ["Helvetica Neue", "Helvetica", "Arial", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["text.color"] = FG
plt.rcParams["axes.labelcolor"] = SOFT
plt.rcParams["xtick.color"] = SOFT
plt.rcParams["ytick.color"] = SOFT

CATS = ["In-domain\n(L1+L2)", "Out-of-domain\n(L3)", "Compound\n(2–4 axes)"]


def draw(fname, series, bw, callout, chip=None):
    fig, ax = plt.subplots(figsize=(7.6, 4.2), dpi=300)
    n = len(series)
    for i, (name, vals, color, emphasis) in enumerate(series):
        offs = [x + (i - (n - 1) / 2) * bw for x in range(3)]
        bars = ax.bar(offs, [0 if v is None else v for v in vals], width=bw * 0.9,
                      color=color, label=name, zorder=3,
                      edgecolor="#0D1826", linewidth=0.8)
        for b, v in zip(bars, vals):
            if v is None:
                b.set_visible(False)
                continue
            ax.text(b.get_x() + b.get_width() / 2, v + 1.6, f"{v:.1f}",
                    ha="center", va="bottom", fontsize=11.5,
                    color=FG if emphasis else SOFT,
                    fontweight="bold" if emphasis else "normal")
    ax.set_xticks(range(3))
    ax.set_xticklabels(CATS, fontsize=14, color=FG)
    ax.set_ylim(0, 124)
    ax.set_yticks([0, 20, 40, 60, 80, 100])
    ax.set_yticklabels(["0", "20", "40", "60", "80", "100"], fontsize=12, color=SOFT)
    ax.yaxis.grid(True, color=GRID, linewidth=0.9, zorder=0)
    ax.set_axisbelow(True)
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(axis="both", length=0)
    ax.text(-0.63, 116, "Success rate (%)", fontsize=12, color=SOFT, ha="left", va="center")
    leg = ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.17), ncol=3, frameon=False,
                    fontsize=11.5, handlelength=1.1, columnspacing=1.2, handletextpad=0.5)
    for t in leg.get_texts():
        t.set_color(FG)
    txt, xy, xytext = callout
    ax.annotate(txt, xy=xy, xytext=xytext, fontsize=13, fontweight="bold",
                color=AMBER, ha="center", va="center",
                bbox=dict(boxstyle="round,pad=0.36", fc="#16263A", ec=AMBER, lw=1.1),
                arrowprops=dict(arrowstyle="-|>", color=AMBER, lw=1.5,
                                shrinkA=1, shrinkB=2, connectionstyle="arc3,rad=-0.3"))
    if chip:
        ctxt, cxy = chip
        ax.text(cxy[0], cxy[1], ctxt, fontsize=12, fontweight="bold", color=AMBER,
                ha="center", va="center",
                bbox=dict(boxstyle="round,pad=0.24", fc="#16263A", ec="none"))
    fig.tight_layout(pad=0.35)
    path = os.path.join(OUT, fname)
    fig.savefig(path, transparent=True)
    plt.close(fig)
    print(f"  {fname}  {os.path.getsize(path)/1e6:.2f} MB")


# --- LIBERO-Ladder: main_v7.tex tab:main (ID/OOD) + tab:compound (Avg) ------
lib = [
    ("COMET (π0.5)",     [98.4, 91.6, 87.0], TEAL,  True),
    ("π0.5† fine-tuned", [93.3, 84.6, 81.7], BLUE,  False),
    ("COMET (OFT)",      [74.9, 68.1, 70.5], SAND,  False),
    ("OpenVLA-OFT† FT",  [66.7, 58.6, 57.2], SAGE,  False),
    ("Cosmos-Policy",    [90.4, 84.1, 83.6], VIOLET, False),
]
bw = 0.175
x_pi = 1 + (-(len(lib) - 1) / 2 + 0.5) * bw
x_oft = 1 + (-(len(lib) - 1) / 2 + 2.5) * bw
draw("libero.png", lib, bw, ("OOD +7.0 pts", (x_pi, 89.5), (x_pi - 0.04, 113)),
     chip=("+9.5 pts", (x_oft - 0.02, 80.0)))

# --- RoboTwin-Ladder: main_v7.tex tab:robotwin + tab:robotwin:compound ------
rt = [
    ("COMET (π0.5)",    [71.5, 67.9, 41.5], TEAL,   True),
    ("π0.5† fine-tuned", [60.4, 53.7, 23.9], ROSE,   False),
    ("COMET (X-VLA)",   [56.7, 49.8, 22.7], SAGE,   False),
    ("X-VLA† fine-tuned", [51.4, 43.2, 15.1], GREY,   False),
    ("Fast-WAM (DR)",   [None, None, 38.2], VIOLET, False),
]
bw = 0.16
x_pi = 1 + (-(len(rt) - 1) / 2 + 0.5) * bw
draw("robotwin.png", rt, bw, ("OOD +14.2 pts", (x_pi, 69.5), (x_pi - 0.03, 111)))
print("charts written to", OUT)

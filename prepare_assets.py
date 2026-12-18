#!/usr/bin/env python3
"""Prepare the asset folder for the COMET / Ladder project page.

- rasterise the paper figures (PDF -> PNG at 2x)
- copy the real-robot videos and export poster frames
- rebuild the two result charts with English labels for the web page

Run:  python3 prepare_assets.py
"""
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PAPER = os.path.abspath(os.path.join(HERE, "..", "paper"))
COMET = os.path.abspath(os.path.join(HERE, ".."))
PPT = os.path.abspath(os.path.join(COMET, "ppt"))
OUT = os.path.join(HERE, "assets")

IMG = os.path.join(OUT, "img")
CHARTS = os.path.join(OUT, "charts")
VIDEO = os.path.join(OUT, "video")

# paper figure PDF -> output name
FIGURES = {
    "1_teaser.pdf": "teaser.png",
    "method2.pdf": "method.png",
    "benchmark2.pdf": "benchmark.png",
    "real.pdf": "real.png",
    "calibration.pdf": "calibration.png",
    "put_carrot.pdf": "carrot.png",
    "Insert_peg.pdf": "peg.png",
}
VIDEOS = {
    "COMET_V12.mp4": "carrot_and_peg.mp4",
    "COMET_V3_final.mp4": "peg_closeup.mp4",
    "COMET_V4.mp4": "peg_wide.mp4",
}


def rasterise():
    import fitz
    for src, dst in FIGURES.items():
        path = os.path.join(PAPER, "figs", src)
        if not os.path.exists(path):
            print("  skip (missing):", src)
            continue
        doc = fitz.open(path)
        page = doc[0]
        # 2x the placed size: the widest figure is ~7.3in wide on the slide
        zoom = 2.0 if src in ("1_teaser.pdf", "method2.pdf") else 2.2
        pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), alpha=False)
        out = os.path.join(IMG, dst)
        pix.save(out)
        print(f"  {src} -> {dst}  {pix.width}x{pix.height}  {os.path.getsize(out)/1e6:.2f} MB")


def copy_videos():
    for src, dst in VIDEOS.items():
        path = os.path.join(COMET, "multimodal", src)
        if not os.path.exists(path):
            print("  skip (missing):", src)
            continue
        out = os.path.join(VIDEO, dst)
        shutil.copy2(path, out)
        print(f"  {src} -> {dst}  {os.path.getsize(out)/1e6:.1f} MB")
        # poster frame via QuickLook (first frame)
        subprocess.run(["qlmanage", "-t", "-s", "1400", "-o", VIDEO, path],
                       capture_output=True)
        poster = os.path.join(VIDEO, src + ".png")
        if os.path.exists(poster):
            final = os.path.join(VIDEO, os.path.splitext(dst)[0] + ".jpg")
            shutil.move(poster, final)
            print(f"    poster -> {os.path.basename(final)}")


def charts():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib import font_manager

    have = {f.name for f in font_manager.fontManager.ttflist}
    fam = next((f for f in ("Helvetica Neue", "Helvetica", "Arial", "Arial Unicode MS")
                if f in have), "Arial")
    plt.rcParams["font.family"] = fam
    plt.rcParams["axes.unicode_minus"] = False

    TEXT, MUTED, GRID, RULE = "#2D2D2D", "#6B7280", "#E5E7EB", "#D1D5DB"
    CATS = ["In-domain\n(L1+L2)", "Out-of-domain\n(L3)", "Compound\n(2–4 axes)"]
    COLORS = {"comet": "#2E75B6", "base": "#1F4E79", "comet2": "#5AA2D0",
              "base2": "#3A6B93", "zero": "#8FAADC", "dr": "#9CA3AF"}

    def draw(fname, series, bw, callout, chip=None):
        fig, ax = plt.subplots(figsize=(7.6, 4.3), dpi=300)
        n = len(series)
        for i, (name, vals, key) in enumerate(series):
            offs = [x + (i - (n - 1) / 2) * bw for x in range(3)]
            bars = ax.bar(offs, [0 if v is None else v for v in vals], width=bw * 0.9,
                          color=COLORS[key], label=name, zorder=3,
                          edgecolor="white", linewidth=0.6)
            for b, v in zip(bars, vals):
                if v is None:
                    b.set_visible(False)
                    continue
                ax.text(b.get_x() + b.get_width() / 2, v + 1.5, f"{v:.1f}",
                        ha="center", va="bottom", fontsize=11,
                        color=TEXT if i < 2 else "#6B7280",
                        fontweight="bold" if i == 0 else "normal")
        ax.set_xticks(range(3))
        ax.set_xticklabels(CATS, fontsize=14, color=TEXT)
        ax.set_ylim(0, 124)
        ax.set_yticks([0, 20, 40, 60, 80, 100])
        ax.set_yticklabels(["0", "20", "40", "60", "80", "100"], fontsize=12, color=MUTED)
        ax.yaxis.grid(True, color=GRID, linewidth=0.8, zorder=0)
        ax.set_axisbelow(True)
        for sp in ("top", "right", "left"):
            ax.spines[sp].set_visible(False)
        ax.spines["bottom"].set_color(RULE)
        ax.tick_params(axis="both", length=0)
        ax.text(-0.64, 116, "Success rate (%)", fontsize=12, color=MUTED, ha="left", va="center")
        ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.16), ncol=3, frameon=False,
                  fontsize=11.5, handlelength=1.2, columnspacing=1.3, labelcolor=TEXT)
        txt, xy, xytext = callout
        ax.annotate(txt, xy=xy, xytext=xytext, fontsize=13, fontweight="bold",
                    color="#7A5200", ha="center", va="center",
                    bbox=dict(boxstyle="round,pad=0.35", fc="#FFF2CC", ec="#E6C800", lw=1.0),
                    arrowprops=dict(arrowstyle="-|>", color="#E6C800", lw=1.4,
                                    shrinkA=1, shrinkB=2, connectionstyle="arc3,rad=-0.3"))
        if chip:
            ctxt, cxy = chip
            ax.text(cxy[0], cxy[1], ctxt, fontsize=12, fontweight="bold", color="#7A5200",
                    ha="center", va="center",
                    bbox=dict(boxstyle="round,pad=0.22", fc="#FFFBEA", ec="none"))
        fig.tight_layout(pad=0.35)
        out = os.path.join(CHARTS, fname)
        fig.savefig(out, facecolor="white")
        plt.close(fig)
        print(f"  {fname}  {os.path.getsize(out)/1e6:.2f} MB")

    # --- LIBERO-Ladder (main_v7.tex tab:main / tab:compound) ---
    s = [("COMET (π0.5)", [98.4, 91.6, 87.0], "comet"),
         ("π0.5† fine-tuned", [93.3, 84.6, 81.7], "base"),
         ("COMET (OFT)", [74.9, 68.1, 70.5], "comet2"),
         ("OpenVLA-OFT† fine-tuned", [66.7, 58.6, 57.2], "base2"),
         ("Cosmos-Policy", [90.4, 84.1, 83.6], "zero")]
    bw = 0.175
    x_pi = 1 + (-(len(s) - 1) / 2 + 0.5) * bw
    x_oft = 1 + (-(len(s) - 1) / 2 + 2.5) * bw
    draw("libero.png", s, bw, ("OOD +7.0 pts", (x_pi, 89.5), (x_pi - 0.04, 114)),
         chip=("+9.5 pts", (x_oft - 0.02, 81.0)))

    # --- RoboTwin-Ladder (main_v7.tex tab:robotwin / tab:robotwin:compound) ---
    s = [("COMET (π0.5)", [71.5, 67.9, 41.5], "comet"),
         ("π0.5† fine-tuned", [60.4, 53.7, 23.9], "base"),
         ("COMET (X-VLA)", [56.7, 49.8, 22.7], "comet2"),
         ("X-VLA† fine-tuned", [51.4, 43.2, 15.1], "base2"),
         ("Fast-WAM (DR)", [None, None, 38.2], "dr")]
    bw = 0.16
    x_pi = 1 + (-(len(s) - 1) / 2 + 0.5) * bw
    draw("robotwin.png", s, bw, ("OOD +14.2 pts", (x_pi, 69.5), (x_pi - 0.03, 112)))


if __name__ == "__main__":
    for d in (IMG, CHARTS, VIDEO):
        os.makedirs(d, exist_ok=True)
    print("figures:")
    rasterise()
    print("videos:")
    copy_videos()
    print("charts:")
    charts()
    total = sum(os.path.getsize(os.path.join(dp, f))
                for dp, _, fs in os.walk(OUT) for f in fs)
    print(f"total assets: {total/1e6:.1f} MB")

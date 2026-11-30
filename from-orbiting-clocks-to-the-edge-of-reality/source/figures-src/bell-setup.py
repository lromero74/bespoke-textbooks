"""Fig 13-2: A Bell test (line-art block diagram).

House style: matplotlib, light background, readable at 6in wide.
No formulas, no numbers, no angles on the figure.
Physics constraint: arrows point OUTWARD from the source only;
nothing on the figure links the two detectors to each other.
H/T strips are one example run: pairwise complementary, each strip 3H/3T.
Output: images/figures/bell-setup.png (path below) (1500 px wide).
"""
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle
OUT = Path(__file__).resolve().parent.parent / "images" / "figures" / "bell-setup.png"

W, H, DPI = 1500, 700, 100

BG = "#ffffff"
BOX_FACE = "#eef4fb"
BOX_EDGE = "#2b5d8a"
ARROW = "#2b5d8a"
STRIP_FACE = "#f4f4f4"
STRIP_EDGE = "#666666"
BAR_FACE = "#eaf7ee"
BAR_EDGE = "#1d7a3a"

fig, ax = plt.subplots(figsize=(W / DPI, H / DPI), dpi=DPI)
ax.set_xlim(0, W)
ax.set_ylim(0, H)
ax.axis("off")
fig.patch.set_facecolor(BG)
ax.set_facecolor(BG)

ax.text(W / 2, 645, "A Bell test", ha="center", va="center",
        fontsize=30, fontweight="bold")


def box(x, y, w, h, title, sub=None, face=BOX_FACE, edge=BOX_EDGE,
        title_size=17):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=8",
                                facecolor=face, edgecolor=edge, linewidth=2.5))
    if sub is None:
        ax.text(x + w / 2, y + h / 2, title, ha="center", va="center",
                fontsize=title_size, fontweight="bold")
    else:
        ax.text(x + w / 2, y + h / 2 + 24, title, ha="center", va="center",
                fontsize=title_size, fontweight="bold")
        ax.text(x + w / 2, y + h / 2 - 30, sub, ha="center", va="center",
                fontsize=13)


def dial(cx, cy, angle_deg, r=24):
    ax.add_patch(Circle((cx, cy), r, facecolor="white", edgecolor=BOX_EDGE,
                        linewidth=2))
    a = math.radians(angle_deg)
    ax.plot([cx, cx + (r - 4) * math.cos(a)],
            [cy, cy + (r - 4) * math.sin(a)],
            color=BOX_EDGE, linewidth=2.5)
    ax.plot(cx, cy, marker="o", color=BOX_EDGE, markersize=4)


def arrow(x1, y, x2):
    ax.add_patch(FancyArrowPatch((x1, y), (x2, y), arrowstyle="-|>",
                                 mutation_scale=22, linewidth=2.5, color=ARROW))


# Source (centre) and detectors (left / right). Taller detector boxes
# hold the title on top and the setting dial below it.
ax.add_patch(FancyBboxPatch((600, 380), 300, 170, boxstyle="round,pad=8",
                            facecolor=BOX_FACE, edgecolor=BOX_EDGE,
                            linewidth=2.5))
ax.text(750, 490, "Source of\nentangled pairs", ha="center", va="center",
        fontsize=16, fontweight="bold")
ax.add_patch(FancyBboxPatch((80, 380), 300, 170, boxstyle="round,pad=8",
                            facecolor=BOX_FACE, edgecolor=BOX_EDGE,
                            linewidth=2.5))
ax.text(230, 522, "Detector A", ha="center", va="center",
        fontsize=17, fontweight="bold")
ax.add_patch(FancyBboxPatch((1120, 380), 300, 170, boxstyle="round,pad=8",
                            facecolor=BOX_FACE, edgecolor=BOX_EDGE,
                            linewidth=2.5))
ax.text(1270, 522, "Detector B", ha="center", va="center",
        fontsize=17, fontweight="bold")

# Setting dials: chosen independently at the last moment (no numbers).
# Both dials show the SAME setting: perfect (anti-)correlation holds only
# when the two detectors measure the same way. Varying the settings is
# where Bell's test lives (book caption says so).
dial(230, 452, 35)
ax.text(230, 412, "setting (same)", ha="center", va="center", fontsize=11,
        style="italic")
dial(1270, 452, 35)
ax.text(1270, 412, "setting (same)", ha="center", va="center", fontsize=11,
        style="italic")

# Particles fly OUTWARD from the source to each detector.
arrow(600, 490, 385)
arrow(900, 490, 1115)
ax.text(492, 460, "particles fly out", ha="center", va="center", fontsize=12,
        style="italic", bbox=dict(facecolor="white", edgecolor="none", pad=2))
ax.text(1007, 460, "particles fly out", ha="center", va="center", fontsize=12,
        style="italic", bbox=dict(facecolor="white", edgecolor="none", pad=2))

# One example run of results under each detector (complementary, each random).
ax.text(230, 354, "Detector A's record:", ha="center", va="center",
        fontsize=12, style="italic")
box(80, 262, 300, 64, "H  T  T  H  T  H", face=STRIP_FACE, edge=STRIP_EDGE,
    title_size=19)
ax.text(1270, 354, "Detector B's record:", ha="center", va="center",
        fontsize=12, style="italic")
box(1120, 262, 300, 64, "T  H  H  T  H  T", face=STRIP_FACE, edge=STRIP_EDGE,
    title_size=19)

# Bottom bar: comparison happens afterwards, classically.
ax.add_patch(FancyBboxPatch((100, 110), 1300, 90, boxstyle="round,pad=8",
                            facecolor=BAR_FACE, edgecolor=BAR_EDGE,
                            linewidth=2.5))
ax.text(750, 155, "Compare the two records afterwards "
        "(ordinary, slower-than-light channel)",
        ha="center", va="center", fontsize=16)

fig.savefig(OUT, dpi=DPI, facecolor=BG)
print("saved", OUT)

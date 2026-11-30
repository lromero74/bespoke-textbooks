"""Fig 4-3: atomic clock feedback loop (line-art block diagram).

House style: matplotlib, light background, readable when printed 6in wide.
Only number on the figure: 9,192,631,770 Hz (per text-v12 art spec).
Coordinates are in pixels: 1500 x 700.
Output: images/figures/atomic-clock-loop.png (path below).
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
OUT = Path(__file__).resolve().parent.parent / "images" / "figures" / "atomic-clock-loop.png"

W, H, DPI = 1500, 700, 100

BG = "#ffffff"
BOX_FACE = "#eef4fb"
BOX_EDGE = "#2b5d8a"
ARROW = "#2b5d8a"
OUT_EDGE = "#1d7a3a"
OUT_FACE = "#eaf7ee"

fig, ax = plt.subplots(figsize=(W / DPI, H / DPI), dpi=DPI)
ax.set_xlim(0, W)
ax.set_ylim(0, H)
ax.axis("off")
fig.patch.set_facecolor(BG)
ax.set_facecolor(BG)

ax.text(W / 2, 635, "How an atomic clock holds its frequency",
        ha="center", va="center", fontsize=30, fontweight="bold")

boxes = [
    # (x, y, w, h, title, subtitle, face, edge)
    (25, 330, 250, 150, "Oscillator", "tunable frequency",
     BOX_FACE, BOX_EDGE),
    (425, 330, 250, 150, "Caesium atoms",
     "flip when the\nfrequency is right", BOX_FACE, BOX_EDGE),
    (825, 330, 250, 150, "Detector", "counts flipped\natoms",
     BOX_FACE, BOX_EDGE),
    (1225, 330, 250, 150, "Error signal", "too many or\ntoo few flipped?",
     BOX_FACE, BOX_EDGE),
    (40, 110, 320, 150, "Output:\noscillator cycles",
     "9,192,631,770 Hz\ndefines the second", OUT_FACE, OUT_EDGE),
]

for x, y, w, h, title, sub, face, edge in boxes:
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=8",
                                facecolor=face, edgecolor=edge, linewidth=2.5))
    ax.text(x + w / 2, y + h / 2 + 30, title, ha="center", va="center",
            fontsize=14, fontweight="bold")
    ax.text(x + w / 2, y + h / 2 - 34, sub, ha="center", va="center", fontsize=14)


def harrow(x1, y, x2, label):
    ax.add_patch(FancyArrowPatch((x1, y), (x2, y), arrowstyle="-|>",
                                 mutation_scale=22, linewidth=2.5, color=ARROW))
    ax.text((x1 + x2) / 2, y + 34, label, ha="center", va="center",
            fontsize=12, style="italic",
            bbox=dict(facecolor="white", edgecolor="none", pad=2))


MID = 405  # vertical centre of the four main boxes
harrow(275, MID, 425, "microwaves")
harrow(675, MID, 825, "flipped atoms")
harrow(1075, MID, 1225, "count")

# Feedback: error signal steers the oscillator (return arc above the boxes).
ax.add_patch(FancyArrowPatch((1300, 480), (200, 480), arrowstyle="-|>",
                             mutation_scale=22, linewidth=2.5, color=ARROW,
                             connectionstyle="arc3,rad=0.15"))
ax.text(750, 595, "steers the oscillator toward the flip peak",
        ha="center", va="center", fontsize=15, style="italic",
        bbox=dict(facecolor="white", edgecolor="none", pad=2))

# Output branch: the clock's output is the OSCILLATOR's own disciplined cycles
# (the detector only counts atoms to build the error signal).
ax.add_patch(FancyArrowPatch((200, 330), (200, 266), arrowstyle="-|>",
                             mutation_scale=22, linewidth=2.5, color=ARROW))
ax.text(268, 290, "cycles out", ha="center", va="center", fontsize=13,
        style="italic",
        bbox=dict(facecolor="white", edgecolor="none", pad=2))

fig.savefig(OUT, dpi=DPI, facecolor=BG)
print("saved", OUT)

"""Reproduce images/figures/assist.png: gravity-assist schematic + probe bars.

LEFT (schematic, illustrative path — no formula; labels match the original):
  'Planetary gravity assist', orange 'Jupiter' disc, dashed brown
  'Planet orbit motion ->', blue bent path with 'Incoming (slower)' and
  'Outgoing (faster)' callouts, grey 'Path bends behind the moving planet'.
RIGHT (bar chart — values from the book's Ch9 spacecraft table,
180-escape.html, encoded as named constants, NOT computed):
  current speeds vs Sun (km/s): V1 16.9, V2 15.3, NH 13.6, P10 11.8, P11 11.1
  local solar escape speeds:    V1 3.2,  V2 3.5,  NH 5.2,  P10 3.6,  P11 3.9
  NOTE: the ORIGINAL art labels Pioneer 10 '11.9' but the Ch9 table says
  ~11.8; this script uses the table (11.8) and flags the mismatch.
Conventions: matplotlib only, default DejaVu Sans, fixed figsize+dpi.
OUT resolves to <repo>/images/figures/assist.png when run from the repo.
"""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch
from matplotlib.gridspec import GridSpec

OUT = Path(__file__).parent.parent / "images" / "figures" / "assist.png"

# From the Ch9 spacecraft table (180-escape.html): (current, local escape).
PROBES = [
    ("Voyager 1", 16.9, 3.2),
    ("Voyager 2", 15.3, 3.5),
    ("New Horizons", 13.6, 5.2),
    ("Pioneer 10", 11.8, 3.6),  # table says 11.8; original art shows 11.9
    ("Pioneer 11", 11.1, 3.9),
]

fig = plt.figure(figsize=(13.66, 6.05), dpi=100)
fig.subplots_adjust(left=0.07, right=0.97, bottom=0.22, top=0.88)
gs = GridSpec(1, 2, width_ratios=[1, 2.1], wspace=0.28)

# ---- left: gravity-assist schematic ----
ax = fig.add_subplot(gs[0])
ax.set_xlim(0, 100)
ax.set_ylim(0, 100)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title("Planetary gravity assist", fontsize=14, pad=8, loc="left")


def catmull_rom(points, samples=25):
    """Smooth interpolating curve through waypoints (schematic path only)."""
    pts = np.asarray(points, float)
    out = []
    ext = np.vstack([pts[0], pts, pts[-1]])
    for i in range(len(pts) - 1):
        p0, p1, p2, p3 = ext[i:i + 4]
        t = np.linspace(0, 1, samples)[:, None]
        seg = (0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2
               - p3) * t ** 2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
        out.append(seg)
    return np.vstack(out)


ax.add_patch(Circle((38, 52), 13, facecolor="#e67e22", edgecolor="#b35a00",
                    linewidth=1.5, zorder=3))
ax.text(38, 52, "Jupiter", ha="center", va="center", fontsize=11,
        fontweight="bold", color="white", zorder=4)
ax.annotate("", xy=(95, 56), xytext=(8, 56),
            arrowprops=dict(color="#8B4512", linewidth=2, linestyle="--",
                             shrinkA=0, shrinkB=2))
ax.text(45, 70, "Planet orbit motion \u2192", fontsize=11, color="#8B4512",
        ha="center")

# Waypoints chosen to swing right of the planet disc (centre (38,52), r 13);
# the curve itself carries no numbers — it is an illustration.
way = [(4, 12), (18, 15), (30, 22), (43, 32), (56, 47), (64, 62), (74, 76),
       (88, 88)]
curve = catmull_rom(way)
ax.plot(curve[:, 0], curve[:, 1], color="#1f77b4", linewidth=2.5)
ax.annotate("Incoming\n(slower)", xy=(10, 13.5), xytext=(2, 26),
            fontsize=11, color="#1f77b4", ha="left",
            arrowprops=dict(color="#1f77b4", linewidth=1.5,
                             arrowstyle="-|>", mutation_scale=12,
                             shrinkB=4))
ax.annotate("Outgoing\n(faster)", xy=(curve[-1, 0], curve[-1, 1]),
            xytext=(64, 92),
            fontsize=11, color="#1a9850", ha="left",
            arrowprops=dict(color="#1a9850", linewidth=1.5,
                             arrowstyle="-|>", mutation_scale=12,
                             shrinkB=4))
ax.text(30, 6, "Path bends behind\nthe moving planet", fontsize=10,
        color="#555555", ha="left", va="top")

# ---- right: escaping-probe bars ----
bx = fig.add_subplot(gs[1])
names = [p[0] for p in PROBES][::-1]
cur = np.array([p[1] for p in PROBES][::-1])
esc = np.array([p[2] for p in PROBES][::-1])
centers = np.array([2.0 * i for i in range(len(names))])
bx.barh(centers + 0.45, cur, height=0.7, color="#2563eb",
        label="Current speed (km/s)")
bx.barh(centers - 0.45, esc, height=0.7, color="#1a9850",
        label="Local solar escape speed")
for yc, v in zip(centers + 0.45, cur):
    bx.text(v + 0.25, yc, f"{v:.1f}", fontsize=13, color="#2563eb",
            va="center")
bx.set_yticks(centers)
bx.set_yticklabels(names, fontsize=14)
bx.set_ylim(-1.2, 9.4)
bx.set_xlim(0, 21)
bx.set_xlabel("Speed relative to Sun (km/s)", fontsize=13)
bx.set_title("Escaping probes easily beat local escape speed", fontsize=14,
             pad=8)
bx.grid(True, axis="x", color="#e5e5e5", linewidth=0.8)
bx.set_axisbelow(True)
bx.legend(loc="lower center", bbox_to_anchor=(0.5, -0.20), ncol=2,
         fontsize=11, frameon=False)

fig.savefig(OUT, dpi=100)
print("saved", OUT)

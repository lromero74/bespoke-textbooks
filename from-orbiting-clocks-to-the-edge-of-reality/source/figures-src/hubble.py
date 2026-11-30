"""Reproduce images/figures/hubble.png: Hubble's discovery scatter + law.

Red line is COMPUTED: v = H0*d with H0 = 70 km/s/Mpc (book's value).
Blue dots are ILLUSTRATIVE scatter about that line (no dataset survives in
the repo): fixed-seed Gaussian scatter, denser nearby, sparser far —
same content and look as the original, not the same points. Seed fixed.
Conventions: matplotlib only, default DejaVu Sans, fixed figsize+dpi.
OUT resolves to <repo>/images/figures/hubble.png when run from the repo.
"""
import os
import sys
from pathlib import Path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import figstyle
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = Path(__file__).parent.parent / "images" / "figures" / "hubble.png"

H0 = 70.0  # km/s/Mpc, the book's rounded Hubble constant
rng = np.random.default_rng(20260529)  # fixed seed: same dots every run

d_near = rng.uniform(2.0, 62.0, 40)
d_far = np.array([81, 87, 88, 95, 97, 112, 130, 132, 148, 157, 176, 184],
                 dtype=float)
d = np.concatenate([d_near, d_far])
v = H0 * d * (1.0 + rng.normal(0.0, 0.075, d.size))
v = np.clip(v, 0, None)
print(f"{d.size} points, H0={H0}")

fig, ax = plt.subplots(figsize=(14.19, 5.81), dpi=100)
ax.scatter(d, v, color="#2563eb", s=110, zorder=3)
dd = np.linspace(0, 211, 300)
ax.plot(dd, H0 * dd, color="#d62728", linewidth=2.5,
        label="Hubble's law: v = H\u2080 \u00d7 d, H\u2080 \u2248 70 km/s "
              "per megaparsec")
ax.set_xlim(0, 211)
ax.set_ylim(0, 15000)
figstyle.apply(ax, 1419,
                 title="Hubble's discovery: the farther a galaxy, the "
                 "faster it recedes",
                 xlabel="Distance (megaparsecs)",
                 ylabel="Recession speed (km/s)")
ax.grid(True, color="#e5e5e5", linewidth=0.8)
ax.set_axisbelow(True)
ax.legend(loc="upper left", fontsize=figstyle.LEGEND * figstyle.scale(1419))
fig.tight_layout()
fig.savefig(OUT, dpi=100)
print("saved", OUT)

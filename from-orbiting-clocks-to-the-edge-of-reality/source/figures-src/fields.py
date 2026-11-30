"""Reproduce images/figures/fields.png: three fields with wave packets.

The wave packets are REAL Gaussian-modulated sine packets (deterministic,
no randomness): y = A*sin(2*pi*(x-c)/L)*exp(-((x-c)/w)^2) on flat baselines.
Centres/widths chosen to match the original's layout; the packet shapes are
illustrative, not measured data.
Conventions: matplotlib only, default DejaVu Sans, fixed figsize+dpi.
OUT resolves to <repo>/images/figures/fields.png when run from the repo.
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

OUT = Path(__file__).parent.parent / "images" / "figures" / "fields.png"

fig, ax = plt.subplots(figsize=(14.20, 5.81), dpi=100)
ax.set_xlim(0, 100)
ax.set_ylim(0, 100)
ax.axis("off")
SC = figstyle.scale(1420)
ax.set_title("All 18 fields fill every point in space \u2014 particles are "
             "localized energy ripples", fontsize=figstyle.TITLE * SC, pad=10)

x = np.linspace(0, 100, 2000)


def packet(x, c, w, L, A):
    return A * np.sin(2 * np.pi * (x - c) / L) * np.exp(-((x - c) / w) ** 2)


y1 = 78 + 5 * np.sin(2 * np.pi * (x + 10) / 110.0)
ax.plot(x, y1, color="#3d4f5f", linewidth=2.5)
ax.text(1, 90, "1. Gravitational field (spacetime geometry)", fontsize=figstyle.LABEL * SC,
        color="#3d4f5f", ha="left", va="center")

y2 = 50 + packet(x, 50, 7.5, 6.0, 17.0)
ax.plot(x, y2, color="#c56a00", linewidth=2.5)
ax.text(1, 74, "2. Electromagnetic field",
        fontsize=figstyle.LABEL * SC, color="#8B4512", ha="left", va="center")
ax.text(1, 64, "(localized ripple = photon)",
        fontsize=figstyle.NOTE * SC, color="#8B4512", ha="left", va="center")

y3 = (22 + packet(x, 20, 5.0, 5.0, 12.0) + packet(x, 72, 5.0, 5.0, 12.0))
ax.plot(x, y3, color="#2563eb", linewidth=2.5)
ax.text(1, 40, "3. Electron field (localized ripples = electrons)",
        fontsize=figstyle.LABEL * SC, color="#2563eb", ha="left", va="center")

ax.annotate("Energy handoff\n(emits light)", xy=(48, 60), xytext=(30, 68),
            fontsize=figstyle.NOTE * SC, color="#1a9850", ha="left", va="bottom",
            arrowprops=dict(color="#1a9850", linewidth=1.5, arrowstyle="-|>",
                             mutation_scale=11, shrinkB=4))
ax.annotate("Energy handoff\n(absorbs light)", xy=(76, 30), xytext=(86, 70),
            fontsize=figstyle.NOTE * SC, color="#1a9850", ha="left", va="top",
            arrowprops=dict(color="#1a9850", linewidth=1.5, arrowstyle="-|>",
                             mutation_scale=11, shrinkB=4))

fig.savefig(OUT, dpi=100)
print("saved", OUT)

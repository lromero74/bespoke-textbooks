"""Reproduce images/figures/resolution.png: diffraction limit vs aperture.

theta = 1.22 lambda / D at lambda = 550 nm, computed in-script; the eye
and a 10-metre telescope are marked at their computed values.
Deterministic: no randomness.

Conventions: matplotlib only, default DejaVu Sans, fixed figsize+dpi.
OUT resolves to <repo>/images/figures/resolution.png when run from the
repo (figures-src/ layout); locally it renders into images/figures/ for review.
"""
import os
import sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import figstyle

OUT = Path(__file__).parent.parent / "images" / "figures" / "resolution.png"

LAM = 550e-9  # m, green light
D = np.logspace(-3, 1.2, 200)  # m, pupil to over 10 m
theta_arcsec = 1.22 * LAM / D * 206265.0

DPI = 150
fig, ax = plt.subplots(figsize=(7.0, 5.0), dpi=DPI)
W_PX = int(7.0 * DPI)
sc = figstyle.apply(ax, W_PX, title="Sharper with size: the diffraction limit",
                    xlabel="telescope diameter (m)", ylabel="sharpest detail (arcseconds)")
ax.set_xscale("log")
ax.set_yscale("log")
ax.plot(D, theta_arcsec, linewidth=2.0)
for d, tag in ((5e-3, "human eye"), (10.0, "10-metre telescope")):
    t = 1.22 * LAM / d * 206265.0
    ax.plot(d, t, marker="o", markersize=7)
    ax.text(d * 1.25, t * 1.3, f"{tag}\n{t:.2g} arcsec", fontsize=figstyle.NOTE * sc)
fig.tight_layout()
fig.savefig(OUT)
print(f"wrote {OUT}")

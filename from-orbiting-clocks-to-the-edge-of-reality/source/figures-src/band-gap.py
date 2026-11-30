"""Reproduce images/figures/band-gap.png (name TBD by author).

Photon energy E = h*c/lambda, COMPUTED (no typed conversions).
Markers (computed): silicon band gap 1.12 eV -> cutoff 1,110 nm (book constants);
red laser 650 nm -> 1.91 eV. The shaded region marks photons too weak
for silicon (E < 1.12 eV).
Conventions: matplotlib only, default DejaVu Sans, fixed figsize+dpi.
OUT resolves to <repo>/images/figures/band-gap.png when run from the
repo.
"""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = Path(__file__).parent.parent / "images" / "figures" / "band-gap.png"

# The BOOK's rounded constants (its Going Deeper boxes print 1,110 nm):
H = 6.63e-34
C = 3.0e8
EV = 1.6e-19
HC_EV_NM = H * C / EV * 1e9  # = 1243.125 eV*nm

E_SI = 1.12  # eV, silicon band gap (book value)
LAM_SI = HC_EV_NM / E_SI  # -> 1107 nm, computed
LAM_RED, E_RED = 650.0, HC_EV_NM / 650.0  # -> 1.91 eV, computed
print(f"hc={HC_EV_NM:.2f} eV*nm; Si cutoff={LAM_SI:.1f} nm; "
      f"red 650nm={E_RED:.3f} eV")

lam = np.logspace(np.log10(200.0), np.log10(2000.0), 600)
fig, ax = plt.subplots(figsize=(14.19, 5.81), dpi=100)
ax.loglog(lam, HC_EV_NM / lam, color="#1f77b4", linewidth=2.5)
ax.axhline(E_SI, color="#1a9850", linewidth=1.5, linestyle="--")
ax.axvline(LAM_SI, color="#1a9850", linewidth=1.5, linestyle="--")
ax.fill_between(lam[lam > LAM_SI], 0.4, E_SI, color="#1a9850", alpha=0.10)
ax.set_xlim(200, 2000)
ax.set_ylim(0.4, 8.0)
ax.set_xlabel("Wavelength (nm)", fontsize=13)
ax.set_ylabel("Photon energy (eV)", fontsize=13)
ax.set_title("Photon energy vs wavelength (E = hc/\u03bb)", fontsize=15)
ax.grid(True, which="both", color="#e5e5e5", linewidth=0.8)
ax.set_axisbelow(True)
ax.plot([LAM_SI], [E_SI], marker="o", color="black", markersize=8, zorder=5)
ax.text(LAM_SI * 1.12, E_SI * 1.25,
        f"silicon band gap\n{E_SI} eV = {LAM_SI:,.0f} nm cutoff",
        fontsize=12, ha="left", va="bottom")
ax.plot([LAM_RED], [E_RED], marker="o", color="black", markersize=8,
        zorder=5)
ax.text(LAM_RED * 0.55, E_RED * 1.18,
        f"red laser\n{LAM_RED:.0f} nm = {E_RED:.2f} eV", fontsize=12,
        ha="left", va="bottom")
ax.text(1600, 0.62, "too weak for silicon", fontsize=12, color="#1a9850",
        ha="center", va="center")

ax.set_xticks([300, 500, 1000, 2000])
ax.set_xticklabels(["300", "500", "1000", "2000"])
ax.set_yticks([0.5, 1, 2, 3, 5])
ax.set_yticklabels(["0.5", "1", "2", "3", "5"])
ax.xaxis.set_minor_formatter(plt.NullFormatter())
ax.yaxis.set_minor_formatter(plt.NullFormatter())
fig.tight_layout()
fig.savefig(OUT, dpi=100)
print("saved", OUT)

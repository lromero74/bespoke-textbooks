"""Reproduce images/figures/gamma.png: time-dilation factor curve.

gamma(beta) = 1/sqrt(1-beta^2), computed — never typed.
Annotated points (computed in-script):
  ISS (v=7.66 km/s) and Parker Solar Probe (v=192 km/s): gamma ~= 1.0000000003/2
  v = sqrt(3)/2 c = 0.866c -> gamma exactly 2 (half rate)
  muons v = 0.998c -> gamma ~= 15.82 (~16x slow)
Conventions: matplotlib only, default DejaVu Sans, fixed figsize+dpi.
OUT resolves to <repo>/images/figures/gamma.png when run from the repo
(figures-src/ layout); locally it renders into images/figures/ for review.
"""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = Path(__file__).parent.parent / "images" / "figures" / "gamma.png"

C = 299792458.0  # m/s, exact
V_ISS = 7660.0  # m/s, typical ISS orbital speed (book Ch4)
V_PARKER = 192000.0  # m/s, Parker Solar Probe record perihelion speed

beta = np.linspace(0.0, 0.9999, 4000)
gamma = 1.0 / np.sqrt(1.0 - beta ** 2)

g_iss = 1.0 / np.sqrt(1.0 - (V_ISS / C) ** 2)
g_parker = 1.0 / np.sqrt(1.0 - (V_PARKER / C) ** 2)
b_half = np.sqrt(3.0) / 2.0  # gamma is exactly 2 here
g_half = 1.0 / np.sqrt(1.0 - b_half ** 2)
b_muon, g_muon = 0.998, 1.0 / np.sqrt(1.0 - 0.998 ** 2)
print(f"g_ISS={g_iss:.10f} g_Parker={g_parker:.10f} "
      f"g_half={g_half:.6f} g_muon={g_muon:.3f}")

fig, ax = plt.subplots(figsize=(14.46, 5.81), dpi=100)
ax.plot(beta * 100.0, gamma, color="#1f77b4", linewidth=3.5)
ax.set_xlim(0, 100)
ax.set_ylim(0, 17.6)
ax.set_xlabel("Speed (% of the speed of light)", fontsize=15)
ax.set_ylabel(r"Time-dilation factor $\gamma$", fontsize=15)
ax.set_title("How much slower a moving clock ticks", fontsize=19)
ax.grid(True, color="#e5e5e5", linewidth=0.8)
ax.set_axisbelow(True)

RED = "#d62728"
ax.plot([V_ISS / C * 100.0], [g_iss], marker="o", color=RED, markersize=7,
        zorder=5)
ax.plot([b_half * 100.0], [g_half], marker="o", color=RED, markersize=8,
        zorder=5)
ax.plot([b_muon * 100.0], [g_muon], marker="o", color=RED, markersize=8,
        zorder=5)

ax.annotate("", xy=(0.6, 1.05), xytext=(29.0, 8.5),
            arrowprops=dict(color=RED, linewidth=1.2, arrowstyle="-|>",
                             mutation_scale=9, shrinkA=2, shrinkB=5))
ax.text(31.0, 9.3, "ISS and Parker Solar Probe live here:\n"
        rf"$\gamma \approx$ {g_iss:.10f} and {g_parker:.10f}", fontsize=13)

ax.annotate("", xy=(b_half * 100.0, g_half), xytext=(67.0, 3.9),
            arrowprops=dict(color=RED, linewidth=1.2, arrowstyle="-|>",
                             mutation_scale=9, shrinkA=2, shrinkB=6))
ax.text(52.0, 4.4, "0.866c: clock runs\nat half rate", fontsize=13)

ax.annotate("", xy=(b_muon * 100.0, g_muon), xytext=(78.0, 14.7),
            arrowprops=dict(color=RED, linewidth=1.2, arrowstyle="-|>",
                             mutation_scale=9, shrinkA=2, shrinkB=6))
ax.text(60.5, 15.2, "Muons, 0.998c:\nclock runs ~16× slow", fontsize=13)

fig.tight_layout()
fig.savefig(OUT, dpi=100)
print("saved", OUT)

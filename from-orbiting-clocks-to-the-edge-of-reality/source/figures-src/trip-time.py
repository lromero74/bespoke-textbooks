"""Reproduce images/figures/trip-time.png (book's filename).

Proxima Centauri trip time vs cruise speed (log-log), all COMPUTED:
  Earth frame: t = D/v.  Ship frame: t = D/(v*gamma) (cruise only).
  1 g profile: proper time 3.54 yr / Earth time 5.87 yr for accelerate-half
  /decelerate-half over D = 4.24 ly (Ackeret form), plotted as a dotted
  guide at its computed peak speed (NOT a cruise point; see annotation).
Markers: Voyager 1 (16.9 km/s -> ~75,200 yr); 0.2c (21.2 yr Earth /
20.8 yr ship); 1 g pair (5.87 yr Earth / 3.54 yr ship) with stars.
v = c marked as a vertical line (unreachable).
D = 4.24 light-years (book value); c = exact (displayed values agree with
the book's rounded constants to the stated precision).
Conventions: matplotlib only, default DejaVu Sans, fixed figsize+dpi.
OUT resolves to <repo>/images/figures/trip-time.png when run from the
repo.
"""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = Path(__file__).parent.parent / "images" / "figures" / "trip-time.png"

C = 299792458.0  # m/s
LY = C * 365.25 * 86400.0
D = 4.24 * LY  # m, Proxima distance (book value)
V_VOYAGER = 16900.0  # m/s (book Ch9 table)
A_G = 9.80665  # 1 g proper acceleration

beta = np.logspace(-5.2, -0.005, 600)
v = beta * C
t_earth = D / v / 31557600.0
gamma = 1.0 / np.sqrt(1.0 - beta ** 2)
t_ship = t_earth / gamma
b_voy = V_VOYAGER / C
t_voy = D / V_VOYAGER / 31557600.0
d_half = D / 2.0
tau1 = (C / A_G) * np.arccosh(1.0 + A_G * d_half / C ** 2)
t1 = (C / A_G) * np.sinh(A_G * tau1 / C)
T_SHIP, T_EARTH = 2 * tau1 / 31557600.0, 2 * t1 / 31557600.0
B_PEAK = float(np.tanh(A_G * tau1 / C))
t02e = D / (0.2 * C) / 31557600.0
g_02 = 1.0 / np.sqrt(1.0 - 0.04)
print(f"Voyager {t_voy:.0f} yr; 0.2c {t02e:.2f}/{t02e/g_02:.2f} yr; 1g ship "
      f"{T_SHIP:.2f} Earth {T_EARTH:.2f} yr, peak beta {B_PEAK:.3f}")

fig, ax = plt.subplots(figsize=(14.19, 6.61), dpi=100)
ax.loglog(beta, t_earth, color="#1f77b4", linewidth=2.5,
          label="Earth-frame trip time (D / v)")
ax.loglog(beta, t_ship, color="#1a9850", linewidth=2.5, linestyle="--",
          label="Ship-frame trip time (D / (v\u03b3))")
ax.set_xlim(3e-5, 1.0)
ax.set_ylim(1.0, 3e5)
ax.set_xlabel("Cruise speed (fraction of light speed)", fontsize=13)
ax.set_ylabel("One-way trip time (years)", fontsize=13)
ax.set_title("How long to Proxima Centauri (4.24 light-years)", fontsize=15)
ax.grid(True, which="both", color="#e5e5e5", linewidth=0.8)
ax.set_axisbelow(True)
ax.axvline(1.0, color="#888888", linewidth=1.5, linestyle=":")
ax.text(0.82, 1.4e5, "speed of light\n(unreachable)", fontsize=11,
        color="#555555", ha="center", va="center")

ax.plot([b_voy], [t_voy], marker="o", color="black", markersize=8, zorder=5)
ax.annotate("Voyager 1\n~75,000 yr", xy=(b_voy, t_voy), xytext=(3e-4, 1.2e5),
            fontsize=11, ha="left", va="center",
            arrowprops=dict(color="black", linewidth=1.2, arrowstyle="->",
                             mutation_scale=11, shrinkB=6))
ax.plot([0.2, 0.2], [t02e, t02e / g_02], marker="o", color="black",
        markersize=8, zorder=5)
ax.annotate("0.2c sail\n21.2 yr Earth /\n20.8 yr ship", xy=(0.2, t02e),
            xytext=(0.012, 40.0), fontsize=11, ha="center", va="center",
            bbox=dict(facecolor="white", edgecolor="none", pad=2),
            arrowprops=dict(color="black", linewidth=1.2, arrowstyle="->",
                             mutation_scale=11, shrinkB=6))
ax.plot([B_PEAK, B_PEAK], [T_SHIP, T_EARTH], marker="*", color="black",
        markersize=11, linestyle="none", zorder=5)
ax.plot([B_PEAK, B_PEAK], [2.0, 12.0], color="black", linewidth=1.2,
        linestyle=(0, (3, 3)), zorder=3)
ax.annotate("1 g all the way\n(accelerate half,\ndecelerate half):\n"
            "5.87 yr Earth / 3.54 yr ship", xy=(B_PEAK, T_EARTH),
            xytext=(0.18, 8.0), fontsize=11, ha="center", va="center",
            bbox=dict(facecolor="white", edgecolor="none", pad=2),
            arrowprops=dict(color="black", linewidth=1.2, arrowstyle="->",
                             mutation_scale=11, shrinkB=8))
ax.legend(loc="lower left", fontsize=11)

fig.tight_layout()
fig.savefig(OUT, dpi=100)
print("saved", OUT)

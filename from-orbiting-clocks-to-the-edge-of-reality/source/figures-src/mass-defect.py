"""Reproduce images/figures/mass-defect.png (name TBD by author).

4 protons + 2 electrons vs one helium-4 atom, in atomic mass units,
COMPUTED from the CODATA masses the book's Going Deeper boxes use.
Book convention (yields the book's 0.685%): constituents 4*m_p + 2*m_e
compared with the helium-4 ATOMIC mass (electrons included on both sides,
so the comparison is apples-to-apples for atoms). NOTE (flagged to the
author): the physically complete pp-chain bookkeeping adds the two
positrons and their annihilation; the 0.685% is the book's chosen
simplification for the figure.
  m_p = 1.007276466879 u, m_e = 0.000548579909 u,
  m_He4 = 4.00260325413 u (CODATA 2018 values used in the book).
Conventions: matplotlib only, default DejaVu Sans, fixed figsize+dpi.
OUT resolves to <repo>/images/figures/mass-defect.png when run from
the repo.
"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = Path(__file__).parent.parent / "images" / "figures" \
    / "mass-defect.png"

M_P = 1.007276466879  # u
M_E = 0.000548579909  # u
M_HE4 = 4.00260325413  # u, atomic mass
M_IN = 4.0 * M_P + 2.0 * M_E
DEFECT = M_IN - M_HE4
PCT = 100.0 * DEFECT / M_IN
print(f"in={M_IN:.6f} u out={M_HE4:.6f} u defect={DEFECT:.6f} u = "
      f"{PCT:.3f}%")

fig, ax = plt.subplots(figsize=(14.20, 5.00), dpi=100)
bars = ax.bar(["4 protons +\n2 electrons", "helium-4\natom"],
              [M_IN, M_HE4], width=0.45, color=["#2563eb", "#1a9850"])
ax.set_ylim(3.96, 4.05)
ax.set_ylabel("Mass (atomic mass units)", fontsize=13)
ax.set_title("Where sunshine comes from: the missing 0.685%", fontsize=15)
for b, v in zip(bars, [M_IN, M_HE4]):
    ax.text(b.get_x() + b.get_width() / 2.0, b.get_height() + 0.002,
            f"{v:.5f} u", fontsize=13, ha="center", va="bottom")
ax.annotate("", xy=(0.5, M_HE4), xytext=(0.5, M_IN),
            arrowprops=dict(color="black", linewidth=1.5,
                             arrowstyle="<|-|>", mutation_scale=12,
                             shrinkA=2, shrinkB=2))
ax.text(0.56, (M_IN + M_HE4) / 2.0,
        f"missing: {DEFECT:.5f} u\n= {PCT:.3f}% \u2014 radiated as sunshine",
        fontsize=12, ha="left", va="center")
ax.grid(True, axis="y", color="#e5e5e5", linewidth=0.8)
ax.set_axisbelow(True)

fig.tight_layout()
fig.savefig(OUT, dpi=100)
print("saved", OUT)

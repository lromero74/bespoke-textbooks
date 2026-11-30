"""Reproduce images/figures/mass-defect.png (name TBD by author).

WHOLE-ATOM masses (spec correction, book's convention so the chart matches
the text's 26.7 MeV): 4 hydrogen atoms vs 1 helium-4 atom, from NIST atomic
weights (https://www.nist.gov/pml/atomic-weights-and-isotopic-compositions):
  m_H  = 1.00782503223 u (hydrogen atom)
  m_He = 4.00260325413 u (helium-4 atom)
  in   = 4 x m_H = 4.031300 u; defect = 0.028697 u = 0.712%;
  x 931.5 MeV/u (book's conversion) = 26.73 MeV.
The book's Going Deeper covers the positron-annihilation bookkeeping; the
figure compares what the text compares. Title uses the book's rounded
'0.7%'. Uncertainty note: with these constants the y-axis MUST be zoomed
(the 0.7% gap is invisible on a 0-based axis), so the figure prints
'vertical axis starts at 3.96 u' as required.
Conventions: matplotlib only, default DejaVu Sans, fixed figsize+dpi.
OUT resolves to <repo>/images/figures/mass-defect.png when run from
the repo.
"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = Path(__file__).parent.parent / "images" / "figures" / "mass-defect.png"

M_H = 1.00782503223  # u, hydrogen atom (NIST atomic weights)
M_HE = 4.00260325413  # u, helium-4 atom (NIST atomic weights)
MEV_PER_U = 931.5  # MeV/u, the book's conversion factor
M_IN = 4.0 * M_H
DEFECT = M_IN - M_HE
PCT = 100.0 * DEFECT / M_IN
MEV = DEFECT * MEV_PER_U
print(f"in={M_IN:.6f} u out={M_HE:.6f} u defect={DEFECT:.6f} u "
      f"= {PCT:.3f}% = {MEV:.2f} MeV")

fig, ax = plt.subplots(figsize=(14.20, 5.00), dpi=100)
bars = ax.bar(["4 hydrogen\natoms", "1 helium-4\natom"], [M_IN, M_HE],
              width=0.45, color=["#2563eb", "#1a9850"])
ax.set_ylim(3.96, 4.05)
ax.set_ylabel("Mass (atomic mass units)", fontsize=13)
ax.set_title("Where sunshine comes from: the missing 0.7%", fontsize=15)
ax.text(0.99, 4.047, "vertical axis starts at 3.96 u", fontsize=12,
        color="#555555", ha="right", va="top")
for b, v in zip(bars, [M_IN, M_HE]):
    ax.text(b.get_x() + b.get_width() / 2.0, v + 0.002, f"{v:.6f} u",
            fontsize=12, ha="center", va="bottom")
ax.annotate("", xy=(0.5, M_HE), xytext=(0.5, M_IN),
            arrowprops=dict(color="black", linewidth=1.5,
                             arrowstyle="<|-|>", mutation_scale=12,
                             shrinkA=2, shrinkB=2))
ax.text(0.56, (M_IN + M_HE) / 2.0,
        f"missing: {DEFECT:.5f} u = {PCT:.3f}%\n= {MEV:.2f} MeV of sunshine",
        fontsize=12, ha="left", va="center")
ax.grid(True, axis="y", color="#e5e5e5", linewidth=0.8)
ax.set_axisbelow(True)

fig.tight_layout()
fig.savefig(OUT, dpi=100)
print("saved", OUT)

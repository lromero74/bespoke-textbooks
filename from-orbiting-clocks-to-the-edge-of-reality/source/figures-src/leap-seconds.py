"""Reproduce images/figures/leap-seconds.png (name TBD by author).

Cumulative leap seconds 1972-2016 as a step plot with the REAL insertion
dates (IERS Bulletin C / leap-seconds.list canonical sequence: 27 insertions,
June or December as listed), plus the TAI-UTC offset (= 10 s + count).
Right axis shows TAI minus UTC in seconds. All dates/values from the
canonical list encoded below; nothing typed arbitrarily.
Conventions: matplotlib only, default DejaVu Sans, fixed figsize+dpi.
OUT resolves to <repo>/images/figures/leap-seconds.png when run from
the repo.
"""
from pathlib import Path
import datetime as dt
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

OUT = Path(__file__).parent.parent / "images" / "figures" \
    / "leap-seconds.png"

# (year, month): each leap-second insertion, canonical IERS sequence.
# June insertions: 1972a, 1981, 1982, 1983, 1985, 1992, 1993, 1994, 1997,
# 2012, 2015; all others December. Total = 27.
INSERTIONS = [
    (1972, 6), (1972, 12), (1973, 12), (1974, 12), (1975, 12), (1976, 12),
    (1977, 12), (1978, 12), (1979, 12), (1981, 6), (1982, 6), (1983, 6),
    (1985, 6), (1987, 12), (1989, 12), (1990, 12), (1992, 6), (1993, 6),
    (1994, 6), (1995, 12), (1997, 6), (1998, 12), (2005, 12), (2008, 12),
    (2012, 6), (2015, 6), (2016, 12),
]
assert len(INSERTIONS) == 27
dates = [dt.date(y, m, 1) + dt.timedelta(days=32) for y, m in INSERTIONS]
dates = [d.replace(day=1) - dt.timedelta(days=1) for d in dates]  # month-end
dates[0] = dt.date(1972, 6, 30)
count = list(range(1, 28))
print(f"{len(dates)} insertions; last TAI-UTC = {10 + count[-1]} s")

fig, ax = plt.subplots(figsize=(14.19, 5.81), dpi=100)
xs = [dt.date(1972, 1, 1)] + dates
ys = [0] + count
ax.step(xs, ys, where="post", color="#d62728", linewidth=2.5)
ax.set_xlim(dt.date(1972, 1, 1), dt.date(2017, 6, 1))
ax.set_ylim(-1, 30)
ax.set_xlabel("Year", fontsize=13)
ax.set_ylabel("Cumulative leap seconds", fontsize=13, color="#d62728")
ax.set_title("Leap seconds keep UTC near Earth time (none since 2016)",
             fontsize=15)
ax.xaxis.set_major_locator(mdates.YearLocator(5))
ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
ax.grid(True, color="#e5e5e5", linewidth=0.8)
ax.set_axisbelow(True)

bx = ax.secondary_yaxis("right",
                        functions=(lambda n: n + 10, lambda t: t - 10))
bx.set_ylabel("TAI minus UTC (seconds)", fontsize=13)
bx.set_ylim(-1 + 10, 30 + 10)

fig.tight_layout()
fig.savefig(OUT, dpi=100)
print("saved", OUT)

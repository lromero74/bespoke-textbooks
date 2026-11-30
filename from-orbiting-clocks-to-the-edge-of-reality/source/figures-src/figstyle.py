"""Shared figure style for the bespoke-textbooks line-art figures.

House scale (matched to the accepted gamma/assist v2 figures at ~1420 px):
title 19, axis labels 15, ticks 12, annotations 13, legend 12.
`apply()` scales all of them by canvas width so the 1500 px (spacetime)
and 1250 px (vanallen) figures keep the same visual size. Import with::

    import os, sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import figstyle
"""

BASE_W = 1420.0
TITLE = 19
LABEL = 15
TICK = 12
NOTE = 13
LEGEND = 12


def scale(w_px):
    """Linear scale factor for a canvas `w_px` pixels wide."""
    return w_px / BASE_W


def apply(ax, w_px, title=None, xlabel=None, ylabel=None):
    """Set title/labels/ticks on `ax` for a `w_px`-wide canvas.

    Returns the scale factor; multiply NOTE/LEGEND sizes by it for any
    extra text the caller draws itself.
    """
    sc = scale(w_px)
    if title is not None:
        ax.set_title(title, fontsize=TITLE * sc)
    if xlabel is not None:
        ax.set_xlabel(xlabel, fontsize=LABEL * sc)
    if ylabel is not None:
        ax.set_ylabel(ylabel, fontsize=LABEL * sc)
    ax.tick_params(labelsize=TICK * sc)
    return sc

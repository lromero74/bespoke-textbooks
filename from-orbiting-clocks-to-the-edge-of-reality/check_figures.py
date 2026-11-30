#!/usr/bin/env python3
"""Compare regenerated figures with the committed ones.   check_figures.py ORIG_DIR

`make figures-check` copies the committed figures to ORIG_DIR, regenerates them from
source/figures-src/*.py, then runs this. The same script on another OS or freetype build
can anti-alias text slightly differently, so byte equality is too strict; instead this
requires identical size and (almost) identical pixels, and prints the numbers.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

STRONG = 48          # a pixel "really differs" if any channel moves by more than this (0-255)
MAX_STRONG_FRAC = 0.002   # fail if more than 0.2% of pixels really differ
HERE = Path(__file__).resolve().parent
NEW = HERE / "source" / "images" / "figures"


def main(orig_dir):
    bad = 0
    for gen in sorted((HERE / "source" / "figures-src").glob("*.py")):
        if gen.stem == "figstyle":      # the shared type-size helper, not a generator
            continue
        name = gen.stem + ".png"
        a = np.asarray(Image.open(Path(orig_dir) / name).convert("RGB"), dtype=int)
        b = np.asarray(Image.open(NEW / name).convert("RGB"), dtype=int)
        if a.shape != b.shape:
            print(f"FAIL {name}: size {a.shape[:2]} -> {b.shape[:2]}")
            bad += 1
            continue
        d = np.abs(a - b).max(axis=2)
        any_frac, strong_frac = float((d > 0).mean()), float((d > STRONG).mean())
        ok = strong_frac <= MAX_STRONG_FRAC
        print(f"{'ok  ' if ok else 'FAIL'} {name}: pixels differing {any_frac:.4%}, strongly {strong_frac:.4%}, max {int(d.max())}")
        bad += not ok
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])

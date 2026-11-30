# Rebuilding this edition

Requires Python 3 and weasyprint (`pip install weasyprint`).

    python3 -m weasyprint v10small.html From_Orbiting_Clocks_to_the_Edge_of_Reality.pdf

`v10small.html` is the source of truth for this edition. It references the
photo and figure folders alongside it. `build_deeper3.py` is the script that
rewrote the sixteen Going Deeper boxes into textbook worked-example format;
it is kept here for provenance, not needed to rebuild.

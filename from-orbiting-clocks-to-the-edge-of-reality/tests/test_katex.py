"""KaTeX production infrastructure tests.   python3 -m unittest discover -s tests -v

Covers the KaTeX switchover: checklib.plain() maps rendered KaTeX back onto
the plain-text surface the checks regex, build.py pre-renders <script
type="tex"> blocks (failing loudly, caching by content hash), and the
strike gate (check_strikes.py, wired into Tier 3) catches a unit struck on
only one side of a fraction while passing clean TeX.
"""
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

BOOK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BOOK))
sys.path.insert(0, str(BOOK / "source"))

import build
import check_strikes
import check_units
import checklib
from checklib import plain


def render_tex(tex, display=False):
    """Render one TeX string through the real pipeline (node + KaTeX)."""
    blocks = [{"id": "probe", "tex": tex, "display": display}]
    with tempfile.TemporaryDirectory(prefix="katex-test-") as tmp:
        cache = Path(tmp) / "cache.json"
        out = Path(tmp) / "out.json"
        blk = Path(tmp) / "blocks.json"
        blk.write_text(json.dumps(blocks), encoding="utf8")
        import subprocess
        node = build.find_node()
        r = subprocess.run([node, str(build.KATEX_RENDER), str(blk), str(out), str(cache)],
                           capture_output=True, text=True)
        assert r.returncode == 0, f"render failed: {r.stderr}"
        return json.loads(out.read_text(encoding="utf8"))["probe"]


class PlainKaTeX(unittest.TestCase):
    def test_superscript_multidigit(self):
        html = render_tex(r"2.84 \times 10^{-9}\,\mathrm{J}")
        self.assertIn("2.84 × 10^(-9) J", plain(html))

    def test_superscript_single_digit_matches_sup_rule(self):
        # KaTeX output must read back exactly like the <sup> entity soup it
        # replaces: TeX m^3 surfaces as m^(3), just as m<sup>3</sup> did.
        html = render_tex(r"\mathrm{m}^3/(\mathrm{kg}\,\mathrm{s}^2)")
        self.assertIn("m^(3)/(kg s^(2))", plain(html))

    def test_subscript(self):
        html = render_tex(r"k_{B}")
        self.assertEqual("k_(B)", plain(html))

    def test_sqrt(self):
        html = render_tex(r"\sqrt{2GM/r}")
        self.assertEqual("√(2GM/r)", plain(html))

    def test_cancelled_units_stay_readable(self):
        html = render_tex(r"(2.84 \times 10^{-9}\,\cancel{\mathrm{J}})")
        self.assertIn("(2.84 × 10^(-9) J)", plain(html))

    def test_no_duplicated_text(self):
        # The aria-hidden presentational copy must not double the words.
        html = render_tex(r"6.16 \times 10^{-8}\,\mathrm{K}")
        self.assertEqual("6.16 × 10^(-8) K", plain(html).strip())

    def test_annotation_tex_never_leaks(self):
        html = render_tex(r"\frac{a}{b}")
        self.assertNotIn("frac", plain(html))

    def test_old_entity_soup_unchanged(self):
        self.assertEqual("2.07 × 10^(-43) m/J",
                         plain("<b>2.07 &times; 10<sup>&minus;43</sup> m/J</b>"))
        # HTML5 &hbar; is U+210F, the same glyph KaTeX \hbar renders.
        self.assertEqual("T = \u210fc³ / (8πGMk_(B))",
                         plain("T = &hbar;c&sup3; / (8&pi;GMk<sub>B</sub>)"))
        self.assertEqual("T=\u210fc^(3)/(8πGMk_(B))",
                         plain(render_tex(r"T = \hbar c^3 / (8\pi G M k_{B})")))


class BuildSubstitution(unittest.TestCase):
    def test_collect_and_substitute(self):
        src = ('<p>before</p><script type="tex" data-id="x1">'
               r'E = m c^2</script><p>after</p>')
        blocks = build.collect_katex(src)
        self.assertEqual(1, len(blocks))
        self.assertEqual("x1", blocks[0]["id"])
        with tempfile.TemporaryDirectory(prefix="katex-test-") as tmp:
            old, build.KATEX_CACHE = build.KATEX_CACHE, Path(tmp) / "c.json"
            try:
                rendered = build.render_katex(blocks)
            finally:
                build.KATEX_CACHE = old
        out = build.substitute_katex(src, rendered)
        self.assertNotIn("<script", out)
        self.assertIn("katex", out)
        self.assertIn("E=mc^(2)", plain(out).replace(" ", "").replace("\n", ""))

    def test_duplicate_id_fails_loudly(self):
        src = ('<script type="tex" data-id="d">a</script>'
               '<script type="tex" data-id="d">b</script>')
        with self.assertRaises(SystemExit):
            build.collect_katex(src)

    def test_broken_tex_fails_loudly(self):
        with tempfile.TemporaryDirectory(prefix="katex-test-") as tmp:
            old, build.KATEX_CACHE = build.KATEX_CACHE, Path(tmp) / "c.json"
            try:
                with self.assertRaises(SystemExit):
                    build.render_katex([{"id": "bad", "tex": r"\frac{", "display": False}])
            finally:
                build.KATEX_CACHE = old

    def test_cache_is_content_keyed(self):
        tex = r"1.23 \times 10^{11}\,\mathrm{K}"
        with tempfile.TemporaryDirectory(prefix="katex-test-") as tmp:
            old, build.KATEX_CACHE = build.KATEX_CACHE, Path(tmp) / "c.json"
            try:
                first = build.render_katex([{"id": "a", "tex": tex, "display": False}])
                stamp = build.KATEX_CACHE.stat().st_mtime_ns
                second = build.render_katex([{"id": "b", "tex": tex, "display": False}])
                keys = json.loads(build.KATEX_CACHE.read_text(encoding="utf8"))
            finally:
                build.KATEX_CACHE = old
        self.assertEqual(first["a"], second["b"])
        self.assertEqual(1, len(keys))

    def test_assembled_book_has_no_tex_scripts(self):
        full = build.assemble()
        self.assertNotIn("type=\"tex\"", full)
        self.assertNotIn("<script", full)
        self.assertIn(".kcancel", full)


class IndexSkipsTex(unittest.TestCase):
    def test_tex_source_is_not_indexed(self):
        text = ('<p>Hawking temperature</p>'
                '<script type="tex" data-id="h">Hawking T = 1</script>')
        pat = re.compile(r"Hawking")
        hits = [h for h in build.index_matches(text, pat)]
        self.assertEqual(1, len(hits))


class StrikeGate(unittest.TestCase):
    def test_one_sided_strike_is_a_miss(self):
        tex = (r"\frac{2.84 \times 10^{-9}\,\cancel{\mathrm{J}}\,\mathrm{m}^3/\mathrm{s}^2}"
               r"{4.60 \times 10^{-2}\,\mathrm{m}^3\,\mathrm{J}/(\mathrm{s}^2\,\mathrm{K})}")
        misses = check_strikes.check(tex)
        self.assertTrue(misses, "shared m struck only on top must miss")
        self.assertTrue(any("'m'" in m for m in misses))

    def test_unstruck_shared_unit_is_a_miss(self):
        tex = (r"\frac{2.84 \times 10^{-9}\,\cancel{\mathrm{J}}\,\cancel{\mathrm{m}}^3/\mathrm{s}^2}"
               r"{4.60 \times 10^{-2}\,\cancel{\mathrm{m}}^3\,\cancel{\mathrm{J}}/(\mathrm{s}^2\,\mathrm{K})}")
        misses = check_strikes.check(tex)
        self.assertTrue(misses, "shared s with no strike must miss")
        self.assertTrue(any("'s'" in m for m in misses))

    def test_pilot_ratio_is_clean(self):
        tex = (r"T = 6.16 \times 10^{-8} \times "
               r"\frac{1.99 \times 10^{30}\,\cancel{\mathrm{kg}}}"
               r"{1 \times 10^{12}\,\cancel{\mathrm{kg}}}")
        self.assertEqual([], check_strikes.check(tex))

    def test_carrier_fraction_is_clean(self):
        self.assertEqual([], check_strikes.check(r"\frac{(a+b)}{(c+d)} = e"))

    def test_dfrac_rides_the_same_gate(self):
        tex = (r"\dfrac{2.84 \times 10^{-9}\,\cancel{\mathrm{m}}^3}"
               r"{4.60 \times 10^{-2}\,\cancel{\mathrm{m}}^3}")
        self.assertEqual([], check_strikes.check(tex))
        bad = (r"\dfrac{2.84 \times 10^{-9}\,\cancel{\mathrm{m}}^3}"
               r"{4.60 \times 10^{-2}\,\mathrm{m}^3}")
        misses = check_strikes.check(bad)
        self.assertTrue(misses, "one-sided dfrac strike must miss")
        self.assertTrue(any("'m'" in m for m in misses))

    def test_pilot_work_tex_all_clean(self):
        path = BOOK / "source" / "text" / "160-black-holes.html"
        blocks = list(check_strikes.iter_work_tex(path))
        self.assertGreater(len(blocks), 5, "pilot box should hold several TeX blocks")
        for label, tex in blocks:
            self.assertEqual([], check_strikes.check(tex), f"strike miss in {label}")


class Tier3cRecalibrated(unittest.TestCase):
    def check(self, line):
        html = f'<div class="worked">{line}</div>'
        return check_units.tier3c_block(html, "test")

    def test_silent_vanishing_still_fails(self):
        # kg nets to zero with no visible pairing and no cancel words.
        errs = self.check("= 10 / (2 kg) + 3 kg")
        self.assertTrue(errs, f"silent kg vanishing should fail, got {errs}")
        self.assertIn("kg", errs[0])

    def test_shown_division_passes(self):
        errs = self.check("Δv = (5.25 × 10^(-21) kg·m/s) / (1.67 × 10^(-27) kg)")
        self.assertEqual([], errs)

    def test_since_justification_passes(self):
        errs = self.check("= 11.2 km/s (÷ 1000, since 1 km = 1000 m)")
        self.assertEqual([], errs)

    def test_identity_chain_passes(self):
        errs = self.check("= 2.07 × 10^(-43) m/J, and m/J is the same s²/(kg·m), since J (joule) = N·m and N (newton) = kg·m/s²")
        self.assertEqual([], errs)


class Tier3SetupClassTolerance(unittest.TestCase):
    def test_heading_classes_do_not_hide_setup(self):
        # No accounting operator on the Work line: it passes ONLY if the
        # class-carrying Setup heading is detected and declares m/s.
        html = ('<div class="deeper"><b class="hd-ex">Example 1: X.</b><br>'
                '<b class="hd">Setup:</b> c = 3.00 × 10^(8) m/s.<br>'
                '<b class="hd-ex">Work:</b> <div class="worked">v = 3.00 × 10^(8) m/s</div></div>')
        errs = check_units.tier3_block(html, "test")
        self.assertEqual([], errs)


if __name__ == "__main__":
    unittest.main()

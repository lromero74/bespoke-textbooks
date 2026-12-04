"""Do the checks actually catch what they are meant to catch?   python3 -m unittest discover -s tests -v   (make test-checks)

Each test copies the book, injects ONE defect of a kind that really occurred while writing it, runs the
relevant checker and requires that it FAILS with the expected message. A baseline test requires the
unmodified copy to PASS, so a check cannot "work" by failing on everything. Source-level tests are fast;
the rendered-PDF tests rebuild the PDF (about 40 s each) and run unless SKIP_SLOW=1.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

BOOK = Path(__file__).resolve().parent.parent
ROOT = BOOK.parent
SLOW = not os.environ.get("SKIP_SLOW")


class Sandbox:
    """A throw-away copy of the book that tests may damage."""

    def __init__(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="bookcheck-"))
        for f in ("LICENSE", "LICENSE-CONTENT.txt", "CHANGELOG.md", "README.md"):
            shutil.copy(ROOT / f, self.tmp / f)
        shutil.copytree(ROOT / "tools", self.tmp / "tools")
        self.book = self.tmp / BOOK.name
        shutil.copytree(BOOK, self.book, ignore=shutil.ignore_patterns("*.pdf", "book.html", "__pycache__", "tests", ".figs-orig"))
        self.text = self.book / "source" / "text"

    def edit(self, relpath, old, new, count=1):
        p = self.book / relpath
        t = p.read_text(encoding="utf-8")
        assert t.count(old) >= 1, f"test setup: {old[:50]!r} not found in {relpath}"
        p.write_text(t.replace(old, new, count), encoding="utf-8")

    def run(self, script, *args):
        r = subprocess.run([sys.executable, script, *args], cwd=self.book, capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr

    def cleanup(self):
        shutil.rmtree(self.tmp, ignore_errors=True)


class CheckTests(unittest.TestCase):
    def setUp(self):
        self.sb = Sandbox()
        self.addCleanup(self.sb.cleanup)

    def fails(self, script, expect, *args):
        code, out = self.sb.run(script, *args)
        self.assertNotEqual(code, 0, f"{script} should have FAILED; output:\n{out[-600:]}")
        self.assertIn(expect, out, f"{script} failed, but not with the expected message:\n{out[-900:]}")

    def passes(self, script):
        code, out = self.sb.run(script)
        self.assertEqual(code, 0, f"{script} should pass on the unmodified book:\n{out[-900:]}")

    def t(self, name):
        return f"source/text/{name}"


class SourceChecks(CheckTests):
    def test_baseline_passes(self):
        self.passes("check_book.py")
        self.passes("check_numbers.py")

    # ---- structure: the numbering that used to be typed by hand
    def test_hand_typed_chapter_number(self):
        self.sb.edit(self.t("150-general-relativity.html"), "Chapter {{ref:black-holes}}", "Chapter 7")
        self.fails("check_book.py", "hand-typed chapter number")

    def test_hand_typed_figure_number(self):
        self.sb.edit(self.t("150-general-relativity.html"), "<b>Figure {{F}}:</b>", "<b>Figure 6.9:</b>")
        self.fails("check_book.py", "hand-typed figure number")

    def test_third_quick_check_question(self):
        self.sb.edit(self.t("110-light.html"), "<b>Q2:</b>", "<b>Q3:</b> Extra?<br><b>Q2:</b>")
        self.fails("check_book.py", "Quick Check must have exactly")

    def test_unbalanced_markup(self):
        self.sb.edit(self.t("110-light.html"), "</h3>", "", 1)
        self.fails("check_book.py", "unclosed tag")

    def test_prose_cites_missing_figure(self):
        self.sb.edit(self.t("110-light.html"), "<p>", "<p>As Figure 99.9 shows, ", 1)
        self.fails("check_book.py", "Figure 99.9, which does not exist")

    def test_figure_reference_out_of_range(self):
        self.sb.edit(self.t("110-light.html"), "(Figure {{F:1}})", "(Figure {{F:9}})")
        self.fails("check_book.py", "refers to Figure 2.9, which does not exist")

    def test_figure_without_in_chapter_reference(self):
        self.sb.edit(self.t("110-light.html"), "(Figure {{F:1}})", "")
        self.fails("check_book.py", "Figure 2.1 has no in-chapter reference")

    def test_figure_link_to_nowhere(self):
        self.sb.edit(self.t("110-light.html"), "<p>", '<p>See <a class="xref" href="#fig-2-99">2.99</a>. ', 1)
        self.fails("check_book.py", "goes nowhere")

    def test_figure_reference_inside_its_own_caption(self):
        self.sb.edit(self.t("110-light.html"), "is a measurement of light (Figure {{F:1}}).",
                     "is a measurement of light.", 1)
        self.sb.edit(self.t("110-light.html"), "lighting dust in the air.",
                     "lighting dust in the air (Figure {{F:1}}).", 1)
        self.fails("check_book.py", "quoting Figure 2.1 to itself")

    def test_chapter_missing_its_going_deeper_box(self):
        import re as _re
        p = self.sb.text / "130-moving-clocks.html"
        txt = p.read_text(encoding="utf-8")
        p.write_text(_re.sub(r'<div class="deeper">.*?</div></div>\s*', "", txt, count=1, flags=_re.S).replace('class="deeper"', 'class="x"'), encoding="utf-8")
        self.fails("check_book.py", "no 'Going Deeper' box")

    def test_stale_going_deeper_exemption(self):
        self.sb.edit("source/no-going-deeper.json", '"_comment"', '"light": "a stale exemption", "_comment"')
        self.fails("check_book.py", "now has a Going Deeper box")

    # ---- text hygiene
    def test_straight_quotes(self):
        self.sb.edit(self.t("110-light.html"), "<p>", '<p>He said "hello" to them. ', 1)
        self.fails("check_book.py", "straight double quote")

    def test_doubled_word(self):
        self.sb.edit(self.t("110-light.html"), "<p>", "<p>This is is wrong. ", 1)
        self.fails("check_book.py", "doubled word")

    def test_unbalanced_parenthesis(self):
        self.sb.edit(self.t("110-light.html"), "<p>", "<p>An opening (parenthesis never closed. ", 1)
        self.fails("check_book.py", "unbalanced parentheses")

    def test_inline_example_heading(self):
        self.sb.edit(self.t("110-light.html"), '.<br><b class="hd-ex">Example 1:', '. <b class="hd-ex">Example 1:')
        self.fails("check_book.py", "shares its line")

    def test_example_numbering_gap(self):
        self.sb.edit(self.t("110-light.html"), '<b class="hd-ex">Example 2:', '<b class="hd-ex">Example 3:')
        self.fails("check_book.py", "out of sequence")

    # ---- images
    def test_image_without_alt_text(self):
        p = self.sb.text / "110-light.html"
        txt = re.sub(r'(<img src="images/photos/sunbeam.jpg" alt=")[^"]*"', r'\1"', p.read_text(encoding="utf-8"), count=1)
        p.write_text(txt, encoding="utf-8")
        self.fails("check_book.py", "alt text missing or too short")

    def test_orphan_image(self):
        shutil.copy(self.sb.book / "source/images/photos/sunbeam.jpg", self.sb.book / "source/images/photos/zzz-unused.jpg")
        self.fails("check_book.py", "orphan image")

    def test_figure_cut_off_at_the_canvas_edge(self):
        from PIL import Image, ImageDraw
        p = self.sb.book / "source/images/figures/atomic-clock-loop.png"
        im = Image.open(p).convert("RGB")
        ImageDraw.Draw(im).rectangle([0, 200, 40, 500], fill=(30, 90, 140))     # art running off the left edge
        im.save(p)
        self.fails("check_book.py", "touches the image edge")

    def test_figure_without_a_generator_script(self):
        (self.sb.book / "source/figures-src/gamma.py").unlink()
        self.fails("check_book.py", "has no generator script")

    def test_figure_art_lost_in_whitespace(self):
        from PIL import Image, ImageDraw
        p = self.sb.book / "source/images/figures/gamma.png"
        with Image.open(p) as src:
            size = src.size
        im = Image.new("RGB", size, "white")
        ImageDraw.Draw(im).rectangle([400, 300, 700, 500], fill=(30, 90, 140))   # a small blob on a big canvas
        im.save(p)
        self.fails("check_book.py", "fills only")

    def test_figure_lettering_too_small(self):
        from PIL import Image
        p = self.sb.book / "source/images/figures/gamma.png"
        im = Image.open(p).convert("RGB")
        w, h = im.size
        small = im.resize((int(w * 0.7), int(h * 0.7)))     # shrink the whole figure (lettering with it), still OCR-readable ...
        canvas = Image.new("RGB", (w, h), "white")
        canvas.paste(small, (int(w * 0.15), int(h * 0.15))) # ... and float it in the middle
        from PIL import ImageDraw
        ImageDraw.Draw(canvas).rectangle([20, 20, w - 21, h - 21], outline=(120, 120, 120), width=2)   # keeps coverage high, edge clear
        canvas.save(p)
        self.fails("check_book.py", "lettering is too small")

    def test_two_sources_without_a_doi_are_not_duplicates(self):
        import json as _json
        p = self.sb.book / "source/bib/lock.json"
        lock = _json.loads(p.read_text(encoding="utf-8"))
        assert lock["sakharov-1967"].get("doi") is None and lock["zwicky-1933"].get("doi") is None
        self.passes("check_book.py")                    # INSPIRE-backed records have no DOI and must not collide

    def test_duplicate_doi_is_still_caught(self):
        import json as _json
        p = self.sb.book / "source/bib/lock.json"
        lock = _json.loads(p.read_text(encoding="utf-8"))
        lock["zwicky-1933"]["doi"] = lock["rubin-ford-1970"]["doi"]
        p.write_text(_json.dumps(lock, indent=1, ensure_ascii=False), encoding="utf-8")
        self.fails("check_book.py", "are the same DOI")

    # ---- index
    def _index_edit(self, change):
        import json as _json
        p = self.sb.book / "source/index-terms.json"
        data = _json.loads(p.read_text(encoding="utf-8"))
        change(data["terms"])
        p.write_text(_json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")

    def test_index_term_that_matches_nothing(self):
        self._index_edit(lambda terms: terms.append({"term": "Zzzz Nothing Here"}))
        self.fails("check_book.py", "matches nothing")

    def test_index_term_listed_twice(self):
        self._index_edit(lambda terms: terms.append({"term": "aether"}))
        self.fails("check_book.py", "is listed twice")

    def test_glossary_term_missing_from_the_index(self):
        self._index_edit(lambda terms: terms.__delitem__(next(i for i, e in enumerate(terms) if e["term"] == "Band gap")))
        self.fails("check_book.py", "glossary term 'Band Gap' is not in the index")

    def test_glossary_term_never_used_by_name_in_the_chapters(self):
        self.sb.edit(self.t("225-quantum-tech.html"), "forbidden gaps, called band gaps,", "forbidden gaps,")
        for old in ("relative to the band gap", "small band gap"):
            self.sb.edit(self.t("225-quantum-tech.html"), old, old.replace("band gap", "gap"))
        self.fails("check_book.py", "is never used by name in the chapters")

    def test_index_see_reference_to_nowhere(self):
        self._index_edit(lambda terms: next(e for e in terms if e["term"] == "Ether").update(see="No Such Entry"))
        self.fails("check_book.py", "which is not an index entry")

    def test_duplicate_anchor_ids(self):
        self.sb.edit(self.t("110-light.html"), "<p>", '<p><span id="dupe"></span><span id="dupe"></span>', 1)
        self.fails("check_book.py", "defines the id 'dupe' 2 times")

    # ---- READMEs: the counts and versions stated there must match the book
    def test_readme_box_count_wrong(self):
        self.sb.edit("README.md", '38 "Going Deeper" boxes', '39 "Going Deeper" boxes')
        self.fails("check_book.py", "but the book has 38")

    def test_readme_version_wrong(self):
        v = (BOOK / "VERSION").read_text(encoding="utf-8").strip()
        self.sb.edit("../README.md", f"| {v} |", "| 9.9.9 |")
        self.fails("check_book.py", "says Version 9.9.9")

    # ---- citations
    def test_citation_of_unknown_source(self):
        self.sb.edit(self.t("110-light.html"), "<p>", "<p>Claim.{{cite:nobody-1999}} ", 1)
        self.fails("check_book.py", "unknown source")

    def test_citation_attached_to_the_wrong_claim(self):
        self.sb.edit(self.t("110-light.html"), "<p>", "<p>Light is a wave.{{cite:bell-1964}} ", 1)
        self.fails("check_book.py", "is not near any of")

    def test_source_never_cited(self):
        self.sb.edit(self.t("175-keeping-time.html"), "{{cite:cgpm-2026-res4}}", "")      # a source cited exactly once
        self.fails("check_book.py", "never cited")

    def test_secondary_source_without_a_primary_search(self):
        import json
        p = self.sb.book / "source/bib/sources.json"
        d = json.loads(p.read_text(encoding="utf-8"))
        del d["ashby-2003"]["seek_primary"]
        p.write_text(json.dumps(d), encoding="utf-8")
        self.fails("check_book.py", "seek_primary")

    def test_missing_license(self):
        (self.sb.tmp / "LICENSE-CONTENT.txt").unlink()
        self.fails("check_book.py", "missing LICENSE-CONTENT.txt")

    # ---- references to position in the book
    def test_relative_chapter_reference(self):
        self.sb.edit(self.t("110-light.html"), "<p>", "<p>We turn to this in the next chapter. ", 1)
        self.fails("check_book.py", "goes stale when chapters are added")

    def test_stale_final_chapter_claim(self):
        self.sb.edit(self.t("110-light.html"), "<p>", "<p>That is the final chapter's job. ", 1)
        self.fails("check_book.py", "says 'final/closing chapter'")

    def test_release_without_changelog_entry(self):
        p = self.sb.tmp / "CHANGELOG.md"
        p.write_text(p.read_text(encoding="utf-8").replace("## [" + (self.sb.book / "VERSION").read_text().strip() + "]", "## [0.0.0]"), encoding="utf-8")
        self.fails("check_book.py", "has no entry for the current version")

    def test_readme_count_out_of_date(self):
        self.sb.edit("README.md", "30 chapters", "3 chapters")
        self.fails("check_book.py", "but the book has")

    # ---- numbers
    def test_wrong_rounding_of_a_worked_example(self):
        self.sb.edit(self.t("180-escape.html"), "2.37\\,\\mathrm{km}/\\mathrm{s}", "2.38\\,\\mathrm{km}/\\mathrm{s}")      # the actual slip found in v10
        self.fails("check_numbers.py", "Moon escape speed (km/s)")

    def test_wrong_arithmetic_in_a_worked_example(self):
        self.sb.edit(self.t("150-general-relativity.html"), "2.07 \\times 10^{-43}", "2.70 \\times 10^{-43}")
        self.fails("check_numbers.py", "8piG/c^4")

    def test_unit_conversion_mismatch(self):
        self.sb.edit(self.t("180-escape.html"), "37{,}800", "33{,}800")
        self.fails("check_numbers.py", "mph")

    # ---- units: Tier 3, conversion accounting
    def test_unexplained_unit_conversion(self):
        # The 1 km = 1000 m identity lives in each example's Setup (rewritten
        # boxes show the conversion as a step instead of narrating it); the
        # block shares Setup declarations, so BOTH copies must go before the
        # km in the answers spends unexplained.
        self.sb.edit(self.t("180-escape.html"), "<br>&nbsp;&nbsp;<script type=\"tex\" data-id=\"esc-earth-r2\">1\\,\\mathrm{km} = 1000\\,\\mathrm{m}</script>.", "")
        self.sb.edit(self.t("180-escape.html"), "<br>&nbsp;&nbsp;<script type=\"tex\" data-id=\"esc-moon-r2\">1\\,\\mathrm{km} = 1000\\,\\mathrm{m}</script>.", "")
        self.fails("check_units.py", "spends new unit(s) ['km'] with no accounting")

    # ---- units: Tier 3b, flip the divisor
    def test_unflipped_quotient_divisor(self):
        self.sb.edit(self.t("190-talking-across-space.html"), "<br>&nbsp;&nbsp;= <script type=\"tex\" data-id=\"talking-mars-r3\">(4.0/3.00) \\times 10^{11-8} \\times \\mathrm{m} \\times (\\mathrm{s}/\\mathrm{m})</script>", "")
        self.fails("check_units.py", "with no flip shown")

    def test_a_checked_number_removed_from_the_text(self):
        self.sb.edit(self.t("100-puzzle-of-light.html"), "(the measured value is 299,792 km/s)", "")
        self.fails("check_numbers.py", "printed result not found")


@unittest.skipUnless(SLOW, "SKIP_SLOW set")
class RenderedPdfChecks(CheckTests):
    def build(self):
        r = subprocess.run([sys.executable, "build.py"], cwd=self.sb.book / "source", capture_output=True, text=True,
                           env={**os.environ, "NO_NETWORK": "1"})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_baseline_pdf_passes(self):
        self.build()
        self.passes("check_pdf.py")

    def test_page_numbers_that_do_not_restart(self):
        self.sb.edit("source/style.css", "/*BODYSTART*/", "")
        # keep the body-start machinery from re-adding the rule
        self.sb.edit("source/build.py", 'f"@page :nth({body_start}) {{ counter-reset: page 1; }}" if body_start else ""', '""')
        self.build()
        self.fails("check_pdf.py", "folio")

    def test_orphaned_example_heading(self):
        self.sb.edit("source/style.css", ".deeper b.hd-ex { display: block; break-after: avoid; }", "")
        self.build()
        self.fails("check_pdf.py", "orphaned")

    def test_index_prints_wrong_page_numbers(self):
        self.sb.edit("source/style.css", "/* index */", '/* index */\n.ix .pgref::after { content: "7"; }')
        self.build()
        self.fails("check_pdf.py", "index:")

    def test_chapters_not_on_right_hand_pages(self):
        self.sb.edit("source/style.css", ".pagebreak { break-before: recto; }", ".pagebreak { break-before: page; }")
        self.build()
        self.fails("check_pdf.py", "right-hand page")

    def test_untagged_pdf_and_missing_language(self):
        self.sb.edit("source/build.py", '"--pdf-variant", "pdf/ua-1"', '"--uncompressed-pdf"')
        self.build()
        self.fails("check_pdf.py", "not tagged")

    def test_missing_metadata(self):
        self.sb.edit("source/text/000-front.html", '<meta name="author"', '<meta name="x-author"')
        self.build()
        self.fails("check_pdf.py", "Author is empty")

    def test_lines_too_long_to_read(self):
        self.sb.edit("source/style.css", "margin: 22mm 26mm 20mm 32mm", "margin: 22mm 6mm 20mm 8mm")
        self.sb.edit("source/style.css", "@page :left { margin: 22mm 32mm 20mm 26mm; }", "@page :left { margin: 22mm 8mm 20mm 6mm; }")
        self.build()
        self.fails("check_pdf.py", "prose lines run up to")


if __name__ == "__main__":
    unittest.main()

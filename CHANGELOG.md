# Changelog

Versions follow MAJOR.MINOR.PATCH; the git tag is `v` + the version and matches the number
printed in the book. Not every change is a major one: see the bump policy in each book's README.

## [Unreleased]
- Still uncited: the 1912 Leavitt period-luminosity claim in Chapter 13 (no verifiable record yet; see 13.1.1).

## [14.2.2] - 2026-12-04  (From Orbiting Clocks to the Edge of Reality; PATCH: figure callouts out of captions)
- Fixed: 31 of the new in-text figure callouts had landed inside their own figures' captions (quoting e.g. Figure 8.2 to itself). All moved into genuine chapter prose, each rewritten to its own words rather than the caption's. The build now fails on any `{{F:k}}` inside a caption, with an injection test proving it bites.
- Book now 30 chapters, 253 pages, 6 appendices, 38 boxes, 32 line diagrams, 82 photographs, 118 cited sources.

## [14.2.1] - 2026-12-04  (From Orbiting Clocks to the Edge of Reality; PATCH: every figure cited in-text)
- Removed the Chapter 1 interferometer schematic (`figures/interferometer.png` + generator) at the author's request: the Blender reconstruction `photos/mm-apparatus.jpg` now carries that figure alone.
- New: every figure is now cited from its own chapter's prose (`Figure {{F:k}}` renders as a linked "Figure N.k"). The build fails on any figure without an in-chapter callout, any out-of-range reference, and any figure link that lands nowhere — in the HTML and in the PDF. 113 callouts added across all 30 chapters, each woven into its sentence rather than restating its caption.
- Book now 30 chapters, 253 pages, 6 appendices, 38 boxes, 32 line diagrams, 82 photographs, 118 cited sources.

## [14.2.0] - 2026-12-04  (From Orbiting Clocks to the Edge of Reality; MINOR: Michelson-Morley apparatus reconstruction)
- New: a reconstructed 1887 Michelson-Morley apparatus joins Figure 1.1's schematic in Chapter 1 (`photos/mm-apparatus.jpg`) — sandstone slab on a mercury float, lamp, half-silvered plate, folding mirror pairs, telescope, with the beam path drawn working. Blender Cycles render from the committed script `source/images/photos-src/mm-apparatus.py`; dimensions and diagonal layout from the 1887 paper, cross-checked against the 1887 apparatus photograph; one fold stage drawn per arm (caption says so). No numbers, units, results, values or physics changed anywhere.
- Book now 30 chapters, 253 pages, 6 appendices, 38 boxes, 33 line diagrams, 82 photographs, 118 cited sources.

## [14.1.4] - 2026-12-03  (From Orbiting Clocks to the Edge of Reality; PATCH: evergreen web edition)
- New: an offline HTML edition of the book ships with every release (pre-rendered KaTeX, vendored fonts, all figures — no scripts, no network needed). `make htmldist` builds it; CI attaches it next to the PDF.
- Cleanup: Mars flip and Hawking box rewritten as pure math chains (shown steps, no narrated operations); primer/warn/analogy boxes cannot split or strand headings across pages (same keep rules as the Deeper boxes); two Tier-3 fixture wordings re-pinned to TeX source. No numbers, units, results, values or physics changed anywhere.
- Book now 30 chapters, 253 pages, 6 appendices, 38 boxes, 33 line diagrams, 81 photographs, 118 cited sources.

## [14.1.3] - 2026-12-03  (From Orbiting Clocks to the Edge of Reality; PATCH: worked math reads as pure chains)
- Every Going Deeper box now shows its work the way school taught it: Setup is a one-given-per-line list, conversion identities and sub-evaluations live in Setup, and Work is a pure a = b = c chain where each flip, reciprocal and division is its own shown step instead of narrated prose ("flipping…", "since 1 km = …" clauses are gone). No numbers, units, results, values or physics changed anywhere.
- Tier-3b now accepts a shown flipped-multiplication step as well as flip/reciprocal wording; the unexplained-unit meta-test covers both Setup identity copies (Earth and Moon twins); primer/warn/analogy boxes cannot split or strand headings across pages, with a PDF orphan detector failing the build if one ever does.
- Book now 30 chapters, 253 pages, 6 appendices, 38 boxes, 33 line diagrams, 81 photographs, 118 cited sources.

## [14.1.2] - 2026-12-03  (From Orbiting Clocks to the Edge of Reality; PATCH: CI installs the KaTeX renderer)
- The v14.1.1 tag's CI build failed in `make check`: KaTeX's `node_modules` is git-ignored, and CI never installed it. The workflow now pins Node 22 and runs `npm ci` (lockfile) before the checks; `make setup` does the same for fresh clones. No book content changed.
- Book now 30 chapters, 243 pages, 6 appendices, 38 boxes, 33 line diagrams, 81 photographs, 118 cited sources.

## [14.1.1] - 2026-12-03  (From Orbiting Clocks to the Edge of Reality; PATCH: production KaTeX math)
- Every formula in the book now renders as real KaTeX instead of entity soup: all equation divs and Work, Setup, Try-it and box-prose lines in all 30 Going Deeper boxes, all chapter body prose, the formula/unit/notation appendices, the glossary, and the answer key. No numbers, units, results, or physics changed anywhere.
- Units cancel with visible red strike-throughs in print (strike-through gate fails the build on any shared unit struck on only one side of a fraction); Example, Work, primer, warn and analogy headings can no longer orphan at page bottoms (CSS keep rules plus a PDF orphan detector); three meta-test fixtures re-pinned from entity soup to the TeX source they inject into.
- Book now 30 chapters, 243 pages, 6 appendices, 38 boxes, 33 line diagrams, 81 photographs, 118 cited sources.

## [14.1.0] - 2026-12-02  (From Orbiting Clocks to the Edge of Reality; MINOR: formulas-and-units appendix)
- New Appendix: Formulas and Units — every worked equation by name, form and job; every unit spent in the Work lines by symbol, name and components; every constant as printed. A dedicated lookup spot for the dimensional-analysis method the boxes now show step by step.
- New Tier 3b units check: dividing by a parenthesized quotient must show the flip (multiply by the reciprocal) — J/(J/s) = J x (s/J), (m/s)/(1/s) = (m/s) x s, and kin — with a meta-test that strips a flip to prove it bites. All 28 previously silent flips now shown.
- Book now 30 chapters, 233 pages, 4 appendices, 38 boxes, 33 line diagrams, 81 photographs, 118 cited sources.

## [14.0.2] - 2026-12-02  (From Orbiting Clocks to the Edge of Reality; PATCH: dimensional-analysis walkthroughs)
- Every Going Deeper box now names each unit it spends (farad, coulomb, volt, newton, ampere, joule, hertz, watt, electronvolt), expands it into components, and shows every cancellation step: F/m times N/A2 worked out to s2/m2, kg times (m/s)2 worked out to J, J/(J s) worked out to 1/s, and kin, for each problem and each step. No numbers or results changed.
- The units checklist learned four real unit names it was missing (arcsecond, arcminute, parsec, centimetre); Tier 3 accounting covers the new names too.
- Book now 30 chapters, 229 pages, 38 boxes, 33 line diagrams, 81 photographs, 118 cited sources.

## [14.0.1] - 2026-12-02  (From Orbiting Clocks to the Edge of Reality; PATCH: repair the 14.0.0 release)
- The 14.0.0 tag's CI build failed in `test-checks`: three meta-test fixtures pinned strings the 14.0.0 content moved (box count 30 to 38, chapter count 22 to 30, the Tier 3 accounting parenthetical in the c-from-constants line). Fixtures updated to the current text. No book content changed.

## [14.0.0] - 2026-12-02  (From Orbiting Clocks to the Edge of Reality; MAJOR: eight new chapters)
- New chapters, in place: How We Look (instruments), A New Sense (gravitational-wave astronomy), What Energy Is, What Banged (inflation), Islands (galaxies), The Ninety-Five Per Cent (dark matter and dark energy), Ghosts (neutrinos), What Information Is. Mid-book insertion renumbers later chapters, hence major.
- Each new chapter ships the standard kit: Going Deeper box with two worked examples and a Try-it, Quick Check with answer-key entries, a line-art figure, fetched primary-source citations (Joule 1850, Guth 1981, Rubin-Ford 1970, Cowan-Reines 1956, Shannon 1948, Landauer 1961), and timeline rows.
- New Tier 3 units check: any worked line spending a unit for the first time in its box must show conversion accounting (operator or stated identity); 14 previously silent restatements (m to km, s to microseconds, J to eV, and kin) now show their work, with a meta-test that strips accounting to prove the check bites.
- Replaced two AI-generated instrument photos that misrepresented their instruments: a physically incoherent Michelson-Morley interferometer and a Pound-Rebka tower with light shining the wrong way, both now correct line-art diagrams verified part by part.
- Book now 30 chapters, 227 pages, 38 boxes, 33 line diagrams, 81 photographs, 118 cited sources.

## [13.4.1] - 2026-12-02  (From Orbiting Clocks to the Edge of Reality; PATCH: repair the 13.4.0 release)
- The 13.4.0 tag's CI build failed in `test-checks`: the `test_readme_box_count_wrong` meta-test still injected the old 26-box count. Updated the fixture to the current 30 boxes. No book content changed.

## [13.4.0] - 2026-12-02  (From Orbiting Clocks to the Edge of Reality; MINOR: second knowledge-gap batch)
- Four new "Going Deeper" boxes (lunar tides, GPS trilateration with a new line-art figure, the vacuum catastrophe at 10^122, black-hole evaporation and heat death), each with two worked examples and a Try-it with an answer-key entry.
- Seven new subsections: Fermi's question, Alcubierre warp drive, closed timelike curves, blue-sky scattering, the pulsar-timing-array background, axions, and string theory's standing relative to field theory (plus the black-hole information paradox in the closing unknowns).
- Inline additions: Gravity Probe B and the gravitational-wave speed (general relativity), the Kibble balance and the optical frequency comb (timekeeping), Olbers' paradox and the cosmic neutrino background (expansion), the CNO cycle and Hoyle's carbon-12 resonance (stars), AEgIS antihydrogen gravity and the muon g-2 gap (antimatter), Boltzmann brains (arrow of time).
- Thirteen new primary-source citations, all fetched (NANOGrav 2023, AEgIS 2023, Fermilab g-2 2023, GP-B 2011, Hoyle 1954, Alcubierre 1994, Gödel 1949, Hawking 1976/1992, Adams-Laughlin 1997, Hall/Hänsch 2005 Nobel lectures, Sikivie 1983). Book now 191 pages, 30 boxes, 23 line diagrams, 114 cited sources.

## [13.3.4] - 2026-12-02  (From Orbiting Clocks to the Edge of Reality; PATCH: fill the knowledge gaps)
- Defined where first used: momentum, the atomic mass unit, exponential decay (with tau tied to the 880 seconds), nuclear binding energy, degeneracy pressure, the flatness and horizon problems, neutrinos, detector polarization, baryons, quasars, the alpha particle, the tesla, rubidium, plasma, ions, the arcsecond, SI prefixes, the light-second, red giants, the Type Ia mechanism, the Schwarzschild rule, rest energy, conservation of energy and momentum, quantum spin, the Sagnac effect, and the GPS/PET/LIGO/NIST acronyms plus CERN. American-spelling sweep completed (tunneling everywhere). the 1912 Leavitt period-luminosity claim in Chapter 13 (no verifiable record yet; see 13.1.1).

## [13.3.3] - 2026-12-02  (From Orbiting Clocks to the Edge of Reality; PATCH: honest arc statement)
- The Why-this-matters opening now describes the arc the book actually has (out through relativity and cosmology, in through quanta and fields, synthesis at the stars) instead of claiming a single thread.
 the 1912 Leavitt period-luminosity claim in Chapter 13 (no verifiable record yet; see 13.1.1).

## [13.3.2] - 2026-12-02  (From Orbiting Clocks to the Edge of Reality; PATCH: Going Deeper boxes keep their framing across page breaks)
- Going Deeper boxes use `box-decoration-break: clone`, so a box that spans two pages redraws its full border and background on each fragment instead of slicing mid-border, with orphans/widows guards so a fragment never strands just the title.

## [13.3.1] - 2026-12-02  (From Orbiting Clocks to the Edge of Reality; PATCH: American spellings, front-matter figure, copyright holder)
- American spellings throughout the book (color, behavior, traveler, center, meter, cesium, vapor, neighbor, signaling, labeled, canceling, aluminum; tonne kept as the metric ton), including the index entry and citation anchors; audit patterns updated to match. No numbers changed.
- New GPS-constellation figure opening "Why this matters".
- Copyright holder corrected to Louis Romero (lromero74 remains the GitHub handle).

## [13.3.0] - 2026-12-02  (From Orbiting Clocks to the Edge of Reality; MINOR: new front-matter sections)
- **Front matter:** new "Why this matters" opening (GPS clocks, the Sun, PET scans, Voyager 1, dark energy) and "Conventions used in this book" (units ride along, powers of ten, light-seconds, pure numbers, recurring elements, figures, sources).

## [13.2.1] - 2026-12-01  (From Orbiting Clocks to the Edge of Reality; PATCH: README counts checked by the build)
- The Going Deeper box count in both READMEs was stale (16 from the original edition import; the book has 26): corrected to 26 and now verified by `make check`, which fails if any README count or version drifts from the book (version, chapters, photographs, line diagrams, cited sources, boxes, git tag; page counts are verified by `make check-pdf` against the printed PDF).

## [13.2.0] - 2026-12-01  (From Orbiting Clocks to the Edge of Reality; MINOR: back-of-book Index, generated at build time)
**Back-of-book Index** (new back-matter section after the Bibliography, about 3 pages): about 200 entries covering concepts, experiments, spacecraft, instruments and people, each with a page reference in every chapter that discusses it, plus see-references ("Ether, see Aether"). Every term in the Beginner's Glossary is indexed. The Index is generated from `source/index-terms.json` at build time, so page numbers follow the layout and can never be out of date.
- **New checks (each with an injection test):** an entry that matches nothing in the book, duplicate terms, a see-reference to nowhere, duplicate anchor ids anywhere in the assembled book, and glossary terms missing from the Index fail `make check`; `make check-pdf` reads the printed Index and confirms that every listed page contains the term's first word (this caught a page-break off-by-one while the feature was built).
- **Fixed in the PDF check:** the bibliography numbering check assumed the Bibliography is the last part; it now finds it by name, so a part after it cannot hide it.
- **Naming fixes:** five glossary concepts are now called by their standard names where the chapters explain them (band gap, Big Bang nucleosynthesis, Chandrasekhar limit, electromagnetic spectrum, wave-particle duality).

## [13.1.2] - 2026-12-01  (From Orbiting Clocks to the Edge of Reality; PATCH: units and significant figures in Going Deeper boxes, two new checks)
- **Units ride along:** every Going Deeper Work line now carries units through each step (constants state units in Setup; c = 1 / light-second boxes say so up front; dimensionless results say they are pure numbers). No number, final answer or physics changed.
- **Significant figures:** constants restated to the digits the answers claim (c = 3.00e8 m/s, g = 9.81 m/s^2); answers trimmed where inputs cannot justify them (Moon 2.37e3 m/s, Mars 1.3e3 s / 22 min, Voyager 8.7e4 s / 24 h, LHC 1.1e-6 J, muon 106 MeV). H0 = 70 stays flagged ambiguous for the author.
- **New checks:** `check_units.py` (bare-number lint over Work lines plus a pint dimensional check of every worked quantity) and `check_sigfigs.py` (every worked example carries no more figures than its inputs allow) run in `make check`.

## [13.1.1] - 2026-11-30  (From Orbiting Clocks to the Edge of Reality; PATCH: one added citation and checker fixes, no new content)
- **Citation:** Chapter 13's statement that Zwicky found in 1933 that the Coma cluster's galaxies move too fast for the visible matter now cites his paper (Helv. Phys. Acta 6, 110-127; record fetched from INSPIRE, a primary source). The Bibliography grows to 101 sources.
- **Known limit, unchanged:** the 1912 Leavitt period-luminosity claim in the same chapter stays uncited. The only record Crossref holds is a 1979 sourcebook reprint with no author or date, so citing it would mean supplying those details by hand; the bibliography's standing search keeps looking for a verifiable record.
- **Tooling:** the duplicate-DOI check no longer treats two sources that have no DOI (INSPIRE-backed records) as duplicates of each other (two new tests); image files are closed properly in the checks and tests, so the suite runs with zero warnings.

## [13.1.0] - 2026-11-30  (From Orbiting Clocks to the Edge of Reality; MINOR: added content and tooling, nothing renumbered)
**Going Deeper for every chapter.** Four chapters had no "Going Deeper" box; each now has one, with worked examples, a Try-it question and an answer-key entry, and every number is recomputed by `check_numbers.py`:
- Light: colour, wavelength and frequency (green light 6.00 x 10^14 Hz; an FM radio wave 3.0 m).
- Spacetime: how tilted someone else's "now" is (the traveller's "now" meets your worldline at 1.28 s; B is 0.90 s in the traveller's future).
- Talking Across Space: how late the news is (Mars 22.2 minutes; Voyager 1 24.1 hours).
- Entanglement: why pre-set instructions cannot reach 2.83 (the CHSH bound of 2, the quantum value 2.83 from -cos theta, the 2015 Delft test S = 2.42 +/- 0.20 in 245 trials). The Cirel'son 1980 paper is added to the Bibliography (100 cited sources).

**All 22 line-art figures are now reproducible.** The 11 legacy figures (clockshift, fields, hubble, light-clock, light-expansion, pair, spacetime, speedwindow, timeline, vanallen, well) have generator scripts in `source/figures-src/`, a shared type-size helper `figstyle.py`, and are regenerated pixel-identically by `make figures-check`. Lettering is larger and overlaps are removed. `light-expansion` now shows the "then" and "later" grids side by side with two marked galaxies, so the growing gap is visible, and its axis is labelled "log10 of minutes".

**Corrected captions.** The Hubble figure's caption called its scatter "real" although the dots are an illustration (simulated scatter about the law); it now says so. The gravity-well and fields captions now say "schematic".

**New checks (each with an injection test):** every chapter has a Going Deeper box unless listed with a reason in `source/no-going-deeper.json`; every figure has a generator script (was only a warning); art must fill at least 40% of its canvas; OCR'd lettering must be at least 0.75% of the image width (all 22 figures measure 0.85-1.27%); the READMEs' "cited sources" count is checked against the Bibliography.


## [13.0.0] - 2026-11-30  (From Orbiting Clocks to the Edge of Reality; MAJOR: six chapters inserted, so later chapter numbers change)
**Six new chapters** (the book grows from 16 to 22 chapters, 133 to 168 pages):
- Chapter 9, **Keeping Time**: from the spinning Earth to the atomic second, TAI and UTC, leap seconds, the relativity built into the world's clock, and the October 2026 decision to end leap seconds (continuous UTC from 20 May 2027) while leaving the definition of the second for 2030.
- Chapter 11, **Journeying to the Stars**: the distance to Proxima Centauri, why rockets cannot do it, laser sails and Breakthrough Starshot (a concept, not a spacecraft), and what relativity does and does not change.
- Chapter 16, **Quantum Mechanics in Your Pocket**: band gaps and transistors, the laser, flash memory by tunnelling, MRI, and the honest state of quantum computing (2019 "supremacy" claim disputed; no real-world encryption broken).
- Chapter 18, **How Stars Shine and Die**: fusion by tunnelling, the Sun's lifetime, white dwarfs, neutron stars and pulsars, SN 1987A's neutrinos, and where the heavy elements come from.
- Chapter 20, **The First Minutes**: Big Bang nucleosynthesis and the quarter-helium result, the deuterium cross-check with the microwave background, the unresolved lithium problem, and inflation (strongly motivated, not established).
- Chapter 21, **The Arrow of Time**: entropy, Boltzmann's counting, the unexplained low-entropy past, time-reversal violation in kaons and B mesons, and black-hole entropy.

**Renumbered chapters** (all references, figures, sections and the answer key follow automatically): Orbits, Escape 9 -> 10; Talking Across Space 10 -> 12; An Expanding Universe 11 -> 13; The Quantum Revolution 12 -> 14; Entanglement 13 -> 15; What Everything Is Made Of 14 -> 17; Antimatter 15 -> 19; Stepping Off the Edge 16 -> 22.

**Other new content:** five "Common Misconception" boxes (fast things get heavier; the twin paradox; black holes suck; the Sun as it is now; the Big Bang as an explosion); Appendix C, a cited **Timeline** of about 40 discoveries; 17 new glossary terms; answer-key entries for every new chapter; 12 new images (six hero illustrations, AI-generated with their prompts recorded, and six line-art figures computed from the formulas).

**Sources:** the Bibliography grows from 53 to 99 entries, all fetched from Crossref, INSPIRE or the publisher's page (primary wherever one exists; two review articles are kept for states of knowledge, with a standing search for primary replacements). Muse adversarially reviewed every claim before it was written.

**Known limit:** two historical claims in Chapter 13 (Leavitt 1912, Zwicky 1933) remain uncited because no verifiable bibliographic record could be retrieved for either; they are left uncited rather than cited from memory.

**Corrections to earlier text:** the cover said "76 photographs" when the book had 77 (the cover count is now measured); the lithium-problem statement is now cited to its primary paper; relative references such as "the next chapter" and "the last chapter" were converted so they cannot go stale.

**Checks and process:** `make check` now also forbids relative chapter references, verifies the READMEs' chapter/photo/diagram/version/page counts against the book, and requires a CHANGELOG entry for the current version; about 50 new worked examples are recomputed by the numbers audit; release notes now come from this CHANGELOG (earlier releases listed only their assets and were corrected).

## [12.1.0] - 2026-11-30  (From Orbiting Clocks to the Edge of Reality; MINOR: content added, nothing renumbered)
- New: numbered citations in the text and a generated **Bibliography** (53 sources). Every entry is fetched from
  Crossref, INSPIRE-HEP or the publisher's page, never typed from memory; primary sources are preferred and every
  build searches for a primary source to replace any secondary one (one review article, for the GPS numbers).
- New front matter: copyright page (license, AI disclosure, provenance), List of Figures; Contents now clickable.
- Book conventions: roman front-matter numbering and arabic body numbering from 1, running heads, chapters open on
  right-hand pages, mirrored margins, serif body type at a readable line length, bundled fonts, tagged (accessible)
  PDF with full metadata, clickable cross-references.
- Fixes found by the new checks: speed-of-light example carried too few digits; solar-mass Hawking temperature
  6.17 -> 6.16 K x 10^-8 (from its own inputs); Moon escape speed 2.38 -> 2.37 km/s; muon rest-energy input given
  to enough digits; 20 straight quotation marks made curly; Chapter 3 title quotes.
- Fixes found by regenerating figures: Parker Solar Probe gamma in the gamma figure was ~100x too small;
  Pioneer 10 speed in the gravity-assist figure (11.9 -> 11.8 km/s, per the table).
- Build: Contents/figure lists use native page references; numbering, references and citations are generated;
  `make check` (source + a recomputation of every worked example), `make check-pdf` (the rendered book),
  `make test-checks` (injects real defects and requires the checks to catch them); CI runs them all and
  attaches the PDF to the GitHub Release on a version tag.

## [12.0.0] - 2026-11-30  (From Orbiting Clocks to the Edge of Reality)
- New: "What Is an Atomic Clock?" box (Ch 4) and "Why atoms are clocks" (Ch 12).
- New chapter 13, Entanglement and the Measurement Problem; former chapters 13-15 are now 14-16.
- New: tests of general relativity incl. lensing (Ch 6); the distance ladder, a three-number
  Hubble tension and the evidence for dark matter (Ch 11).
- Fix: Figure 8.2 caption (GPS flies rubidium as well as caesium clocks).
- Source split into per-part files with an assembling build.

## [11.0.0] - 2026-11-29
- Corrected errors found in a review of Edition 10: a mislabeled answer-key entry, a wrong
  cross-reference, decimal-place and orbit-clock claims, and several smaller wording and rounding fixes.
- Added the AI-generation disclaimer (Muse, Claude, Gemini; errors may persist) and the version number.

## Edition 10
- First tracked version of the book (107 pages).

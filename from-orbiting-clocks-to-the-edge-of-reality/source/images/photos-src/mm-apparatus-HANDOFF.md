# Michelson-Morley Figure 1.1 Experiment — HANDOFF

Date: 2026-12-03. Goal (from Louis): replace the lame line-art Figure 1.1
(`interferometer.png` in the relativity book) with a nicer rendered 3D
instrument — but ONLY if the instrument is the correct one, shown working
correctly. Nothing here has been copied into the book repo. Everything lives
in this directory (`/tmp/mm/`).

## Exact paths (absolute — use these verbatim in a fresh session)
- `/tmp/mm/build.py` — ONE idempotent build script. Rebuild+render with:
  `blender -b --factory-startup --python-exit-code 1 -P /tmp/mm/build.py`
  Append `-- --final` for the deliverable (1400x1000, 128 samples, saves .blend).
- `/tmp/mm/render_preview.png` — latest quick-look render (700x500, 16 spp).
- `/tmp/mm/render_final.png` — final-quality render (1400x1000, 128 spp, 2026-12-03).
- `/tmp/mm/mm.blend` — saved scene (written only by `-- --final` runs).
- `/tmp/mm/ref_apparatus.jpg` — 1887 photograph of the real apparatus (742x432, via Wikipedia API).
- `/tmp/mm/ref_zoom.png` — that photo zoomed 3x2 (read this to see the mounts).
- `/tmp/mm/ref_fig6.png` — the paper's Figure 6 (fringe-drift plots, NOT the apparatus — only useful as a negative example).
- `/tmp/mm/ref_setup1887.png`, `/tmp/mm/ref_interferometer.png` — generic textbook schematics (mid-edge layout; DO NOT treat as ground truth for device placement).
- `/tmp/mm/mm_wiki.html`, `/tmp/mm/mm_images.json` — scratch fetch artifacts.

## Ground-truth specs (corroborated across 3+ sources, incl. the 1887 paper text via Wikisource and the Alexandria Press instrument history)
- Stone slab: 1.5 m square x 0.3 m thick, Berea sandstone. Source `build.py` uses exactly this.
- Annular wooden float: 1.5 m OD / 0.7 m ID / 0.25 m thick. Slab OVERHANGS the round trough (square on circle is correct, not a modeling error).
- Cast-iron annular mercury trough with ~1 cm clearance around the float; ~60 kg mercury; hollow octagonal brick pier underneath.
- Optics: half-silvered beamsplitter plate at 45 deg at the center; TWO perpendicular arms, each END mirror retroreflecting on itself (out and back overlap on one line — that overlap is correct Michelson geometry, not a bug); the 11 m path came from repeated folds between parallel mirrors (NOT explicitly modeled — see open questions).
- Devices identified in the 1887 photo zoom: boxy lamp/telescope assembly at the LEFT corner; one small mount just right of it; ONE thin vertical plate near center (beamsplitter); one thin plate right of center; a TIGHT CLUSTER of 3-4 parallel dark plates at the RIGHT corner (the multi-reflection mirror set); a dark box-like object off-slab to the right-rear (unidentified — possibly the lamp housing or a separate stand).

## What is verified vs open (read before touching the model)
- VERIFIED (2026-12-04 rework): diagonal layout per the paper text ("light reaching diagonally from mirror to mirror") + photo. Lamp (argand housing + lens barrel) SW corner; plane-parallel glass beamsplitter at center, normal +Y (transmitted arm NE, reflected SE); folding pairs dd (NE corner) + ee (SE corner), plates in dark-iron screw castings per the paper ("screws in the castings ... pressed by springs"); compensator parallel to BS in NE arm; brass telescope NW corner aimed at center (recombined output exits NW — exact by reflection geometry). Beam path lamp -> BS -> fold kink per arm -> BS -> telescope. Devices chunkier to match photo (13 cm plates). Mirrors darkened (#AEB6BE, rough 0.18) so they shade instead of blowing out. render_final.png (1400x1000, 128spp) + mm.blend cut from this layout.
- CLOSED Q1: devices moved to corners; construction re-derived from paper text + photo zoom (see above). Remaining judgment call, stated plainly: one photo shows a single tight cluster at the right; the model puts dd at NE + ee at SE (both read as one right-side cluster from the book's 3/4 camera). The paper's "four mirrors dd ee ... at each corner" supports two pairs; exact dd-vs-ee corner assignment is not recoverable from one photo.
- CLOSED Q3: one fold stage drawn explicitly per arm (beam kinks once between its pair and returns); caption must say the 11 m path came from repeated folds, not to scale.
- OPEN Q2: `muse.image_generation` restyle of a render at the render's own perspective, guided by the photo. NOT DONE (optional now — geometry is fixed, so it can run anytime).
- OPEN Q4 (partly): mirrors fixed; still white-void studio (no HDRI). Fine for a book figure on white paper.
- NOT MODELED (deliberate): the dark box-like object off-slab right-rear in the photo is unidentified and would float in the void (no floor); omitted. Small screw mounts between center plates approximated by post+knob construction.

## How to resume (fresh session, or another Claude in a couple days)
1. Read this file, then `build.py` (P dict at top has every dimension).
2. Review: `ref_apparatus.jpg` + `ref_zoom.png` (ground truth), `render_final.png` (current state).
3. Skill: `bundled:blender` (headless bpy, helper module path is imported at top of build.py). Environment 2026-12-03: Blender 5.3.0 at /opt/homebrew/bin/blender, CPU rendering, no GPU check done, Blender-Python numpy status UNVERIFIED (script avoids numpy).
4. Conventions: metres, Z up, front = -Y, `H.reset_scene()` first, one idempotent script, preview before final, view every render with the image tool, never `bpy.ops` in background mode.
5. Do NOT copy anything into bespoke-textbooks until Louis approves a specific render for Figure 1.1.

## Louis's standing asks on this thread (do not drop)
- a) Corner-align devices to the 1887 photo + verify each device's shape/construction.
- b) image_generation restyle of a render at the render's own perspective, guided by the photo.
- c) Verdict whether the result beats the line art enough to ship as Figure 1.1.

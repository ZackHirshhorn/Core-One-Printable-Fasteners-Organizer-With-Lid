# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project status

This is a CAD project for a "Core One Printable Fasteners Organizer With Lid" — a 3D-printable parts organizer sized to the Prusa CORE One's build plate. The model is authored as code using [build123d](https://build123d.readthedocs.io/), a Python CAD library built on OpenCascade (via `cadquery-ocp`).

The organizer body (`box.py`) is in place: a 5x3 grid of fastener cells with rounded corners, a chamfered bottom, and a sliding-lid mechanism (a channel with retaining lips and an outer stop barrier). `lid.py` builds the matching sliding lid — a flat plate with a finger-grip ridge texture on top. The lid is *not* a captive slider: the barrier and the 3 lips together block both a pure horizontal slide-out and a pure vertical lift-out, so removal is a deliberate push-toward-the-opening-while-lifting motion that relies on the thin printed plate's own elastic flex (PLA) to cam past the barrier's and lips' existing ramped/chamfered profiles — see the `LID_LIP_CORNER_MARGIN` and lid-plate comment blocks in `parameters.py` for the reasoning. `assembly.py` renders `box.py` + `lid.py` together in their closed/resting position for visualization only — not something to print as one part. `main.py` is a leftover starter placeholder (a plain `Box(50, 30, 10)`) predating `box.py` — not part of the active design.

## Environment setup

A virtual environment already exists at `.venv/` with build123d installed (Python 3.14, build123d 0.11.1), including `ocp_vscode` for live viewing. To recreate it from scratch:

```
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

`requirements.txt` pins only the top-level `build123d` dependency; `requirements-lock.txt` has the fully frozen set of installed versions for reproducing the exact environment (`pip install -r requirements-lock.txt`).

## Commands

Run the organizer body script (regenerates exports, and pushes the model to the OCP CAD Viewer if it's open):

```
.venv\Scripts\python.exe box.py
```

This writes `exports/box.step` and `exports/box.stl`. Exported files are not committed — regenerate from source instead of hand-editing exports.

To view the model interactively: open the **OCP CAD Viewer** VS Code extension panel (Command Palette → "OCP CAD Viewer: Open Viewer") before running `box.py`, so `show()` has a live viewer to connect to (default port 3939). If the panel isn't open, the script still exports STEP/STL successfully — only the `show()` call fails.

The same pattern applies to `lid.py` (writes `exports/lid.step`/`exports/lid.stl`) and `assembly.py` (writes `exports/assembly.step`, a multi-solid file with both parts for reference — not a single fused part). Run any of the three directly with `.venv\Scripts\python.exe <file>.py`.

## Architecture

- `parameters.py` — single source of truth for every dimension (build plate size, wall thicknesses, cell grid, corner radii, chamfers, lid/lip/barrier geometry, lid-plate clearances/grip texture). Change values here, not in `box.py`/`lid.py`.
- `box.py` — the organizer body:
  - `build_box()` — the main entry point. Builds the outer rounded-rect shell, cuts the 5x3 cell grid, cuts the sliding-lid channel, fuses in the 3 retaining lips + 1 barrier stop, then applies all of the barrier's finishing (self-supporting ramp chamfer, corner fillets, and the fillet streamlining it into the wall — see `build_barrier()`), fillets the two corners where the front/back walls' rounded corners meet the left wall, then chamfers the bottom and cell floors. Returns a `BuildPart`.
  - `_build_lip()` — shared helper for the 3 retaining lips (front/back/right walls): builds a small block flush with the wall's inner face and chamfers one corner to a 45-degree ramp-then-flat profile, so it prints without support and doesn't taper to a knife edge. The front/back lips are positioned off-center (`along=`), shifted toward the right wall via `LID_LIP_CORNER_MARGIN`, to lengthen the unsupported span the lid has to flex across during removal.
  - `build_barrier()` — returns a plain, *unfinished* block for the stop block on the outside of the opening (left wall). All of its chamfering/filleting is deliberately done in `build_box()` after fusion instead of here — see the ordering gotcha below.
  - `LEFT_WALL_TOP` — the left (opening) wall's actual top is *not* `HEIGHT`; it's cut down to make room for the lid channel. Any feature attaching to that wall must reference `LEFT_WALL_TOP`, not `HEIGHT`.
- `lid.py` — the sliding lid:
  - `build_lid()` — a flat `RectangleRounded` plate sized to `LID_THICKNESS`, positioned at `box.LEFT_WALL_TOP` so it sits in the channel with `LID_CLEARANCE` against every side it touches (front/back walls, right wall/lip, and the barrier on the opening side). Adds a small top/bottom edge-break fillet, then a finger-grip texture: a row of raised ridges running crosswise to the sliding direction, inset from the edges by `LID_GRIP_PADDING`.
- `assembly.py` — `build_assembly()` combines `build_box()` + `build_lid()` (already authored in the same coordinate frame, no extra alignment needed) into a `Compound` for visualization/reference only.
- `exports/` — generated CAD output (STEP, STL). Gitignored; not a source of truth.
- `main.py` — stale placeholder, superseded by `box.py`.

### build123d gotchas learned while building this

- **`BuildSketch` nested inside an active `BuildPart` auto-registers as a pending face**, even if you only wanted it as a scratch computation (e.g. an offset boundary used purely for clipping). If you don't want that face extruded, compute it in a standalone `BuildSketch()` *outside* any `BuildPart` context, then `add()` the finished sketch where you actually need it.
- **`Box(length, width, height)` maps to (X, Y, Z)** — easy to transpose when a feature's "length" and "protrusion" don't obviously map to X vs Y.
- **`chamfer()`/`fillet()` fails right at the exact size of the material it's cutting** (e.g. chamfering a 1mm-radius fillet by exactly 1mm, a 2mm-thick block by exactly 2mm, or a 3mm-thick wall by exactly 4mm) — it's an OCCT numerical precision boundary, and can fail asymmetrically on geometrically-mirrored features due to floating-point differences. Back off by ~0.001mm (e.g. `radius - 0.001`) rather than using the exact value; the difference is un-printable at any real resolution.
- **`fillet()` can also fail outright regardless of radius** (even down to 0.01mm) when other chamfer/fillet geometry already exists nearby — not just when the radius is too large. Symptom: `StdFail_NotDone`/"try a smaller value" even at a trivial radius. Fix is ordering, not radius: apply the fragile fillet to the plain, unmodified shape *first*, then add the neighboring chamfers/fillets afterward (see `build_barrier()` / `build_box()` for a worked example — the wall-seam fillet has to run before the barrier's own ramp and corner fillets exist).
- **`fillet()` can also fail outright on a straight edge that runs tangent into an existing rounded corner** (e.g. an outer-wall top edge that terminates at a `RectangleRounded` corner arc) — again regardless of radius, and with no workaround found so far. Edges that dead-end into a large existing corner fillet may just have to stay unfilleted; edges that terminate elsewhere (e.g. at a cutout) are usually fine.
- To round a shape's corners *after* a boolean clip (so newly-created sharp corners get treated the same as originally-rounded ones), don't fillet vertices directly — do an erode-then-dilate `offset()` pass (negative then equal positive amount, `kind=Kind.ARC`), which is far more numerically robust than `fillet()`/`chamfer()` on individual vertices.
- When selecting a face by `sort_by(Axis.Z)[...]` to fillet/chamfer it (e.g. "the top face"), add any features that sit *higher* than that face (like `lid.py`'s grip ridges) *after* that selection+fillet, not before — otherwise the new feature's own top faces become the highest Z and the sort picks those instead of the one you meant.

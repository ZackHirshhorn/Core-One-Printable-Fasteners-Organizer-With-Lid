# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project status

This is a CAD project for a "Core One Printable Fasteners Organizer With Lid" — a 3D-printable parts organizer sized to the Prusa CORE One's build plate. The model is authored as code using [build123d](https://build123d.readthedocs.io/), a Python CAD library built on OpenCascade (via `cadquery-ocp`).

The organizer body (`box.py`) is actively developed: a 5x3 grid of fastener cells with rounded corners, a chamfered bottom, and a sliding-lid mechanism (a channel with retaining lips and an outer stop barrier) is in place. The lid itself has not been built yet. `main.py` is a leftover starter placeholder (a plain `Box(50, 30, 10)`) predating `box.py` — not part of the active design.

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

## Architecture

- `parameters.py` — single source of truth for every dimension (build plate size, wall thicknesses, cell grid, corner radii, chamfers, lid/lip/barrier geometry). Change values here, not in `box.py`.
- `box.py` — the organizer body:
  - `build_box()` — the main entry point. Builds the outer rounded-rect shell, cuts the 5x3 cell grid, cuts the sliding-lid channel, fuses in the 3 retaining lips + 1 barrier stop, then chamfers the bottom and cell floors. Returns a `BuildPart`.
  - `_build_lip()` — shared helper for the 3 retaining lips (front/back/right walls): builds a small block flush with the wall's inner face and chamfers one corner to a 45-degree ramp-then-flat profile, so it prints without support and doesn't taper to a knife edge.
  - `build_barrier()` — the stop block on the outside of the opening (left wall). Kept as a separate function for clarity but fused into `build_box()`'s result via `add(..., mode=Mode.ADD)`.
  - `LEFT_WALL_TOP` — the left (opening) wall's actual top is *not* `HEIGHT`; it's cut down to make room for the lid channel. Any feature attaching to that wall must reference `LEFT_WALL_TOP`, not `HEIGHT`.
- `exports/` — generated CAD output (STEP, STL). Gitignored; not a source of truth.
- `main.py` — stale placeholder, superseded by `box.py`.

### build123d gotchas learned while building this

- **`BuildSketch` nested inside an active `BuildPart` auto-registers as a pending face**, even if you only wanted it as a scratch computation (e.g. an offset boundary used purely for clipping). If you don't want that face extruded, compute it in a standalone `BuildSketch()` *outside* any `BuildPart` context, then `add()` the finished sketch where you actually need it.
- **`Box(length, width, height)` maps to (X, Y, Z)** — easy to transpose when a feature's "length" and "protrusion" don't obviously map to X vs Y.
- **`chamfer()` fails right at the exact size of the material it's cutting** (e.g. chamfering a 1mm-radius fillet by exactly 1mm, or a 2mm-thick block by exactly 2mm) — it's an OCCT numerical precision boundary, and can fail asymmetrically on geometrically-mirrored features due to floating-point differences. Back off by ~0.001mm (e.g. `radius - 0.001`) rather than using the exact value; the difference is un-printable at any real resolution.
- To round a shape's corners *after* a boolean clip (so newly-created sharp corners get treated the same as originally-rounded ones), don't fillet vertices directly — do an erode-then-dilate `offset()` pass (negative then equal positive amount, `kind=Kind.ARC`), which is far more numerically robust than `fillet()`/`chamfer()` on individual vertices.

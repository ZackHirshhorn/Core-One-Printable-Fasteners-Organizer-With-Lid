"""Starter script for the Core One Printable Fasteners Organizer With Lid.

Run with the project's virtual environment active:
    python main.py

This exports a STEP and STL file into the exports/ directory.
"""

from pathlib import Path

from build123d import BuildPart, Box, export_step, export_stl

EXPORT_DIR = Path(__file__).parent / "exports"


def build_part() -> BuildPart:
    with BuildPart() as part:
        Box(50, 30, 10)
    return part


if __name__ == "__main__":
    EXPORT_DIR.mkdir(exist_ok=True)
    part = build_part()
    export_step(part.part, str(EXPORT_DIR / "organizer.step"))
    export_stl(part.part, str(EXPORT_DIR / "organizer.stl"))
    print(f"Exported to {EXPORT_DIR}")

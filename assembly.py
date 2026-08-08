"""Assembly of box.py + lid.py in their closed/resting position, for
visualization only — not something to print as one part. Both files are
authored in the same coordinate frame (lid.py positions itself off box.py's
LEFT_WALL_TOP), so no extra alignment is needed here; this just builds both
and displays/exports them together. Print box.py and lid.py separately.
"""

from pathlib import Path

from build123d import Compound

from box import build_box
from lid import build_lid


def build_assembly() -> Compound:
    box_part = build_box().part
    lid_part = build_lid().part
    return Compound(children=[box_part, lid_part])


if __name__ == "__main__":
    from build123d import export_step
    from ocp_vscode import show

    box_part = build_box().part
    lid_part = build_lid().part

    export_dir = Path(__file__).parent / "exports"
    export_dir.mkdir(exist_ok=True)
    export_step(Compound(children=[box_part, lid_part]), str(export_dir / "assembly.step"))
    print(f"Exported assembly to {export_dir}")

    show(box_part, lid_part)

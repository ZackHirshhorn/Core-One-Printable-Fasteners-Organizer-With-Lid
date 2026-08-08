"""Sliding lid: a flat plate that rests in box.py's lid channel."""

from pathlib import Path

from build123d import Axis, BuildPart, BuildSketch, GridLocations, Locations, Plane, Rectangle, RectangleRounded, extrude, fillet

from box import LEFT_WALL_TOP
from parameters import (
    WIDTH,
    LENGTH,
    OUTER_WALL_THICKNESS,
    LID_THICKNESS,
    LID_CLEARANCE,
    LID_CORNER_RADIUS,
    LID_GRIP_PADDING,
    LID_GRIP_RIDGE_HEIGHT,
    LID_GRIP_RIDGE_WIDTH,
    LID_GRIP_RIDGE_SPACING,
)

# Small top/bottom edge break for hand-feel, same spirit as box.py's
# wall-top fillet — not load-bearing.
_EDGE_BREAK = 0.4


def build_lid() -> BuildPart:
    right_inner_x = WIDTH / 2 - OUTER_WALL_THICKNESS

    # Trailing (closed-side) edge sits just inside the right wall/lip, with
    # standard sliding clearance. Leading (opening-side) edge stops just
    # short of the wall plane (X = -WIDTH/2, where the barrier's inner face
    # sits flush) by that same clearance — not the grid's interior boundary,
    # which would leave an unnecessarily large ~3mm gap to the barrier even
    # though nothing above LEFT_WALL_TOP occupies that extra span (it's the
    # open channel, not wall material).
    lid_east_x = right_inner_x - LID_CLEARANCE
    lid_west_x = -WIDTH / 2 + LID_CLEARANCE
    plate_length = lid_east_x - lid_west_x
    plate_center_x = (lid_east_x + lid_west_x) / 2

    # Y clearance against the front/back walls.
    plate_width = LENGTH - 2 * OUTER_WALL_THICKNESS - 2 * LID_CLEARANCE

    with BuildPart() as lid:
        with BuildSketch(Plane.XY.offset(LEFT_WALL_TOP)):
            with Locations((plate_center_x, 0)):
                RectangleRounded(plate_length, plate_width, LID_CORNER_RADIUS)
        extrude(amount=LID_THICKNESS)

        top_face = lid.faces().sort_by(Axis.Z)[-1]
        bottom_face = lid.faces().sort_by(Axis.Z)[0]
        fillet(top_face.edges(), radius=_EDGE_BREAK)
        fillet(bottom_face.edges(), radius=_EDGE_BREAK)

        # Finger-grip texture: added after the top-edge fillet above (not
        # before), so that fillet's face/edge selection still sees a single
        # flat top face rather than picking up the ridge tops as well.
        grip_length = plate_length - 2 * LID_GRIP_PADDING
        grip_width = plate_width - 2 * LID_GRIP_PADDING
        ridge_count = int(grip_length // LID_GRIP_RIDGE_SPACING)

        with BuildSketch(Plane.XY.offset(LEFT_WALL_TOP + LID_THICKNESS)):
            with Locations((plate_center_x, 0)):
                with GridLocations(LID_GRIP_RIDGE_SPACING, 1, ridge_count, 1):
                    Rectangle(LID_GRIP_RIDGE_WIDTH, grip_width)
        extrude(amount=LID_GRIP_RIDGE_HEIGHT)

    return lid


if __name__ == "__main__":
    from build123d import export_step, export_stl
    from ocp_vscode import show

    lid = build_lid()
    export_dir = Path(__file__).parent / "exports"
    export_dir.mkdir(exist_ok=True)
    export_step(lid.part, str(export_dir / "lid.step"))
    export_stl(lid.part, str(export_dir / "lid.stl"))
    print(f"Exported lid to {export_dir}")

    show(lid)

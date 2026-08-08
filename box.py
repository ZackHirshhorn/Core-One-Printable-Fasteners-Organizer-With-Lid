"""Organizer box: outer shell with a 5x3 grid of fastener cells."""

from pathlib import Path

from build123d import Axis, Box, BuildPart, BuildSketch, GeomType, GridLocations, Kind, Locations, Plane, Rectangle, RectangleRounded, add, chamfer, extrude, offset, Mode

from parameters import (
    WIDTH,
    LENGTH,
    HEIGHT,
    CORNER_RADIUS,
    CELL_WIDTH,
    CELL_LENGTH,
    CELL_CORNER_RADIUS,
    WALL_THICKNESS,
    OUTER_WALL_THICKNESS,
    BOTTOM_CHAMFER,
    CELL_FLOOR_CHAMFER,
    LID_THICKNESS,
    LID_TOP_CLEARANCE,
    LID_LIP_HEIGHT,
    LID_LIP_PROTRUSION,
    LID_LIP_LENGTH,
    LID_BARRIER_PROTRUSION,
    LID_BARRIER_TOTAL_HEIGHT,
    LID_BARRIER_ABOVE_TOP,
)

# At exactly LID_LIP_PROTRUSION, the chamfer would consume the lip block's
# ramp section right to a knife edge at the transition — the same OCCT
# precision-boundary issue as CELL_FLOOR_CHAMFER. 1-micron under keeps the
# ramp reliable while still leaving a flat top.
_LIP_CHAMFER = LID_LIP_PROTRUSION - 0.001


def _build_lip(wall_inner_pos: float, sign: int, axis: str = "y", along: float = 0) -> BuildPart:
    """A retaining lip protruding from a wall's inner face.

    axis="y": wall runs along X, protrudes toward +/-Y (front/back walls).
    axis="x": wall runs along Y, protrudes toward +/-X (left/right walls).
    sign selects which way it protrudes along that axis. `along` positions
    the lip's center along the wall (X position for axis="y", Y position
    for axis="x") — defaults to the wall's midpoint.

    The lip spans LID_LIP_HEIGHT vertically, flush with the box's top: the
    bottom LID_LIP_PROTRUSION of that is a 45-degree ramp (self-supporting,
    no print support needed) up to LID_LIP_PROTRUSION reach, then it
    continues at that constant protrusion to the top, ending in a flat area
    rather than tapering to a knife edge.
    """
    protrusion_center = wall_inner_pos + sign * LID_LIP_PROTRUSION / 2
    target_pos = wall_inner_pos + sign * LID_LIP_PROTRUSION
    target_z = HEIGHT - LID_LIP_HEIGHT

    if axis == "y":
        location = (along, protrusion_center, HEIGHT - LID_LIP_HEIGHT / 2)
        box_dims = (LID_LIP_LENGTH, LID_LIP_PROTRUSION, LID_LIP_HEIGHT)
        edge_filter = lambda e: (
            abs(e.center().Y - target_pos) < 1e-6 and abs(e.center().Z - target_z) < 1e-6
        )
    else:
        location = (protrusion_center, along, HEIGHT - LID_LIP_HEIGHT / 2)
        box_dims = (LID_LIP_PROTRUSION, LID_LIP_LENGTH, LID_LIP_HEIGHT)
        edge_filter = lambda e: (
            abs(e.center().X - target_pos) < 1e-6 and abs(e.center().Z - target_z) < 1e-6
        )

    with BuildPart() as lip:
        with Locations(location):
            Box(*box_dims)
        edge = lip.edges().filter_by(edge_filter)
        chamfer(edge, length=_LIP_CHAMFER)
    return lip

# Not yet defined in parameters.py — how deep the cell pockets go, leaving
# this much solid floor at the bottom of the box.
FLOOR_THICKNESS = 2

# The left wall (where the opening is) is cut down along with the dividers,
# so its actual remaining top is well below HEIGHT — not flush with the
# other three walls.
LEFT_WALL_TOP = HEIGHT - (LID_THICKNESS + LID_TOP_CLEARANCE + LID_LIP_HEIGHT)


def build_barrier() -> BuildPart:
    """Stop block on the outside of the opening — a plain rectangular
    protrusion, not an overhang lip. Standalone part, not fused to the box.
    LID_BARRIER_TOTAL_HEIGHT tall, topping out LID_BARRIER_ABOVE_TOP above
    the left wall's actual (lowered) top.
    """
    barrier_top = LEFT_WALL_TOP + LID_BARRIER_ABOVE_TOP
    with BuildPart() as barrier:
        with Locations((-WIDTH / 2 - LID_BARRIER_PROTRUSION / 2, 0, barrier_top - LID_BARRIER_TOTAL_HEIGHT / 2)):
            Box(LID_BARRIER_PROTRUSION, LID_LIP_LENGTH, LID_BARRIER_TOTAL_HEIGHT)
    return barrier


def build_box() -> BuildPart:
    # Pockets are inset from their CELL_WIDTH x CELL_LENGTH grid slot by
    # WALL_THICKNESS, so material remains between cells and around the
    # perimeter (the slot grid itself spans the full WIDTH x LENGTH).
    pocket_width = CELL_WIDTH - WALL_THICKNESS
    pocket_length = CELL_LENGTH - WALL_THICKNESS

    # Computed standalone (outside BuildPart) so these helper sketches don't
    # auto-register as pending faces on the part — only the final clipped
    # pocket sketch below should ever get extruded/subtracted.
    with BuildSketch() as interior_sk:
        RectangleRounded(WIDTH, LENGTH, CORNER_RADIUS)
        offset(amount=-OUTER_WALL_THICKNESS, mode=Mode.REPLACE)

    # The corner cells' pockets would otherwise extend past where the outer
    # rounded corner (CORNER_RADIUS) actually has wall material, pinching
    # the corner wall to nothing and splitting it in two. Clip all pockets
    # to the wall-inset interior boundary to prevent that.
    #
    # Pockets start sharp-cornered (not RectangleRounded) because clipping
    # against the interior boundary would otherwise leave the clipped
    # corners sharp — i.e. exactly where a divider wall meets the outer
    # wall — while the untouched corners stayed CELL_CORNER_RADIUS-rounded.
    # Rounding everything uniformly afterward, via an erode-then-dilate
    # offset pass, fillets every corner the same way, clipped or not.
    with BuildSketch() as pockets_sk:
        with GridLocations(CELL_WIDTH, CELL_LENGTH, 5, 3):
            Rectangle(pocket_width, pocket_length)
        add(interior_sk.sketch, mode=Mode.INTERSECT)
        offset(amount=-CELL_CORNER_RADIUS, kind=Kind.ARC, mode=Mode.REPLACE)
        offset(amount=CELL_CORNER_RADIUS, kind=Kind.ARC, mode=Mode.REPLACE)

    # Sliding-lid prep: drop the divider walls by LID_THICKNESS below the
    # outer wall's top, and open the left (-X) wall over the same drop — the
    # short side (LENGTH long) rather than the long side (WIDTH long) — so a
    # lid of that thickness can slide in from the left and rest on the
    # lowered dividers, guided on its sides by the still-full-height right,
    # front, and back outer walls.
    with BuildSketch() as dividers_sk:
        add(interior_sk.sketch, mode=Mode.ADD)
        add(pockets_sk.sketch, mode=Mode.SUBTRACT)

    opening_margin = 10
    opening_x_min = -WIDTH / 2 - opening_margin
    opening_x_max = -(WIDTH / 2 - OUTER_WALL_THICKNESS) + 2
    opening_x_center = (opening_x_min + opening_x_max) / 2
    opening_x_width = opening_x_max - opening_x_min
    opening_y_height = LENGTH + 2 * opening_margin

    with BuildSketch() as opening_sk:
        with Locations((opening_x_center, 0)):
            Rectangle(opening_x_width, opening_y_height)

    with BuildSketch() as lid_channel_sk:
        add(dividers_sk.sketch, mode=Mode.ADD)
        add(opening_sk.sketch, mode=Mode.ADD)

    with BuildPart() as box:
        with BuildSketch():
            RectangleRounded(WIDTH, LENGTH, CORNER_RADIUS)
        extrude(amount=HEIGHT)

        with BuildSketch(Plane.XY.offset(HEIGHT)):
            add(pockets_sk.sketch)
        extrude(amount=-(HEIGHT - FLOOR_THICKNESS), mode=Mode.SUBTRACT)

        with BuildSketch(Plane.XY.offset(HEIGHT)):
            add(lid_channel_sk.sketch)
        extrude(amount=-(HEIGHT - LEFT_WALL_TOP), mode=Mode.SUBTRACT)

        # Retaining lips on the front and back walls (the long sides,
        # opposite the left-wall opening) so the lid can't lift out
        # vertically once slid in, only back out through the opening. A
        # third lip on the right wall (the closed short side, opposite the
        # opening) also retains the far end of the lid.
        front_inner_y = -(LENGTH / 2 - OUTER_WALL_THICKNESS)
        back_inner_y = LENGTH / 2 - OUTER_WALL_THICKNESS
        right_inner_x = WIDTH / 2 - OUTER_WALL_THICKNESS
        add(_build_lip(front_inner_y, sign=1, axis="y").part, mode=Mode.ADD)
        add(_build_lip(back_inner_y, sign=-1, axis="y").part, mode=Mode.ADD)
        add(_build_lip(right_inner_x, sign=-1, axis="x").part, mode=Mode.ADD)

        # Fuse the barrier into the box as a single solid part.
        add(build_barrier().part, mode=Mode.ADD)

        bottom_face = box.faces().sort_by(Axis.Z)[0]
        chamfer(bottom_face.edges(), length=BOTTOM_CHAMFER)

        # Only the straight portions of each floor's perimeter — the
        # CELL_CORNER_RADIUS corner arcs are themselves only 1mm, too
        # tight to also carry an equal-sized chamfer.
        cell_floor_faces = box.faces().filter_by(
            lambda f: abs(f.center().Z - FLOOR_THICKNESS) < 1e-6
        )
        cell_floor_edges = [
            e
            for f in cell_floor_faces
            for e in f.edges()
            if e.geom_type == GeomType.LINE
        ]
        chamfer(cell_floor_edges, length=CELL_FLOOR_CHAMFER)

    return box


if __name__ == "__main__":
    from build123d import export_step, export_stl
    from ocp_vscode import show

    box = build_box()
    export_dir = Path(__file__).parent / "exports"
    export_dir.mkdir(exist_ok=True)
    export_step(box.part, str(export_dir / "box.step"))
    export_stl(box.part, str(export_dir / "box.stl"))
    print(f"Exported box to {export_dir}")

    show(box)

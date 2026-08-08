"""Organizer box: outer shell with a 5x3 grid of fastener cells."""

from pathlib import Path

from build123d import Axis, Box, BuildPart, BuildSketch, GeomType, GridLocations, Kind, Locations, Plane, Rectangle, RectangleRounded, add, chamfer, extrude, fillet, offset, Mode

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
    LID_LIP_CORNER_MARGIN,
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

# Same precision-boundary backoff as _LIP_CHAMFER: at exactly LID_BARRIER_
# PROTRUSION, the chamfer would consume the barrier's full width right at
# its base, another OCCT numerical edge case.
_BARRIER_CHAMFER = LID_BARRIER_PROTRUSION - 0.001

# Softens the two exposed vertical corners on the barrier's outer face (the
# ones a hand would actually touch) — purely cosmetic/hand-feel, not needed
# for printability.
_BARRIER_CORNER_FILLET = 0.5


BARRIER_TOP = LEFT_WALL_TOP + LID_BARRIER_ABOVE_TOP
BARRIER_BOTTOM = BARRIER_TOP - LID_BARRIER_TOTAL_HEIGHT


def build_barrier() -> BuildPart:
    """Stop block on the outside of the opening, as a plain unfinished
    block — fused into the box as a single solid part. LID_BARRIER_
    TOTAL_HEIGHT tall, topping out LID_BARRIER_ABOVE_TOP above the left
    wall's actual (lowered) top.

    All chamfering/filleting is deliberately left to build_box() instead of
    done here: the ramp and outer-corner fillet both crowd the same small
    area as the wall-seam fillet (see build_box()), and OCCT's fillet solver
    fails outright on the seam once that nearby geometry already exists —
    even at a trivial radius, not just a too-large one. Applying the
    seam fillet to a plain block first, before the ramp/corner treatments
    exist, avoids the conflict.
    """
    with BuildPart() as barrier:
        with Locations((-WIDTH / 2 - LID_BARRIER_PROTRUSION / 2, 0, BARRIER_TOP - LID_BARRIER_TOTAL_HEIGHT / 2)):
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

        # Front/back lips are shifted from the wall's midpoint (X=0) toward
        # the right wall, rather than staying centered on the opening — see
        # LID_LIP_CORNER_MARGIN in parameters.py for why. `along` is clamped
        # to the wall's straight run (short of the rounded corner at
        # WIDTH/2 - CORNER_RADIUS) by that same margin.
        front_back_lip_along = (WIDTH / 2 - CORNER_RADIUS) - LID_LIP_CORNER_MARGIN - LID_LIP_LENGTH / 2

        add(_build_lip(front_inner_y, sign=1, axis="y", along=front_back_lip_along).part, mode=Mode.ADD)
        add(_build_lip(back_inner_y, sign=-1, axis="y", along=front_back_lip_along).part, mode=Mode.ADD)
        add(_build_lip(right_inner_x, sign=-1, axis="x").part, mode=Mode.ADD)

        # Fuse the barrier into the box as a single solid part. All of its
        # chamfering/filleting happens here, in this order, rather than in
        # build_barrier() — see that function's docstring for why.
        add(build_barrier().part, mode=Mode.ADD)

        # 1. Streamline the barrier into the wall: below LEFT_WALL_TOP, the
        # wall is still solid behind the barrier, so its side faces meet the
        # wall's flat face in a sharp concave step. That step only exists
        # once the two are fused — build_barrier() alone has no wall to meet.
        # Above LEFT_WALL_TOP the opening cut has already removed the wall
        # there, so there's no step to round. Must run before the ramp/
        # corner treatments below: once those exist nearby, OCCT's fillet
        # solver fails on this seam outright, at any radius.
        barrier_wall_seam_x = -WIDTH / 2
        barrier_seam_edges = box.edges().filter_by(
            lambda e: (
                abs(e.center().X - barrier_wall_seam_x) < 1e-6
                and abs(abs(e.center().Y) - LID_LIP_LENGTH / 2) < 1e-6
                and e.center().Z < LEFT_WALL_TOP - 1e-6
            )
        )
        fillet(barrier_seam_edges, radius=_BARRIER_CORNER_FILLET)

        # 1b. The same two inner corners, continued above LEFT_WALL_TOP: no
        # wall to streamline into up there, just a plain fillet on the
        # barrier's own corner. Also has to run before the ramp/corner
        # treatments below, same reason as step 1.
        barrier_top_edges = box.edges().filter_by(
            lambda e: (
                abs(e.center().X - barrier_wall_seam_x) < 1e-6
                and abs(abs(e.center().Y) - LID_LIP_LENGTH / 2) < 1e-6
                and e.center().Z > LEFT_WALL_TOP + 1e-6
            )
        )
        fillet(barrier_top_edges, radius=_BARRIER_CORNER_FILLET)

        # 2. Ramp the barrier's bottom-outer edge, self-supporting like the
        # retaining lips: flush with the wall at the very bottom, reaching
        # full LID_BARRIER_PROTRUSION reach a short climb up, then flat to
        # the top. Without this the barrier is a flat, unsupported overhang
        # starting mid-air at its base — nothing else in the model occupies
        # the space below it, outside the box's own footprint.
        barrier_outer_x = -WIDTH / 2 - LID_BARRIER_PROTRUSION
        barrier_ramp_edge = box.edges().filter_by(
            lambda e: abs(e.center().X - barrier_outer_x) < 1e-6 and abs(e.center().Z - BARRIER_BOTTOM) < 1e-6
        )
        chamfer(barrier_ramp_edge, length=_BARRIER_CHAMFER)

        # 3. The two vertical edges where the (now-ramped) outer face meets
        # each end face — the barrier's only genuinely external corners;
        # the other two verticals sit flush against the wall (handled in
        # step 1 above).
        barrier_corner_edges = box.edges().filter_by(
            lambda e: (
                abs(e.center().X - barrier_outer_x) < 1e-6
                and abs(abs(e.center().Y) - LID_LIP_LENGTH / 2) < 1e-6
            )
        )
        fillet(barrier_corner_edges, radius=_BARRIER_CORNER_FILLET)

        # Where the front/back walls' rounded corners meet the left wall:
        # the lid-channel opening cut removes the entire rounded-corner
        # region down to LEFT_WALL_TOP, so the step back up to full HEIGHT
        # lands right where the straight run of the front/back wall begins
        # (WIDTH/2 - CORNER_RADIUS in from the side). At each of the two
        # corners, this is the horizontal edge along the bottom of that
        # step — where the lowered corner's top surface meets the step —
        # not the two vertical edges bounding the step's sides.
        wall_step_x = -(WIDTH / 2 - CORNER_RADIUS)

        def _is_left_corner_step_bottom_edge(e):
            if e.geom_type != GeomType.LINE:
                return False
            verts = e.vertices()
            return (
                len(verts) == 2
                and all(abs(v.Z - LEFT_WALL_TOP) < 1e-6 for v in verts)
                and abs(e.center().X - wall_step_x) < 1e-6
            )

        left_corner_step_bottom_edges = box.edges().filter_by(_is_left_corner_step_bottom_edge)
        fillet(left_corner_step_bottom_edges, radius=1)

        # The mirror-image horizontal edge at the top of the same step —
        # where the still-full-height wall's top surface meets the step.
        def _is_left_corner_step_top_edge(e):
            if e.geom_type != GeomType.LINE:
                return False
            verts = e.vertices()
            return (
                len(verts) == 2
                and all(abs(v.Z - HEIGHT) < 1e-6 for v in verts)
                and abs(e.center().X - wall_step_x) < 1e-6
            )

        left_corner_step_top_edges = box.edges().filter_by(_is_left_corner_step_top_edge)
        # Same OCCT precision-boundary issue as _LIP_CHAMFER/_BARRIER_CHAMFER:
        # at exactly 4mm the fillet solver fails outright (confirmed 3.999
        # succeeds, 4.0 doesn't); 1 micron under is unprintable at any real
        # resolution.
        fillet(left_corner_step_top_edges, radius=4 - 0.001)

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

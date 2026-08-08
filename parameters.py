"""Shared dimensional parameters for the organizer and lid."""

# Prusa CORE One build plate is 250 x 220 mm (X x Y).
CORE_ONE_BUILD_PLATE_WIDTH = 250
CORE_ONE_BUILD_PLATE_LENGTH = 220

WIDTH = CORE_ONE_BUILD_PLATE_WIDTH - 10
LENGTH = CORE_ONE_BUILD_PLATE_LENGTH - 10

CORNER_RADIUS = 5

HEIGHT = 50

CELL_WIDTH = WIDTH / 5
CELL_LENGTH = LENGTH / 3

CELL_CORNER_RADIUS = 1

# Internal divider wall (between adjacent cells).
WALL_THICKNESS = 2.5

# Perimeter wall (between the outermost cells and the outside of the box).
OUTER_WALL_THICKNESS = 3

BOTTOM_CHAMFER = 1

# 0.999 instead of 1: at exactly 1mm, OCCT's chamfer solver sits right on a
# numerical precision boundary for some (but not all, due to floating-point
# asymmetry) of the cell floors and fails. 0.999mm is a 1-micron difference,
# well under any 3D printer's resolution, and builds reliably.
CELL_FLOOR_CHAMFER = 0.999

# Thickness of the sliding lid material — sets how far the divider walls
# (and the left wall opening) drop below the outer wall's top, forming the
# channel the lid slides in and rests on.
LID_THICKNESS = 3

# Flat clearance directly above the lid, before the retaining lips start
# protruding at all, so the lid never touches a lip just by sitting flat.
LID_TOP_CLEARANCE = 0.5

# Total vertical extent of each retaining lip, starting LID_LIP_HEIGHT below
# the outer wall's top and reaching the top.
LID_LIP_HEIGHT = 1.5

# How far each lip reaches into the box (in the XY plane) from the wall's
# inner face. The bottom LID_LIP_PROTRUSION of the lip's height is a
# 45-degree ramp (self-supporting, no print support needed); above that,
# the lip continues at this constant protrusion up to the top, so it ends
# in a flat area instead of tapering to a knife edge. Must be less than
# LID_LIP_HEIGHT for a flat top to exist.
LID_LIP_PROTRUSION = 1

# Length (along the wall) of each retaining lip.
LID_LIP_LENGTH = 30

# A separate stop block on the outside of the left (opening) wall — not an
# overhang lip like the other 3, just a plain rectangular protrusion that
# sticks out BARRIER_PROTRUSION past the outer wall face, spanning
# LID_LIP_LENGTH along Y (centered on the opening). BARRIER_TOTAL_HEIGHT
# tall, topping out BARRIER_ABOVE_TOP above the left wall's actual (lowered)
# top.
LID_BARRIER_PROTRUSION = 2
LID_BARRIER_TOTAL_HEIGHT = 7
LID_BARRIER_ABOVE_TOP = 3

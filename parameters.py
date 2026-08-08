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

# Front/back lips are shifted from the wall's midpoint toward the right
# (closed) wall — see LID_LIP_CORNER_MARGIN below for why — instead of
# staying centered on the opening at X=0.
#
# Margin kept between a front/back lip's near edge and where the wall's
# straight run ends (WIDTH/2 - CORNER_RADIUS, where the rounded corner
# starts), so shifting the lip toward the right wall doesn't run it into
# that corner fillet.
LID_LIP_CORNER_MARGIN = 5

# --- Lid plate (lid.py) ---

# The lid is a single plain plate, no captive notch or barrier-avoiding
# cutout. Removal is a flex-and-peel motion — push the lid toward the
# opening while lifting — not a rigid-body slide-then-lift: the barrier
# sits flush with the wall and its Z range fully overlaps the lid's, so a
# purely horizontal slide would jam against it almost immediately, and the
# 3 retaining lips together span the full opening-to-right-wall run, so a
# purely vertical lift is blocked everywhere too. Combining both lets the
# thin PLA plate's own elastic flex do the work: the leading (opening-side)
# edge has no lip above it at all, so it lifts freely first, and that lift
# propagates inward as a shallow bend while the barrier's and lips' existing
# ramped/chamfered profiles let the plate cam past them rather than needing
# to clear them by rigid-body translation. The front/back lips were moved
# toward the right wall (LID_LIP_CORNER_MARGIN) specifically to lengthen
# the unsupported span between them and that free leading edge — strain for
# a given local deflection drops roughly with the square of that span, so a
# longer span keeps the flex well inside PLA's (fairly brittle) elastic
# range instead of near its breaking point.

# Sliding-fit slop between the lid's edges and the walls/right-lip it slides
# against. Applied per side (e.g. the lid's Y width is reduced by 2x this).
LID_CLEARANCE = 0.3

# The lid's leading (opening-side) edge deliberately does NOT overhang past
# the outer wall face when closed/at rest: the barrier's inner face sits
# exactly flush with that wall (X = -WIDTH/2), so any resting overhang would
# mean the lid is permanently wedged into the barrier rather than just
# passing through it during a deliberate push-and-lift removal. Instead it
# stops LID_CLEARANCE short of that wall plane — the same minimal clearance
# used against the walls it actually slides against — rather than the
# grid's interior boundary further in, which would leave an unnecessarily
# large ~3mm gap even though nothing above LEFT_WALL_TOP occupies that span
# (it's the open channel, not wall material). No wall exists above the
# leading edge, so there's nothing to grip against for sliding-fit purposes
# there, and fingers can reach the plate directly through the open channel.
#
# Corner-rounding radius for the lid plate's sketch outline.
LID_CORNER_RADIUS = 1.5

# Finger-grip texture on the lid's top face: a row of raised ridges, each
# running along Y (crosswise to the X sliding direction) so a fingertip
# pushing/pulling along X catches on them, inset from the plate edges by
# LID_GRIP_PADDING on all sides so the textured area doesn't run into the
# rounded corners or the top edge break.
LID_GRIP_PADDING = 20

# Ridge height, printed as a plain sit-on-top bump — well within FDM
# resolution and no overhang, so it needs no ramp/chamfer treatment like the
# lips or barrier do.
LID_GRIP_RIDGE_HEIGHT = 0.6

# Each ridge's width along the sliding (X) direction.
LID_GRIP_RIDGE_WIDTH = 1.6

# Center-to-center spacing between ridges along X.
LID_GRIP_RIDGE_SPACING = 4.0

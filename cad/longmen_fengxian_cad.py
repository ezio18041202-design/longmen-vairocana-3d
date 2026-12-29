"""
Longmen Grottoes — Fengxian Temple & Vairocana Buddha (卢舍那大佛)
1:1 Scale Parametric Architectural CAD Model (OpenCASCADE / Build123d)

All dimensions are in millimeters (1:1 real-world archaeological scale).
Coordinate convention:
  +X : North (viewer's right, Buddha's left)
  -X : South (viewer's left, Buddha's right)
  +Y : East  (front facing Yi River & approaching visitors)
  -Y : West  (into the West Hill cliff face)
  +Z : Up    (Z = 0.0 mm is Fengxian Temple courtyard datum)

Authoritative archaeological datums:
  - Vairocana total height (pedestal bottom to ushnisha top): 17,140 mm (17.14 m)
  - Vairocana head height (chin to ushnisha top):              4,000 mm ( 4.00 m)
  - Vairocana ear length:                                      1,900 mm ( 1.90 m)
  - Fengxian Temple West Wall span (N-S):                     34,000 mm (34.00 m)
  - Fengxian Temple site depth (E-W):                         38,700 mm (38.70 m)
  - Flanking attendants heights:
      Bodhisattvas (Manjushri & Samantabhadra): 13,300 mm
      Disciples (Kasyapa & Ananda):             10,650 mm
      Heavenly Kings (N & S):                   10,500 mm
      Vajrapani Guardians (N & S):              10,300 mm
"""

import math
import os
from build123d import (
    Align,
    Axis,
    Box,
    BuildLine,
    BuildPart,
    BuildSketch,
    Circle,
    Compound,
    Cylinder,
    Ellipse,
    Locations,
    Mode,
    Plane,
    PolarLocations,
    Pos,
    RegularPolygon,
    Rot,
    Solid,
    export_step,
    export_stl,
    extrude,
    loft,
    make_face,
)

# =============================================================================
# 1. NAMED PARAMETRIC ARCHAEOLOGICAL DIMENSIONS (mm)
# =============================================================================
TOTAL_BUDDHA_HEIGHT_MM = 17140.0
HEAD_HEIGHT_MM = 4000.0
EAR_LENGTH_MM = 1900.0

# Pedestal & Octagonal Sumeru Lotus Throne (Z = 0 .. 4240 mm)
PEDESTAL_TOTAL_H = 4240.0
SUB_PLINTH_H = 550.0
SUB_PLINTH_R = 6250.0
LOWER_MOLDING_H = 900.0      # Z = 550 .. 1450
WAIST_DRUM_H = 1200.0        # Z = 1450 .. 2650
WAIST_DRUM_R = 4580.0
UPPER_CORNICE_H = 580.0      # Z = 2650 .. 3230
LOTUS_THRONE_H = 1010.0      # Z = 3230 .. 4240
LOTUS_TOP_R = 5280.0
LOTUS_PETAL_COUNT = 20

# Mandorla (Head Nimbus + Body Aureole) on West Cliff
PEDESTAL_CENTER_Y = 800.0
CLIFF_WEST_Y = -3200.0
MANDORLA_BASE_Y = -3120.0
HEAD_HALO_CENTER_Z = 15100.0
HEAD_HALO_R1 = 2400.0
HEAD_HALO_R2 = 3350.0
HEAD_HALO_R3 = 4350.0
BODY_HALO_CENTER_Z = 10800.0
BODY_HALO_RX = 6350.0
BODY_HALO_RZ = 8850.0

# Fengxian Temple Site Courtyard & Grand Staircase
NICHE_HALF_WIDTH_X = 17000.0   # Total N-S width = 34,000 mm
COURTYARD_FRONT_Y = 19800.0
COURTYARD_THICKNESS = 1400.0
STAIR_WIDTH = 10400.0
STAIR_STEP_COUNT = 24
STAIR_RUN_PER_STEP = 560.0
STAIR_RISE_PER_STEP = 280.0

# Nine-Bay Timber Pavilion ("九间房") Cliff Beam Sockets
CLIFF_HEIGHT_Z = 24600.0
CLIFF_SIDE_LENGTH_Y = 17500.0
BEAM_SOCKET_W = 580.0
BEAM_SOCKET_H = 760.0
BEAM_SOCKET_DEPTH = 950.0

# Attendant Pedestal Coordinates (x, y, z_h, radius_x, radius_y, rot_z_deg, label)
ATTENDANT_PLINTHS = [
    (+7500.0,  -450.0, 1380.0, 1650.0, 1550.0,  -8.0, "kasyapa_plinth"),
    (-7500.0,  -450.0, 1380.0, 1650.0, 1550.0,  +8.0, "ananda_plinth"),
    (+12500.0, +900.0, 1550.0, 1950.0, 1800.0, -18.0, "samantabhadra_plinth"),
    (-12500.0, +900.0, 1550.0, 1950.0, 1800.0, +18.0, "manjushri_plinth"),
    (+15100.0, +6800.0, 1450.0, 1900.0, 1850.0, -82.0, "north_king_plinth"),
    (+15100.0, +12600.0, 1350.0, 1850.0, 1750.0, -85.0, "north_vajrapani_plinth"),
    (-15100.0, +6800.0, 1450.0, 1900.0, 1850.0, +82.0, "south_king_plinth"),
    (-15100.0, +12600.0, 1350.0, 1850.0, 1750.0, +85.0, "south_vajrapani_plinth"),
]


# =============================================================================
# 2. OCTAGONAL SUMERU PEDESTAL & DOUBLE-TIER LOTUS THRONE
# =============================================================================
def build_sumeru_lotus_pedestal() -> Solid:
    """Builds the 1:1 octagonal Sumeru pedestal + 40-petal double-tier lotus throne."""
    with BuildPart() as bp:
        # 2a. Wide octagonal rock-cut sub-plinth (Z = 0 .. 550)
        with BuildSketch(Plane.XY.offset(0.0)):
            RegularPolygon(radius=SUB_PLINTH_R, side_count=8, rotation=22.5)
        with BuildSketch(Plane.XY.offset(SUB_PLINTH_H)):
            RegularPolygon(radius=SUB_PLINTH_R - 260.0, side_count=8, rotation=22.5)
        loft()

        # 2b. Lower Sumeru stepped moldings (Z = 550 .. 1450)
        tiers_lower = [
            (550.0, 5820.0),
            (850.0, 5580.0),
            (1150.0, 5200.0),
            (1450.0, 4880.0),
        ]
        for i in range(len(tiers_lower) - 1):
            z0, r0 = tiers_lower[i]
            z1, r1 = tiers_lower[i + 1]
            with BuildSketch(Plane.XY.offset(z0)):
                RegularPolygon(radius=r0, side_count=8, rotation=22.5)
            with BuildSketch(Plane.XY.offset(z1)):
                RegularPolygon(radius=r1, side_count=8, rotation=22.5)
            loft()

        # 2c. Recessed octagonal Sumeru waist drum (Z = 1450 .. 2650)
        with BuildSketch(Plane.XY.offset(1450.0)):
            RegularPolygon(radius=WAIST_DRUM_R, side_count=8, rotation=22.5)
        extrude(amount=WAIST_DRUM_H)

        # 8 corner pilasters & relief frame panels around Sumeru waist
        for k in range(8):
            ang_deg = 22.5 + k * 45.0
            ang = math.radians(ang_deg)
            px = (WAIST_DRUM_R - 80.0) * math.cos(ang)
            py = (WAIST_DRUM_R - 80.0) * math.sin(ang)
            with Locations(Pos(px, py, 1450.0 + WAIST_DRUM_H / 2.0) * Rot(0, 0, ang_deg)):
                Box(420.0, 420.0, WAIST_DRUM_H)

            # Mid-face carved relief tablet panel on each octagon face
            face_ang_deg = k * 45.0
            face_ang = math.radians(face_ang_deg)
            apothem = WAIST_DRUM_R * math.cos(math.radians(22.5))
            fx = (apothem + 45.0) * math.cos(face_ang)
            fy = (apothem + 45.0) * math.sin(face_ang)
            with Locations(Pos(fx, fy, 1450.0 + WAIST_DRUM_H / 2.0) * Rot(0, 0, face_ang_deg)):
                Box(220.0, 2100.0, 820.0)

        # 2d. Upper flaring Sumeru cornice (Z = 2650 .. 3230)
        tiers_upper = [
            (2650.0, 4720.0),
            (2920.0, 5120.0),
            (3230.0, 5360.0),
        ]
        for i in range(len(tiers_upper) - 1):
            z0, r0 = tiers_upper[i]
            z1, r1 = tiers_upper[i + 1]
            with BuildSketch(Plane.XY.offset(z0)):
                RegularPolygon(radius=r0, side_count=8, rotation=22.5)
            with BuildSketch(Plane.XY.offset(z1)):
                RegularPolygon(radius=r1, side_count=8, rotation=22.5)
            loft()

        # 2e. Lotus Throne circular-octagonal core drum (Z = 3230 .. 4240)
        with BuildSketch(Plane.XY.offset(3230.0)):
            Circle(radius=4850.0)
        with BuildSketch(Plane.XY.offset(3750.0)):
            Circle(radius=5260.0)
        with BuildSketch(Plane.XY.offset(PEDESTAL_TOTAL_H)):
            Circle(radius=LOTUS_TOP_R)
        loft()

        # 2f. Double-tier sculpted 3D Tang Lotus Petals (2 x 20 = 40 overlapping petals)
        # Upper tier petals (tall, plump, curved outward at belly and gently upturned at tip)
        for tier_idx, (z_base, z_mid, z_tip, r_base, r_mid, r_tip, w_base, w_mid, w_tip, phase_deg) in enumerate([
            # Lower overlapping row
            (3180.0, 3550.0, 3960.0, 4880.0, 5420.0, 5360.0, 620.0, 860.0, 260.0, 0.0),
            # Upper prominent crown row (staggered by half-pitch)
            (3420.0, 3860.0, 4265.0, 5020.0, 5600.0, 5460.0, 640.0, 920.0, 280.0, 360.0 / (2.0 * LOTUS_PETAL_COUNT)),
        ]):
            # Build one master petal along +X, then array around Z
            with BuildPart(mode=Mode.PRIVATE) as petal_bp:
                with BuildSketch(Plane.XY.offset(z_base)):
                    with Locations((r_base, 0.0)):
                        Ellipse(x_radius=320.0, y_radius=w_base)
                with BuildSketch(Plane.XY.offset(z_mid)):
                    with Locations((r_mid, 0.0)):
                        Ellipse(x_radius=420.0, y_radius=w_mid)
                with BuildSketch(Plane.XY.offset(z_tip)):
                    with Locations((r_tip, 0.0)):
                        Ellipse(x_radius=170.0, y_radius=w_tip)
                loft()
            petal_solid = petal_bp.part

            for i in range(LOTUS_PETAL_COUNT):
                deg = phase_deg + i * (360.0 / LOTUS_PETAL_COUNT)
                bp.part = bp.part.fuse(petal_solid.rotate(Axis.Z, deg))

    return bp.part.translate((0.0, PEDESTAL_CENTER_Y, 0.0))


# =============================================================================
# 3. MANDORLA (HEAD NIMBUS & BODY AUREOLE ARCHITECTURAL RELIEF RINGS)
# =============================================================================
def build_mandorla_relief() -> Solid:
    """Builds the 1:1 stepped concentric Head Nimbus + Body Aureole datum relief."""
    with BuildPart() as bp:
        # Body Aureole stepped elliptical relief backing (Z center = 10800, protruding in +Y)
        body_rings = [
            (BODY_HALO_RX, BODY_HALO_RZ, 340.0),
            (BODY_HALO_RX - 950.0, BODY_HALO_RZ - 1150.0, 520.0),
            (BODY_HALO_RX - 1900.0, BODY_HALO_RZ - 2300.0, 680.0),
        ]
        for rx, rz, depth in body_rings:
            with BuildSketch(Plane.XZ.offset(-MANDORLA_BASE_Y)):
                with Locations((0.0, BODY_HALO_CENTER_Z)):
                    Ellipse(x_radius=rx, y_radius=rz)
            extrude(amount=-depth)  # Plane.XZ normal is -Y, so -depth extrudes toward +Y!

        # Head Nimbus concentric circular relief discs (centered at Z = 15100)
        head_rings = [
            (HEAD_HALO_R3, 460.0),
            (HEAD_HALO_R2, 660.0),
            (HEAD_HALO_R1, 840.0),
        ]
        for r_ring, depth in head_rings:
            with BuildSketch(Plane.XZ.offset(-MANDORLA_BASE_Y)):
                with Locations((0.0, HEAD_HALO_CENTER_Z)):
                    Circle(radius=r_ring)
            extrude(amount=-depth)

        # Clip bottom of mandorla cleanly at pedestal top Z = 4240 mm
        with BuildPart(mode=Mode.PRIVATE) as clip_box:
            with Locations((0.0, MANDORLA_BASE_Y + 500.0, 2120.0)):
                Box(16000.0, 4000.0, 4240.0)
        bp.part = bp.part.cut(clip_box.part)

    return bp.part


# =============================================================================
# 4. COURTYARD TERRACE, ATTENDANT PLINTHS, BALUSTRADE & GRAND STAIRCASE
# =============================================================================
def build_courtyard_and_stairs() -> Solid:
    """Builds the 1:1 Fengxian Temple terrace slab, 8 attendant plinths, balustrade & stairs."""
    with BuildPart() as bp:
        # 4a. Main Fengxian courtyard terrace slab (top at Z = 0.0)
        cy_len = COURTYARD_FRONT_Y - (CLIFF_WEST_Y - 1200.0)
        cy_center_y = (COURTYARD_FRONT_Y + CLIFF_WEST_Y - 1200.0) / 2.0
        with Locations((0.0, cy_center_y, -COURTYARD_THICKNESS / 2.0)):
            Box(NICHE_HALF_WIDTH_X * 2.0 + 3600.0, cy_len, COURTYARD_THICKNESS)

        # 4b. Eastern front stone balustrade & carved corner newel posts
        # Leave central 10.4 m opening for the Grand Staircase
        bal_y = COURTYARD_FRONT_Y - 450.0
        side_span = (NICHE_HALF_WIDTH_X - STAIR_WIDTH / 2.0)
        for sign in (-1.0, +1.0):
            cx = sign * (STAIR_WIDTH / 2.0 + side_span / 2.0)
            # Base kerb
            with Locations((cx, bal_y, 160.0)):
                Box(side_span, 520.0, 320.0)
            # Stone panel parapet
            with Locations((cx, bal_y, 640.0)):
                Box(side_span, 300.0, 680.0)
            # Top rail coping
            with Locations((cx, bal_y, 1040.0)):
                Box(side_span + 160.0, 440.0, 160.0)
            # Newel pillars along balustrade
            for p_idx in range(4):
                px = sign * (STAIR_WIDTH / 2.0 + p_idx * (side_span / 3.0))
                with Locations((px, bal_y, 680.0)):
                    Box(480.0, 480.0, 1360.0)
                with Locations((px, bal_y, 1440.0)):
                    Box(560.0, 560.0, 180.0)

        # 4c. Grand Stone Staircase descending East (24 steps + middle landing)
        # Retaining cheek walls on North & South edges of stairs
        total_run = STAIR_STEP_COUNT * STAIR_RUN_PER_STEP + 2400.0
        total_drop = STAIR_STEP_COUNT * STAIR_RISE_PER_STEP
        landing_after = 12
        curr_y = COURTYARD_FRONT_Y
        curr_z = 0.0
        for s in range(STAIR_STEP_COUNT):
            if s == landing_after:
                # Intermediate viewing landing (2.4 m deep)
                with Locations((0.0, curr_y + 1200.0, curr_z - 900.0)):
                    Box(STAIR_WIDTH, 2400.0, 1800.0)
                curr_y += 2400.0
            step_z = curr_z - STAIR_RISE_PER_STEP
            with Locations((0.0, curr_y + STAIR_RUN_PER_STEP / 2.0, step_z - 600.0)):
                Box(STAIR_WIDTH, STAIR_RUN_PER_STEP + 40.0, 1200.0)
            curr_y += STAIR_RUN_PER_STEP
            curr_z = step_z

        # Stepped stone cheek walls flanking the staircase
        for sign in (-1.0, +1.0):
            wx = sign * (STAIR_WIDTH / 2.0 + 420.0)
            # Upper flight cheek wall
            with Locations((wx, COURTYARD_FRONT_Y + 3400.0, -1400.0)):
                Box(840.0, 7200.0, 4200.0)
            # Lower flight cheek wall
            with Locations((wx, COURTYARD_FRONT_Y + 11400.0, -4500.0)):
                Box(840.0, 9200.0, 4800.0)

        # Lower approach plaza at bottom of stairs
        with Locations((0.0, curr_y + 3200.0, curr_z - 700.0)):
            Box(18000.0, 6400.0, 1400.0)

        # 4d. Eight sculpted architectural stone plinths for the flanking statues
        for (ax, ay, ah, rx, ry, rot_deg, _label) in ATTENDANT_PLINTHS:
            with BuildPart(mode=Mode.PRIVATE) as pl_bp:
                # Lower rock footing
                with BuildSketch(Plane.XY.offset(0.0)):
                    Ellipse(x_radius=rx * 1.08, y_radius=ry * 1.08)
                with BuildSketch(Plane.XY.offset(ah * 0.42)):
                    Ellipse(x_radius=rx * 0.96, y_radius=ry * 0.96)
                loft()
                # Waisted shaft
                with BuildSketch(Plane.XY.offset(ah * 0.42)):
                    Ellipse(x_radius=rx * 0.84, y_radius=ry * 0.84)
                extrude(amount=ah * 0.30)
                # Flaring lotus cap
                with BuildSketch(Plane.XY.offset(ah * 0.72)):
                    Ellipse(x_radius=rx * 0.86, y_radius=ry * 0.86)
                with BuildSketch(Plane.XY.offset(ah)):
                    Ellipse(x_radius=rx * 1.02, y_radius=ry * 1.02)
                loft()
            pl_placed = pl_bp.part.rotate(Axis.Z, rot_deg).translate((ax, ay, 0.0))
            bp.part = bp.part.fuse(pl_placed)

    return bp.part


# =============================================================================
# 5. CLIFF ARCHITECTURAL DATUM WITH "九间房" TANG TIMBER PAVILION BEAM SOCKETS
# =============================================================================
def build_cliff_beam_sockets_datum() -> Solid:
    """Builds the horseshoe cliff architectural backplate with carved Nine-Bay beam sockets."""
    with BuildPart() as bp:
        # West cliff structural slab (behind Y = -3200, deep enough to house pedestal back cleanly)
        wall_t = 4800.0
        with Locations((0.0, CLIFF_WEST_Y - wall_t / 2.0, CLIFF_HEIGHT_Z / 2.0)):
            Box(NICHE_HALF_WIDTH_X * 2.0 + 9600.0, wall_t, CLIFF_HEIGHT_Z)

        # North & South flanking cliff wings (Y = -3200 .. +14800)
        wing_len = CLIFF_SIDE_LENGTH_Y + 600.0
        wing_cy = CLIFF_WEST_Y + wing_len / 2.0
        for sign in (-1.0, +1.0):
            with Locations((sign * (NICHE_HALF_WIDTH_X + wall_t / 2.0), wing_cy, CLIFF_HEIGHT_Z / 2.0)):
                Box(wall_t, wing_len, CLIFF_HEIGHT_Z)

        # Subtract "九间房" (Nine-Bay Tang Timber Shelter) square beam sockets on West Wall
        # High ridge sockets (Z = 21200 mm) and upper purlin row (Z = 18600 mm)
        for z_row, x_positions in [
            (21200.0, [-14400, -10800, -7200, -3600, 0, 3600, 7200, 10800, 14400]),
            (18400.0, [-15000, -11200, -7400, 7400, 11200, 15000]),
        ]:
            for bx in x_positions:
                with Locations((float(bx), CLIFF_WEST_Y - BEAM_SOCKET_DEPTH / 2.0 + 60.0, z_row)):
                    Box(BEAM_SOCKET_W, BEAM_SOCKET_DEPTH, BEAM_SOCKET_H, mode=Mode.SUBTRACT)

        # Subtract side-wall timber bracket sockets on North & South Walls
        for sign in (-1.0, +1.0):
            sx = sign * (NICHE_HALF_WIDTH_X + BEAM_SOCKET_DEPTH / 2.0 - 60.0)
            for z_row in (19200.0, 15600.0):
                for by in (1500.0, 5200.0, 9000.0, 12800.0):
                    with Locations((sx, by, z_row)):
                        Box(BEAM_SOCKET_DEPTH, BEAM_SOCKET_W, BEAM_SOCKET_H, mode=Mode.SUBTRACT)

    return bp.part


# =============================================================================
# 6. BUILD MASTER ASSEMBLY & EXPORT STEP + PER-SUBASSEMBLY STLS
# =============================================================================
EXPORT_DIR = r"C:\Users\Ezio\.gemini\antigravity\scratch\longmen-vairocana-3d\cad\exports"
os.makedirs(EXPORT_DIR, exist_ok=True)

pedestal = build_sumeru_lotus_pedestal()
pedestal.label = "sumeru_lotus_pedestal"

mandorla = build_mandorla_relief()
mandorla.label = "mandorla_relief_datum"

courtyard = build_courtyard_and_stairs()
courtyard.label = "fengxian_courtyard_stairs"

cliff_datum = build_cliff_beam_sockets_datum()
cliff_datum.label = "nine_bay_cliff_datum"

# Export individual clean watertight STLs for Blender 1:1 scene assembly
export_stl(pedestal, os.path.join(EXPORT_DIR, "cad_pedestal_lotus.stl"), tolerance=18.0, angular_tolerance=0.22)
export_stl(mandorla, os.path.join(EXPORT_DIR, "cad_mandorla_datum.stl"), tolerance=22.0, angular_tolerance=0.25)
export_stl(courtyard, os.path.join(EXPORT_DIR, "cad_courtyard_stairs.stl"), tolerance=25.0, angular_tolerance=0.28)
export_stl(cliff_datum, os.path.join(EXPORT_DIR, "cad_cliff_ninebay_datum.stl"), tolerance=25.0, angular_tolerance=0.28)

# Combine into named Compound for master STEP export & verification
result = Compound(
    label="Longmen_Fengxian_Temple_1to1_CAD",
    children=[pedestal, mandorla, courtyard, cliff_datum],
)

export_step(result, os.path.join(EXPORT_DIR, "longmen_fengxian_architecture_1to1.step"))

# Print exact CAD metrology verification
for child in [pedestal, mandorla, courtyard, cliff_datum]:
    bb = child.bounding_box()
    print(
        f"[CAD] {child.label}: "
        f"X=[{bb.min.X/1000:.2f}, {bb.max.X/1000:.2f}]m "
        f"Y=[{bb.min.Y/1000:.2f}, {bb.max.Y/1000:.2f}]m "
        f"Z=[{bb.min.Z/1000:.2f}, {bb.max.Z/1000:.2f}]m "
        f"Vol={child.volume/1e9:.2f} m^3"
    )

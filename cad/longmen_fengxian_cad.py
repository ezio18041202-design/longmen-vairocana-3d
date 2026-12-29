"""
Longmen Grottoes — Fengxian Temple & Vairocana Buddha (卢舍那大佛)
Master Edition 1:1 Scale Parametric Architectural CAD Model (OpenCASCADE / Build123d)

True 1:1 millimeter-precision OpenCASCADE B-Rep engineering for all architectural
elements of Fengxian Temple (672-675 CE):
  1. Multi-tiered Octagonal Sumeru Pedestal & 48-Petal Double-Rimmed Lotus Throne
     (Z = 0 .. 4240 mm):
       - Stepped octagonal cliff footing + inverted-lotus base molding (覆莲叠涩)
       - Octagonal waisted drum with recessed arched shrine niches, corner pilasters,
         and relief molding rails (八角束腰须弥座)
       - Flaring multi-stepped upper cornice & beaded lotus stamen ring (莲蕊联珠)
       - Double-staggered 48 sculpted lofted Tang lotus petals with raised central ridge!
  2. Stepped Concentric Mandorla Architectural Backing Datum (Z = 4240 .. 19850 mm)
  3. Fengxian Temple Courtyard, Grand 24-Step East Staircase, Tang Lotus-Bud Finial
     Balustrade (莲瓣望柱栏板), Stone Incense Altar (石供案), and Historically Documented
     Tang Imperial Inscription Stele (《大卢舍那像龛记》唐代石碑) on North Terrace!
  4. Horseshoe Cliff Structural Backing with OpenCASCADE-subtracted "Nine-Bay" Tang
     Timber Pavilion Beam Sockets (九间房梁孔) AND projecting Stone Single-Bracket
     Corbels (石质单头拱) on the North & South cliff walls!
"""

import math
import os
from build123d import (
    Axis,
    Box,
    BuildPart,
    BuildSketch,
    Circle,
    Compound,
    Cylinder,
    Ellipse,
    Locations,
    Mode,
    Plane,
    Pos,
    RegularPolygon,
    Rot,
    Solid,
    export_step,
    export_stl,
    extrude,
    loft,
)

# =============================================================================
# 1. PARAMETRIC ARCHAEOLOGICAL DIMENSIONS (mm, 1:1 metric scale)
# =============================================================================
TOTAL_BUDDHA_HEIGHT_MM = 17140.0
HEAD_HEIGHT_MM = 4000.0
EAR_LENGTH_MM = 1900.0

PEDESTAL_CENTER_Y = 800.0
PEDESTAL_TOTAL_H = 4240.0
SUB_PLINTH_H = 520.0
SUB_PLINTH_R = 6350.0
WAIST_DRUM_H = 1180.0
WAIST_DRUM_R = 4600.0
LOTUS_TOP_R = 5320.0
LOTUS_PETAL_COUNT = 24  # 2 staggered rows x 24 = 48 petals!

CLIFF_WEST_Y = -3200.0
MANDORLA_BASE_Y = -3120.0
HEAD_HALO_CENTER_Z = 15100.0
HEAD_HALO_R1 = 2420.0
HEAD_HALO_R2 = 3380.0
HEAD_HALO_R3 = 4420.0
BODY_HALO_CENTER_Z = 10850.0
BODY_HALO_RX = 6400.0
BODY_HALO_RZ = 8950.0

NICHE_HALF_WIDTH_X = 17000.0
COURTYARD_FRONT_Y = 19800.0
COURTYARD_THICKNESS = 1500.0
STAIR_WIDTH = 10400.0
STAIR_STEP_COUNT = 24
STAIR_RUN_PER_STEP = 560.0
STAIR_RISE_PER_STEP = 280.0

CLIFF_HEIGHT_Z = 24600.0
CLIFF_SIDE_LENGTH_Y = 18100.0
BEAM_SOCKET_W = 600.0
BEAM_SOCKET_H = 780.0
BEAM_SOCKET_DEPTH = 1050.0

ATTENDANT_PLINTHS = [
    (+7500.0,  -450.0, 1380.0, 1680.0, 1580.0,  +10.0, "kasyapa_plinth"),
    (-7500.0,  -450.0, 1380.0, 1680.0, 1580.0,  -10.0, "ananda_plinth"),
    (+12500.0, +900.0, 1550.0, 2020.0, 1860.0,  +22.0, "samantabhadra_plinth"),
    (-12500.0, +900.0, 1550.0, 2020.0, 1860.0,  -22.0, "manjushri_plinth"),
    (+15100.0, +6800.0, 1450.0, 1980.0, 1880.0, +82.0, "north_king_plinth"),
    (+15100.0, +12600.0, 1350.0, 1920.0, 1800.0, +85.0, "north_vajrapani_plinth"),
    (-15100.0, +6800.0, 1450.0, 1980.0, 1880.0, -82.0, "south_king_plinth"),
    (-15100.0, +12600.0, 1350.0, 1920.0, 1800.0, -85.0, "south_vajrapani_plinth"),
]


# =============================================================================
# 2. MASTER OCTAGONAL SUMERU PEDESTAL & 48-PETAL DOUBLE-RIMMED LOTUS THRONE
# =============================================================================
def build_sumeru_lotus_pedestal() -> Solid:
    with BuildPart() as bp:
        # 2a. Wide stepped rock-cut octagonal footing (Z = 0 .. 520 mm)
        with BuildSketch(Plane.XY.offset(0.0)):
            RegularPolygon(radius=SUB_PLINTH_R, side_count=8, rotation=22.5)
        with BuildSketch(Plane.XY.offset(260.0)):
            RegularPolygon(radius=SUB_PLINTH_R - 140.0, side_count=8, rotation=22.5)
        loft()
        with BuildSketch(Plane.XY.offset(260.0)):
            RegularPolygon(radius=SUB_PLINTH_R - 300.0, side_count=8, rotation=22.5)
        with BuildSketch(Plane.XY.offset(SUB_PLINTH_H)):
            RegularPolygon(radius=SUB_PLINTH_R - 440.0, side_count=8, rotation=22.5)
        loft()

        # 2b. Multi-molded Lower Sumeru & Inverted-Lotus Base (覆莲叠涩, Z = 520 .. 1460 mm)
        lower_profile = [
            (520.0,  5860.0),
            (740.0,  5740.0),
            (960.0,  5480.0),
            (1160.0, 5240.0),
            (1320.0, 4960.0),
            (1460.0, 4820.0),
        ]
        for i in range(len(lower_profile) - 1):
            z0, r0 = lower_profile[i]
            z1, r1 = lower_profile[i + 1]
            with BuildSketch(Plane.XY.offset(z0)):
                RegularPolygon(radius=r0, side_count=8, rotation=22.5)
            with BuildSketch(Plane.XY.offset(z1)):
                RegularPolygon(radius=r1, side_count=8, rotation=22.5)
            loft()

        # 2c. Waisted Octagonal Sumeru Drum (Z = 1460 .. 2640 mm) with corner columns,
        # capitals, molding rails & twin relief shrine panel frames on each face!
        with BuildSketch(Plane.XY.offset(1460.0)):
            RegularPolygon(radius=WAIST_DRUM_R, side_count=8, rotation=22.5)
        extrude(amount=WAIST_DRUM_H)

        apothem = WAIST_DRUM_R * math.cos(math.radians(22.5))
        for k in range(8):
            # Corner octagonal engaged pilaster + base + capital
            ang_deg = 22.5 + k * 45.0
            ang = math.radians(ang_deg)
            px = (WAIST_DRUM_R - 40.0) * math.cos(ang)
            py = (WAIST_DRUM_R - 40.0) * math.sin(ang)
            with Locations(Pos(px, py, 1460.0 + WAIST_DRUM_H / 2.0) * Rot(0, 0, ang_deg)):
                Box(440.0, 440.0, WAIST_DRUM_H)
            # Pilaster base & capital block
            for cap_z in (1540.0, 2560.0):
                with Locations(Pos(px, py, cap_z) * Rot(0, 0, ang_deg)):
                    Box(560.0, 560.0, 160.0)

            # Face center relief panel frame + recessed central niche divider pilaster!
            f_deg = k * 45.0
            f_ang = math.radians(f_deg)
            fx = (apothem + 70.0) * math.cos(f_ang)
            fy = (apothem + 70.0) * math.sin(f_ang)
            # Upper & lower horizontal relief rails
            for rz in (1590.0, 2510.0):
                with Locations(Pos(fx, fy, rz) * Rot(0, 0, f_deg)):
                    Box(240.0, 2860.0, 140.0)
            # Twin framed relief medallions on each face (left & right of center muntin)
            with Locations(Pos(fx, fy, 2050.0) * Rot(0, 0, f_deg)):
                Box(260.0, 240.0, 960.0)  # Center vertical divider
            for side_off in (-780.0, +780.0):
                tx = fx - side_off * math.sin(f_ang)
                ty = fy + side_off * math.cos(f_ang)
                with Locations(Pos(tx, ty, 2050.0) * Rot(0, 0, f_deg)):
                    Box(170.0, 980.0, 680.0)

        # 2d. Upper Flaring Sumeru Cornice (上枭叠涩, Z = 2640 .. 3240 mm)
        upper_profile = [
            (2640.0, 4760.0),
            (2820.0, 5020.0),
            (3040.0, 5260.0),
            (3240.0, 5420.0),
        ]
        for i in range(len(upper_profile) - 1):
            z0, r0 = upper_profile[i]
            z1, r1 = upper_profile[i + 1]
            with BuildSketch(Plane.XY.offset(z0)):
                RegularPolygon(radius=r0, side_count=8, rotation=22.5)
            with BuildSketch(Plane.XY.offset(z1)):
                RegularPolygon(radius=r1, side_count=8, rotation=22.5)
            loft()

        # 2e. Circular Lotus Throne Core + Stepped Seed-Pod Platform (Z = 3240 .. 4240 mm)
        with BuildSketch(Plane.XY.offset(3240.0)):
            Circle(radius=4920.0)
        with BuildSketch(Plane.XY.offset(3760.0)):
            Circle(radius=5300.0)
        with BuildSketch(Plane.XY.offset(4120.0)):
            Circle(radius=5340.0)
        with BuildSketch(Plane.XY.offset(PEDESTAL_TOTAL_H)):
            Circle(radius=LOTUS_TOP_R)
        loft()

        # 2f. Double-Tiered 48 Sculpted Tang Lotus Petals (24 lower + 24 upper staggered)
        # Each petal has an outer plump body PLUS a carved raised inner petal ridge (双层重瓣仰莲)!
        for tier_idx, (z0, z1, z2, z3, r0, r1, r2, r3, w0, w1, w2, w3, ph_deg) in enumerate([
            # Lower overlapping petal row
            (3160.0, 3440.0, 3760.0, 4020.0, 4920.0, 5420.0, 5540.0, 5420.0, 520.0, 740.0, 620.0, 180.0, 0.0),
            # Upper prominent crown petal row (curled upturned tips framing seated legs!)
            (3380.0, 3720.0, 4060.0, 4285.0, 5060.0, 5580.0, 5680.0, 5500.0, 540.0, 780.0, 640.0, 190.0, 360.0 / (2.0 * LOTUS_PETAL_COUNT)),
        ]):
            # Build single master double-ridged petal along +X
            with BuildPart(mode=Mode.PRIVATE) as p_bp:
                with BuildSketch(Plane.XY.offset(z0)):
                    with Locations((r0, 0.0)):
                        Ellipse(x_radius=260.0, y_radius=w0)
                with BuildSketch(Plane.XY.offset(z1)):
                    with Locations((r1, 0.0)):
                        Ellipse(x_radius=370.0, y_radius=w1)
                with BuildSketch(Plane.XY.offset(z2)):
                    with Locations((r2, 0.0)):
                        Ellipse(x_radius=310.0, y_radius=w2)
                with BuildSketch(Plane.XY.offset(z3)):
                    with Locations((r3, 0.0)):
                        Ellipse(x_radius=130.0, y_radius=w3)
                loft()
                # Raised inner carved lotus petal boss (重瓣内莲瓣凸雕)
                with BuildSketch(Plane.XY.offset(z0 + 120.0)):
                    with Locations((r0 + 180.0, 0.0)):
                        Ellipse(x_radius=160.0, y_radius=w0 * 0.56)
                with BuildSketch(Plane.XY.offset(z1 + 80.0)):
                    with Locations((r1 + 210.0, 0.0)):
                        Ellipse(x_radius=220.0, y_radius=w1 * 0.56)
                with BuildSketch(Plane.XY.offset(z2 + 100.0)):
                    with Locations((r2 + 130.0, 0.0)):
                        Ellipse(x_radius=110.0, y_radius=w2 * 0.34)
                loft()
            petal_solid = p_bp.part
            for i in range(LOTUS_PETAL_COUNT):
                deg = ph_deg + i * (360.0 / LOTUS_PETAL_COUNT)
                bp.part = bp.part.fuse(petal_solid.rotate(Axis.Z, deg))

        # 2g. Subtle Inverted-Lotus Petals around Lower Base Molding (覆莲瓣, 16 wide petals)
        with BuildPart(mode=Mode.PRIVATE) as inv_bp:
            with BuildSketch(Plane.XY.offset(540.0)):
                with Locations((5840.0, 0.0)):
                    Ellipse(x_radius=170.0, y_radius=460.0)
            with BuildSketch(Plane.XY.offset(860.0)):
                with Locations((5580.0, 0.0)):
                    Ellipse(x_radius=280.0, y_radius=780.0)
            with BuildSketch(Plane.XY.offset(1220.0)):
                with Locations((5120.0, 0.0)):
                    Ellipse(x_radius=190.0, y_radius=620.0)
            loft()
        inv_petal = inv_bp.part
        for i in range(16):
            bp.part = bp.part.fuse(inv_petal.rotate(Axis.Z, i * 22.5))

    return bp.part.translate((0.0, PEDESTAL_CENTER_Y, 0.0))


# =============================================================================
# 3. MANDORLA STEPPED ARCHITECTURAL RELIEF DATUM
# =============================================================================
def build_mandorla_relief() -> Solid:
    with BuildPart() as bp:
        for rx, rz, depth in [
            (BODY_HALO_RX, BODY_HALO_RZ, 320.0),
            (BODY_HALO_RX - 920.0, BODY_HALO_RZ - 1100.0, 500.0),
            (BODY_HALO_RX - 1860.0, BODY_HALO_RZ - 2240.0, 680.0),
        ]:
            with BuildSketch(Plane.XZ.offset(-MANDORLA_BASE_Y)):
                with Locations((0.0, BODY_HALO_CENTER_Z)):
                    Ellipse(x_radius=rx, y_radius=rz)
            extrude(amount=-depth)

        for r_ring, depth in [
            (HEAD_HALO_R3, 460.0),
            (HEAD_HALO_R2, 660.0),
            (HEAD_HALO_R1, 860.0),
        ]:
            with BuildSketch(Plane.XZ.offset(-MANDORLA_BASE_Y)):
                with Locations((0.0, HEAD_HALO_CENTER_Z)):
                    Circle(radius=r_ring)
            extrude(amount=-depth)

        with BuildPart(mode=Mode.PRIVATE) as clip_box:
            with Locations((0.0, MANDORLA_BASE_Y + 600.0, 2120.0)):
                Box(16000.0, 4200.0, 4240.0)
        bp.part = bp.part.cut(clip_box.part)
    return bp.part


# =============================================================================
# 4. COURTYARD, GRAND STAIRCASE, LOTUS BALUSTRADE, INCENSE ALTAR & TANG STELE
# =============================================================================
def build_courtyard_and_monuments() -> Solid:
    with BuildPart() as bp:
        # 4a. Courtyard Terrace Slab (top Z = 0.0)
        cy_len = COURTYARD_FRONT_Y - (CLIFF_WEST_Y - 1200.0)
        cy_center_y = (COURTYARD_FRONT_Y + CLIFF_WEST_Y - 1200.0) / 2.0
        with Locations((0.0, cy_center_y, -COURTYARD_THICKNESS / 2.0)):
            Box(NICHE_HALF_WIDTH_X * 2.0 + 3600.0, cy_len, COURTYARD_THICKNESS)

        # 4b. Carved Tang Balustrade with Sculpted Lotus-Bud Newel Finials (莲瓣望柱)
        bal_y = COURTYARD_FRONT_Y - 450.0
        side_span = NICHE_HALF_WIDTH_X - STAIR_WIDTH / 2.0
        for sign in (-1.0, +1.0):
            cx = sign * (STAIR_WIDTH / 2.0 + side_span / 2.0)
            with Locations((cx, bal_y, 170.0)):
                Box(side_span, 560.0, 340.0)
            with Locations((cx, bal_y, 650.0)):
                Box(side_span, 280.0, 660.0)
            with Locations((cx, bal_y, 1050.0)):
                Box(side_span + 160.0, 460.0, 160.0)
            # 5 carved pillars per wing topped with stepped lotus-bud finials!
            for p_idx in range(5):
                px = sign * (STAIR_WIDTH / 2.0 + p_idx * (side_span / 4.0))
                with Locations((px, bal_y, 680.0)):
                    Box(480.0, 480.0, 1360.0)
                with Locations((px, bal_y, 1430.0)):
                    Box(580.0, 580.0, 140.0)
                with BuildSketch(Plane.XY.offset(1500.0)):
                    with Locations((px, bal_y)):
                        Circle(radius=210.0)
                with BuildSketch(Plane.XY.offset(1660.0)):
                    with Locations((px, bal_y)):
                        Circle(radius=240.0)
                with BuildSketch(Plane.XY.offset(1840.0)):
                    with Locations((px, bal_y)):
                        Circle(radius=50.0)
                loft()

        # 4c. Grand 24-Step East Staircase + Intermediate Landing + Cheek Walls
        landing_after = 12
        curr_y = COURTYARD_FRONT_Y
        curr_z = 0.0
        for s in range(STAIR_STEP_COUNT):
            if s == landing_after:
                with Locations((0.0, curr_y + 1200.0, curr_z - 900.0)):
                    Box(STAIR_WIDTH, 2400.0, 1800.0)
                curr_y += 2400.0
            step_z = curr_z - STAIR_RISE_PER_STEP
            with Locations((0.0, curr_y + STAIR_RUN_PER_STEP / 2.0, step_z - 600.0)):
                Box(STAIR_WIDTH, STAIR_RUN_PER_STEP + 40.0, 1200.0)
            curr_y += STAIR_RUN_PER_STEP
            curr_z = step_z

        for sign in (-1.0, +1.0):
            wx = sign * (STAIR_WIDTH / 2.0 + 440.0)
            with Locations((wx, COURTYARD_FRONT_Y + 3400.0, -1400.0)):
                Box(880.0, 7200.0, 4200.0)
            with Locations((wx, COURTYARD_FRONT_Y + 11400.0, -4500.0)):
                Box(880.0, 9200.0, 4800.0)

        with Locations((0.0, curr_y + 3400.0, curr_z - 750.0)):
            Box(18600.0, 6800.0, 1500.0)

        # 4d. Carved Tang Stone Incense Altar (石供案) centered on courtyard axis (Y = +11200 mm)
        alt_y = 11200.0
        with Locations((0.0, alt_y, 140.0)):
            Box(3400.0, 1450.0, 280.0)
        with Locations((0.0, alt_y, 580.0)):
            Box(2850.0, 1050.0, 600.0)
        with Locations((0.0, alt_y, 980.0)):
            Box(3550.0, 1550.0, 200.0)
        # Carved circular Tang Tripod Incense Burner (石香炉) atop altar!
        with BuildSketch(Plane.XY.offset(1080.0)):
            with Locations((0.0, alt_y)):
                Circle(radius=380.0)
        with BuildSketch(Plane.XY.offset(1450.0)):
            with Locations((0.0, alt_y)):
                Circle(radius=520.0)
        with BuildSketch(Plane.XY.offset(1660.0)):
            with Locations((0.0, alt_y)):
                Circle(radius=460.0)
        loft()

        # 4e. Historical Tang Imperial Stele (《大卢舍那像龛记》石碑, North Side X = +9200, Y = +9200)
        sx, sy = 9200.0, 9200.0
        # Stepped tortoise-pedestal base (碑趺)
        with Locations((sx, sy, 320.0)):
            Box(1900.0, 1150.0, 640.0)
        with Locations((sx, sy, 740.0)):
            Box(1520.0, 880.0, 220.0)
        # Tall inscribed stele tablet shaft (碑身)
        with Locations((sx, sy, 2350.0)):
            Box(1280.0, 380.0, 3000.0)
        # Arched dragon-cap crown (螭首碑额)
        with BuildSketch(Plane.XY.offset(3850.0)):
            with Locations((sx, sy)):
                Ellipse(x_radius=680.0, y_radius=240.0)
        with BuildSketch(Plane.XY.offset(4480.0)):
            with Locations((sx, sy)):
                Ellipse(x_radius=420.0, y_radius=190.0)
        with BuildSketch(Plane.XY.offset(4760.0)):
            with Locations((sx, sy)):
                Ellipse(x_radius=140.0, y_radius=110.0)
        loft()

        # 4f. Eight Sculpted Multi-Tiered Lotus Plinths for the Eight Flanking Attendants
        for (ax, ay, ah, rx, ry, rot_deg, _label) in ATTENDANT_PLINTHS:
            with BuildPart(mode=Mode.PRIVATE) as pl_bp:
                with BuildSketch(Plane.XY.offset(0.0)):
                    Ellipse(x_radius=rx * 1.10, y_radius=ry * 1.10)
                with BuildSketch(Plane.XY.offset(ah * 0.36)):
                    Ellipse(x_radius=rx * 0.96, y_radius=ry * 0.96)
                loft()
                with BuildSketch(Plane.XY.offset(ah * 0.36)):
                    Ellipse(x_radius=rx * 0.82, y_radius=ry * 0.82)
                extrude(amount=ah * 0.30)
                with BuildSketch(Plane.XY.offset(ah * 0.66)):
                    Ellipse(x_radius=rx * 0.86, y_radius=ry * 0.86)
                with BuildSketch(Plane.XY.offset(ah * 0.88)):
                    Ellipse(x_radius=rx * 1.04, y_radius=ry * 1.04)
                with BuildSketch(Plane.XY.offset(ah)):
                    Ellipse(x_radius=rx * 1.00, y_radius=ry * 1.00)
                loft()
            bp.part = bp.part.fuse(pl_bp.part.rotate(Axis.Z, rot_deg).translate((ax, ay, 0.0)))

    return bp.part


# =============================================================================
# 5. CLIFF STRUCTURAL DATUM WITH "九间房" BEAM SOCKETS & STONE CORBEL BRACKETS
# =============================================================================
def build_cliff_beam_sockets_datum() -> Solid:
    with BuildPart() as bp:
        wall_t = 4800.0
        with Locations((0.0, CLIFF_WEST_Y - wall_t / 2.0, CLIFF_HEIGHT_Z / 2.0)):
            Box(NICHE_HALF_WIDTH_X * 2.0 + 9600.0, wall_t, CLIFF_HEIGHT_Z)

        wing_cy = CLIFF_WEST_Y + CLIFF_SIDE_LENGTH_Y / 2.0
        for sign in (-1.0, +1.0):
            with Locations((sign * (NICHE_HALF_WIDTH_X + wall_t / 2.0), wing_cy, CLIFF_HEIGHT_Z / 2.0)):
                Box(wall_t, CLIFF_SIDE_LENGTH_Y, CLIFF_HEIGHT_Z)

        # Nine-Bay Timber Shelter square beam sockets on West Wall (Z = 21200 & 18400 mm)
        for z_row, x_positions in [
            (21200.0, [-14400, -10800, -7200, -3600, 0, 3600, 7200, 10800, 14400]),
            (18400.0, [-15000, -11200, -7400, 7400, 11200, 15000]),
        ]:
            for bx in x_positions:
                with Locations((float(bx), CLIFF_WEST_Y - BEAM_SOCKET_DEPTH / 2.0 + 80.0, z_row)):
                    Box(BEAM_SOCKET_W, BEAM_SOCKET_DEPTH, BEAM_SOCKET_H, mode=Mode.SUBTRACT)

        # Side-wall timber beam sockets + historically documented Stone Single-Bracket Corbels (石质单头拱)!
        for sign in (-1.0, +1.0):
            sx_cut = sign * (NICHE_HALF_WIDTH_X + BEAM_SOCKET_DEPTH / 2.0 - 80.0)
            sx_corbel = sign * (NICHE_HALF_WIDTH_X - 240.0)
            for z_row in (19200.0, 15600.0):
                for by in (1500.0, 5200.0, 9000.0, 12800.0):
                    with Locations((sx_cut, by, z_row)):
                        Box(BEAM_SOCKET_DEPTH, BEAM_SOCKET_W, BEAM_SOCKET_H, mode=Mode.SUBTRACT)
                    # Projecting carved stone single-head bracket corbel right underneath each socket!
                    with Locations((sx_corbel, by, z_row - 560.0)):
                        Box(520.0, 520.0, 340.0)
                    with Locations((sx_corbel + sign * 110.0, by, z_row - 830.0)):
                        Box(300.0, 440.0, 220.0)

    return bp.part


EXPORT_DIR = r"C:\Users\Ezio\.gemini\antigravity\scratch\longmen-vairocana-3d\cad\exports"
os.makedirs(EXPORT_DIR, exist_ok=True)

pedestal = build_sumeru_lotus_pedestal()
pedestal.label = "sumeru_lotus_pedestal_48petals"

mandorla = build_mandorla_relief()
mandorla.label = "mandorla_relief_datum"

courtyard = build_courtyard_and_monuments()
courtyard.label = "fengxian_courtyard_stairs_stele_altar"

cliff_datum = build_cliff_beam_sockets_datum()
cliff_datum.label = "nine_bay_cliff_brackets_datum"

export_stl(pedestal, os.path.join(EXPORT_DIR, "cad_pedestal_lotus.stl"), tolerance=14.0, angular_tolerance=0.18)
export_stl(mandorla, os.path.join(EXPORT_DIR, "cad_mandorla_datum.stl"), tolerance=18.0, angular_tolerance=0.22)
export_stl(courtyard, os.path.join(EXPORT_DIR, "cad_courtyard_stairs.stl"), tolerance=20.0, angular_tolerance=0.24)
export_stl(cliff_datum, os.path.join(EXPORT_DIR, "cad_cliff_ninebay_datum.stl"), tolerance=22.0, angular_tolerance=0.25)

result = Compound(
    label="Longmen_Fengxian_Temple_Master_1to1_CAD",
    children=[pedestal, mandorla, courtyard, cliff_datum],
)
export_step(result, os.path.join(EXPORT_DIR, "longmen_fengxian_architecture_1to1.step"))

for child in [pedestal, mandorla, courtyard, cliff_datum]:
    bb = child.bounding_box()
    print(f"[MASTER CAD] {child.label}: X=[{bb.min.X/1000:.2f},{bb.max.X/1000:.2f}]m Y=[{bb.min.Y/1000:.2f},{bb.max.Y/1000:.2f}]m Z=[{bb.min.Z/1000:.2f},{bb.max.Z/1000:.2f}]m")

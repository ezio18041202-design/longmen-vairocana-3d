"""
Generates a 1:1 scale 2D architectural CAD blueprint (.DXF + high-res blueprint .PNG)
for Longmen Grottoes — Fengxian Temple & Vairocana Buddha (奉先寺卢舍那大佛测绘蓝图).
"""

import math
import os
import ezdxf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches

EXPORT_DIR = r"C:\Users\Ezio\.gemini\antigravity\scratch\longmen-vairocana-3d\cad\exports"
os.makedirs(EXPORT_DIR, exist_ok=True)


def generate_dxf(path: str):
    doc = ezdxf.new("R2010")
    doc.units = ezdxf.units.MM
    msp = doc.modelspace()

    # Layers
    doc.layers.add("CLIFF_WALL", color=7)
    doc.layers.add("PEDESTAL_LOTUS", color=3)
    doc.layers.add("BUDDHA_SILHOUETTE", color=2)
    doc.layers.add("ATTENDANTS", color=4)
    doc.layers.add("BEAM_SOCKETS", color=1)
    doc.layers.add("DIMENSIONS", color=6)

    # --- PLAN VIEW (centered around origin X=0, Y=0, units mm) ---
    # Courtyard rectangle
    msp.add_lwpolyline(
        [(-17000, -2650), (17000, -2650), (17000, 19800), (-17000, 19800), (-17000, -2650)],
        dxfattribs={"layer": "CLIFF_WALL"},
    )
    # Horseshoe cliff thickness outline
    msp.add_lwpolyline(
        [(-20200, 14850), (-20200, -5850), (20200, -5850), (20200, 14850),
         (17000, 14850), (17000, -2650), (-17000, -2650), (-17000, 14850), (-20200, 14850)],
        dxfattribs={"layer": "CLIFF_WALL"},
    )
    # Grand staircase plan
    for s in range(25):
        yy = 19800 + s * 560 + (2400 if s > 12 else 0)
        msp.add_line((-5200, yy), (5200, yy), dxfattribs={"layer": "CLIFF_WALL"})
    msp.add_line((-5200, 19800), (-5200, 35640), dxfattribs={"layer": "CLIFF_WALL"})
    msp.add_line((5200, 19800), (5200, 35640), dxfattribs={"layer": "CLIFF_WALL"})

    # Octagonal Sumeru Pedestal in Plan
    for r in (6250.0, 5280.0, 4580.0):
        pts = [
            (r * math.cos(math.radians(22.5 + 45 * k)), r * math.sin(math.radians(22.5 + 45 * k)))
            for k in range(9)
        ]
        msp.add_lwpolyline(pts, dxfattribs={"layer": "PEDESTAL_LOTUS"})
    msp.add_circle((0, 0), radius=5280.0, dxfattribs={"layer": "PEDESTAL_LOTUS"})

    # Attendant Plinths in Plan
    attendants = [
        (7400, -350, 1650, "Kasyapa (10.65m)"),
        (-7400, -350, 1650, "Ananda (10.65m)"),
        (12500, 750, 1950, "Samantabhadra (13.30m)"),
        (-12500, 750, 1950, "Manjushri (13.30m)"),
        (15200, 6600, 1900, "N. Heavenly King (10.50m)"),
        (15200, 12400, 1850, "N. Vajrapani (10.30m)"),
        (-15200, 6600, 1900, "S. Heavenly King (10.50m)"),
        (-15200, 12400, 1850, "S. Vajrapani (10.30m)"),
    ]
    for ax, ay, ar, name in attendants:
        msp.add_circle((ax, ay), radius=ar, dxfattribs={"layer": "ATTENDANTS"})
        msp.add_text(name, dxfattribs={"height": 420, "layer": "DIMENSIONS"}).set_placement((ax - 2200, ay + ar + 300))

    # --- WEST ELEVATION VIEW (offset to X_base = 52000 mm, Y = Z height) ---
    ox = 52000.0
    # West cliff outline (34m wide x 24.6m tall)
    msp.add_lwpolyline(
        [(ox - 17000, 0), (ox + 17000, 0), (ox + 17000, 24600), (ox - 17000, 24600), (ox - 17000, 0)],
        dxfattribs={"layer": "CLIFF_WALL"},
    )
    # Nine-bay beam sockets
    for bx in [-14400, -10800, -7200, -3600, 0, 3600, 7200, 10800, 14400]:
        msp.add_lwpolyline(
            [(ox + bx - 290, 20820), (ox + bx + 290, 20820),
             (ox + bx + 290, 21580), (ox + bx - 290, 21580), (ox + bx - 290, 20820)],
            dxfattribs={"layer": "BEAM_SOCKETS"},
        )
    # Pedestal elevation silhouette
    msp.add_lwpolyline(
        [(ox - 6250, 0), (ox + 6250, 0), (ox + 5800, 550), (ox + 4880, 1450),
         (ox + 4580, 1450), (ox + 4580, 2650), (ox + 5360, 3230), (ox + 5550, 4240),
         (ox - 5550, 4240), (ox - 5360, 3230), (ox - 4580, 2650), (ox - 4580, 1450),
         (ox - 4880, 1450), (ox - 5800, 550), (ox - 6250, 0)],
        dxfattribs={"layer": "PEDESTAL_LOTUS"},
    )
    # Vairocana elevation silhouette key contour (17.14m total, 4.0m head)
    buddha_elev = [
        (-5100, 4240), (-5000, 5900), (-3600, 7300), (-3350, 10500),
        (-3100, 11850), (-1350, 12350), (-1200, 13140), (-1420, 14300),
        (-1320, 15850), (-780, 16500), (0, 17140), (780, 16500),
        (1320, 15850), (1420, 14300), (1200, 13140), (1350, 12350),
        (3100, 11850), (3350, 10500), (3600, 7300), (5000, 5900), (5100, 4240),
    ]
    msp.add_lwpolyline([(ox + x, z) for x, z in buddha_elev], dxfattribs={"layer": "BUDDHA_SILHOUETTE"})
    # Head nimbus circles
    for hr in (2400, 3350, 4350):
        msp.add_circle((ox, 15100), radius=hr, dxfattribs={"layer": "BUDDHA_SILHOUETTE"})

    # Elevation datum reference lines
    for z, label in [
        (0.0, "Z = 0.00 m  COURTYARD DATUM"),
        (4240.0, "Z = 4.24 m  LOTUS THRONE TOP"),
        (13140.0, "Z = 13.14 m CHIN DATUM (HEAD H = 4.00 m)"),
        (17140.0, "Z = 17.14 m VAIROCANA USHNISHA TOP"),
        (21200.0, "Z = 21.20 m NINE-BAY TIMBER BEAM SOCKETS"),
    ]:
        msp.add_line((ox + 17800, z), (ox + 21500, z), dxfattribs={"layer": "DIMENSIONS"})
        msp.add_text(label, dxfattribs={"height": 480, "layer": "DIMENSIONS"}).set_placement((ox + 21700, z - 180))

    doc.saveas(path)
    print(f"[DXF] Saved 1:1 architectural DXF blueprint to {path}")


def generate_blueprint_png(path: str):
    """Renders an architectural cyanotype/blueprint PNG for the web app & README."""
    fig, (ax_elev, ax_plan) = plt.subplots(
        1, 2, figsize=(16, 8.2), dpi=180,
        gridspec_kw={"width_ratios": [1.18, 1.0]},
        facecolor="#0a1628",
    )
    for ax in (ax_elev, ax_plan):
        ax.set_facecolor("#0d1e38")
        ax.tick_params(colors="#7fb3e8", labelsize=8)
        for sp in ax.spines.values():
            sp.set_color("#2e5888")
        ax.grid(True, color="#19345c", linestyle="--", linewidth=0.55)

    # --- LEFT: WEST WALL ELEVATION (1:1 METERS) ---
    ax_elev.set_title("WEST WALL ELEVATION — LONGMEN FENGXIAN TEMPLE (1:1 METRIC CAD)", color="#dceeff", fontsize=11, pad=10, fontweight="bold")
    # Cliff face
    ax_elev.add_patch(patches.Rectangle((-17, 0), 34, 24.6, fill=True, facecolor="#112747", edgecolor="#4d88c7", lw=1.6))
    # Nine-bay beam sockets
    for bx in [-14.4, -10.8, -7.2, -3.6, 0, 3.6, 7.2, 10.8, 14.4]:
        ax_elev.add_patch(patches.Rectangle((bx - 0.29, 20.82), 0.58, 0.76, facecolor="#ff8a5b", edgecolor="#ffd166", lw=0.9))
    for bx in [-15.0, -11.2, -7.4, 7.4, 11.2, 15.0]:
        ax_elev.add_patch(patches.Rectangle((bx - 0.29, 18.02), 0.58, 0.76, facecolor="#ff8a5b", edgecolor="#ffd166", lw=0.8))

    # Mandorla rings
    ax_elev.add_patch(patches.Ellipse((0, 10.8), 12.3, 17.2, fill=False, edgecolor="#58a6ff", lw=1.3, ls="-."))
    for hr in (2.4, 3.35, 4.35):
        ax_elev.add_patch(patches.Circle((0, 15.1), hr, fill=False, edgecolor="#7ec8ff", lw=1.1))

    # Sumeru pedestal + Lotus throne
    ped_x = [-6.25, 6.25, 5.8, 4.88, 4.58, 4.58, 5.36, 5.55, -5.55, -5.36, -4.58, -4.58, -4.88, -5.8, -6.25]
    ped_z = [0, 0, 0.55, 1.45, 1.45, 2.65, 3.23, 4.24, 4.24, 3.23, 2.65, 1.45, 1.45, 0.55, 0]
    ax_elev.fill(ped_x, ped_z, facecolor="#193b68", edgecolor="#70d6ff", lw=1.5)

    # Vairocana silhouette
    bx = [-5.1, -5.0, -3.6, -3.35, -3.1, -1.35, -1.2, -1.42, -1.32, -0.78, 0, 0.78, 1.32, 1.42, 1.2, 1.35, 3.1, 3.35, 3.6, 5.0, 5.1]
    bz = [4.24, 5.9, 7.3, 10.5, 11.85, 12.35, 13.14, 14.3, 15.85, 16.5, 17.14, 16.5, 15.85, 14.3, 13.14, 12.35, 11.85, 10.5, 7.3, 5.9, 4.24]
    ax_elev.fill(bx, bz, facecolor="#244f82", edgecolor="#ffd166", lw=2.0)
    # Ears (1.90 m)
    for sx in (-1, 1):
        ax_elev.plot([sx * 1.42, sx * 1.62, sx * 1.42], [15.10, 14.15, 13.20], color="#ffd166", lw=1.4)

    # Flanking West Wall attendants silhouettes
    for ax_pos, h_tot, col, lbl in [
        (7.4, 10.65, "#64dfdf", "Kasyapa\n10.65m"),
        (-7.4, 10.65, "#64dfdf", "Ananda\n10.65m"),
        (12.5, 13.30, "#80ffdb", "Samantabhadra\n13.30m"),
        (-12.5, 13.30, "#80ffdb", "Manjushri\n13.30m"),
    ]:
        ax_elev.add_patch(patches.FancyBboxPatch((ax_pos - 1.25, 1.4), 2.5, h_tot - 1.4, boxstyle="round,pad=0.35", facecolor="#17385c", edgecolor=col, lw=1.3))
        ax_elev.add_patch(patches.Rectangle((ax_pos - 1.5, 0), 3.0, 1.4, facecolor="#142d4c", edgecolor=col, lw=1.1))
        ax_elev.text(ax_pos, h_tot + 0.65, lbl, color=col, ha="center", va="bottom", fontsize=7.5)

    # Human scale figure (1.75 m)
    ax_elev.plot([-9.8, -9.8], [0.0, 1.75], color="#ff6b6b", lw=2.4)
    ax_elev.scatter([-9.8], [1.62], color="#ff6b6b", s=16, zorder=5)
    ax_elev.text(-9.8, 2.05, "Visitor\n1.75m", color="#ff8e8e", ha="center", fontsize=7)

    # Dimension callouts
    for z_val, txt, col in [
        (17.14, "17.14 m  Total Height (Ushnisha)", "#ffd166"),
        (13.14, "13.14 m  Chin (Head = 4.00 m | Ear = 1.90 m)", "#ffe8a3"),
        (4.24,  " 4.24 m  Octagonal Lotus Throne Top", "#70d6ff"),
        (21.20, "21.20 m  Nine-Bay Timber Beam Sockets", "#ff8a5b"),
    ]:
        ax_elev.axhline(z_val, color=col, ls=":", lw=0.85, alpha=0.8)
        ax_elev.text(17.4, z_val, txt, color=col, va="center", fontsize=7.5, fontweight="bold")

    ax_elev.set_xlim(-18.5, 31.0)
    ax_elev.set_ylim(-0.5, 26.2)
    ax_elev.set_aspect("equal")
    ax_elev.set_xlabel("North-South Span X (meters)  [Total Niche Width = 34.0 m]", color="#9ec5ee", fontsize=8.5)
    ax_elev.set_ylabel("Elevation Z (meters)", color="#9ec5ee", fontsize=8.5)

    # --- RIGHT: HORSESHOE PLAN VIEW (1:1 METERS) ---
    ax_plan.set_title("HORSESHOE SITE PLAN — FENGXIAN TEMPLE (34.0m x 38.7m)", color="#dceeff", fontsize=11, pad=10, fontweight="bold")
    # Cliff mass
    cliff_poly = [(-21.8, 14.9), (-21.8, -8.0), (21.8, -8.0), (21.8, 14.9),
                  (17.0, 14.9), (17.0, -3.2), (-17.0, -3.2), (-17.0, 14.9)]
    ax_plan.add_patch(patches.Polygon(cliff_poly, facecolor="#1a3457", edgecolor="#5c9ce6", lw=1.6))
    # Courtyard
    ax_plan.add_patch(patches.Rectangle((-17.0, -3.2), 34.0, 23.0, facecolor="#10223d", edgecolor="#467cb8", lw=1.2))
    # Grand stairs
    ax_plan.add_patch(patches.Rectangle((-5.2, 19.8), 10.4, 16.0, facecolor="#153154", edgecolor="#70d6ff", lw=1.3))
    for s in range(0, 16, 1):
        ax_plan.plot([-5.2, 5.2], [19.8 + s, 19.8 + s], color="#3e6ea3", lw=0.65)
    ax_plan.text(0, 28.0, "GRAND STONE STAIRCASE\n(East Approach from Yi River)", color="#a8d5ff", ha="center", va="center", fontsize=8, fontweight="bold")

    # Vairocana octagonal pedestal (centered at Y=+0.8 m)
    oct_pts = [(6.25 * math.cos(math.radians(22.5 + 45 * k)), 0.8 + 6.25 * math.sin(math.radians(22.5 + 45 * k))) for k in range(8)]
    ax_plan.add_patch(patches.Polygon(oct_pts, facecolor="#244f82", edgecolor="#ffd166", lw=1.8))
    ax_plan.add_patch(patches.Circle((0, 0.8), 5.28, fill=False, edgecolor="#70d6ff", lw=1.1, ls="--"))
    ax_plan.text(0, 0.8, "VAIROCANA\n17.14 m", color="#ffd166", ha="center", va="center", fontsize=8.5, fontweight="bold")

    # 8 Attendants
    plan_att = [
        (7.4, -0.35, 1.65, "Kasyapa"),
        (-7.4, -0.35, 1.65, "Ananda"),
        (12.5, 0.75, 1.95, "Samantabhadra"),
        (-12.5, 0.75, 1.95, "Manjushri"),
        (15.2, 6.6, 1.90, "N. King"),
        (15.2, 12.4, 1.85, "N. Vajrapani"),
        (-15.2, 6.6, 1.90, "S. King"),
        (-15.2, 12.4, 1.85, "S. Vajrapani"),
    ]
    for px, py, pr, nm in plan_att:
        ax_plan.add_patch(patches.Circle((px, py), pr, facecolor="#19426b", edgecolor="#80ffdb", lw=1.3))
        ax_plan.text(px, py + pr + 0.65, nm, color="#9ef5e2", ha="center", fontsize=6.8)

    ax_plan.set_xlim(-22, 22)
    ax_plan.set_ylim(-7.5, 38.0)
    ax_plan.set_aspect("equal")
    ax_plan.set_xlabel("South (-X)  <--->  North (+X)  [meters]", color="#9ec5ee", fontsize=8.5)
    ax_plan.set_ylabel("West Cliff (-Y)  --->  East Yi River (+Y)  [meters]", color="#9ec5ee", fontsize=8.5)

    fig.suptitle("LONGMEN GROTTOES (672-675 CE) — FENGXIAN TEMPLE 1:1 PARAMETRIC CAD SURVEY", color="#ffffff", fontsize=13.5, fontweight="bold", y=0.975)
    plt.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig(path, facecolor=fig.get_facecolor(), dpi=180)
    plt.close(fig)
    print(f"[PNG] Saved 1:1 architectural blueprint image to {path}")


if __name__ == "__main__":
    generate_dxf(os.path.join(EXPORT_DIR, "fengxian_temple_blueprint_1to1.dxf"))
    generate_blueprint_png(os.path.join(EXPORT_DIR, "fengxian_temple_blueprint_1to1.png"))

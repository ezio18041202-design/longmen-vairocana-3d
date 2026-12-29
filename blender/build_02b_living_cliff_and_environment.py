"""
Longmen Grottoes — Fengxian Temple (奉先寺)
MASTER EDITION — Stage 2B: Living Stratified Karst Cliff, Rock-Cut Tang Donor Niches,
                 CAD Courtyard/Stele/Incense Altar, and Cliff-Top Henan Cypress Trees

Eliminates the flat "studio drywall box" look completely by wrapping the CAD
Nine-Bay beam-socket datum with:
  1. High-resolution 3D sculpted karst limestone interior cliff veneers (West, North,
     South walls) featuring authentic horizontal geological sedimentary bedding strata,
     real 3D vertical tectonic fissures, and organic cliff rock roughness — while
     neatly receding around every CAD Nine-Bay beam socket (`九间房梁孔`) and
     projecting Stone Single-Bracket Corbel (`石质单头拱`) so they stay razor sharp!
  2. 14 authentic miniature rock-cut Tang donor Buddha niches (`龙门崖壁小佛龛`)
     scattered naturally along the flanking North & South cliff zones (pointed Tang
     horseshoe arch + shadow recess + miniature seated Buddha).
  3. 9 organically branching sculpted Henan Cliff Cypress trees (`龙门侧柏`) crowning
     the rugged West Hill limestone ridge and eastern rocky hillside flanks!
  4. Toggleable 1.75 m human visitor scale reference on the courtyard.
"""

import math
import os
import random
import struct
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler

PROJECT_DIR = r"C:\Users\Ezio\.gemini\antigravity\scratch\longmen-vairocana-3d"
CAD_EXPORT_DIR = os.path.join(PROJECT_DIR, "cad", "exports")
RENDER_DIR = os.path.join(PROJECT_DIR, "renders")
STAGE2A_BLEND = os.path.join(PROJECT_DIR, "blender", "master_stage2a_statues.blend")
STAGE2B_BLEND = os.path.join(PROJECT_DIR, "blender", "master_stage2b_full_scene.blend")


def clamp(x, lo, hi):
    return lo if x < lo else (hi if x > hi else x)


def smoothstep(e0, e1, x):
    if e1 == e0:
        return 0.0
    t = clamp((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def gauss(d, sigma):
    return math.exp(-0.5 * (d / sigma) ** 2)


def get_or_create_collection(name):
    if name in bpy.data.collections:
        return bpy.data.collections[name]
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    return col


def link_to_col(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)


def set_smooth(obj):
    if obj.type == "MESH" and obj.data.polygons:
        obj.data.polygons.foreach_set("use_smooth", [True] * len(obj.data.polygons))
        obj.data.update()


def import_cad_stl_fast(filepath, name, col, mat, scale=0.001):
    with open(filepath, "rb") as f:
        f.read(80)
        n_tris = struct.unpack("<I", f.read(4))[0]
        raw = f.read(n_tris * 50)
    verts, faces, v_map = [], [], {}
    for i in range(n_tris):
        off = i * 50 + 12
        fl = struct.unpack_from("<9f", raw, off)
        tri = []
        for k in range(3):
            p = (round(fl[k * 3] * scale, 5), round(fl[k * 3 + 1] * scale, 5), round(fl[k * 3 + 2] * scale, 5))
            idx = v_map.get(p)
            if idx is None:
                idx = len(verts)
                v_map[p] = idx
                verts.append(p)
            tri.append(idx)
        if tri[0] != tri[1] and tri[1] != tri[2] and tri[2] != tri[0]:
            faces.append(tuple(tri))
    mesh = bpy.data.meshes.new(name + "_Mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    link_to_col(obj, col)
    obj.data.materials.clear()
    obj.data.materials.append(mat)
    return obj


# =============================================================================
# 1. REAL 3D STRATIFIED KARST CLIFF WALL VENEER + MOUNTAIN RIDGE
# =============================================================================
def build_living_longmen_cliff(col, mat_cliff):
    bm = bmesh.new()

    # 1A. WEST WALL SCULPTED KARST ROCK VENEER (X in [-17.2, +17.2], Z in [0, 25.4])
    # Hugs Y = -3.14 m with authentic 3D horizontal sedimentary strata ledges & vertical
    # karst fissures, cleanly pinching back behind every CAD Nine-Bay beam socket!
    west_sockets = (
        [(bx, 21.2) for bx in (-14.4, -10.8, -7.2, -3.6, 0.0, 3.6, 7.2, 10.8, 14.4)]
        + [(bx, 18.4) for bx in (-15.0, -11.2, -7.4, 7.4, 11.2, 15.0)]
    )
    nx_w, nz_w = 110, 76
    w_grid = []
    for iz in range(nz_w + 1):
        z = 25.2 * iz / nz_w
        row = []
        for ix in range(nx_w + 1):
            x = -17.15 + 34.30 * ix / nx_w
            # Horizontal limestone sedimentary strata + natural broad rock undulations
            strata = (
                0.14 * math.sin(z * 1.45 + 0.12 * x)
                + 0.075 * math.sin(z * 3.80 - 0.18 * x)
                + 0.045 * math.cos(z * 7.6 + 0.25 * x)
            )
            # Authentic vertical geological karst fissures running organically down the cliff!
            fissure = 0.0
            for fx, fw in ((-10.2, 0.26), (-5.8, 0.22), (4.6, 0.24), (11.5, 0.28)):
                wiggle = fx + 0.42 * math.sin(z * 0.42 + fx)
                fissure -= 0.24 * gauss(x - wiggle, fw)
            # Natural overhanging upper cliff brow (Z > 22.8 m)
            brow = 0.48 * smoothstep(22.6, 25.2, z) * (0.6 + 0.4 * math.sin(x * 0.45))
            # Softly flatten behind Vairocana Mandorla center & pinch around every Nine-Bay beam socket!
            socket_clear = 1.0
            for sx, sz in west_sockets:
                if abs(x - sx) < 0.85 and abs(z - sz) < 0.95:
                    socket_clear *= (1.0 - 0.95 * gauss(x - sx, 0.42) * gauss(z - sz, 0.48))
            y = -3.14 + (0.16 + strata + fissure + brow) * socket_clear - (0.35 * (1.0 - socket_clear))
            row.append(bm.verts.new((x, y, z)))
        w_grid.append(row)
    for iz in range(nz_w):
        for ix in range(nx_w):
            bm.faces.new((w_grid[iz][ix], w_grid[iz][ix + 1], w_grid[iz + 1][ix + 1], w_grid[iz + 1][ix]))

    # 1B. NORTH & SOUTH WING SCULPTED KARST CLIFF VENEERS (Y in [-3.1, 14.9], Z in [0, 25.0])
    side_sockets = [(by, sz) for sz in (19.2, 15.6) for by in (1.5, 5.2, 9.0, 12.8)]
    for side in (-1.0, +1.0):
        ny_s, nz_s = 68, 68
        s_grid = []
        for iz in range(nz_s + 1):
            z = 25.0 * iz / nz_s
            row = []
            for iy in range(ny_s + 1):
                y = -3.15 + 18.05 * iy / ny_s
                strata = 0.14 * math.sin(z * 1.45 + 0.15 * y * side) + 0.07 * math.sin(z * 3.7 - 0.2 * y)
                fissure = -0.22 * gauss(y - (3.4 + 0.35 * math.sin(z * 0.4)), 0.24) - 0.20 * gauss(y - (10.2 + 0.3 * math.cos(z * 0.35)), 0.24)
                brow = 0.42 * smoothstep(22.5, 25.0, z) * (0.65 + 0.35 * math.cos(y * 0.5))
                sock_c = 1.0
                for sy, sz in side_sockets:
                    if abs(y - sy) < 0.90 and abs(z - sz) < 1.15:
                        sock_c *= (1.0 - 0.95 * gauss(y - sy, 0.45) * gauss(z - (sz - 0.25), 0.62))
                x_wall = side * (16.92 - (0.14 + strata + fissure + brow) * sock_c + 0.35 * (1.0 - sock_c))
                row.append(bm.verts.new((x_wall, y, z)))
            s_grid.append(row)
        for iz in range(nz_s):
            for iy in range(ny_s):
                if side > 0:
                    bm.faces.new((s_grid[iz][iy], s_grid[iz][iy + 1], s_grid[iz + 1][iy + 1], s_grid[iz + 1][iy]))
                else:
                    bm.faces.new((s_grid[iz][iy + 1], s_grid[iz][iy], s_grid[iz + 1][iy], s_grid[iz + 1][iy + 1]))

    # 1C. OUTER LONGMEN WEST HILL MOUNTAIN RIDGE & OPEN EASTERN SLOPE (unobstructed +Y vista!)
    nx, ny = 96, 84
    x_min, x_max, y_min, y_max = -46.0, 46.0, -24.0, 44.0
    m_grid = []
    for iy in range(ny + 1):
        y = y_min + (y_max - y_min) * iy / ny
        row = []
        for ix in range(nx + 1):
            x = x_min + (x_max - x_min) * ix / nx
            ax = abs(x)
            if ax < 18.0 and -3.8 < y < 20.6:
                z = -1.7
            elif ax < 6.8 and 19.5 <= y < 44.5:
                z = -1.8 - 7.1 * clamp((y - 19.8) / 16.0, 0.0, 1.0)
            else:
                dx_out = max(0.0, ax - 17.6)
                dy_back = max(0.0, -3.6 - y)
                if y <= -3.6:
                    rh = 24.9 + 8.0 * smoothstep(0.0, 15.0, dy_back) + 2.2 * math.cos(x * 0.09)
                elif y <= 14.6:
                    tw = clamp((y + 3.6) / 18.2, 0.0, 1.0)
                    md = smoothstep(11.4, 14.8, y)
                    rh = 24.8 * (1.0 - 0.34 * (tw ** 1.6)) * (1.0 - 0.56 * md) + 3.8 * smoothstep(0.0, 16.0, dx_out) * (1.0 - 0.65 * md)
                else:
                    te = clamp((y - 14.6) / 29.4, 0.0, 1.0)
                    toe = (1.0 - smoothstep(14.6, 20.5, y)) * smoothstep(17.8, 25.0, ax) * 9.5
                    rh = -1.2 - 7.8 * (te ** 0.85) + 2.2 * smoothstep(18.0, 40.0, ax) * (1.0 - 0.6 * te) + toe

                if ax < 19.6 and -6.2 < y < 15.2:
                    rh = min(rh, 24.6)
                    if ax < 18.0 and y > -3.8:
                        rh = -1.7

                strata = 0.55 * math.sin(rh * 1.35 + 0.14 * x) + 0.24 * math.sin(rh * 3.0 - 0.10 * y)
                crag = 0.78 * math.sin(x * 0.25 + y * 0.20) * math.cos(x * 0.17 - y * 0.27) + 0.35 * math.sin(x * 0.64 - y * 0.57)
                z = rh + (strata + crag) * smoothstep(-5.0, 3.0, rh)
            row.append(bm.verts.new((x, y, z)))
        m_grid.append(row)
    for iy in range(ny):
        for ix in range(nx):
            bm.faces.new((m_grid[iy][ix], m_grid[iy][ix + 1], m_grid[iy + 1][ix + 1], m_grid[iy + 1][ix]))

    # Natural stratified brow ledge crowning top rim of West Wall (Z = 24.5 .. 27.2 m)
    bnx, bny = 56, 8
    b_grid = []
    for iy in range(bny + 1):
        v = iy / bny
        yb = -3.02 - 4.4 * v
        row = []
        for ix in range(bnx + 1):
            u = -1.0 + 2.0 * ix / bnx
            xb = u * 18.8
            el = smoothstep(0.0, 0.32, v)
            zb = 24.48 + el * (2.15 + 1.05 * math.sin(u * 4.4 + 0.6) + 0.48 * math.cos(u * 12.0 - v * 3.0)) + 0.25 * math.sin(u * 25.0 + v * 8.0)
            row.append(bm.verts.new((xb, yb, zb)))
        b_grid.append(row)
    for iy in range(bny):
        for ix in range(bnx):
            bm.faces.new((b_grid[iy][ix], b_grid[iy][ix + 1], b_grid[iy + 1][ix + 1], b_grid[iy + 1][ix]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new("Longmen_WestHill_Cliff_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new("Longmen_WestHill_Cliff", mesh)
    link_to_col(obj, col)
    obj.data.materials.append(mat_cliff)
    set_smooth(obj)
    return obj


# =============================================================================
# 2. 14 AUTHENTIC MINIATURE ROCK-CUT TANG DONOR BUDDHA NICHES (龙门崖壁小佛龛)
# =============================================================================
def build_tang_donor_niches(col, mat_stone):
    """Builds 14 authentic rock-cut miniature Tang Buddhist niches along the flanking cliff walls!"""
    bm = bmesh.new()
    # (x, y, z, rot_z_deg, scale)
    niche_locs = [
        # North Wall flanking & upper cliff rocks
        (16.65, 2.6, 5.2,  +90, 0.95),
        (16.65, 3.8, 8.8,  +90, 0.80),
        (16.65, 9.8, 6.4,  +90, 0.90),
        (16.65, 10.6, 10.5, +90, 0.78),
        (16.65, 14.1, 4.2, +90, 0.85),
        (16.65, 14.3, 8.0, +90, 0.75),
        # South Wall flanking & upper cliff rocks
        (-16.65, 2.6, 5.5,  -90, 0.95),
        (-16.65, 3.7, 9.2,  -90, 0.80),
        (-16.65, 9.8, 6.2,  -90, 0.90),
        (-16.65, 10.5, 10.8, -90, 0.78),
        (-16.65, 14.1, 4.4, -90, 0.85),
        (-16.65, 14.2, 8.3, -90, 0.75),
        # West Wall outer corner spandrels
        (15.5, -2.85, 14.5, 0, 0.88),
        (-15.5, -2.85, 14.5, 0, 0.88),
    ]
    for (nx, ny, nz, rz, sc) in niche_locs:
        mat_n = Matrix.Translation((nx, ny, nz)) @ Euler((0, 0, math.radians(rz)), "XYZ").to_matrix().to_4x4() @ Matrix.Scale(sc, 4)
        # Carved Tang pointed arch frame (12 arch voussoirs)
        for k in range(13):
            u = -1.0 + 2.0 * k / 12.0
            ax = 0.62 * math.sin(u * math.pi * 0.62)
            az = 0.72 * math.cos(u * math.pi * 0.5) + 0.12 - 0.18 * (u * u)
            bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0, matrix=mat_n @ Matrix.Translation((ax, 0.12, az)) @ Matrix.Diagonal((0.12, 0.14, 0.12, 1.0)))
        # Sill ledge + miniature seated donor Buddha inside the niche!
        bmesh.ops.create_cube(bm, size=1.0, matrix=mat_n @ Matrix.Translation((0.0, 0.14, -0.58)) @ Matrix.Diagonal((1.22, 0.34, 0.16, 1.0)))
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0, matrix=mat_n @ Matrix.Translation((0.0, 0.18, -0.34)) @ Matrix.Diagonal((0.36, 0.22, 0.16, 1.0)))
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0, matrix=mat_n @ Matrix.Translation((0.0, 0.18, -0.05)) @ Matrix.Diagonal((0.24, 0.18, 0.24, 1.0)))
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0, matrix=mat_n @ Matrix.Translation((0.0, 0.20, 0.28)) @ Matrix.Diagonal((0.13, 0.13, 0.16, 1.0)))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new("Longmen_Tang_Donor_Niches_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new("Longmen_Tang_Donor_Niches", mesh)
    link_to_col(obj, col)
    obj.data.materials.append(mat_stone)
    set_smooth(obj)
    return obj


# =============================================================================
# 3. GNARLED HENAN CLIFF CYPRESS TREES (龙门侧柏 — CROWNING WEST HILL RIDGE!)
# =============================================================================
def build_longmen_cliff_cypresses(col, mat_bark, mat_foliage):
    """Creates 9 organic gnarled evergreen cypress trees along the upper cliff ridge & rocky slopes."""
    rng = random.Random(675)  # 675 CE seed!
    tree_specs = [
        # Upper West Hill cliff crest overlooking Fengxian Temple
        (-15.5, -6.5, 25.4, 5.4),
        (-9.2,  -7.8, 26.8, 6.2),
        (-2.4,  -9.2, 27.6, 5.8),
        (+5.8,  -8.4, 27.0, 6.4),
        (+13.8, -6.8, 25.6, 5.6),
        # North & South flanking rocky cliff shoulders
        (-21.5, +4.2, 22.8, 5.2),
        (+21.5, +5.5, 22.4, 5.5),
        # Eastern hillside flanks beside the grand approach staircase
        (-14.2, +23.5, -2.5, 5.8),
        (+14.8, +24.2, -2.6, 6.0),
    ]

    bm_bark = bmesh.new()
    bm_leaf = bmesh.new()

    for tx, ty, tz, th in tree_specs:
        # Gnarled twisting main trunk (5 segments) + 3 organic ascending boughs
        lean_x = rng.uniform(-0.35, 0.35)
        lean_y = rng.uniform(0.15, 0.55)  # Leaning gracefully outward toward Yi River sun!
        p_prev = Vector((tx, ty, tz - 0.5))
        for seg in range(5):
            u = (seg + 1) / 5.0
            p_next = Vector((
                tx + lean_x * u + rng.uniform(-0.18, 0.18),
                ty + lean_y * u + rng.uniform(-0.15, 0.15),
                tz + th * 0.72 * u,
            ))
            mid = (p_prev + p_next) * 0.5
            vec = p_next - p_prev
            r0 = 0.24 * (1.0 - 0.65 * (seg / 5.0))
            r1 = 0.24 * (1.0 - 0.65 * u)
            rot_q = vec.normalized().to_track_quat("Z", "Y").to_matrix().to_4x4()
            bmesh.ops.create_cone(
                bm_bark, cap_ends=True, segments=7, radius1=r0, radius2=r1, depth=vec.length * 1.08,
                matrix=Matrix.Translation(mid) @ rot_q
            )
            p_prev = p_next

        # Layered sculptural Chinese landscape cypress foliage pads (层次分明的古柏树冠!)
        crown_base = Vector((tx + lean_x * 0.6, ty + lean_y * 0.6, tz + th * 0.42))
        n_pads = 10
        for p_i in range(n_pads):
            pu = p_i / (n_pads - 1)
            ang = p_i * 2.39996 + rng.uniform(-0.2, 0.2)
            rad_off = (1.35 - 0.95 * pu) * (th / 5.8) * rng.uniform(0.75, 1.15)
            pad_pos = crown_base + Vector((
                rad_off * math.cos(ang),
                rad_off * math.sin(ang),
                th * 0.58 * pu + rng.uniform(-0.15, 0.15),
            ))
            sx = (1.45 - 0.72 * pu) * (th / 5.8) * rng.uniform(0.85, 1.18)
            sy = sx * rng.uniform(0.82, 1.12)
            sz = (0.62 - 0.18 * pu) * (th / 5.8) * rng.uniform(0.85, 1.15)
            # Layered flattened organic cypress foliage cluster
            bmesh.ops.create_icosphere(
                bm_leaf, subdivisions=2, radius=1.0,
                matrix=Matrix.Translation(pad_pos) @ Matrix.Diagonal((sx, sy, sz, 1.0))
            )

    # Displace foliage vertices slightly for natural needle-tuft silhouette
    for v in bm_leaf.verts:
        n_off = 0.14 * math.sin(v.co.x * 3.7 + v.co.y * 2.9) * math.cos(v.co.z * 4.3)
        v.co += Vector((n_off, n_off * 0.8, n_off * 0.6))

    bmesh.ops.recalc_face_normals(bm_bark, faces=bm_bark.faces)
    bmesh.ops.recalc_face_normals(bm_leaf, faces=bm_leaf.faces)

    m_bark = bpy.data.meshes.new("Longmen_Cypress_Trunks_Mesh")
    bm_bark.to_mesh(m_bark)
    bm_bark.free()
    o_bark = bpy.data.objects.new("Longmen_Cypress_Trunks", m_bark)
    link_to_col(o_bark, col)
    o_bark.data.materials.append(mat_bark)
    set_smooth(o_bark)

    m_leaf = bpy.data.meshes.new("Longmen_Cypress_Foliage_Mesh")
    bm_leaf.to_mesh(m_leaf)
    bm_leaf.free()
    o_leaf = bpy.data.objects.new("Longmen_Cypress_Foliage", m_leaf)
    link_to_col(o_leaf, col)
    o_leaf.data.materials.append(mat_foliage)
    set_smooth(o_leaf)
    return o_bark, o_leaf


def build_visitor_scale_reference(col, mat_ref):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=0.14, radius2=0.11, depth=0.84, matrix=Matrix.Translation((-0.11, 0, 0.42)))
    bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=0.14, radius2=0.11, depth=0.84, matrix=Matrix.Translation((+0.11, 0, 0.42)))
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0, matrix=Matrix.Translation((0, 0, 1.14)) @ Matrix.Diagonal((0.23, 0.14, 0.34, 1.0)))
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0, matrix=Matrix.Translation((0, 0.02, 1.63)) @ Matrix.Diagonal((0.105, 0.115, 0.125, 1.0)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new("Visitor_Scale_175cm_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("Visitor_Scale_175cm", mesh)
    obj.location = Vector((-4.8, 12.6, 0.0))
    link_to_col(obj, col)
    obj.data.materials.append(mat_ref)
    set_smooth(obj)
    return obj


def make_simple_mat(name, rgba, rough=0.85):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Roughness"].default_value = rough
    return mat


def main():
    if "Mandorla_Tang_Relief_Ornaments" not in bpy.data.objects:
        bpy.ops.wm.open_mainfile(filepath=STAGE2A_BLEND)

    for nm in [
        "CAD_Fengxian_Courtyard_Stairs", "CAD_NineBay_Cliff_Datum",
        "Longmen_WestHill_Cliff", "Longmen_Tang_Donor_Niches",
        "Longmen_Cypress_Trunks", "Longmen_Cypress_Foliage", "Visitor_Scale_175cm",
    ]:
        if nm in bpy.data.objects:
            bpy.data.objects.remove(bpy.data.objects[nm], do_unlink=True)

    col_cad = get_or_create_collection("CAD_Architecture")
    col_cliff = get_or_create_collection("Fengxian_Cliff")
    col_ref = get_or_create_collection("Scale_Reference_Visitor")

    mat_stone = bpy.data.materials.get("Longmen_Sculpt_Clay")
    mat_cliff = make_simple_mat("Longmen_Cliff_Preview", (0.24, 0.22, 0.19, 1.0), 0.88)
    mat_bark = make_simple_mat("Longmen_Cypress_Bark", (0.16, 0.12, 0.09, 1.0), 0.92)
    mat_leaf = make_simple_mat("Longmen_Cypress_Foliage_Mat", (0.075, 0.145, 0.068, 1.0), 0.82)
    mat_ref = make_simple_mat("Scale_Visitor_Accent", (0.78, 0.26, 0.18, 1.0), 0.55)

    import_cad_stl_fast(os.path.join(CAD_EXPORT_DIR, "cad_courtyard_stairs.stl"), "CAD_Fengxian_Courtyard_Stairs", col_cad, mat_cliff)
    import_cad_stl_fast(os.path.join(CAD_EXPORT_DIR, "cad_cliff_ninebay_datum.stl"), "CAD_NineBay_Cliff_Datum", col_cad, mat_cliff)

    cliff_o = build_living_longmen_cliff(col_cliff, mat_cliff)
    niches_o = build_tang_donor_niches(col_cliff, mat_stone)
    bark_o, leaf_o = build_longmen_cliff_cypresses(col_cliff, mat_bark, mat_leaf)
    build_visitor_scale_reference(col_ref, mat_ref)

    bpy.ops.wm.save_as_mainfile(filepath=STAGE2B_BLEND)
    return {
        "status": "ok",
        "cliff_polys": len(cliff_o.data.polygons),
        "donor_niches_polys": len(niches_o.data.polygons),
        "cypress_polys": len(bark_o.data.polygons) + len(leaf_o.data.polygons),
        "total_scene_polys": sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH"),
        "blend_path": STAGE2B_BLEND,
    }


if __name__ == "__main__":
    print(main())

"""
Longmen Grottoes — Fengxian Temple (奉先寺大卢舍那像龛)
Stage 2 Blender 5.3 Scene Builder

Loads `vairocana_stage1_hero.blend` and builds the full 1:1 scale Fengxian Temple
open-air cliff amphitheater (34.0 m wide x 38.7 m deep):
  1. Ornate carved relief Mandorla: radiating head-nimbus lotus petals, beaded
     pearl halo ring, scrolling vine relief, 7 seated relief Transformation
     Buddhas (七化佛), and 54 leaping Tang flame tongues (火焰纹).
  2. All 8 flanking colossal Tang statues at exact 1:1 archaeological heights
     and positions:
       - Kasyapa (迦叶, 10.65 m) & Ananda (阿难, 10.65 m)
       - Samantabhadra (普贤菩萨, 13.30 m) & Manjushri (文殊菩萨, 13.30 m)
       - North Vaisravana Heavenly King holding Tang stupa (多闻天王, 10.50 m)
         & South Heavenly King (南天王, 10.50 m), trampling crouching demons
       - North & South Muscular Vajrapani Guardians (金刚力士, 10.30 m)
  3. Build123d CAD courtyard, grand 24-step staircase, balustrade, and Nine-Bay
     timber pavilion cliff datum (`九间房梁孔`), seamlessly framed by stratified
     Longmen West Hill limestone cliff slopes.
  4. Toggleable 1.75 m human visitor scale reference silhouette on the courtyard.
"""

import math
import os
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler

PROJECT_DIR = r"C:\Users\Ezio\.gemini\antigravity\scratch\longmen-vairocana-3d"
CAD_EXPORT_DIR = os.path.join(PROJECT_DIR, "cad", "exports")
RENDER_DIR = os.path.join(PROJECT_DIR, "renders")
STAGE1_BLEND = os.path.join(PROJECT_DIR, "blender", "vairocana_stage1_hero.blend")
STAGE2_BLEND = os.path.join(PROJECT_DIR, "blender", "fengxian_stage2_full_scene.blend")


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


import struct

def import_cad_stl(filepath, name, col, mat, scale=0.001):
    """Context-independent fast binary STL importer (mm -> m scale=0.001)."""
    with open(filepath, "rb") as f:
        f.read(80)  # header
        n_tris = struct.unpack("<I", f.read(4))[0]
        raw = f.read(n_tris * 50)
    verts = []
    faces = []
    v_map = {}
    for i in range(n_tris):
        off = i * 50 + 12  # skip 12-byte normal
        floats = struct.unpack_from("<9f", raw, off)
        tri = []
        for k in range(3):
            p = (round(floats[k * 3] * scale, 5), round(floats[k * 3 + 1] * scale, 5), round(floats[k * 3 + 2] * scale, 5))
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
# 1. ORNATE CARVED RELIEF MANDORLA (莲瓣头光 + 联珠纹 + 七化佛 + 火焰纹)
# =============================================================================
def build_mandorla_ornaments(col, mat_stone):
    """Sculpts rich 3D Tang relief ornamentation over the CAD mandorla datum."""
    bm = bmesh.new()
    y_plane = -2.30  # Just proud of CAD_Mandorla_Relief_Datum front planes

    # 1a. 24 radiating sculpted lotus petals encircling the Head Nimbus (center Z=15.10, R=1.9..2.55 m)
    hc_z = 15.10
    n_petals = 24
    for k in range(n_petals):
        ang = 2.0 * math.pi * k / n_petals
        ca, sa = math.cos(ang), math.sin(ang)
        # Build plump pointed relief lotus petal
        res_u, res_v = 8, 6
        p_grid = []
        for iu in range(res_u + 1):
            u = iu / res_u  # 0 inner .. 1 pointed tip
            r = 1.65 + 0.85 * u
            w_half = 0.23 * math.sin(u * math.pi) ** 0.72
            thick = 0.26 * math.sin(u * math.pi) ** 0.55 + 0.06
            row = []
            for iv in range(res_v + 1):
                v = -1.0 + 2.0 * (iv / res_v)
                prof_y = thick * math.sqrt(max(0.0, 1.0 - v * v))
                px = r * ca - (w_half * v) * sa
                pz = hc_z + r * sa + (w_half * v) * ca
                py = y_plane + 0.16 + prof_y
                row.append(bm.verts.new((px, py, pz)))
            p_grid.append(row)
        for iu in range(res_u):
            for iv in range(res_v):
                bm.faces.new((p_grid[iu][iv], p_grid[iu + 1][iv], p_grid[iu + 1][iv + 1], p_grid[iu][iv + 1]))

    # 1b. 48 Tang Pearl Bosses (联珠纹) along Head Nimbus ring R = 2.90 m
    for k in range(48):
        ang = 2.0 * math.pi * k / 48
        px = 2.90 * math.cos(ang)
        pz = hc_z + 2.90 * math.sin(ang)
        if pz > 11.4:
            mat_t = Matrix.Translation((px, y_plane + 0.12, pz)) @ Matrix.Diagonal((0.12, 0.11, 0.12, 1.0))
            bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0, matrix=mat_t)

    # 1c. Scrolling Relief Vine Band (忍冬缠枝纹) along R = 3.72 m
    n_scroll = 96
    for k in range(n_scroll):
        ang0 = -0.35 + (math.pi + 0.70) * (k / n_scroll)
        ang1 = -0.35 + (math.pi + 0.70) * ((k + 1) / n_scroll)
        r0 = 3.72 + 0.24 * math.sin(ang0 * 14.0)
        r1 = 3.72 + 0.24 * math.sin(ang1 * 14.0)
        p0 = Vector((r0 * math.cos(ang0), y_plane + 0.04, hc_z + r0 * math.sin(ang0)))
        p1 = Vector((r1 * math.cos(ang1), y_plane + 0.04, hc_z + r1 * math.sin(ang1)))
        mid = (p0 + p1) * 0.5
        seg_l = (p1 - p0).length
        mat_b = Matrix.Translation(mid) @ Matrix.Diagonal((seg_l * 0.7, 0.15, seg_l * 0.7, 1.0))
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0, matrix=mat_b)

    # 1d. 7 Seated Relief Transformation Buddhas (七化佛) arrayed on the upper Body Aureole!
    # Elliptical arc RX=5.05 m, RZ=7.45 m centered at Z=10.80 m
    for deg in (-68, -46, -24, 0, 24, 46, 68):
        rad = math.radians(deg)
        bx = 5.10 * math.sin(rad)
        bz = 10.80 + 7.55 * math.cos(rad)
        by = y_plane - 0.10
        # Tiny seated relief Buddha: halo disc + lotus base + seated triangular body + head + ushnisha
        bmesh.ops.create_icosphere(
            bm, subdivisions=2, radius=1.0,
            matrix=Matrix.Translation((bx, by + 0.05, bz + 0.10)) @ Matrix.Diagonal((0.46, 0.12, 0.62, 1.0))
        )
        # Seated knees
        bmesh.ops.create_icosphere(
            bm, subdivisions=2, radius=1.0,
            matrix=Matrix.Translation((bx, by + 0.18, bz - 0.22)) @ Matrix.Diagonal((0.36, 0.22, 0.16, 1.0))
        )
        # Torso
        bmesh.ops.create_icosphere(
            bm, subdivisions=2, radius=1.0,
            matrix=Matrix.Translation((bx, by + 0.18, bz + 0.04)) @ Matrix.Diagonal((0.24, 0.18, 0.24, 1.0))
        )
        # Head + Ushnisha
        bmesh.ops.create_icosphere(
            bm, subdivisions=2, radius=1.0,
            matrix=Matrix.Translation((bx, by + 0.20, bz + 0.36)) @ Matrix.Diagonal((0.14, 0.14, 0.17, 1.0))
        )

    # 1e. 54 Sculpted Asymmetric Leaping Tang Flame Tongues (火焰纹浮雕) framing Body Aureole!
    n_flames = 54
    for k in range(n_flames):
        # Sweep from lower south (-102 deg) over crown (0 deg) to lower north (+102 deg)
        u_f = -1.0 + 2.0 * (k / (n_flames - 1))
        ang = u_f * math.radians(104.0)
        sx, cz = math.sin(ang), math.cos(ang)
        base_x = 6.18 * sx
        base_z = 10.80 + 8.65 * cz
        if base_z < 4.55:
            continue
        # Outward normal of ellipse
        nx = sx / 6.18
        nz = cz / 8.65
        n_len = math.hypot(nx, nz) + 1e-6
        nx, nz = nx / n_len, nz / n_len
        # Tangent sweeps UPWARD toward crown apex (classic Tang upward-licking flame rhythm!)
        tx = -nz if u_f >= 0 else nz
        tz = nx if u_f >= 0 else -nx
        if tz < 0:
            tx, tz = -tx, -tz

        flame_len = 1.05 + 0.35 * (1.0 - abs(u_f)) + 0.22 * (k % 2)
        flame_w = 0.24 + 0.06 * (k % 2)
        # Build S-curved sculpted tapering flame tongue (6 stations x 8 radial)
        f_rings = []
        for s_i in range(7):
            s = s_i / 6.0
            # S-curl upward licking profile
            curl = 0.24 * math.sin(s * math.pi * 1.65)
            out_d = s * flame_len * 0.72 + curl * 0.25
            up_d = (s ** 1.35) * flame_len * 0.65 + curl * 0.35
            cx = base_x + nx * out_d + tx * up_d
            cz_p = base_z + nz * out_d + tz * up_d
            cy_p = y_plane - 0.38 + 0.14 * (1.0 - 0.5 * s)
            rad_f = flame_w * (1.0 - s * 0.90) * (0.65 + 0.35 * math.sin(s * math.pi + 0.25))
            ring = []
            for r_i in range(8):
                a_r = 2.0 * math.pi * r_i / 8
                # Flatten along Y slightly for authentic rock-cut relief
                rx_f = rad_f * math.cos(a_r)
                ry_f = rad_f * 0.65 * math.sin(a_r)
                ring.append(bm.verts.new((cx + tx * rx_f, cy_p + ry_f, cz_p + tz * rx_f)))
            f_rings.append(ring)
        for s_i in range(6):
            r0, r1 = f_rings[s_i], f_rings[s_i + 1]
            for r_i in range(8):
                rn = (r_i + 1) % 8
                bm.faces.new((r0[r_i], r0[rn], r1[rn], r1[r_i]))
        tip_v = bm.verts.new((
            base_x + nx * (flame_len * 0.76) + tx * (flame_len * 0.74),
            y_plane - 0.34,
            base_z + nz * (flame_len * 0.76) + tz * (flame_len * 0.74),
        ))
        for r_i in range(8):
            rn = (r_i + 1) % 8
            bm.faces.new((f_rings[-1][r_i], f_rings[-1][rn], tip_v))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new("Mandorla_Tang_Relief_Ornaments_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new("Mandorla_Tang_Relief_Ornaments", mesh)
    link_to_col(obj, col)
    obj.data.materials.append(mat_stone)
    set_smooth(obj)
    return obj


# =============================================================================
# 2. SCULPTED TANG ATTENDANT STATUE BUILDER (8 COLOSSAL FLANKING FIGURES)
# =============================================================================
def add_sculpted_limb_to_bm(bm, pts, rads, n_seg=16, fold_amp=0.0):
    """Appends a clean closed sculpted tube (arm, ribbon, garment fold, or pagoda shaft) to an existing bmesh."""
    rings = []
    m = len(pts)
    for idx, (pt, (rx, ry)) in enumerate(zip(pts, rads)):
        p = Vector(pt)
        if idx == 0:
            tang = (Vector(pts[1]) - p).normalized()
        elif idx == m - 1:
            tang = (p - Vector(pts[idx - 1])).normalized()
        else:
            tang = (Vector(pts[idx + 1]) - Vector(pts[idx - 1])).normalized()
        up = Vector((0, 1, 0)) if abs(tang.dot(Vector((0, 0, 1)))) > 0.92 else Vector((0, 0, 1))
        bn = tang.cross(up).normalized()
        nm = bn.cross(tang).normalized()
        tu = idx / max(1, m - 1)
        ring = []
        for k in range(n_seg):
            a = 2.0 * math.pi * k / n_seg
            dr = fold_amp * math.sin(tu * 18.0 + 0.5 * math.sin(a)) if fold_amp else 0.0
            ring.append(bm.verts.new(p + bn * ((rx + dr) * math.cos(a)) + nm * ((ry + dr) * math.sin(a))))
        rings.append(ring)
    for j in range(m - 1):
        r0, r1 = rings[j], rings[j + 1]
        for k in range(n_seg):
            kn = (k + 1) % n_seg
            bm.faces.new((r0[k], r0[kn], r1[kn], r1[k]))
    c0 = bm.verts.new(Vector(pts[0]))
    c1 = bm.verts.new(Vector(pts[-1]))
    for k in range(n_seg):
        kn = (k + 1) % n_seg
        bm.faces.new((rings[0][kn], rings[0][k], c0))
        bm.faces.new((rings[-1][k], rings[-1][kn], c1))


def build_attendant_statue(name, archetype, base_pos, rot_z_deg, total_h, plinth_h, col, mat_stone, mirror_x=1.0):
    """
    Sculpts a high-craft standing Tang statue at exact 1:1 height (plinth top -> crown top = total_h - plinth_h).
    Archetypes:
      - 'disciple_elder'  (Kasyapa 迦叶, 10.65 m): austere monastic robe, slight inward bow, shaven head
      - 'disciple_young'  (Ananda 阿难, 10.65 m): serene youthful monk, flowing kasaya, clasped hands
      - 'bodhisattva'     (Samantabhadra / Manjushri 菩萨, 13.30 m): sinuous S-curve tribhanga sway,
                          tall jeweled chignon crown, beaded garlands 璎珞, sweeping celestial ribbons 帔帛
      - 'heavenly_king'   (Vaisravana / South King 天王, 10.50 m): broad Tang lamellar armor 明光铠,
                          helmet crown, raised right hand holding miniature 5-tier stupa 宝塔, crouching earth demon
      - 'vajrapani'       (North / South Guardian 力士, 10.30 m): dynamic muscular bare-chested warrior twist,
                          bulging pectoral/bicep anatomy, clenched raised fist, billowing martial waist sash
    """
    fig_h = total_h - plinth_h  # Standing statue height above plinth top
    bm = bmesh.new()

    # 1. Sculpted standing body shaft (high-res lofted anatomical & draped silhouette)
    n_th = 64
    n_z = 84
    rings = []

    is_bodhi = archetype == "bodhisattva"
    is_king = archetype == "heavenly_king"
    is_vajra = archetype == "vajrapani"
    is_elder = archetype == "disciple_elder"

    body_top_z = fig_h * (0.80 if not is_bodhi else 0.77)  # Shoulder/neck junction height
    head_base_z = body_top_z - 0.18                        # Deep seamless neck overlap (ZERO gap!)
    head_h = fig_h - head_base_z

    for j in range(n_z + 1):
        t = j / n_z  # 0 feet .. 1 upper neck
        z = t * body_top_z

        # Authentic Tang contrapposto / S-curve sway (X offset) & posture lean (Y offset)
        if is_bodhi:
            cx = mirror_x * 0.28 * math.sin(t * math.pi * 1.25)  # Graceful Tribhanga S-curve!
            cy = 0.08 * math.sin(t * math.pi)
        elif is_vajra:
            cx = mirror_x * 0.36 * math.sin(t * math.pi * 1.20)  # Dynamic muscular warrior stance!
            cy = 0.14 * math.sin(t * math.pi * 0.9)
        elif is_king:
            cx = mirror_x * 0.14 * math.sin(t * math.pi)
            cy = 0.08 * math.sin(t * math.pi)
        elif is_elder:
            cx = -mirror_x * 0.10 * (t ** 1.6)
            cy = 0.18 * (t ** 1.5)  # Slight devotional bow toward Buddha
        else:
            cx = 0.04 * mirror_x * math.sin(t * math.pi)
            cy = 0.06 * math.sin(t * math.pi)

        # Cross-section radii tailored per archetype (fuller, dignified High Tang sculptural volume!)
        if is_bodhi:
            rx = (1.38 - 0.48 * smoothstep(0.0, 0.56, t) + 0.56 * smoothstep(0.56, 0.85, t)) * (1.0 - 0.56 * smoothstep(0.86, 1.0, t))
            ry = (1.06 - 0.30 * smoothstep(0.0, 0.56, t) + 0.26 * smoothstep(0.56, 0.85, t)) * (1.0 - 0.48 * smoothstep(0.86, 1.0, t))
        elif is_king:
            rx = (1.42 - 0.34 * smoothstep(0.05, 0.52, t) + 0.78 * smoothstep(0.54, 0.84, t)) * (1.0 - 0.56 * smoothstep(0.86, 1.0, t))
            ry = (1.12 - 0.20 * smoothstep(0.05, 0.52, t) + 0.36 * smoothstep(0.54, 0.84, t)) * (1.0 - 0.46 * smoothstep(0.86, 1.0, t))
        elif is_vajra:
            rx = (1.45 - 0.42 * smoothstep(0.0, 0.50, t) + 0.86 * smoothstep(0.52, 0.83, t)) * (1.0 - 0.56 * smoothstep(0.86, 1.0, t))
            ry = (1.08 - 0.22 * smoothstep(0.0, 0.50, t) + 0.38 * smoothstep(0.52, 0.83, t)) * (1.0 - 0.46 * smoothstep(0.86, 1.0, t))
        else:
            rx = (1.26 - 0.12 * math.sin(t * math.pi) + 0.26 * smoothstep(0.55, 0.84, t)) * (1.0 - 0.52 * smoothstep(0.85, 1.0, t))
            ry = (1.02 - 0.08 * math.sin(t * math.pi) + 0.16 * smoothstep(0.55, 0.84, t)) * (1.0 - 0.46 * smoothstep(0.85, 1.0, t))

        ring = []
        for i in range(n_th):
            th = -math.pi + 2.0 * math.pi * i / n_th  # 0 = +Y front
            st, ct = math.sin(th), math.cos(th)
            x = rx * st
            y = ry * ct

            # Sculpted archetype surface relief (drapery folds / armor plates / musculature)
            disp = 0.0
            if is_bodhi:
                # Pleated flowing vertical dhoti folds on lower half + graceful diagonal chest garland (璎珞)
                if t < 0.58:
                    disp += 0.075 * math.sin(th * 12.0 + t * 4.5) * smoothstep(0.02, 0.12, t)
                else:
                    # U-draped jeweled garland loop across upper chest!
                    g_z = 0.72 + 0.12 * (st ** 2)
                    disp += 0.09 * gauss(t - g_z, 0.032) * smoothstep(0.0, 0.5, ct)
                    # Sash belt at waist (t ~ 0.56)
                    disp += 0.10 * gauss(t - 0.56, 0.035)
            elif is_king:
                # Tang lamellar armor plates (明光铠): waist belt + breastplate discs + fluted tasset panels
                disp += 0.13 * gauss(t - 0.52, 0.038)  # Armored belt
                if 0.56 < t < 0.82 and ct > 0.1:
                    # Twin circular Tang Ming-guang mirror breastplates!
                    disp += 0.14 * (gauss(abs(st) - 0.36, 0.18) * gauss(t - 0.72, 0.075)) * ct
                if 0.18 < t < 0.50:
                    disp += 0.08 * math.cos(th * 10.0) * smoothstep(0.18, 0.25, t)
            elif is_vajra:
                # Muscular bare warrior torso (bulging pectorals, abs) + billowing tied dhoti skirt below waist!
                if t < 0.50:
                    disp += 0.12 * math.sin(th * 9.0 + t * 6.0)
                    disp += 0.16 * gauss(t - 0.48, 0.042)  # Thick knotted martial waist sash!
                elif ct > 0.05:
                    # Sculpted heroic pectorals & abdominal muscle blocks
                    pecs = 0.16 * gauss(abs(st) - 0.35, 0.22) * gauss(t - 0.75, 0.075)
                    abs_m = 0.08 * gauss(abs(st) - 0.16, 0.14) * (gauss(t - 0.61, 0.045) + gauss(t - 0.54, 0.045))
                    disp += (pecs + abs_m) * smoothstep(0.05, 0.45, ct)
            else:
                # Monastic Kasaya rhythmic diagonal & concentric U-drapery folds
                phi_m = (t * 24.0 + 0.65 * st * (1.0 if not is_elder else -1.0))
                disp += 0.068 * (0.55 * math.sin(phi_m) + 0.22 * math.sin(2.0 * phi_m)) * smoothstep(-0.2, 0.4, ct)

            rl = math.hypot(x, y) + 1e-6
            x += disp * (x / rl)
            y += disp * (y / rl)
            ring.append(bm.verts.new((cx + x, cy + y, z)))
        rings.append(ring)

    for j in range(n_z):
        r0, r1 = rings[j], rings[j + 1]
        for i in range(n_th):
            inext = (i + 1) % n_th
            bm.faces.new((r0[i], r0[inext], r1[inext], r1[i]))
    c_bot = bm.verts.new((0.0, 0.0, 0.0))
    c_top = bm.verts.new((0.0, 0.0, body_top_z))
    for i in range(n_th):
        inext = (i + 1) % n_th
        bm.faces.new((rings[0][inext], rings[0][i], c_bot))
        bm.faces.new((rings[n_z][i], rings[n_z][inext], c_top))

    # 2. Sculpted Tang Head & Crown / Helmet / Shaven Cranium (seamless deep neck root + noble proportions!)
    h_cx = mirror_x * (0.08 if is_bodhi else (0.14 if is_vajra else (-0.08 if is_elder else 0.0)))
    h_cy = 0.18 if is_elder else (0.10 if is_vajra else 0.04)
    h_rx = 0.72 if is_bodhi else (0.68 if (is_king or is_vajra) else 0.62)
    h_ry = h_rx * 1.12

    hn_th, hn_s = 48, 38
    h_rings = []
    for j in range(hn_s + 1):
        u = j / hn_s  # 0 deep inside trapezius .. 1 top of head/crown
        z_h = head_base_z - 0.42 + (head_h + 0.42) * u
        if u < 0.22:
            # Solid Tang neck column seamlessly embedded into shoulders!
            sc = 0.84 - 0.10 * (u / 0.22)
        elif u < 0.72:
            v_f = (u - 0.22) / 0.50
            sc = 0.74 + 0.30 * math.sin(v_f * math.pi)
        else:
            v_c = (u - 0.72) / 0.28
            if is_bodhi:
                # Regal smooth High Tang Bodhisattva jeweled diadem + tall smooth topknot (no mushroom bulge!)
                sc = 0.76 * (1.0 - 0.34 * v_c) * math.sqrt(max(0.02, 1.0 - (max(0.0, (v_c - 0.52) / 0.48)) ** 1.9)) + 0.06 * gauss(v_c - 0.14, 0.12)
            elif is_king:
                # Flared martial Tang helmet crown
                sc = 0.84 * (1.0 - 0.34 * (v_c ** 1.4)) * math.sqrt(max(0.02, 1.0 - (max(0.0, (v_c - 0.58) / 0.42)) ** 2))
            elif is_vajra:
                # Fierce warrior cranium + tied chignon
                sc = 0.78 * math.sqrt(max(0.02, 1.0 - (v_c ** 1.55))) + 0.14 * gauss(v_c - 0.74, 0.16)
            else:
                # Smooth seamless shaven monastic dome (continues directly from u=0.72 sc=0.74!)
                sc = 0.74 * math.sqrt(max(0.02, 1.0 - (v_c ** 1.85)))

        if j == hn_s:
            h_rings.append([bm.verts.new((h_cx, h_cy, head_base_z + head_h))])
            continue

        ring = []
        for i in range(hn_th):
            th = -math.pi + 2.0 * math.pi * i / hn_th
            st, ct = math.sin(th), math.cos(th)
            x = h_rx * sc * st
            y = h_ry * sc * ct
            # Sculpted facial relief (brows, nose, eyes, mouth, crown medallion)
            if ct > 0.15 and 0.18 < u < 0.74:
                fm = smoothstep(0.15, 0.50, ct)
                ax = abs(st)
                # Brow ridge (arched serene vs fierce furrowed V-brow for King/Vajrapani!)
                brow_u = 0.53 - (0.04 * (1.0 - ax * 1.4) if (is_king or is_vajra) else -0.025 * math.sin(ax * 3.0))
                y += 0.095 * gauss(u - brow_u, 0.035) * smoothstep(0.65, 0.15, ax) * fm
                # Nose bridge
                y += 0.19 * gauss(ax, 0.13) * smoothstep(0.56, 0.38, u) * smoothstep(0.32, 0.39, u) * fm
                # Eyes & orbital hollow
                y -= 0.075 * gauss(ax - 0.32, 0.16) * gauss(u - 0.45, 0.045) * fm
                # Mouth
                y += 0.065 * gauss(ax, 0.22) * gauss(u - 0.28, 0.028) * fm
            if is_bodhi and ct > 0.35 and 0.70 < u < 0.92:
                # Ornate front jewel medallion on Bodhisattva crown
                y += 0.14 * gauss(abs(st), 0.22) * gauss(u - 0.80, 0.065) * ct
            ring.append(bm.verts.new((h_cx + x, h_cy + y, z_h)))
        h_rings.append(ring)

    for j in range(hn_s - 1):
        r0, r1 = h_rings[j], h_rings[j + 1]
        for i in range(hn_th):
            inext = (i + 1) % hn_th
            bm.faces.new((r0[i], r0[inext], r1[inext], r1[i]))
    for i in range(hn_th):
        inext = (i + 1) % hn_th
        bm.faces.new((h_rings[hn_s - 1][i], h_rings[hn_s - 1][inext], h_rings[hn_s][0]))

    # 3. Sculpted Archetype Arms (tucked smoothly with deltoid spheres!), Celestial Ribbons, Pagoda Stupa & Crouching Demon!
    sh_z = body_top_z * 0.84
    # Add smooth spherical deltoid caps at both shoulder roots so limbs never show flat cut tops!
    sh_span = 1.28 if (is_king or is_vajra) else (1.08 if is_bodhi else 1.04)
    sh_rad = 0.58 if (is_king or is_vajra) else 0.46
    for sx in (-1.0, 1.0):
        bmesh.ops.create_icosphere(
            bm, subdivisions=2, radius=1.0,
            matrix=Matrix.Translation((sx * sh_span, 0.04, sh_z + 0.05)) @ Matrix.Diagonal((sh_rad, sh_rad * 0.92, sh_rad * 1.05, 1.0))
        )

    if is_bodhi:
        # Graceful Bodhisattva arms + continuous draped celestial scarf (帔帛) connected cleanly to both arms!
        add_sculpted_limb_to_bm(bm, [
            (-mirror_x * 1.05, 0.04, sh_z),
            (-mirror_x * 1.40, 0.25, sh_z - 1.45),
            (-mirror_x * 1.06, 0.88, sh_z - 1.05),
            (-mirror_x * 0.72, 1.08, sh_z - 0.42),
        ], [(0.44, 0.44), (0.36, 0.36), (0.28, 0.26), (0.22, 0.20)], fold_amp=0.022)
        add_sculpted_limb_to_bm(bm, [
            (mirror_x * 1.05, 0.04, sh_z),
            (mirror_x * 1.46, 0.18, sh_z - 1.55),
            (mirror_x * 1.42, 0.44, sh_z - 3.15),
            (mirror_x * 1.18, 0.62, sh_z - 4.05),
        ], [(0.44, 0.44), (0.36, 0.36), (0.28, 0.26), (0.22, 0.20)], fold_amp=0.022)
        # Continuous draped Tang celestial scarf looping smoothly from elbows across front skirt (zero floating ends!)
        ribbon_pts = []
        for k in range(15):
            u_r = -1.0 + 2.0 * (k / 14.0)
            ribbon_pts.append((u_r * 1.38, 0.38 + 0.66 * (1.0 - u_r * u_r), 3.45 + 2.25 * (u_r * u_r)))
        add_sculpted_limb_to_bm(bm, ribbon_pts, [(0.15, 0.10)] * len(ribbon_pts), n_seg=10)

    elif is_king:
        # Heavenly King (多闻天王): right arm raised proudly holding miniature 5-tier Tang Stupa (宝塔)!
        # Left arm planted authoritatively akimbo on hip!
        add_sculpted_limb_to_bm(bm, [
            (-1.45, 0.08, sh_z),
            (-1.92, 0.35, sh_z - 1.35),
            (-1.55, 1.25, sh_z - 0.85),
            (-1.18, 1.58, sh_z - 0.32),
        ], [(0.52, 0.50), (0.44, 0.42), (0.34, 0.32), (0.26, 0.24)], fold_amp=0.03)
        # Left arm akimbo on hip
        add_sculpted_limb_to_bm(bm, [
            (1.45, 0.08, sh_z),
            (2.15, 0.18, sh_z - 1.25),
            (1.85, 0.45, sh_z - 2.45),
            (1.18, 0.52, sh_z - 2.65),
        ], [(0.52, 0.50), (0.44, 0.42), (0.34, 0.32), (0.25, 0.24)], fold_amp=0.03)
        # Miniature 5-tier Tang Stupa/Pagoda held aloft in right palm!
        px, py, pz = -1.16, 1.62, sh_z - 0.12
        for tier in range(5):
            r_t = 0.42 * (1.0 - tier * 0.15)
            z_t = pz + tier * 0.30
            bmesh.ops.create_cone(
                bm, cap_ends=True, cap_tris=False, segments=8,
                radius1=r_t * 1.15, radius2=r_t * 0.72, depth=0.22,
                matrix=Matrix.Translation((px, py, z_t + 0.11))
            )
        # Pagoda spire finial
        bmesh.ops.create_cone(
            bm, cap_ends=True, cap_tris=False, segments=8,
            radius1=0.10, radius2=0.02, depth=0.45,
            matrix=Matrix.Translation((px, py, pz + 1.68))
        )
        # Crouching earth demon / Yaksha trampled at feet (脚踏夜叉)
        bmesh.ops.create_icosphere(
            bm, subdivisions=2, radius=1.0,
            matrix=Matrix.Translation((0.0, 0.72, 0.48)) @ Matrix.Diagonal((1.05, 0.68, 0.48, 1.0))
        )
        bmesh.ops.create_icosphere(
            bm, subdivisions=2, radius=1.0,
            matrix=Matrix.Translation((0.55 * mirror_x, 1.15, 0.62)) @ Matrix.Diagonal((0.40, 0.38, 0.42, 1.0))
        )

    elif is_vajra:
        # Muscular Vajrapani Guardian (金刚力士): inner arm raised in thunderous clenched fist, outer arm flexed downward!
        add_sculpted_limb_to_bm(bm, [
            (-mirror_x * 1.48, 0.12, sh_z),
            (-mirror_x * 2.10, 0.45, sh_z - 0.80),
            (-mirror_x * 1.95, 1.15, sh_z + 0.35),
            (-mirror_x * 1.55, 1.38, sh_z + 0.92),
        ], [(0.54, 0.52), (0.48, 0.46), (0.38, 0.36), (0.36, 0.34)])
        add_sculpted_limb_to_bm(bm, [
            (mirror_x * 1.48, 0.12, sh_z),
            (mirror_x * 2.18, 0.25, sh_z - 1.35),
            (mirror_x * 2.02, 0.72, sh_z - 2.65),
            (mirror_x * 1.45, 0.95, sh_z - 3.10),
        ], [(0.54, 0.52), (0.48, 0.46), (0.38, 0.36), (0.32, 0.30)])

    else:
        # Monastic Disciples (迦叶/阿难): draped sleeves curving gently inward with hands clasped at chest
        for sx in (-1.0, 1.0):
            add_sculpted_limb_to_bm(bm, [
                (sx * 1.12, 0.05, sh_z),
                (sx * 1.36, 0.32, sh_z - 1.45),
                (sx * 0.95, 0.92, sh_z - 1.75),
                (sx * 0.28, 1.16, sh_z - 1.35),
            ], [(0.44, 0.44), (0.40, 0.40), (0.34, 0.32), (0.24, 0.22)], fold_amp=0.03)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    obj.location = Vector((base_pos[0], base_pos[1], plinth_h))
    obj.rotation_euler = Euler((0.0, 0.0, math.radians(rot_z_deg)), "XYZ")
    link_to_col(obj, col)
    obj.data.materials.append(mat_stone)

    # Monolithic sculptural voxel-weld + smooth so head, neck, shoulders, robes & arms read as carved Tang stone!
    rm = obj.modifiers.new(name="MonolithWeld", type="REMESH")
    rm.mode = "VOXEL"
    rm.voxel_size = 0.095
    rm.use_smooth_shade = True
    sm = obj.modifiers.new(name="SculptSmooth", type="SMOOTH")
    sm.factor = 0.5
    sm.iterations = 3
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=rm.name)
    bpy.ops.object.modifier_apply(modifier=sm.name)

    set_smooth(obj)
    return obj


# =============================================================================
# 3. STRATIFIED LONGMEN WEST HILL CLIFF SHELL (framing CAD Nine-Bay datum)
# =============================================================================
def build_stratified_longmen_cliff(col, mat_cliff):
    """
    Creates the dramatic organic stratified limestone cliff mountain embracing
    the 1:1 Fengxian Temple horseshoe alcove — rising above the 24.6 m CAD wall
    and sweeping down both hillside shoulders beside the grand staircase —
    while keeping the interior CAD Nine-Bay beam sockets cleanly unobstructed!
    """
    bm = bmesh.new()

    # Build a high-resolution terrain/cliff mantle wrapping strictly BEHIND the horseshoe alcove
    # and sloping cleanly DOWN below the courtyard in front (+Y > 15 m) so every eastern vista is unobstructed!
    nx, ny = 96, 84
    x_min, x_max = -44.0, 44.0
    y_min, y_max = -22.0, 44.0

    grid = []
    for iy in range(ny + 1):
        y = y_min + (y_max - y_min) * (iy / ny)
        row = []
        for ix in range(nx + 1):
            x = x_min + (x_max - x_min) * (ix / nx)
            ax = abs(x)

            # Interior courtyard & grand staircase corridor stay cleanly below terrace level!
            in_courtyard = (ax < 18.0 and -3.8 < y < 20.6)
            in_stairs = (ax < 6.8 and 19.5 <= y < 44.5)

            if in_courtyard:
                z = -1.6
            elif in_stairs:
                t_st = clamp((y - 19.8) / 16.0, 0.0, 1.0)
                z = -1.8 - 7.0 * t_st
            else:
                dx_out = max(0.0, ax - 17.6)
                dy_back = max(0.0, -3.6 - y)

                if y <= -3.6:
                    # West Hill limestone ridge rising monumentally behind West Wall (Z = 24.6 .. 34.0 m)
                    ridge_h = 24.8 + 7.4 * smoothstep(0.0, 14.0, dy_back) + 1.8 * math.cos(x * 0.09)
                elif y <= 14.6:
                    # Flanking North & South cliffs tapering smoothly down toward open eastern edge!
                    t_wing = clamp((y + 3.6) / 18.2, 0.0, 1.0)
                    wing_h = 24.6 * (1.0 - 0.35 * (t_wing ** 1.6))
                    # Gently drop down right at the eastern mouth (Y = 12..14.6)
                    mouth_drop = smoothstep(11.5, 14.8, y)
                    ridge_h = wing_h * (1.0 - 0.55 * mouth_drop) + 3.6 * smoothstep(0.0, 16.0, dx_out) * (1.0 - 0.65 * mouth_drop)
                else:
                    # Open eastern Yi River hillside slopes — ALWAYS BELOW COURTYARD TERRACE LEVEL (Z <= -0.6 m)!
                    # Slopes gracefully down from flanking cliff toes down to Yi River valley (-9.0 m)!
                    t_east = clamp((y - 14.6) / 29.4, 0.0, 1.0)
                    # Smooth drop from wing toe (Y=14.6, |X|>19) down below 0.0 by Y=19.0!
                    toe_fade = (1.0 - smoothstep(14.6, 20.5, y)) * smoothstep(17.8, 25.0, ax) * 9.5
                    valley_slope = -1.2 - 7.8 * (t_east ** 0.85) + 2.2 * smoothstep(18.0, 40.0, ax) * (1.0 - 0.6 * t_east)
                    ridge_h = valley_slope + toe_fade

                # Keep cliff skin cleanly tucked behind CAD beam-socket interior face
                if ax < 19.6 and -6.2 < y < 15.2:
                    ridge_h = min(ridge_h, 24.5)
                    if ax < 18.0 and y > -3.8:
                        ridge_h = -1.6

                # Crisp horizontal limestone bedding strata & angular karst step ledges (NO smooth balls!)
                strata = 0.52 * math.sin(ridge_h * 1.35 + 0.14 * x) + 0.24 * math.sin(ridge_h * 3.1 - 0.10 * y)
                crag = (
                    0.72 * math.sin(x * 0.27 + y * 0.21) * math.cos(x * 0.17 - y * 0.29)
                    + 0.34 * math.sin(x * 0.68 - y * 0.59)
                )
                z = ridge_h + (strata + crag) * smoothstep(-5.0, 3.0, ridge_h)

            row.append(bm.verts.new((x, y, z)))
        grid.append(row)

    for iy in range(ny):
        for ix in range(nx):
            bm.faces.new((grid[iy][ix], grid[iy][ix + 1], grid[iy + 1][ix + 1], grid[iy + 1][ix]))

    # Continuous weathered stratified limestone cliff brow crowning West Wall (Z = 24.4 .. 26.8 m)
    # Organic continuous geological brow ridge (ZERO castle-battlement cubes or bubble puffs!)
    brow_nx, brow_ny = 48, 8
    brow_grid = []
    for iy in range(brow_ny + 1):
        v = iy / brow_ny
        y_b = -3.18 - 4.2 * v
        row = []
        for ix in range(brow_nx + 1):
            u = -1.0 + 2.0 * (ix / brow_nx)
            x_b = u * 18.6
            # Continuous rugged karst cliff crest profile rising naturally behind wall rim
            edge_lift = smoothstep(0.0, 0.35, v)
            z_b = (
                24.52
                + edge_lift * (1.85 + 0.95 * math.sin(u * 4.2 + 0.7) + 0.45 * math.cos(u * 11.5 - v * 3.0))
                + 0.28 * math.sin(u * 23.0 + v * 9.0)
            )
            row.append(bm.verts.new((x_b, y_b, z_b)))
        brow_grid.append(row)
    for iy in range(brow_ny):
        for ix in range(brow_nx):
            bm.faces.new((brow_grid[iy][ix], brow_grid[iy][ix + 1], brow_grid[iy + 1][ix + 1], brow_grid[iy + 1][ix]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new("Longmen_WestHill_Cliff_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new("Longmen_WestHill_Cliff", mesh)
    link_to_col(obj, col)
    obj.data.materials.append(mat_cliff)
    # Flat-shaded faceted limestone ledges on cliff mountain look rugged & geological!
    return obj


# =============================================================================
# 4. 1.75 m HUMAN VISITOR SCALE REFERENCE SILHOUETTE (Toggleable in WebGL Tour)
# =============================================================================
def build_visitor_scale_reference(col, mat_ref):
    """Places a dignified 1.75 m human visitor figure at (X=-5.5, Y=12.5, Z=0.0) looking up at Vairocana."""
    bm = bmesh.new()
    # Simple clean sculptural museum scale figure (1.75 m exact!)
    # Legs, torso, shoulders, head
    bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=0.14, radius2=0.11, depth=0.84, matrix=Matrix.Translation((-0.11, 0, 0.42)))
    bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=0.14, radius2=0.11, depth=0.84, matrix=Matrix.Translation((+0.11, 0, 0.42)))
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0, matrix=Matrix.Translation((0, 0, 1.14)) @ Matrix.Diagonal((0.23, 0.14, 0.34, 1.0)))
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0, matrix=Matrix.Translation((0, 0.02, 1.63)) @ Matrix.Diagonal((0.105, 0.115, 0.125, 1.0)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new("Visitor_Scale_175cm_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new("Visitor_Scale_175cm", mesh)
    obj.location = Vector((-4.8, 12.2, 0.0))
    link_to_col(obj, col)
    obj.data.materials.append(mat_ref)
    set_smooth(obj)
    return obj


def render_cam(name, loc, target, lens_mm, out_path, col_studio):
    cam_data = bpy.data.cameras.new(name)
    cam_data.lens = lens_mm
    cam_data.clip_start = 0.1
    cam_data.clip_end = 600.0
    cam_obj = bpy.data.objects.new(name, cam_data)
    cam_obj.location = Vector(loc)
    cam_obj.rotation_euler = (Vector(target) - cam_obj.location).to_track_quat("-Z", "Y").to_euler()
    link_to_col(cam_obj, col_studio)
    bpy.context.scene.camera = cam_obj
    bpy.context.scene.render.filepath = out_path
    bpy.ops.render.render(write_still=True)


def main():
    # Use live Stage 1 scene if already open (avoid resetting GUI context via open_mainfile)
    if "Vairocana_Head_Neck" not in bpy.data.objects:
        bpy.ops.wm.open_mainfile(filepath=STAGE1_BLEND)

    # Remove any prior Stage 2 objects so script is cleanly re-runnable
    for old_name in [
        "CAD_Fengxian_Courtyard_Stairs", "CAD_NineBay_Cliff_Datum",
        "Mandorla_Tang_Relief_Ornaments", "Longmen_WestHill_Cliff",
        "Visitor_Scale_175cm",
        "Attendant_01_Kasyapa_Elder", "Attendant_02_Ananda_Youth",
        "Attendant_03_Samantabhadra_Bodhi", "Attendant_04_Manjushri_Bodhi",
        "Attendant_05_Vaisravana_King_N", "Attendant_06_Vajrapani_North",
        "Attendant_07_HeavenlyKing_South", "Attendant_08_Vajrapani_South",
    ]:
        if old_name in bpy.data.objects:
            bpy.data.objects.remove(bpy.data.objects[old_name], do_unlink=True)

    col_cad = get_or_create_collection("CAD_Architecture")
    col_hero = get_or_create_collection("Vairocana_Hero")
    col_cliff = get_or_create_collection("Fengxian_Cliff")
    col_att = get_or_create_collection("Attendants")
    col_ref = get_or_create_collection("Scale_Reference_Visitor")
    col_studio = get_or_create_collection("Lighting_Studio")

    mat_stone = bpy.data.materials.get("Longmen_Limestone_Clay")
    if mat_stone and mat_stone.use_nodes:
        bsdf_s = next((n for n in mat_stone.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if bsdf_s:
            bsdf_s.inputs["Base Color"].default_value = (0.34, 0.31, 0.27, 1.0)
            bsdf_s.inputs["Roughness"].default_value = 0.78
    # Slightly darker geological limestone tone for mountain cliff & courtyard contrast
    mat_cliff = bpy.data.materials.new("Longmen_Cliff_Clay")
    mat_cliff.use_nodes = True
    bsdf = next(n for n in mat_cliff.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (0.22, 0.21, 0.19, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.88

    mat_ref = bpy.data.materials.new("Scale_Visitor_Accent")
    mat_ref.use_nodes = True
    bsdf_ref = next(n for n in mat_ref.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf_ref.inputs["Base Color"].default_value = (0.78, 0.26, 0.18, 1.0)

    # 1. Import CAD Courtyard, Grand Staircase & Nine-Bay Cliff Datum (1:1 m scale)
    import_cad_stl(
        os.path.join(CAD_EXPORT_DIR, "cad_courtyard_stairs.stl"),
        "CAD_Fengxian_Courtyard_Stairs", col_cad, mat_cliff, scale=0.001
    )
    import_cad_stl(
        os.path.join(CAD_EXPORT_DIR, "cad_cliff_ninebay_datum.stl"),
        "CAD_NineBay_Cliff_Datum", col_cad, mat_cliff, scale=0.001
    )

    # 2. Build Ornate Carved Relief Mandorla (Lotus Ring, Pearls, 7 Transformation Buddhas, 54 Flame Tongues)
    build_mandorla_ornaments(col_hero, mat_stone)

    # 3. Build All 8 Colossal Flanking Statues facing INWARD into the Fengxian courtyard!
    # Right-hand rule around +Z: local +Y rotates to -X at +90 deg, and to +X at -90 deg!
    attendant_specs = [
        ("Attendant_01_Kasyapa_Elder",       "disciple_elder", (+7.5,  -0.45), +10.0, 10.65, 1.38, +1.0),
        ("Attendant_02_Ananda_Youth",        "disciple_young", (-7.5,  -0.45), -10.0, 10.65, 1.38, -1.0),
        ("Attendant_03_Samantabhadra_Bodhi", "bodhisattva",    (+12.5, +0.90), +22.0, 13.30, 1.55, +1.0),
        ("Attendant_04_Manjushri_Bodhi",     "bodhisattva",    (-12.5, +0.90), -22.0, 13.30, 1.55, -1.0),
        ("Attendant_05_Vaisravana_King_N",   "heavenly_king",  (+15.1, +6.80), +82.0, 10.50, 1.45, +1.0),
        ("Attendant_06_Vajrapani_North",     "vajrapani",      (+15.1, +12.60),+85.0, 10.30, 1.35, +1.0),
        ("Attendant_07_HeavenlyKing_South",  "heavenly_king",  (-15.1, +6.80), -82.0, 10.50, 1.45, -1.0),
        ("Attendant_08_Vajrapani_South",     "vajrapani",      (-15.1, +12.60),-85.0, 10.30, 1.35, -1.0),
    ]
    for nm, arch, pos, rotz, th, ph, mx in attendant_specs:
        build_attendant_statue(nm, arch, pos, rotz, th, ph, col_att, mat_stone, mirror_x=mx)

    # 4. Build Stratified Longmen West Hill Cliff Mantle
    build_stratified_longmen_cliff(col_cliff, mat_cliff)

    # 5. Build Toggleable 1.75 m Visitor Scale Reference
    build_visitor_scale_reference(col_ref, mat_ref)

    # Configure fast Cycles GPU panoramic verification renders
    scene = bpy.context.scene
    scene.cycles.samples = 28
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.view_settings.exposure = -0.35

    # Render 3 iconic Fengxian Temple verification shots!
    # Shot A: Human-eye 1.7 m upward awe-inspiring view from top of Grand Staircase!
    render_cam(
        "Cam_Check_HumanEye_Stairs", (0.0, 21.5, 1.75), (0.0, 0.8, 10.8), 26.0,
        os.path.join(RENDER_DIR, "stage2_01_human_eye_panorama.png"), col_studio
    )
    # Shot B: Dramatic 3/4 Elevated Aerial Amphitheater view showing all 9 statues, Nine-Bay sockets & stairs!
    render_cam(
        "Cam_Check_Amphitheater_Aerial", (-19.0, 31.0, 16.5), (1.0, 3.5, 8.2), 28.0,
        os.path.join(RENDER_DIR, "stage2_02_amphitheater_aerial.png"), col_studio
    )
    # Shot C: Close-up of Vairocana + Carved Flame Mandorla + Flanking Kasyapa/Ananda & Bodhisattvas
    render_cam(
        "Cam_Check_Mandorla_Ensemble", (10.5, 22.5, 11.2), (0.0, 0.5, 10.2), 34.0,
        os.path.join(RENDER_DIR, "stage2_03_mandorla_ensemble.png"), col_studio
    )

    bpy.ops.wm.save_as_mainfile(filepath=STAGE2_BLEND)

    total_polys = sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH")
    return {
        "status": "ok",
        "total_mesh_objects": sum(1 for o in bpy.data.objects if o.type == "MESH"),
        "total_polygons": total_polys,
        "attendants_count": len(col_att.objects),
        "blend_path": STAGE2_BLEND,
    }


if __name__ == "__main__":
    print(main())

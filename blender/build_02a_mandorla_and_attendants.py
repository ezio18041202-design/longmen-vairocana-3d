"""
Longmen Grottoes — Fengxian Temple (奉先寺)
MASTER EDITION — Stage 2A: Ornate Tang Mandorla Relief + Eight High-Craft Colossal Attendants

Replaces blurry low-detail placeholders with true museum-grade sculptural carving:
  1. Mandorla Relief (头光与身光大背光):
     - Concentric molded architectural halo torus rings
     - 24 double-rimmed carved lotus petals with raised central midribs
     - Continuous swept calligraphic Tang honeysuckle scroll arabesques (忍冬卷草连续浮雕, ZERO bead-worms!)
     - 7 finely sculpted miniature seated Transformation Buddhas (七化佛) in pointed lotus niches
     - 2 sculpted flying Tang celestial Apsaras (飞天) with billowing ribbons
     - Double-layered calligraphic S-curve Tang cloud-flame tongues (双层流云火焰纹)
  2. All 8 Flanking Colossal Tang Statues (NO coarse voxel melting!):
     - Dedicated crisp 96x80 analytically sculpted faces per archetype (aged austere Kasyapa,
       youthful serene Ananda, royal jeweled Bodhisattvas, fierce armored Heavenly Kings,
       roaring muscular Vajrapani Guardians)
     - Ornate 5-leaf Bodhisattva crowns, beaded Yingluo garlands & jade waist ring, continuous
       draped celestial shawl ribbons, Tang Ming-Guang lamellar armor plates & breastplate mirrors,
       5-tier octagonal upturned-eave Tang stupa pagoda, sculpted crouching earth yakshas,
       and heroic Vajrapani warrior musculature!
"""

import math
import os
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler

PROJECT_DIR = r"C:\Users\Ezio\.gemini\antigravity\scratch\longmen-vairocana-3d"
RENDER_DIR = os.path.join(PROJECT_DIR, "renders")
STAGE1_BLEND = os.path.join(PROJECT_DIR, "blender", "master_stage1_vairocana.blend")
STAGE2A_BLEND = os.path.join(PROJECT_DIR, "blender", "master_stage2a_statues.blend")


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


def add_swept_tube(bm, pts, rads, n_seg=12, y_squash=1.0, closed_loop=False):
    """Appends a crisp sculpted swept tube/scroll/limb to bmesh `bm`."""
    m = len(pts)
    if m < 2:
        return
    rings = []
    for idx, (pt, r) in enumerate(zip(pts, rads)):
        p = Vector(pt)
        rx, ry = (r, r) if isinstance(r, (int, float)) else r
        if closed_loop:
            tang = (Vector(pts[(idx + 1) % m]) - Vector(pts[(idx - 1) % m])).normalized()
        elif idx == 0:
            tang = (Vector(pts[1]) - p).normalized()
        elif idx == m - 1:
            tang = (p - Vector(pts[idx - 1])).normalized()
        else:
            tang = (Vector(pts[idx + 1]) - Vector(pts[idx - 1])).normalized()
        up = Vector((0, 1, 0)) if abs(tang.dot(Vector((0, 0, 1)))) > 0.92 else Vector((0, 0, 1))
        bn = tang.cross(up).normalized()
        nm = bn.cross(tang).normalized()
        ring = []
        for k in range(n_seg):
            a = 2.0 * math.pi * k / n_seg
            v = p + bn * (rx * math.cos(a)) + nm * (ry * math.sin(a))
            if y_squash != 1.0:
                v.y = p.y + (v.y - p.y) * y_squash
            ring.append(bm.verts.new(v))
        rings.append(ring)

    n_steps = m if closed_loop else m - 1
    for j in range(n_steps):
        r0 = rings[j]
        r1 = rings[(j + 1) % m]
        for k in range(n_seg):
            kn = (k + 1) % n_seg
            bm.faces.new((r0[k], r0[kn], r1[kn], r1[k]))
    if not closed_loop:
        c0 = bm.verts.new(Vector(pts[0]))
        c1 = bm.verts.new(Vector(pts[-1]))
        for k in range(n_seg):
            kn = (k + 1) % n_seg
            bm.faces.new((rings[0][kn], rings[0][k], c0))
            bm.faces.new((rings[-1][k], rings[-1][kn], c1))


# =============================================================================
# 1. MASTERPIECE CARVED TANG MANDORLA (莲瓣头光 + 连续忍冬卷草 + 七化佛 + 飞天 + 流云火焰)
# =============================================================================
def build_master_mandorla_ornaments(col, mat_stone):
    bm = bmesh.new()
    y_base = -2.26
    hc_z = 15.10

    # 1a. Molded Concentric Architectural Halo Torus Rings (crisp Tang relief borders!)
    for r_ring, tube_r, y_off in [
        (1.62, 0.085, 0.14),
        (2.58, 0.095, 0.10),
        (3.38, 0.105, 0.02),
        (4.36, 0.110, -0.06),
    ]:
        pts = []
        for k in range(72):
            ang = 2.0 * math.pi * k / 72
            px = r_ring * math.cos(ang)
            pz = hc_z + r_ring * math.sin(ang)
            pts.append((px, y_base + y_off, pz))
        add_swept_tube(bm, pts, [(tube_r, tube_r * 0.7)] * len(pts), n_seg=10, closed_loop=True)

    # Elliptical Body Aureole molded border rings (RX=5.45, RZ=7.85 & RX=6.28, RZ=8.82)
    for rx_e, rz_e, tr, y_off in [
        (4.58, 6.75, 0.10, -0.14),
        (5.52, 7.90, 0.11, -0.24),
        (6.32, 8.86, 0.12, -0.34),
    ]:
        pts = []
        for k in range(64):
            ang = math.radians(-105.0 + 210.0 * k / 63.0)
            px = rx_e * math.sin(ang)
            pz = 10.85 + rz_e * math.cos(ang)
            if pz >= 4.28:
                pts.append((px, y_base + y_off, pz))
        add_swept_tube(bm, pts, [(tr, tr * 0.72)] * len(pts), n_seg=10, closed_loop=False)

    # 1b. 24 Double-Rimmed Carved Head-Nimbus Lotus Petals with Raised Central Midrib!
    for k in range(24):
        ang = 2.0 * math.pi * k / 24
        ca, sa = math.cos(ang), math.sin(ang)
        res_u, res_v = 10, 8
        p_grid = []
        for iu in range(res_u + 1):
            u = iu / res_u
            r = 1.66 + 0.88 * u
            w_half = 0.24 * (math.sin(u * math.pi) ** 0.70)
            thick = 0.24 * (math.sin(u * math.pi) ** 0.55) + 0.04
            row = []
            for iv in range(res_v + 1):
                v = -1.0 + 2.0 * (iv / res_v)
                # Double-rimmed bevelled Tang lotus petal + raised crisp central vein!
                rim_bump = 0.045 * gauss(abs(v) - 0.72, 0.14)
                midrib = 0.055 * gauss(v, 0.16) * math.sin(u * math.pi)
                prof_y = thick * math.sqrt(max(0.0, 1.0 - v * v)) + rim_bump + midrib
                px = r * ca - (w_half * v) * sa
                pz = hc_z + r * sa + (w_half * v) * ca
                row.append(bm.verts.new((px, y_base + 0.12 + prof_y, pz)))
            p_grid.append(row)
        for iu in range(res_u):
            for iv in range(res_v):
                bm.faces.new((p_grid[iu][iv], p_grid[iu + 1][iv], p_grid[iu + 1][iv + 1], p_grid[iu][iv + 1]))

    # 1c. CONTINUOUS SWEPT CALLIGRAPHIC TANG HONEYSUCKLE SCROLL ARABESQUES (忍冬卷草连续浮雕!)
    # Sweeping sinusoidal stem + curled spiral leaf tendrils along R = 2.98 m & R = 3.86 m!
    for r_band, n_waves, y_off, stem_r in [
        (2.98, 12, 0.05, 0.068),
        (3.88, 14, -0.02, 0.075),
    ]:
        # Continuous undulating main vine stem
        stem_pts = []
        stem_rads = []
        n_st = 140
        for s in range(n_st):
            ang = math.radians(-30.0 + 240.0 * s / (n_st - 1))
            r_loc = r_band + 0.24 * math.sin(ang * n_waves)
            px = r_loc * math.cos(ang)
            pz = hc_z + r_loc * math.sin(ang)
            if pz > 10.6:
                stem_pts.append((px, y_base + y_off, pz))
                stem_rads.append((stem_r, stem_r * 0.72))
        add_swept_tube(bm, stem_pts, stem_rads, n_seg=8, closed_loop=False)

        # Calligraphic curled honeysuckle spiral leaf fronds sprouting at every wave crest!
        for w in range(n_waves * 2):
            ang0 = math.radians(-20.0 + 220.0 * w / (n_waves * 2 - 1))
            side_dir = 1.0 if (w % 2 == 0) else -1.0
            r0 = r_band + 0.14 * side_dir
            cx0 = r0 * math.cos(ang0)
            cz0 = hc_z + r0 * math.sin(ang0)
            if cz0 < 11.2:
                continue
            # Build logarithmic spiral curl frond (7 pts tapering smoothly to a curled tip!)
            f_pts = []
            f_rads = []
            for p_i in range(8):
                u = p_i / 7.0
                phi = ang0 + side_dir * (u * 2.8)
                rad_sp = 0.20 * (1.0 - 0.65 * u)
                fx = cx0 + rad_sp * math.cos(phi)
                fz = cz0 + rad_sp * math.sin(phi)
                f_pts.append((fx, y_base + y_off + 0.03 * (1.0 - u), fz))
                f_rads.append((stem_r * (0.95 - 0.72 * u), stem_r * 0.65 * (0.95 - 0.72 * u)))
            add_swept_tube(bm, f_pts, f_rads, n_seg=6, closed_loop=False)

    # 1d. 7 HIGH-CRAFT MINIATURE SEATED TRANSFORMATION BUDDHAS (七化佛 in pointed niches!)
    for deg in (-66, -44, -22, 0, 22, 44, 66):
        rad = math.radians(deg)
        bx = 5.02 * math.sin(rad)
        bz = 10.85 + 7.40 * math.cos(rad)
        by = y_base - 0.14
        # Pointed Tang lotus-arch niche frame behind each Transformation Buddha
        n_pts = []
        for k in range(21):
            u = -1.0 + 2.0 * k / 20.0
            nx = bx + 0.48 * math.sin(u * math.pi * 0.85)
            nz = bz + 0.05 + 0.68 * math.cos(u * math.pi * 0.5) - 0.18 * (u * u)
            n_pts.append((nx, by + 0.04, nz))
        add_swept_tube(bm, n_pts, [(0.055, 0.055)] * len(n_pts), n_seg=7)
        # Miniature lotus throne + Padmasana knees + draped torso + shoulders + serene head + ushnisha
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0, matrix=Matrix.Translation((bx, by + 0.14, bz - 0.34)) @ Matrix.Diagonal((0.36, 0.16, 0.10, 1.0)))
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0, matrix=Matrix.Translation((bx, by + 0.22, bz - 0.18)) @ Matrix.Diagonal((0.35, 0.20, 0.14, 1.0)))
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0, matrix=Matrix.Translation((bx, by + 0.20, bz + 0.07)) @ Matrix.Diagonal((0.23, 0.17, 0.23, 1.0)))
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0, matrix=Matrix.Translation((bx, by + 0.22, bz + 0.37)) @ Matrix.Diagonal((0.12, 0.12, 0.14, 1.0)))
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0, matrix=Matrix.Translation((bx, by + 0.21, bz + 0.51)) @ Matrix.Diagonal((0.06, 0.06, 0.06, 1.0)))

    # 1e. 2 SCULPTED FLYING CELESTIAL APSARAS (唐代飞天浮雕) soaring symmetrically in upper spandrels!
    for side in (-1.0, +1.0):
        ax0, az0 = side * 3.75, 17.55
        ay0 = y_base - 0.10
        # Graceful arched flying body swooping inward toward Buddha's crown
        aps_pts = [
            (ax0 + side * 1.10, ay0 + 0.10, az0 + 0.65),  # Trailing skirt/feet
            (ax0 + side * 0.55, ay0 + 0.16, az0 + 0.18),  # Arched waist
            (ax0,               ay0 + 0.20, az0 - 0.02),  # Chest
            (ax0 - side * 0.42, ay0 + 0.22, az0 + 0.16),  # Head & high chignon
        ]
        add_swept_tube(bm, aps_pts, [(0.14, 0.10), (0.20, 0.14), (0.24, 0.16), (0.16, 0.15)], n_seg=10)
        # Fluttering long Tang celestial ribbons sweeping gracefully behind the Apsara!
        for r_off in (-0.25, +0.28):
            rib = []
            for k in range(12):
                u = k / 11.0
                rx = (ax0 - side * 0.15) + side * (u * 2.15)
                rz = (az0 + r_off) + 0.45 * math.sin(u * math.pi * 1.8) + 0.55 * u
                rib.append((rx, ay0 + 0.08, rz))
            add_swept_tube(bm, rib, [(0.055 * (1.0 - 0.5 * k / 11.0), 0.04)] * 12, n_seg=6)

    # 1f. DOUBLE-LAYERED CALLIGRAPHIC S-CURVE TANG CLOUD-FLAME TONGUES (双层流云火焰纹!)
    for layer_idx, (n_fl, rx_b, rz_b, len_sc, w_sc, y_off) in enumerate([
        (46, 6.26, 8.80, 1.38, 0.28, -0.36),   # Outer bold calligraphic flames
        (38, 5.75, 8.20, 0.92, 0.20, -0.26),   # Inner secondary swirling cloud-flames
    ]):
        for k in range(n_fl):
            u_f = -1.0 + 2.0 * (k / (n_fl - 1))
            ang = u_f * math.radians(102.0)
            sx, cz = math.sin(ang), math.cos(ang)
            bx = rx_b * sx
            bz = 10.85 + rz_b * cz
            if bz < 4.55:
                continue
            nx, nz = sx / rx_b, cz / rz_b
            nl = math.hypot(nx, nz) + 1e-6
            nx, nz = nx / nl, nz / nl
            # Upward sweeping tangent toward crown apex
            tx, tz = (-nz, nx) if u_f >= 0 else (nz, -nx)
            if tz < 0:
                tx, tz = -tx, -tz

            f_len = len_sc * (0.88 + 0.36 * (1.0 - abs(u_f)) + 0.18 * (k % 2))
            f_pts = []
            f_rads = []
            for si in range(9):
                s = si / 8.0
                # Graceful Tang calligraphic S-wave lick curling gently UPWARD!
                swave = 0.28 * math.sin(s * math.pi * 1.9 + layer_idx * 1.1)
                out_d = (s ** 0.85) * f_len * 0.58 + swave * 0.24
                up_d = (s ** 1.35) * f_len * 0.82 + swave * 0.30
                px = bx + nx * out_d + tx * up_d
                pz = bz + nz * out_d + tz * up_d
                py = y_base + y_off + 0.10 * (1.0 - 0.5 * s)
                r_loc = w_sc * (1.0 - s * 0.92) * (0.65 + 0.40 * math.sin(s * math.pi + 0.2))
                f_pts.append((px, py, pz))
                f_rads.append((r_loc, r_loc * 0.58))
            add_swept_tube(bm, f_pts, f_rads, n_seg=8, closed_loop=False)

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
# 2. HIGH-CRAFT ANALYTICAL TANG HEAD SCULPTOR FOR ATTENDANTS (NO BLURRY MELTING!)
# =============================================================================
def eval_catmull_chain(ctrl_pts, ctrl_rads, samples_per_seg=4):
    """Smoothly interpolates a sparse limb/ribbon control polyline into silky organic curves."""
    pts = [Vector(p) for p in ctrl_pts]
    rads = [r if isinstance(r, tuple) else (r, r) for r in ctrl_rads]
    m = len(pts)
    if m < 2:
        return ctrl_pts, rads
    out_p, out_r = [], []
    for i in range(m - 1):
        p0 = pts[max(0, i - 1)]
        p1 = pts[i]
        p2 = pts[i + 1]
        p3 = pts[min(m - 1, i + 2)]
        r1, r2 = rads[i], rads[i + 1]
        steps = samples_per_seg if i < m - 2 else samples_per_seg + 1
        for k in range(steps):
            t = k / samples_per_seg
            t2, t3 = t * t, t * t * t
            pos = 0.5 * (
                (2.0 * p1)
                + (-p0 + p2) * t
                + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * t2
                + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * t3
            )
            rr = (r1[0] * (1.0 - t) + r2[0] * t, r1[1] * (1.0 - t) + r2[1] * t)
            out_p.append(pos)
            out_r.append(rr)
    return out_p, out_r


def add_smooth_limb(bm, ctrl_pts, ctrl_rads, n_seg=18, samples_per_seg=4, fold_amp=0.0):
    pts, rads = eval_catmull_chain(ctrl_pts, ctrl_rads, samples_per_seg=samples_per_seg)
    if fold_amp > 0.0:
        m = len(pts)
        rads = [
            (rx + fold_amp * math.sin(i / max(1, m - 1) * 18.0), ry + fold_amp * math.sin(i / max(1, m - 1) * 18.0))
            for i, (rx, ry) in enumerate(rads)
        ]
    add_swept_tube(bm, pts, rads, n_seg=n_seg, closed_loop=False)


def add_sculpted_fist_or_hand(bm, pos, rot_deg, scale=1.0, is_fist=True):
    """Adds a clean articulated sculpted Tang hand or clenched warrior fist (zero raw flat tube cut!)."""
    mat = Matrix.Translation(pos) @ Euler([math.radians(a) for a in rot_deg], "XYZ").to_matrix().to_4x4()
    if is_fist:
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0, matrix=mat @ Matrix.Diagonal((0.26 * scale, 0.24 * scale, 0.30 * scale, 1.0)))
        # Sculpted curled knuckles & thumb wrap
        for fi in range(4):
            fx = (-0.15 + fi * 0.10) * scale
            bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0, matrix=mat @ Matrix.Translation((fx, 0.14 * scale, 0.12 * scale)) @ Matrix.Diagonal((0.065 * scale, 0.10 * scale, 0.11 * scale, 1.0)))
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0, matrix=mat @ Matrix.Translation((0.18 * scale, 0.18 * scale, 0.02 * scale)) @ Matrix.Diagonal((0.11 * scale, 0.075 * scale, 0.08 * scale, 1.0)))
    else:
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0, matrix=mat @ Matrix.Diagonal((0.22 * scale, 0.11 * scale, 0.26 * scale, 1.0)))
        for fi, fl in enumerate([0.24, 0.28, 0.26, 0.20]):
            fx = (-0.14 + fi * 0.095) * scale
            bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0, matrix=mat @ Matrix.Translation((fx, 0.02 * scale, (0.24 + fl * 0.45) * scale)) @ Matrix.Diagonal((0.045 * scale, 0.042 * scale, fl * 0.55 * scale, 1.0)))
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0, matrix=mat @ Matrix.Translation((0.20 * scale, 0.05 * scale, 0.08 * scale)) @ Matrix.Diagonal((0.055 * scale, 0.05 * scale, 0.14 * scale, 1.0)))


def append_crisp_tang_head(bm, archetype, head_center_xyz, head_h, head_rx, mirror_x=1.0):
    """
    Appends a crisp 88x72 analytically sculpted Tang head + sculpted ears + ornate
    archetype crown / winged martial helmet / warrior topknot directly to `bm`!
    """
    cx, cy, z_base = head_center_xyz
    is_bodhi = archetype == "bodhisattva"
    is_king = archetype == "heavenly_king"
    is_vajra = archetype == "vajrapani"
    is_elder = archetype == "disciple_elder"

    n_th, n_s = 88, 72
    rings = []
    # Keep generous smooth cranial dome for ALL archetypes (especially shaven Disciples -> 0.72, NOT 0.94!)
    face_top_u = 0.64 if is_bodhi else (0.68 if is_king else (0.72 if is_vajra else 0.70))

    for j in range(n_s + 1):
        u = j / n_s  # 0 neck root .. 1 crown apex
        z = z_base + head_h * u

        # Sculpted head-to-crown silhouette with smooth spherical cranium!
        if u < 0.18:
            un = u / 0.18
            rx = head_rx * (0.80 - 0.10 * un)
            ry = head_rx * (0.78 - 0.06 * un)
        elif u < face_top_u:
            vf = (u - 0.18) / (face_top_u - 0.18)
            if vf < 0.52:
                sc = 0.68 + 0.34 * (math.sin((vf / 0.52) * math.pi * 0.5) ** 0.75)
            else:
                vt = (vf - 0.52) / 0.48
                sc = 1.02 - 0.14 * (vt ** 1.6)
            rx = head_rx * sc
            ry = head_rx * sc * 1.12
        else:
            vc = (u - face_top_u) / max(1e-4, 1.0 - face_top_u)
            if is_bodhi:
                diadem = 0.20 * gauss(vc - 0.16, 0.12)
                chignon = 0.60 * math.sqrt(max(0.01, 1.0 - (max(0.0, (vc - 0.32) / 0.68)) ** 1.9))
                sc = max(0.03, chignon + diadem + 0.28 * (1.0 - smoothstep(0.0, 0.42, vc)))
            elif is_king:
                brim = 0.22 * gauss(vc - 0.12, 0.10)
                dome = 0.88 * math.sqrt(max(0.01, 1.0 - (vc ** 1.85)))
                sc = max(0.03, dome + brim)
            elif is_vajra:
                bun = 0.26 * gauss(vc - 0.76, 0.16)
                dome = 0.88 * math.sqrt(max(0.01, 1.0 - (vc ** 1.75)))
                sc = max(0.03, dome + bun)
            else:
                # Smooth authentic spherical shaven monastic head!
                sc = 0.88 * math.sqrt(max(0.01, 1.0 - (vc ** 1.95)))
            rx = head_rx * sc
            ry = head_rx * sc * 1.08

        if j == n_s:
            rings.append([bm.verts.new((cx, cy, z_base + head_h))])
            continue

        ring = []
        for i in range(n_th):
            th = -math.pi + 2.0 * math.pi * i / n_th  # 0 = +Y front
            st, ct = math.sin(th), math.cos(th)
            x = rx * st
            y = ry * ct

            # CRISP ANALYTICAL FACIAL SCULPTURE PER ARCHETYPE!
            if ct > 0.08 and 0.16 < u < face_top_u + 0.06:
                fm = smoothstep(0.08, 0.45, ct)
                vf = (u - 0.16) / (face_top_u - 0.16)  # 0 chin .. 1 hairline
                ax = abs(st)

                # Cheekbones (full Tang oval for Bodhi/Ananda; gaunt ascetic hollows for Elder Kasyapa; rugged warrior cheeks for King/Vajra!)
                if is_elder:
                    y -= 0.065 * head_rx * gauss(ax - 0.44, 0.20) * gauss(vf - 0.34, 0.14) * fm
                    y += 0.075 * head_rx * gauss(ax - 0.50, 0.18) * gauss(vf - 0.54, 0.12) * fm
                else:
                    y += 0.085 * head_rx * gauss(ax - 0.46, 0.24) * gauss(vf - 0.44, 0.16) * fm

                # Orbital bowls
                y -= 0.115 * head_rx * gauss(ax - 0.34, 0.18) * gauss(vf - 0.62, 0.10) * fm

                # Eyebrows (serene high crescent arches vs FIERCE furrowed V-brows for King/Vajrapani!)
                if is_king or is_vajra:
                    brow_v = 0.72 + 0.10 * (ax - 0.15)  # Angry inward V-scowl!
                    y += 0.125 * head_rx * gauss(vf - brow_v, 0.042) * smoothstep(0.72, 0.12, ax) * fm
                    # Glaring bulging warrior eyes!
                    y += 0.095 * head_rx * gauss(ax - 0.34, 0.12) * gauss(vf - 0.59, 0.045) * fm
                    y -= 0.055 * head_rx * gauss(ax - 0.34, 0.11) * gauss(vf - 0.585, 0.018) * fm
                else:
                    brow_v = 0.75 - 0.10 * ((ax - 0.36) / 0.36) ** 2
                    y += 0.088 * head_rx * gauss(vf - brow_v, 0.036) * smoothstep(0.72, 0.14, ax) * fm
                    # Serene downcast almond eyelids!
                    y += 0.075 * head_rx * gauss(ax - 0.34, 0.15) * gauss(vf - 0.62, 0.036) * fm
                    y -= 0.068 * head_rx * gauss(ax - 0.34, 0.14) * gauss(vf - 0.585, 0.018) * fm

                # Sculpted Classical Tang Nose + Nostril Wings!
                nv = clamp((0.70 - vf) / 0.30, 0.0, 1.0)
                if 0.32 < vf < 0.74 and ax < 0.38:
                    lp = smoothstep(0.74, 0.64, vf) * (0.4 + 0.6 * nv) if vf >= 0.41 else smoothstep(0.33, 0.41, vf)
                    y += (
                        0.28 * head_rx * lp * gauss(ax, 0.095 + 0.05 * nv)
                        + 0.095 * head_rx * gauss(ax - 0.15, 0.065) * gauss(vf - 0.39, 0.042)
                        - 0.055 * head_rx * gauss(ax - 0.09, 0.038) * gauss(vf - 0.355, 0.020)
                    ) * fm

                # Mouth (serene smiling Tang lips vs stern clenched/roaring warrior mouth!)
                if 0.14 < vf < 0.34 and ax < 0.45:
                    if is_vajra:
                        # Dramatic roaring guardian mouth!
                        y -= 0.11 * head_rx * gauss(ax, 0.18) * gauss(vf - 0.23, 0.042) * fm
                        y += 0.08 * head_rx * gauss(ax, 0.24) * (gauss(vf - 0.28, 0.024) + gauss(vf - 0.17, 0.024)) * fm
                    elif is_king:
                        # Stern downturned martial mouth
                        mv = 0.24 - 0.03 * (ax / 0.28) ** 2
                        y += 0.085 * head_rx * gauss(ax, 0.22) * (gauss(vf - (mv + 0.025), 0.022) + gauss(vf - (mv - 0.028), 0.026)) * fm
                        y -= 0.055 * head_rx * gauss(ax, 0.24) * gauss(vf - mv, 0.014) * fm
                    else:
                        # Serene smiling Tang mouth!
                        mv = 0.24 + 0.024 * (ax / 0.26) ** 2
                        y += 0.085 * head_rx * gauss(ax, 0.20) * (gauss(vf - (mv + 0.024), 0.022) + gauss(vf - (mv - 0.030), 0.026)) * fm
                        y -= 0.055 * head_rx * gauss(ax, 0.22) * gauss(vf - mv, 0.013) * fm

            # Crown / Helmet relief carvings!
            if u > face_top_u:
                vc = (u - face_top_u) / max(1e-4, 1.0 - face_top_u)
                if is_bodhi and vc < 0.55:
                    # 5-petal Tang Jeweled Crown (五叶宝冠) + beaded diadem band!
                    petal_w = 0.14 * head_rx * (0.5 + 0.5 * math.cos(th * 5.0)) * gauss(vc - 0.22, 0.16)
                    medallion = 0.16 * head_rx * gauss(abs(st), 0.18) * gauss(vc - 0.28, 0.12) * smoothstep(0.3, 0.8, ct)
                    rl = math.hypot(x, y) + 1e-6
                    x += (petal_w + medallion) * (x / rl)
                    y += (petal_w + medallion) * (y / rl)
                elif is_king and vc < 0.45:
                    # Ornate martial helmet brim & side wings
                    wing = 0.16 * head_rx * gauss(abs(abs(th) - 1.45), 0.35) * gauss(vc - 0.22, 0.14)
                    rl = math.hypot(x, y) + 1e-6
                    x += wing * (x / rl)
                    y += wing * (y / rl)

            ring.append(bm.verts.new((cx + x, cy + y, z)))
        rings.append(ring)

    for j in range(n_s - 1):
        r0, r1 = rings[j], rings[j + 1]
        for i in range(n_th):
            inext = (i + 1) % n_th
            bm.faces.new((r0[i], r0[inext], r1[inext], r1[i]))
    for i in range(n_th):
        inext = (i + 1) % n_th
        bm.faces.new((rings[n_s - 1][i], rings[n_s - 1][inext], rings[n_s][0]))

    # Sculpted ears on both sides of attendant head!
    ear_z = z_base + head_h * (0.16 + 0.42 * (face_top_u - 0.16))
    for sx in (-1.0, 1.0):
        bmesh.ops.create_icosphere(
            bm, subdivisions=2, radius=1.0,
            matrix=Matrix.Translation((cx + sx * head_rx * 0.96, cy - 0.04, ear_z))
            @ Matrix.Diagonal((head_rx * 0.16, head_rx * 0.22, head_rx * 0.56, 1.0))
        )

    # Extra Bodhisattva braided hair locks draping organically onto the sloped shoulders!
    if is_bodhi:
        for sx in (-1.0, 1.0):
            add_smooth_limb(bm, [
                (cx + sx * head_rx * 0.78, cy - 0.12, z_base + head_h * 0.50),
                (cx + sx * head_rx * 0.96, cy - 0.04, z_base + head_h * 0.22),
                (cx + sx * head_rx * 1.24, cy + 0.18, z_base - 0.18),
                (cx + sx * head_rx * 1.38, cy + 0.34, z_base - 0.55),
            ], [(0.13, 0.10), (0.12, 0.09), (0.10, 0.08), (0.05, 0.04)], n_seg=8, samples_per_seg=3)


# =============================================================================
# 3. MASTER ATTENDANT SCULPTOR (ALL 8 FLANKING TANG STATUES — CRISP DETAIL!)
# =============================================================================
def build_master_attendant(name, archetype, base_pos, rot_z_deg, total_h, plinth_h, col, mat_stone, mirror_x=1.0):
    fig_h = total_h - plinth_h
    bm = bmesh.new()

    is_bodhi = archetype == "bodhisattva"
    is_king = archetype == "heavenly_king"
    is_vajra = archetype == "vajrapani"
    is_elder = archetype == "disciple_elder"

    body_top_z = fig_h * (0.765 if is_bodhi else 0.795)
    head_base_z = body_top_z - 0.24
    head_h = fig_h - head_base_z

    # 3A. HIGH-RES CRISP BODY WITH SMOOTH SLOPING TRAPEZIUS SHOULDERS (ZERO FLAT SHELF!)
    n_th, n_z = 96, 108
    rings = []
    neck_target_r = 0.46 if is_bodhi else (0.48 if (is_king or is_vajra) else 0.44)
    top_cx, top_cy = 0.0, 0.0

    for j in range(n_z + 1):
        t = j / n_z
        z = t * body_top_z
        sh_taper = smoothstep(0.83, 1.0, t)  # Smooth curved trapezius closure right into neck radius!

        if is_bodhi:
            cx = mirror_x * 0.28 * math.sin(t * math.pi * 1.15)
            cy = 0.08 * math.sin(t * math.pi)
            rx_base = 1.40 - 0.48 * smoothstep(0.0, 0.56, t) + 0.56 * smoothstep(0.56, 0.82, t)
            ry_base = 1.04 - 0.30 * smoothstep(0.0, 0.56, t) + 0.26 * smoothstep(0.56, 0.82, t)
        elif is_king:
            cx = mirror_x * 0.12 * math.sin(t * math.pi)
            cy = 0.08 * math.sin(t * math.pi)
            rx_base = 1.44 - 0.34 * smoothstep(0.06, 0.50, t) + 0.78 * smoothstep(0.52, 0.82, t)
            ry_base = 1.12 - 0.20 * smoothstep(0.06, 0.50, t) + 0.34 * smoothstep(0.52, 0.82, t)
        elif is_vajra:
            cx = mirror_x * 0.34 * math.sin(t * math.pi * 1.12)
            cy = 0.14 * math.sin(t * math.pi * 0.9)
            rx_base = 1.46 - 0.44 * smoothstep(0.0, 0.48, t) + 0.82 * smoothstep(0.50, 0.81, t)
            ry_base = 1.08 - 0.22 * smoothstep(0.0, 0.48, t) + 0.36 * smoothstep(0.50, 0.81, t)
        else:
            cx = (-mirror_x * 0.08 * (t ** 1.6)) if is_elder else (0.04 * mirror_x * math.sin(t * math.pi))
            cy = (0.18 * (t ** 1.5)) if is_elder else (0.06 * math.sin(t * math.pi))
            rx_base = 1.28 - 0.14 * math.sin(t * math.pi) + 0.28 * smoothstep(0.55, 0.82, t)
            ry_base = 1.04 - 0.10 * math.sin(t * math.pi) + 0.18 * smoothstep(0.55, 0.82, t)

        # Rounded dome closure into exact neck radius (eliminates sharp shoulder table ledge!)
        dome_blend = math.cos(sh_taper * math.pi * 0.5) ** 0.78
        rx = neck_target_r + (rx_base - neck_target_r) * dome_blend
        ry = neck_target_r * 0.96 + (ry_base - neck_target_r * 0.96) * dome_blend
        if j == n_z:
            top_cx, top_cy = cx, cy

        ring = []
        for i in range(n_th):
            th = -math.pi + 2.0 * math.pi * i / n_th
            st, ct = math.sin(th), math.cos(th)
            x, y = rx * st, ry * ct
            disp = 0.0

            if is_bodhi:
                # Deep silk pleated dhoti skirt + rolled waist sash + diagonal jeweled torso folds!
                if t < 0.56:
                    pleat = 0.095 * math.sin(th * 14.0 + t * 3.8) + 0.035 * math.sin(th * 28.0)
                    disp += pleat * smoothstep(0.02, 0.10, t) * (1.0 - smoothstep(0.50, 0.58, t))
                disp += 0.13 * gauss(t - 0.55, 0.028)  # Rolled embroidered waist girdle
                if t > 0.56:
                    # Graceful sweeping U-draped necklet collar & shoulder capelet folds
                    g_z = 0.78 + 0.09 * (st * st)
                    disp += 0.08 * gauss(t - g_z, 0.025) * smoothstep(-0.1, 0.5, ct)
            elif is_king:
                # TANG MING-GUANG LAMELLAR ARMOR (唐代明光铠甲) with armored gorget collar, X-straps & breastplate mirrors!
                disp += 0.15 * gauss(t - 0.51, 0.032)
                disp += 0.12 * gauss(t - 0.85, 0.030)  # Armored gorget collar rim
                if ct > 0.35:
                    disp += 0.15 * gauss(st, 0.22) * gauss(t - 0.51, 0.045) * ct
                if 0.54 < t < 0.84 and ct > 0.08:
                    fm_k = smoothstep(0.08, 0.45, ct)
                    # Sculpted armored cuirass plate border + crisp central sternum ridge + leather X-straps!
                    cuirass = 0.085 * smoothstep(0.54, 0.60, t) * smoothstep(0.85, 0.79, t)
                    mirror_d = math.hypot((abs(st) - 0.35) * 1.20, (t - 0.71) * 4.5)
                    mirror_rim = 0.065 * gauss(mirror_d - 0.22, 0.045) + 0.055 * smoothstep(0.24, 0.14, mirror_d)
                    x_strap = 0.070 * (gauss(t - (0.68 + 0.32 * st), 0.025) + gauss(t - (0.68 - 0.32 * st), 0.025))
                    disp += (cuirass + mirror_rim + x_strap) * fm_k
                if 0.14 < t < 0.49:
                    plate_v = 0.072 * (0.55 * math.sin(t * 72.0) + 0.25 * math.sin(t * 144.0))
                    tasset_split = 0.080 * math.cos(th * 8.0)
                    disp += (plate_v + tasset_split) * smoothstep(0.14, 0.20, t)
            elif is_vajra:
                # HEROIC TANG VAJRAPANI MUSCULAR ANATOMY + BILLOWING BATTLE DHOTI!
                if t < 0.48:
                    disp += (0.14 * math.sin(th * 10.0 + t * 5.0) + 0.05 * math.cos(th * 20.0)) * smoothstep(0.02, 0.10, t)
                    disp += 0.18 * gauss(t - 0.47, 0.036)  # Thick knotted martial waist sash
                elif ct > 0.0:
                    fm = smoothstep(0.0, 0.42, ct)
                    # Deeply carved heroic pectorals, ribcage & 6-pack abs!
                    pecs = 0.22 * gauss(abs(st) - 0.34, 0.20) * gauss(t - 0.74, 0.068)
                    sternum = -0.075 * gauss(st, 0.08) * gauss(t - 0.72, 0.08)
                    abs6 = 0.11 * gauss(abs(st) - 0.15, 0.11) * (
                        gauss(t - 0.62, 0.032) + gauss(t - 0.555, 0.030) + gauss(t - 0.495, 0.028)
                    )
                    obliques = 0.09 * gauss(abs(st) - 0.58, 0.15) * gauss(t - 0.57, 0.075)
                    disp += (pecs + sternum + abs6 + obliques) * fm
            else:
                # CRISP STEPPED MONASTIC KASAYA ROBE FOLDS (Kasyapa & Ananda)!
                phi_m = t * 32.0 + 0.95 * st * (-1.0 if is_elder else 1.0)
                step_m = 0.56 * math.sin(phi_m) + 0.24 * math.sin(2.0 * phi_m - 0.3)
                disp += 0.082 * step_m * smoothstep(-0.25, 0.35, ct) * smoothstep(0.03, 0.12, t)
                # Diagonal Kasaya over-shoulder edge sash
                diag_t = 0.68 + 0.22 * st * (-1.0 if is_elder else 1.0)
                disp += 0.095 * gauss(t - diag_t, 0.030) * smoothstep(0.0, 0.45, ct)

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

    # 3B. APPEND DEDICATED CRISP ANALYTICAL HEAD ALIGNED EXACTLY WITH TOP OF NECK!
    h_rx = 0.65 if is_bodhi else (0.64 if (is_king or is_vajra) else 0.58)
    append_crisp_tang_head(bm, archetype, (top_cx, top_cy, head_base_z), head_h, h_rx, mirror_x=mirror_x)

    # 3C. SMOOTH CATMULL-INTERPOLATED ARMS, SCULPTED HANDS/FISTS, YINGLUO, ARMOR PAULDRONS & STUPA!
    sh_z = body_top_z * 0.82
    sh_span = 1.24 if (is_king or is_vajra) else (1.06 if is_bodhi else 1.02)
    sh_r = 0.58 if (is_king or is_vajra) else 0.45
    for sx in (-1.0, 1.0):
        bmesh.ops.create_icosphere(
            bm, subdivisions=2, radius=1.0,
            matrix=Matrix.Translation((top_cx * 0.5 + sx * sh_span, top_cy + 0.04, sh_z + 0.02))
            @ Matrix.Diagonal((sh_r * (1.28 if is_king else 1.02), sh_r * 0.94, sh_r * (1.15 if is_king else 1.02), 1.0))
        )

    if is_bodhi:
        # Silky Catmull-curved Bodhisattva arms + sculpted graceful hand holding lotus bud!
        add_smooth_limb(bm, [
            (top_cx * 0.5 - mirror_x * 1.04, 0.04, sh_z),
            (-mirror_x * 1.40, 0.30, sh_z - 1.45),
            (-mirror_x * 1.06, 0.94, sh_z - 1.02),
            (-mirror_x * 0.72, 1.15, sh_z - 0.38),
        ], [(0.42, 0.40), (0.34, 0.32), (0.26, 0.24), (0.18, 0.16)], n_seg=16, fold_amp=0.018)
        add_sculpted_fist_or_hand(bm, (-mirror_x * 0.70, 1.18, sh_z - 0.28), (-10, 0, -18 * mirror_x), scale=0.88, is_fist=False)
        bmesh.ops.create_icosphere(
            bm, subdivisions=2, radius=1.0,
            matrix=Matrix.Translation((-mirror_x * 0.68, 1.30, sh_z + 0.02)) @ Matrix.Diagonal((0.18, 0.16, 0.32, 1.0))
        )
        add_smooth_limb(bm, [
            (top_cx * 0.5 + mirror_x * 1.04, 0.04, sh_z),
            (mirror_x * 1.46, 0.20, sh_z - 1.55),
            (mirror_x * 1.42, 0.50, sh_z - 3.15),
            (mirror_x * 1.18, 0.70, sh_z - 4.05),
        ], [(0.42, 0.40), (0.34, 0.32), (0.26, 0.24), (0.18, 0.16)], n_seg=16, fold_amp=0.018)
        add_sculpted_fist_or_hand(bm, (mirror_x * 1.16, 0.74, sh_z - 4.22), (170, 0, 15 * mirror_x), scale=0.85, is_fist=False)

        # Draped Yingluo necklace hugging body front smoothly (tucked cleanly into shoulder collar!)
        ring_z = body_top_z * 0.55
        ring_y = 0.94
        j_pts = [(0.20 * math.cos(2 * math.pi * k / 18), ring_y + 0.02, ring_z + 0.20 * math.sin(2 * math.pi * k / 18)) for k in range(18)]
        add_swept_tube(bm, j_pts, [(0.055, 0.045)] * 18, n_seg=8, closed_loop=True)
        for sx in (-1.0, 1.0):
            add_smooth_limb(bm, [
                (top_cx * 0.5 + sx * 0.80, 0.42, sh_z + 0.32),
                (sx * 0.52, 0.86, body_top_z * 0.70),
                (0.0,       ring_y + 0.02, ring_z),
                (-sx * 0.62, 0.98, body_top_z * 0.38),
                (-sx * 0.96, 0.84, body_top_z * 0.20),
            ], [(0.052, 0.045)] * 5, n_seg=8, samples_per_seg=3)

        sc_pts = []
        for k in range(21):
            u = -1.0 + 2.0 * k / 20.0
            rx_s = u * 1.44
            ry_s = 0.24 + 0.84 * (1.0 - u * u)
            rz_s = 3.25 + 4.70 * (u * u) ** 1.35
            sc_pts.append((rx_s, ry_s, min(sh_z + 0.12, rz_s)))
        add_swept_tube(bm, sc_pts, [(0.13, 0.075)] * len(sc_pts), n_seg=10)

    elif is_king:
        # Heavenly King: silky Catmull armored arms + sculpted palm holding 5-TIER TANG STUPA PAGODA!
        add_smooth_limb(bm, [
            (-1.26, 0.06, sh_z),
            (-1.86, 0.40, sh_z - 1.28),
            (-1.54, 1.22, sh_z - 0.80),
            (-1.18, 1.56, sh_z - 0.28),
        ], [(0.52, 0.48), (0.44, 0.42), (0.34, 0.32), (0.24, 0.22)], n_seg=16, fold_amp=0.022)
        add_sculpted_fist_or_hand(bm, (-1.16, 1.60, sh_z - 0.18), (-85, 0, 0), scale=1.0, is_fist=False)
        add_smooth_limb(bm, [
            (1.26, 0.06, sh_z),
            (2.06, 0.20, sh_z - 1.18),
            (1.86, 0.52, sh_z - 2.32),
            (1.18, 0.64, sh_z - 2.58),
        ], [(0.52, 0.48), (0.44, 0.42), (0.34, 0.32), (0.24, 0.22)], n_seg=16, fold_amp=0.022)
        add_sculpted_fist_or_hand(bm, (1.12, 0.66, sh_z - 2.60), (0, 0, 90), scale=1.0, is_fist=True)

        px, py, pz = -1.16, 1.62, sh_z - 0.10
        bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.46, radius2=0.52, depth=0.14, matrix=Matrix.Translation((px, py, pz + 0.07)))
        for tier in range(5):
            r_t = 0.44 * (1.0 - tier * 0.14)
            z_t = pz + 0.14 + tier * 0.32
            bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=r_t * 0.72, radius2=r_t * 0.68, depth=0.20, matrix=Matrix.Translation((px, py, z_t + 0.10)))
            bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=r_t * 1.22, radius2=r_t * 0.65, depth=0.14, matrix=Matrix.Translation((px, py, z_t + 0.25)))
        bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.09, radius2=0.02, depth=0.48, matrix=Matrix.Translation((px, py, pz + 1.98)))

        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0, matrix=Matrix.Translation((0.0, 0.82, 0.48)) @ Matrix.Diagonal((1.08, 0.66, 0.48, 1.0)))
        append_crisp_tang_head(bm, "vajrapani", (0.58 * mirror_x, 1.28, 0.32), 0.72, 0.34, mirror_x=mirror_x)

    elif is_vajra:
        # Muscular Vajrapani: silky Catmull flexed warrior arms + CLENCHED THUNDERBOLT FISTS!
        add_smooth_limb(bm, [
            (top_cx * 0.5 - mirror_x * 1.28, 0.10, sh_z),
            (-mirror_x * 2.02, 0.48, sh_z - 0.72),
            (-mirror_x * 1.94, 1.16, sh_z + 0.36),
            (-mirror_x * 1.56, 1.40, sh_z + 0.94),
        ], [(0.54, 0.52), (0.50, 0.48), (0.38, 0.36), (0.28, 0.26)], n_seg=16)
        add_sculpted_fist_or_hand(bm, (-mirror_x * 1.52, 1.44, sh_z + 1.08), (-12, 0, -25 * mirror_x), scale=1.22, is_fist=True)
        add_smooth_limb(bm, [
            (top_cx * 0.5 + mirror_x * 1.28, 0.10, sh_z),
            (mirror_x * 2.08, 0.28, sh_z - 1.28),
            (mirror_x * 1.98, 0.74, sh_z - 2.52),
            (mirror_x * 1.44, 0.98, sh_z - 2.98),
        ], [(0.54, 0.52), (0.50, 0.48), (0.38, 0.36), (0.28, 0.26)], n_seg=16)
        add_sculpted_fist_or_hand(bm, (mirror_x * 1.38, 1.02, sh_z - 3.08), (155, 0, 20 * mirror_x), scale=1.18, is_fist=True)
        add_smooth_limb(bm, [
            (-mirror_x * 1.55, 0.38, sh_z - 2.10),
            (-mirror_x * 1.75, -0.35, sh_z - 0.15),
            (0.0,              -0.75, sh_z + 0.65),
            (mirror_x * 1.75,  -0.35, sh_z - 0.12),
            (mirror_x * 1.62,   0.42, sh_z - 2.00),
        ], [(0.14, 0.09)] * 5, n_seg=10, samples_per_seg=4)

    else:
        # Monastic Disciples: silky Catmull draped sleeves + twin sculpted clasped devotional palms (合十)!
        for sx in (-1.0, 1.0):
            add_smooth_limb(bm, [
                (top_cx * 0.5 + sx * 1.02, 0.04, sh_z),
                (sx * 1.34, 0.38, sh_z - 1.38),
                (sx * 0.94, 0.94, sh_z - 1.68),
                (sx * 0.24, 1.18, sh_z - 1.30),
            ], [(0.44, 0.42), (0.40, 0.38), (0.34, 0.32), (0.22, 0.20)], n_seg=16, fold_amp=0.025)
            add_sculpted_fist_or_hand(bm, (sx * 0.10, 1.26, sh_z - 1.24), (-10, 0, 82 * sx), scale=0.88, is_fist=False)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    obj.location = Vector((base_pos[0], base_pos[1], plinth_h))
    obj.rotation_euler = Euler((0.0, 0.0, math.radians(rot_z_deg)), "XYZ")
    link_to_col(obj, col)
    obj.data.materials.append(mat_stone)
    set_smooth(obj)
    return obj


def quick_render(name, loc, target, lens, out_path, col_studio):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    co = bpy.data.objects.new(name, cd)
    co.location = Vector(loc)
    co.rotation_euler = (Vector(target) - co.location).to_track_quat("-Z", "Y").to_euler()
    link_to_col(co, col_studio)
    bpy.context.scene.camera = co
    bpy.context.scene.render.filepath = out_path
    bpy.ops.render.render(write_still=True)


def main():
    if "Vairocana_Head_Neck" not in bpy.data.objects:
        bpy.ops.wm.open_mainfile(filepath=STAGE1_BLEND)

    # Clean previous Stage 2A objects for idempotent re-runs
    for nm in [
        "Mandorla_Tang_Relief_Ornaments",
        "Attendant_01_Kasyapa_Elder", "Attendant_02_Ananda_Youth",
        "Attendant_03_Samantabhadra_Bodhi", "Attendant_04_Manjushri_Bodhi",
        "Attendant_05_Vaisravana_King_N", "Attendant_06_Vajrapani_North",
        "Attendant_07_HeavenlyKing_South", "Attendant_08_Vajrapani_South",
    ]:
        if nm in bpy.data.objects:
            bpy.data.objects.remove(bpy.data.objects[nm], do_unlink=True)

    col_hero = get_or_create_collection("Vairocana_Hero")
    col_att = get_or_create_collection("Attendants")
    col_studio = get_or_create_collection("Lighting_Studio")
    mat_stone = bpy.data.materials.get("Longmen_Sculpt_Clay")

    # 1. Masterpiece Mandorla Relief
    mand_obj = build_master_mandorla_ornaments(col_hero, mat_stone)

    # 2. All 8 High-Craft Flanking Colossal Tang Statues!
    specs = [
        ("Attendant_01_Kasyapa_Elder",       "disciple_elder", (+7.5,  -0.45), +10.0, 10.65, 1.38, +1.0),
        ("Attendant_02_Ananda_Youth",        "disciple_young", (-7.5,  -0.45), -10.0, 10.65, 1.38, -1.0),
        ("Attendant_03_Samantabhadra_Bodhi", "bodhisattva",    (+12.5, +0.90), +22.0, 13.30, 1.55, +1.0),
        ("Attendant_04_Manjushri_Bodhi",     "bodhisattva",    (-12.5, +0.90), -22.0, 13.30, 1.55, -1.0),
        ("Attendant_05_Vaisravana_King_N",   "heavenly_king",  (+15.1, +6.80), +82.0, 10.50, 1.45, +1.0),
        ("Attendant_06_Vajrapani_North",     "vajrapani",      (+15.1, +12.60),+85.0, 10.30, 1.35, +1.0),
        ("Attendant_07_HeavenlyKing_South",  "heavenly_king",  (-15.1, +6.80), -82.0, 10.50, 1.45, -1.0),
        ("Attendant_08_Vajrapani_South",     "vajrapani",      (-15.1, +12.60),-85.0, 10.30, 1.35, -1.0),
    ]
    att_polys = 0
    for nm, arch, pos, rotz, th, ph, mx in specs:
        ao = build_master_attendant(nm, arch, pos, rotz, th, ph, col_att, mat_stone, mirror_x=mx)
        att_polys += len(ao.data.polygons)

    bpy.context.scene.cycles.samples = 22
    bpy.context.scene.render.resolution_x = 1280
    bpy.context.scene.render.resolution_y = 720

    # Render close-up checks of Mandorla + Bodhisattva/Disciple + Armored Heavenly King/Vajrapani!
    quick_render(
        "Master_Check_Mandorla", (0.0, 19.5, 13.5), (0.0, -1.5, 14.5), 34.0,
        os.path.join(RENDER_DIR, "master_03_mandorla_detail.jpg"), col_studio
    )
    quick_render(
        "Master_Check_Attendants_North", (-3.5, 11.5, 7.2), (14.5, 8.2, 6.8), 34.0,
        os.path.join(RENDER_DIR, "master_04_king_vajrapani_detail.jpg"), col_studio
    )
    quick_render(
        "Master_Check_Bodhi_Disciple", (4.5, 12.5, 9.2), (10.5, 0.4, 8.8), 42.0,
        os.path.join(RENDER_DIR, "master_05_bodhi_kasyapa_detail.jpg"), col_studio
    )

    bpy.ops.wm.save_as_mainfile(filepath=STAGE2A_BLEND)
    return {
        "status": "ok",
        "mandorla_polys": len(mand_obj.data.polygons),
        "attendants_total_polys": att_polys,
        "blend_path": STAGE2A_BLEND,
    }


if __name__ == "__main__":
    print(main())

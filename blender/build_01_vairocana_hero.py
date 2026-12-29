"""
Longmen Grottoes — Vairocana Buddha (卢舍那大佛)
MASTER EDITION — Stage 1 Ultra-Detailed Hero Sculptor (Blender 5.3)

Features:
  1. True Vertex-Level Anatomical Zone Masking (`TangZone` color attribute):
     - R: Antique Gold-Leaf Skin (face, ears, neck, exposed U-chest triangle, bare hands)
     - G: Deep Mineral Lapis-Azurite Hair (follows exact sculpted arched hairline & ushnisha!)
     - B: Malachite Green & Gold Inner Samkakshika & Knotted Chest Bow
     - A: Vermilion Lip Tint (>0.7) & Charcoal-Ink Brow Accent (0.35..0.55)
     - Zero artificial horizontal cutoff lines on shoulders or forehead!
  2. Ultra-High-Resolution (320 x 240 = 76,800 quads) Analytically Sculpted Head & Neck:
     - Exact 4.00 m head height (Z = 13.14 .. 17.14 m) & 1.90 m pendulous ears
     - Deeply carved High Tang sweeping water-wave hair ribbons (波状发纹) + spiralling ushnisha
     - Refined willow-leaf downcast eyes with inner tear-duct canthus, double eyelid crease,
       sweeping bevelled crescent brows, noble nose with alar creases, Cupid's-bow smiling lips,
       and three auspicious neck creases (三道纹).
  3. High-Res (280 x 200) Monolithic Broad Tang Torso & Sloped Shoulders:
     - Layered primary + secondary stepped parabolic Kasaya drapery folds (阶梯式衣纹)
     - Dedicated 3D sculpted inner Samkakshika diagonal lapel & knotted chest ribbon bow (胸前系带)
  4. High-Res (240 x 120) Articulated Padmasana Crossed Legs + Upturned Lotus Feet +
     Cascading Waterfall Apron Drapery overhanging the 48-petal CAD Lotus Throne!
  5. Dual-State Arms:
     - Present-Day: Asymmetric angular karst-fractured limestone arm breaks
     - Tang 675 CE Restored: Draped hanging sleeve cuffs (广袖垂袂) + seamlessly voxel-welded
       bare wrists & sculpted 5-finger Abhaya/Vitarka & Varada mudra hands!
"""

import math
import os
import struct
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler

PROJECT_DIR = r"C:\Users\Ezio\.gemini\antigravity\scratch\longmen-vairocana-3d"
CAD_EXPORT_DIR = os.path.join(PROJECT_DIR, "cad", "exports")
RENDER_DIR = os.path.join(PROJECT_DIR, "renders")
os.makedirs(RENDER_DIR, exist_ok=True)

PEDESTAL_CENTER_Y = 0.80
THRONE_TOP_Z = 4.24
HEAD_CHIN_Z = 13.14
HEAD_TOP_Z = 17.14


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


def set_vertex_zone_attribute(mesh, vert_rgba_list, attr_name="TangZone"):
    """Writes per-vertex (R,G,B,A) Tang polychrome zone masks onto a Blender 5.3 Float Color Attribute."""
    if attr_name in mesh.color_attributes:
        mesh.color_attributes.remove(mesh.color_attributes[attr_name])
    attr = mesh.color_attributes.new(name=attr_name, type="FLOAT_COLOR", domain="POINT")
    flat = []
    for rgba in vert_rgba_list:
        flat.extend(rgba)
    attr.data.foreach_set("color", flat)
    mesh.update()


def fill_uniform_zone_attribute(mesh, rgba, attr_name="TangZone"):
    n = len(mesh.vertices)
    set_vertex_zone_attribute(mesh, [rgba] * n, attr_name=attr_name)


def clear_scene_safely():
    """Clears scene without calling read_factory_settings() (preserves Blender Lab MCP!)."""
    bpy.ops.object.select_all(action="DESELECT")
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for datablock_col in (bpy.data.meshes, bpy.data.materials, bpy.data.cameras, bpy.data.lights, bpy.data.images):
        for db in list(datablock_col):
            if db.users == 0:
                datablock_col.remove(db)
    for col in list(bpy.data.collections):
        try:
            bpy.data.collections.remove(col)
        except Exception:
            pass


def import_cad_stl_fast(filepath, name, col, mat, scale=0.001, smooth=False):
    """Context-independent binary STL loader at exact 1:1 meter scale."""
    with open(filepath, "rb") as f:
        f.read(80)
        n_tris = struct.unpack("<I", f.read(4))[0]
        raw = f.read(n_tris * 50)
    verts = []
    faces = []
    v_map = {}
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
    if smooth:
        set_smooth(obj)
    return obj


def make_preview_sculpt_mat(name="Sculpt_Preview_Clay", rgb=(0.34, 0.31, 0.27)):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 12
    ao.inputs["Distance"].default_value = 0.70
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.72
    mix.inputs[6].default_value = (*rgb, 1.0)
    nt.links.new(ao.outputs["AO"], mix.inputs[7])
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.76
    return mat


# =============================================================================
# 1. ULTRA-DETAILED HIGH TANG HEAD & NECK (320 x 240 = 76,800 QUADS!)
# =============================================================================
def build_master_vairocana_head_and_ears(col, mat_stone, mat_eye):
    n_theta = 320
    n_s = 240
    z_min = 11.72
    z_chin = HEAD_CHIN_Z
    z_top = HEAD_TOP_Z
    head_y_center = PEDESTAL_CENTER_Y - 0.14

    bm = bmesh.new()
    rings = []
    zone_colors = []  # Aligned strictly with bm.verts creation order!

    for j in range(n_s + 1):
        t = j / n_s
        if t < 0.12:
            u = t / 0.12
            z = z_min + (z_chin - 0.10 - z_min) * u
        elif t < 0.76:
            u = (t - 0.12) / 0.64
            z = (z_chin - 0.10) + 2.96 * u  # Ultra-dense face + lower hair (13.04 .. 16.00)
        else:
            u = (t - 0.76) / 0.24
            u_eased = math.sin(u * math.pi * 0.5)
            z = 16.00 + (z_top - 16.00) * u_eased

        fz = z - z_chin

        # Classical High Tang cranial & oval face envelope
        if fz < -0.10:
            u_n = clamp((fz - (z_min - z_chin)) / (-0.10 - (z_min - z_chin)), 0.0, 1.0)
            trap = (1.0 - smoothstep(0.0, 0.58, u_n)) ** 1.5
            rx = 1.15 + 0.60 * trap
            ry_f = 1.08 + 0.30 * trap
            ry_b = 1.14 + 0.38 * trap
            y_shift = -0.14 * (1.0 - u_n)
        elif fz < 0.0:
            u_c = smoothstep(0.0, 1.0, (fz + 0.10) / 0.10)
            rx = 1.15 * (1.0 - u_c) + 0.74 * u_c + 0.24 * math.sin(u_c * math.pi)
            ry_f = 1.08 + 0.34 * u_c
            ry_b = 1.14 + 0.02 * u_c
            y_shift = 0.0
        elif fz <= 3.32:
            if fz < 1.25:
                u = fz / 1.25
                rx = 0.74 + 0.54 * (math.sin(u * math.pi * 0.5) ** 0.72)
            elif fz < 2.45:
                u = (fz - 1.25) / 1.20
                rx = 1.28 - 0.11 * (u ** 1.55)
            else:
                u = clamp((fz - 2.45) / 0.90, 0.0, 1.0)
                rx = 1.17 * math.sqrt(max(0.10, 1.0 - 0.80 * (u ** 2.0)))

            if fz < 0.36:
                u = fz / 0.36
                ry_f = 1.16 + 0.32 * (math.sin(u * math.pi * 0.5) ** 0.75)
            elif fz < 2.45:
                u = (fz - 0.36) / 2.09
                ry_f = 1.48 + 0.06 * math.sin(u * math.pi) - 0.14 * (u ** 1.9)
            else:
                u = clamp((fz - 2.45) / 0.90, 0.0, 1.0)
                ry_f = 1.34 * math.sqrt(max(0.10, 1.0 - 0.82 * (u ** 2.0)))

            if fz < 2.40:
                u = fz / 2.40
                ry_b = 1.14 + 0.34 * math.sin(u * math.pi * 0.76)
            else:
                u = clamp((fz - 2.40) / 0.95, 0.0, 1.0)
                ry_b = 1.36 * math.sqrt(max(0.10, 1.0 - 0.82 * (u ** 2.0)))
            y_shift = 0.03 * smoothstep(0.0, 0.5, fz) * (1.0 - smoothstep(2.3, 3.3, fz))
        else:
            u_u = clamp((fz - 3.32) / 0.68, 0.0, 1.0)
            r_dome = 0.78 * math.sqrt(max(1e-6, 1.0 - (u_u ** 2.02)))
            rx = r_dome
            ry_f = r_dome * 0.98
            ry_b = r_dome * 1.02
            y_shift = -0.07 * smoothstep(0.0, 0.35, u_u)

        if 3.08 < fz < 3.50:
            w_p = math.exp(-0.5 * ((fz - 3.29) / 0.082) ** 2)
            rx *= (1.0 - 0.10 * w_p)
            ry_f *= (1.0 - 0.10 * w_p)
            ry_b *= (1.0 - 0.10 * w_p)

        if j == n_s:
            v_apex = bm.verts.new((0.0, head_y_center - 0.07, z_top))
            zone_colors.append((0.0, 1.0, 0.0, 0.0))  # Pure lapis hair apex
            rings.append([v_apex])
            continue

        ring_verts = []
        for i in range(n_theta):
            theta = -math.pi + (2.0 * math.pi * i) / n_theta
            st, ct = math.sin(theta), math.cos(theta)
            ry = ry_f if ct >= 0.0 else ry_b

            cheek_full = 0.068 * math.sin(clamp((fz - 0.08) / 1.67, 0.0, 1.0) * math.pi) * (st * st) * ct if (0.08 < fz < 1.75 and ct > 0.0) else 0.0
            x = rx * st * (1.0 + cheek_full)
            y = ry * ct + y_shift

            if -0.15 < fz < 0.34 and ct > 0.1:
                y += 0.115 * gauss(fz - 0.17, 0.125) * (ct ** 2.4) * gauss(x, 0.40)
                y += 0.058 * gauss(fz + 0.04, 0.095) * (ct ** 2.0) * gauss(x, 0.52)

            # Zone tracking per vertex
            lip_mask = 0.0
            brow_mask = 0.0

            # =================================================================
            # MUSEUM-GRADE HIGH TANG FACIAL MICRO-SCULPTING
            # =================================================================
            dy = 0.0
            if ct > 0.05 and -0.08 < fz < 2.95:
                fm = smoothstep(0.05, 0.45, ct)
                ax = abs(x)

                # Facial plane harmony & plump Tang cheeks + subtle nasolabial fullness
                dy -= 0.055 * smoothstep(0.0, 0.50, fz) * (1.0 - smoothstep(2.15, 2.75, fz)) * gauss(x, 0.90) * fm
                dy += 0.115 * gauss(ax - 0.66, 0.28) * gauss(fz - 1.24, 0.29) * fm
                dy += 0.075 * gauss(ax - 0.58, 0.28) * gauss(fz - 0.72, 0.28) * fm
                # Subtle cheek-to-mouth sculptural warmth
                dy += 0.022 * gauss(ax - 0.46, 0.14) * gauss(fz - 0.92, 0.16) * fm

                # Orbital bowls
                orb = math.exp(-0.5 * (((ax - 0.54) / 0.34) ** 2 + ((fz - 1.69) / 0.22) ** 2))
                medial = gauss(ax - 0.28, 0.14) * gauss(fz - 1.66, 0.16)
                dy -= (0.148 * orb + 0.058 * medial) * fm

                # RAZOR-GRACEFUL ARCHED TANG CRESCENT EYEBROWS (弯眉如月)
                if ax < 1.15:
                    bu = (ax - 0.54) / 0.46
                    brow_z = 2.04 - 0.235 * (bu ** 2) - 0.025 * (bu ** 3)
                    brow_env = smoothstep(0.06, 0.16, ax) * (1.0 - smoothstep(0.84, 1.05, ax))
                    db = fz - brow_z
                    b_prof = math.exp(-0.5 * (db / (0.072 if db >= 0 else 0.032)) ** 2)
                    dy += 0.105 * b_prof * brow_env * fm
                    # Paint delicate dark-ink brow line strictly along the ridge peak for Tang 675 CE mode!
                    brow_mask = clamp(math.exp(-0.5 * (db / 0.026) ** 2) * brow_env * fm, 0.0, 1.0)

                # NOBLE STRAIGHT TANG NOSE WITH DELICATE ALAR WINGS & NOSTRIL RECESSES
                nv = clamp((1.88 - fz) / (1.88 - 1.13), 0.0, 1.0)
                if 0.93 < fz < 2.02 and ax < 0.52:
                    bw = 0.102 + 0.060 * (nv ** 1.35)
                    lp = smoothstep(1.98, 1.76, fz) * (0.40 + 0.60 * (nv ** 0.85)) if fz >= 1.13 else smoothstep(0.94, 1.13, fz)
                    dy += (
                        0.372 * lp * gauss(ax, bw)
                        + 0.078 * gauss(ax, 0.135) * gauss(fz - 1.13, 0.085)
                        + 0.122 * gauss(ax - 0.205, 0.082) * gauss(fz - 1.07, 0.075)
                        - 0.034 * gauss(ax - 0.308, 0.044) * gauss(fz - 1.07, 0.078)
                        - 0.092 * gauss(ax - 0.128, 0.040) * gauss(fz - 0.985, 0.028)
                    ) * fm

                # Delicate sculpted Philtrum
                if 0.78 < fz < 1.04 and ax < 0.24:
                    pe = smoothstep(0.78, 0.84, fz) * (1.0 - smoothstep(0.97, 1.04, fz))
                    dy += (-0.026 * gauss(ax, 0.046) + 0.017 * gauss(ax - 0.078, 0.034)) * pe * fm

                # WILLOW-LEAF DOWNCAST MEDITATIVE EYES + DOUBLE EYELID CREASE + INNER CANTHUS!
                if 0.18 < ax < 0.92 and 1.38 < fz < 1.92:
                    ex = (ax - 0.55) / 0.278
                    if abs(ex) < 1.10:
                        es = smoothstep(1.06, 0.76, abs(ex))
                        arch = max(0.0, 1.0 - ex * ex)
                        slit_z = 1.560 + 0.048 * ex + 0.036 * arch - 0.056 * (arch ** 1.6) * (0.5 + 0.5 * ex)
                        ul_z = slit_z + 0.054 * arch + 0.008
                        ll_z = slit_z - 0.026 * arch - 0.005

                        # Plump overhanging upper lid hood + crisp Tang upper eyelid rim bevel
                        upper_lid = 0.136 * gauss(fz - (ul_z + 0.068), 0.062) * es
                        upper_margin = 0.026 * gauss(fz - (slit_z + 0.028), 0.016) * smoothstep(0.95, 0.55, abs(ex))
                        # Delicate double eyelid fold crease (重睑)
                        upper_crease = -0.040 * gauss(fz - (ul_z + 0.136), 0.017) * es
                        # Subtle lower lid & tear-duct inner canthus dip (内眦)
                        lower_lid = 0.046 * gauss(fz - (ll_z - 0.030), 0.034) * es
                        inner_canthus = -0.036 * gauss(ax - 0.275, 0.032) * gauss(fz - 1.535, 0.025)
                        slit_cut = -0.108 * gauss(fz - slit_z, 0.020) * smoothstep(0.98, 0.55, abs(ex))

                        dy += (upper_lid + upper_margin + upper_crease + lower_lid + inner_canthus + slit_cut) * fm

                # EXQUISITE CUPID'S-BOW SMILING HIGH TANG LIPS ("东方的蒙娜丽莎")
                if 0.34 < fz < 0.96 and ax < 0.60:
                    mx = ax / 0.42
                    smile_z = 0.700 - 0.015 * math.cos(min(mx, 1.0) * math.pi) + 0.048 * (min(mx, 1.15) ** 2.2)
                    ls = smoothstep(1.05, 0.68, mx)

                    cupid = 0.016 * gauss(ax - 0.102, 0.050) - 0.012 * gauss(ax, 0.040)
                    ul_zc = smile_z + 0.050 * (1.0 - 0.58 * min(mx, 1.0) ** 2) + cupid
                    ll_zc = smile_z - 0.066 * (1.0 - 0.52 * min(mx, 1.0) ** 2)

                    u_lip = 0.116 * gauss(fz - ul_zc, 0.036) * ls + 0.024 * gauss(ax, 0.075) * gauss(fz - (smile_z + 0.028), 0.026)
                    # Crisp upper vermilion border ridge
                    u_vermilion = 0.014 * gauss(fz - (ul_zc + 0.032), 0.012) * smoothstep(0.88, 0.45, mx)
                    l_lip = 0.122 * gauss(fz - ll_zc, 0.048) * smoothstep(0.96, 0.54, mx)
                    m_slit = -0.078 * gauss(fz - smile_z, 0.015) * smoothstep(1.04, 0.76, mx)
                    dimple = -0.050 * gauss(ax - 0.425, 0.065) * gauss(fz - (smile_z + 0.012), 0.055)
                    cleft = -0.056 * gauss(fz - 0.48, 0.068) * gauss(ax, 0.31)

                    dy += (u_lip + u_vermilion + l_lip + m_slit + dimple + cleft) * fm
                    # Vermilion lip tint mask for Tang 675 CE mode!
                    lip_mask = clamp((gauss(fz - ul_zc, 0.038) + gauss(fz - ll_zc, 0.046)) * smoothstep(1.0, 0.62, mx) * fm, 0.0, 1.0)

                # Delicate raised Urna (白毫)
                dy += 0.028 * gauss(ax, 0.045) * gauss(fz - 1.99, 0.045) * fm

            # THREE AUSPICIOUS NECK CREASES (颈部三道纹)
            if -0.84 < fz < -0.10 and ct > -0.22:
                nm = smoothstep(-0.22, 0.35, ct)
                for cz0 in (-0.23, -0.47, -0.70):
                    cz = cz0 - 0.044 * max(0.0, ct)
                    fld = -0.034 * gauss(fz - cz, 0.020) + 0.020 * gauss(fz - (cz + 0.048), 0.036)
                    x += fld * st * nm
                    y += fld * ct * nm

            # =================================================================
            # DEEPLY CARVED TANG WATER-WAVE HAIR RIBBONS (水波状高发髻 — CRISP & LUSH!)
            # =================================================================
            abs_th = abs(theta)
            if abs_th < 0.72:
                uh = abs_th / 0.72
                hairline_fz = 2.55 + 0.14 * math.sin(uh * math.pi) - 0.06 * (uh ** 2)
            elif abs_th < 1.38:
                uh = (abs_th - 0.72) / 0.66
                hairline_fz = 2.49 - 0.80 * smoothstep(0.0, 1.0, uh)
            else:
                uh = clamp((abs_th - 1.38) / 0.65, 0.0, 1.0)
                hairline_fz = 1.69 - 1.32 * smoothstep(0.0, 1.0, uh)

            hair_mask = smoothstep(hairline_fz - 0.025, hairline_fz + 0.055, fz)
            if hair_mask > 0.001:
                cap_step = 0.088 * hair_mask
                if fz < 3.28:
                    # Deep sweeping S-wave ribbons radiating back from center part across forehead & sides!
                    # Primary deep carved ribbon channels + secondary fine combed strand ridges!
                    w_phase = (fz - hairline_fz) * 18.5 + 1.85 * math.sin(abs_th * 5.0) + 0.55 * math.cos(abs_th * 10.0)
                    rib_primary = 0.58 * math.sin(w_phase) + 0.26 * math.sin(2.0 * w_phase)
                    # Fine longitudinal combed Tang hair strands inside each ribbon!
                    strand_fine = 0.18 * math.sin(abs_th * 42.0 + 1.4 * math.sin((fz - hairline_fz) * 9.0))
                    # Raised beaded/carved hairline border frame
                    border_rim = 0.028 * gauss(fz - (hairline_fz + 0.055), 0.040)
                    hair_disp = cap_step + border_rim + (0.062 * rib_primary + 0.014 * strand_fine) * hair_mask
                else:
                    # Lush coiled swirling hair ribbons spiralling up around the domed ushnisha (高肉髻)!
                    u_sp = (fz - 3.28) * 23.0 + 1.25 * math.sin(abs_th * 5.0) + 0.4 * theta
                    rib_u = 0.58 * math.sin(u_sp) + 0.24 * math.sin(2.0 * u_sp)
                    strand_u = 0.15 * math.sin(abs_th * 30.0)
                    pole_fade = 1.0 - smoothstep(3.84, 3.99, fz)
                    hair_disp = cap_step * 0.90 + (0.050 * rib_u + 0.012 * strand_u) * pole_fade

                rl = math.hypot(x, y) + 1e-6
                x += hair_disp * (x / rl)
                y += hair_disp * (y / rl)

            y += dy

            # Benevolent 5.5 deg downward gaze inclination
            tilt_rad = math.radians(5.5) * smoothstep(12.20, 13.35, z)
            pz_rel = z - 12.95
            y_tilted = y * math.cos(tilt_rad) + pz_rel * math.sin(tilt_rad)
            z_tilted = -y * math.sin(tilt_rad) + pz_rel * math.cos(tilt_rad) + 12.95

            ring_verts.append(bm.verts.new((x, head_y_center + y_tilted, z_tilted)))

            # Store exact vertex-level Tang 675 CE Polychrome zone mask!
            # R=gold skin, G=lapis hair, B=0, A=lip(>0.7) / brow(0.35..0.55)
            r_skin = clamp(1.0 - hair_mask, 0.0, 1.0)
            g_hair = clamp(hair_mask, 0.0, 1.0)
            a_accent = 0.85 * lip_mask if lip_mask > 0.25 else (0.45 * brow_mask if brow_mask > 0.25 else 0.0)
            zone_colors.append((r_skin, g_hair, 0.0, a_accent))

        rings.append(ring_verts)

    for j in range(n_s - 1):
        r0, r1 = rings[j], rings[j + 1]
        for i in range(n_theta):
            inext = (i + 1) % n_theta
            bm.faces.new((r0[i], r0[inext], r1[inext], r1[i]))
    for i in range(n_theta):
        inext = (i + 1) % n_theta
        bm.faces.new((rings[n_s - 1][i], rings[n_s - 1][inext], rings[n_s][0]))

    base_c = bm.verts.new((0.0, head_y_center - 0.14, z_min))
    zone_colors.append((1.0, 0.0, 0.0, 0.0))
    for i in range(n_theta):
        inext = (i + 1) % n_theta
        bm.faces.new((rings[0][inext], rings[0][i], base_c))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    max_z = max(v.co.z for v in bm.verts)
    z_corr = HEAD_TOP_Z - max_z
    for v in bm.verts:
        v.co.z += z_corr * smoothstep(12.0, 13.2, v.co.z)

    mesh = bpy.data.meshes.new("Vairocana_Head_Neck_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    set_vertex_zone_attribute(mesh, zone_colors)

    head_obj = bpy.data.objects.new("Vairocana_Head_Neck", mesh)
    link_to_col(head_obj, col)
    head_obj.data.materials.append(mat_stone)
    set_smooth(head_obj)

    # 1B. ULTRA-DETAILED 1.90 m PENDULOUS TANG EARS (64 x 40)
    ear_objs = []
    for side, sname in ((+1.0, "Left"), (-1.0, "Right")):
        ebm = bmesh.new()
        nu, nv = 64, 40
        ez0, ez1 = 13.20, 15.10  # EXACT 1.90 m!
        ey0 = head_y_center - 0.04
        ex0 = side * 1.15
        er = []
        for iu in range(nu + 1):
            u = 0.5 * (1.0 - math.cos(math.pi * iu / nu))
            z_e = ez0 + (ez1 - ez0) * u
            bot_r = math.sqrt(clamp(u / 0.085, 0.0, 1.0)) if u < 0.085 else 1.0
            top_r = math.sqrt(clamp((1.0 - u) / 0.11, 0.0, 1.0)) if u > 0.89 else 1.0
            te = bot_r * top_r
            if u < 0.38:
                tl = u / 0.38
                br = (0.215 + 0.075 * math.sin(tl * math.pi * 0.8)) * te
                thk = (0.14 + 0.018 * math.sin(tl * math.pi)) * te
                ox = 0.13 + 0.06 * tl
                yo = 0.04 - 0.04 * tl
            elif u < 0.86:
                tm = (u - 0.38) / 0.48
                br = (0.295 + 0.115 * math.sin(tm * math.pi * 0.88)) * te
                thk = 0.14 * te
                ox = 0.19 + 0.082 * math.sin(tm * math.pi * 0.85)
                yo = 0.0 - 0.13 * tm
            else:
                tt = (u - 0.86) / 0.14
                br = 0.285 * te
                thk = 0.125 * te
                ox = 0.19 * (1.0 - 0.55 * tt)
                yo = -0.13 - 0.05 * tt

            ring = []
            for iv in range(nv):
                ang = 2.0 * math.pi * iv / nv
                ca, sa = math.cos(ang), math.sin(ang)
                lx = thk * ca
                ly = br * sa
                if 0.28 < u < 0.90 and ca > 0.0:
                    # Sculpted outer helix roll + inner antihelix ridge + deep concha + tragus + antitragus!
                    helix = 0.060 * gauss(sa + 0.74, 0.24) * ca
                    antihelix = 0.036 * gauss(sa + 0.28, 0.20) * gauss(u - 0.64, 0.18) * ca
                    concha = -0.092 * gauss(sa - 0.14, 0.32) * gauss(u - 0.54, 0.16) * ca
                    tragus = 0.046 * gauss(sa - 0.80, 0.18) * gauss(u - 0.44, 0.08) * ca
                    lx += helix + antihelix + concha + tragus
                if 0.09 < u < 0.29:
                    lx += -0.040 * gauss(sa, 0.24) * gauss(u - 0.19, 0.052) * abs(ca) * (1.0 if ca >= 0 else -1.0)

                ra = math.radians(-26.0 * side)
                rx_e = lx * math.cos(ra) - ly * math.sin(ra)
                ry_e = lx * math.sin(ra) + ly * math.cos(ra)
                ring.append(ebm.verts.new((ex0 + side * (ox + rx_e), ey0 + yo + ry_e, z_e)))
            er.append(ring)

        for iu in range(nu):
            r0, r1 = er[iu], er[iu + 1]
            for iv in range(nv):
                ivn = (iv + 1) % nv
                ebm.faces.new((r0[iv], r0[ivn], r1[ivn], r1[iv]) if side > 0 else (r0[ivn], r0[iv], r1[iv], r1[ivn]))
        bc = ebm.verts.new((ex0 + side * 0.13, ey0 + 0.04, ez0))
        tc = ebm.verts.new((ex0 + side * 0.09, ey0 - 0.18, ez1))
        for iv in range(nv):
            ivn = (iv + 1) % nv
            ebm.faces.new((er[0][ivn], er[0][iv], bc))
            ebm.faces.new((er[nu][iv], er[nu][ivn], tc))

        bmesh.ops.recalc_face_normals(ebm, faces=ebm.faces)
        em = bpy.data.meshes.new(f"Vairocana_Ear_{sname}_Mesh")
        ebm.to_mesh(em)
        ebm.free()
        fill_uniform_zone_attribute(em, (1.0, 0.0, 0.0, 0.0))  # Antique gold-leaf skin!
        eo = bpy.data.objects.new(f"Vairocana_Ear_{sname}", em)
        link_to_col(eo, col)
        eo.data.materials.append(mat_stone)
        set_smooth(eo)
        ear_objs.append(eo)

    # 1C. RECESSED GLAZED EMERALD EYEBALLS (positioned cleanly behind narrow eye slit, zero upper-crease poke-through!)
    eye_objs = []
    for side, sname in ((+1.0, "Left"), (-1.0, "Right")):
        bpy.ops.mesh.primitive_uv_sphere_add(
            segments=28, ring_count=18, radius=0.125,
            location=(side * 0.54, head_y_center + 1.275, 14.655 + z_corr)
        )
        ey = bpy.context.active_object
        ey.name = f"Vairocana_Eyeball_{sname}"
        ey.scale = (1.18, 0.85, 0.92)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        link_to_col(ey, col)
        ey.data.materials.append(mat_eye)
        set_smooth(ey)
        eye_objs.append(ey)

    return head_obj, ear_objs, eye_objs


# =============================================================================
# 2. MASTER TORSO + SLOPED SHOULDERS + PARABOLIC KASAYA DRAPERY + ZONE MASKING
# =============================================================================
def build_master_vairocana_torso(col, mat_stone):
    """
    280 x 200 sculpted torso with:
      - TRUE curved Kasaya U-collar zone mask: vermilion robe drapes PROPERLY over
        both shoulders & upper arms, while ONLY the exposed V/U chest triangle is
        gold-leaf skin & inner Samkakshika is malachite green!
      - Organic primary + secondary stepped Tang drapery folds
      - Dedicated 3D sculpted knotted chest sash bow & trailing ribbons (胸前系带)!
    """
    n_theta = 280
    n_z = 200
    z_bot = 5.95
    z_top = 12.24
    cy = PEDESTAL_CENTER_Y - 0.14

    bm = bmesh.new()
    rings = []
    zone_colors = []

    for j in range(n_z + 1):
        t = j / n_z
        z = z_bot + (z_top - z_bot) * t

        if t < 0.24:
            u = t / 0.24
            rx = 3.16 - 0.60 * smoothstep(0.0, 1.0, u)
            ry_f = 2.00 - 0.18 * smoothstep(0.0, 1.0, u)
            ry_b = 1.84 - 0.08 * smoothstep(0.0, 1.0, u)
        elif t < 0.72:
            u = (t - 0.24) / 0.48
            rx = 2.56 + 1.18 * (math.sin(u * math.pi * 0.62) ** 0.80)
            ry_f = 1.82 + 0.34 * math.sin(u * math.pi * 0.75)
            ry_b = 1.76 + 0.16 * math.sin(u * math.pi * 0.70)
        else:
            u = (t - 0.72) / 0.28
            sc = smoothstep(0.0, 1.0, u)
            sh_r = math.cos(u * math.pi * 0.5) ** 0.72
            rx = 1.24 + (3.70 - 1.24) * sh_r
            ry_f = 1.16 + (2.08 - 1.16) * (1.0 - sc)
            ry_b = 1.22 + (1.86 - 1.22) * (1.0 - sc)

        ring = []
        for i in range(n_theta):
            theta = -math.pi + 2.0 * math.pi * i / n_theta
            st, ct = math.sin(theta), math.cos(theta)
            ry = ry_f if ct >= 0.0 else ry_b

            arm_env = smoothstep(7.15, 8.25, z) * (1.0 - smoothstep(10.25, 11.15, z))
            arm_crease = -0.20 * gauss(abs(theta) - 0.96, 0.14) * arm_env * smoothstep(-0.2, 0.5, ct)
            arm_bulge = 0.24 * gauss(abs(theta) - 1.38, 0.25) * arm_env

            super_m = 1.0 + 0.055 * (st ** 2) * (ct ** 2) * smoothstep(0.20, 0.72, t) * (1.0 - smoothstep(0.76, 1.0, t))
            x = (rx + arm_bulge) * st * super_m
            y = (ry + arm_crease) * ct * super_m

            if abs(theta) > 0.95 and 6.8 < z < 9.6:
                elb_w = smoothstep(9.6, 7.5, z) * smoothstep(6.7, 7.4, z) * gauss(abs(theta) - 1.42, 0.34)
                y += 0.60 * elb_w

            if ct > 0.0:
                y += 0.22 * gauss(z - 9.85, 1.10) * gauss(abs(x) - 0.92, 1.00) * (ct ** 1.5)
                y += 0.18 * gauss(z - 7.35, 1.00) * gauss(x, 1.50) * (ct ** 1.8)

            # Separate smooth geometric collar for drapery streamlines vs steep U-collar for Tang polychrome shoulder coverage!
            collar_z = 10.28 + 0.23 * (x ** 2)
            mask_collar_z = 10.28 + 0.56 * (x ** 2) if ct > -0.15 else 11.95
            inner_line_z = 11.12 + 0.34 * x

            above_mask_collar = smoothstep(mask_collar_z - 0.06, mask_collar_z + 0.08, z) * smoothstep(-0.15, 0.25, ct)
            in_inner_garment = above_mask_collar * (1.0 - smoothstep(inner_line_z - 0.05, inner_line_z + 0.05, z))
            is_exposed_skin = clamp(above_mask_collar - in_inner_garment, 0.0, 1.0)
            top_neck_blend = smoothstep(11.78, 12.02, z) * (1.0 - smoothstep(1.22, 1.60, abs(x)))
            is_exposed_skin = clamp(max(is_exposed_skin, top_neck_blend), 0.0, 1.0)

            disp = 0.0
            if ct > -0.22:
                vm = smoothstep(-0.22, 0.34, ct)
                sil_soft = 1.0 - 0.58 * smoothstep(0.95, 1.55, abs(theta))

                if z < collar_z + 0.16:
                    collar_rim = 0.120 * gauss(z - collar_z, 0.105) * smoothstep(0.0, 0.45, ct)
                    s_fold = (collar_z - z) - 0.036 * (x ** 2) * smoothstep(0.0, 3.0, collar_z - z)
                    if s_fold > 0.0:
                        ff = smoothstep(0.0, 0.20, s_fold) * smoothstep(5.98, 6.45, z)
                        phi = s_fold * (2.0 * math.pi / 0.48) + 0.12 * math.sin(x * 0.75 + z * 0.40)
                        stepped = 0.58 * math.sin(phi) + 0.24 * math.sin(2.0 * phi - 0.35) + 0.08 * math.sin(3.0 * phi - 0.7)
                        amp = 0.092 * sil_soft * (0.68 + 0.32 * ct)
                        disp += (amp * stepped * ff + collar_rim) * vm
                    else:
                        disp += collar_rim * vm
                else:
                    if z < inner_line_z + 0.12 and ct > 0.22:
                        lapel = 0.068 * gauss(z - inner_line_z, 0.055) + 0.036 * (1.0 - smoothstep(inner_line_z - 0.05, inner_line_z + 0.04, z))
                        disp += lapel * smoothstep(0.22, 0.55, ct)

            rl = math.hypot(x, y) + 1e-6
            x += disp * (x / rl)
            y += disp * (y / rl)
            ring.append(bm.verts.new((x, cy + y, z)))
            # R=gold skin, G=0, B=malachite inner Samkakshika, (0,0,0)=Cinnabar Kasaya!
            zone_colors.append((is_exposed_skin, 0.0, clamp(in_inner_garment, 0.0, 1.0), 0.0))
        rings.append(ring)

    for j in range(n_z):
        r0, r1 = rings[j], rings[j + 1]
        for i in range(n_theta):
            inext = (i + 1) % n_theta
            bm.faces.new((r0[i], r0[inext], r1[inext], r1[i]))
    c_bot = bm.verts.new((0.0, cy, z_bot))
    c_top = bm.verts.new((0.0, cy, z_top))
    zone_colors.append((0.0, 0.0, 0.0, 0.0))
    zone_colors.append((1.0, 0.0, 0.0, 0.0))
    for i in range(n_theta):
        inext = (i + 1) % n_theta
        bm.faces.new((rings[0][inext], rings[0][i], c_bot))
        bm.faces.new((rings[n_z][i], rings[n_z][inext], c_top))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new("Vairocana_Torso_Kasaya_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    set_vertex_zone_attribute(mesh, zone_colors)

    torso_obj = bpy.data.objects.new("Vairocana_Torso_Kasaya", mesh)
    link_to_col(torso_obj, col)
    torso_obj.data.materials.append(mat_stone)
    set_smooth(torso_obj)

    # 2B. DEDICATED 3D SCULPTED CHEST SASH BOW & TRAILING RIBBONS (胸前蝴蝶结系带)
    bbm = bmesh.new()
    # Central knot + two sculpted arched ribbon loops + two gently draped ribbon tails
    bmesh.ops.create_icosphere(
        bbm, subdivisions=2, radius=1.0,
        matrix=Matrix.Translation((-0.08, cy + 1.86, 10.90)) @ Matrix.Diagonal((0.16, 0.12, 0.13, 1.0))
    )
    for sx in (-1.0, +1.0):
        bmesh.ops.create_icosphere(
            bbm, subdivisions=2, radius=1.0,
            matrix=Matrix.Translation((-0.08 + sx * 0.28, cy + 1.83, 10.93))
            @ Euler((0.0, math.radians(-12.0 * sx), math.radians(-14.0 * sx)), "XYZ").to_matrix().to_4x4()
            @ Matrix.Diagonal((0.24, 0.09, 0.11, 1.0))
        )
        # Trailing ribbon tail
        bmesh.ops.create_icosphere(
            bbm, subdivisions=2, radius=1.0,
            matrix=Matrix.Translation((-0.08 + sx * 0.15, cy + 1.89, 10.62))
            @ Euler((math.radians(8.0), math.radians(16.0 * sx), 0.0), "XYZ").to_matrix().to_4x4()
            @ Matrix.Diagonal((0.08, 0.06, 0.24, 1.0))
        )
    bmesh.ops.recalc_face_normals(bbm, faces=bbm.faces)
    bmsh = bpy.data.meshes.new("Vairocana_Chest_SashBow_Mesh")
    bbm.to_mesh(bmsh)
    bbm.free()
    fill_uniform_zone_attribute(bmsh, (0.0, 0.0, 1.0, 0.0))  # Malachite & gold sash bow!
    bow_obj = bpy.data.objects.new("Vairocana_Chest_SashBow", bmsh)
    link_to_col(bow_obj, col)
    bow_obj.data.materials.append(mat_stone)
    set_smooth(bow_obj)
    return torso_obj, bow_obj


# =============================================================================
# 3. ARTICULATED PADMASANA CROSSED LEGS + UPTURNED LOTUS FEET + CASCADING APRON
# =============================================================================
def build_master_padmasana_legs(col, mat_stone):
    n_theta = 240
    n_z = 120
    z_bot = THRONE_TOP_Z - 0.18
    z_top = 7.05
    cy = PEDESTAL_CENTER_Y + 0.36

    bm = bmesh.new()
    rings = []

    for j in range(n_z + 1):
        t = j / n_z
        z = z_bot + (z_top - z_bot) * t
        if t < 0.56:
            u = t / 0.56
            rx = 5.08 + 0.24 * math.sin(u * math.pi) - 0.40 * (u ** 2)
            ry_f = 3.34 + 0.22 * math.sin(u * math.pi * 0.85) - 0.32 * (u ** 1.8)
            ry_b = 2.66 - 0.25 * u
        else:
            u = (t - 0.56) / 0.44
            s = smoothstep(0.0, 1.0, u)
            rx = 4.68 * (1.0 - s) + 2.86 * s
            ry_f = 3.02 * (1.0 - s) + 1.88 * s
            ry_b = 2.41 * (1.0 - s) + 1.76 * s

        ring = []
        for i in range(n_theta):
            theta = -math.pi + 2.0 * math.pi * i / n_theta
            st, ct = math.sin(theta), math.cos(theta)
            ry = ry_f if ct >= 0.0 else ry_b

            knee_l = gauss(abs(theta) - 1.00, 0.38) * math.sin(clamp(t * 1.12, 0.0, 1.0) * math.pi)
            lap_cradle = -0.30 * gauss(theta, 0.38) * smoothstep(0.42, 0.88, t)
            # Clear overlapping diagonal front shin volume + upper tucked lotus foot silhouette!
            shin_ridge = 0.28 * gauss(t - 0.36, 0.15) * gauss(theta + 0.10, 0.62) * smoothstep(0.2, 0.8, ct)
            foot_bulge = 0.20 * gauss(t - 0.62, 0.10) * gauss(abs(theta) - 0.32, 0.20) * smoothstep(0.45, 0.9, ct)

            rx_loc = rx * (1.0 + 0.090 * knee_l)
            ry_loc = ry * (1.0 + 0.150 * knee_l + lap_cradle) + shin_ridge + foot_bulge

            x = rx_loc * st
            y = ry_loc * ct

            disp = 0.0
            if ct > -0.30:
                vis = smoothstep(-0.30, 0.30, ct)
                r_k = math.hypot(abs(x) * 0.56, (z - 4.35) * 1.40)
                phi = r_k * (2.0 * math.pi / 0.45) + 0.52 * math.sin(theta * 3.0)
                stepped = 0.56 * math.sin(phi) + 0.25 * math.sin(2.0 * phi - 0.3)
                # Scalloped waterfall apron folds spilling cleanly over the lotus throne lip!
                apron = 0.19 * (0.5 + 0.5 * math.cos(x * 2.15)) * smoothstep(5.35, 4.25, z) * smoothstep(0.15, 0.72, ct)
                disp = (0.092 * stepped + apron) * vis

            rl = math.hypot(x, y) + 1e-6
            x += disp * (x / rl)
            y += disp * (y / rl)
            z_mod = z + 0.38 * knee_l * smoothstep(0.30, 0.78, t) * (1.0 - smoothstep(0.84, 1.0, t))
            ring.append(bm.verts.new((x, cy + y, z_mod)))
        rings.append(ring)

    for j in range(n_z):
        r0, r1 = rings[j], rings[j + 1]
        for i in range(n_theta):
            inext = (i + 1) % n_theta
            bm.faces.new((r0[i], r0[inext], r1[inext], r1[i]))
    c_bot = bm.verts.new((0.0, cy, z_bot))
    c_top = bm.verts.new((0.0, cy, z_top))
    for i in range(n_theta):
        inext = (i + 1) % n_theta
        bm.faces.new((rings[0][inext], rings[0][i], c_bot))
        bm.faces.new((rings[n_z][i], rings[n_z][inext], c_top))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new("Vairocana_Padmasana_Legs_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    fill_uniform_zone_attribute(mesh, (0.0, 0.0, 0.0, 0.0))  # Cinnabar Kasaya robe!

    obj = bpy.data.objects.new("Vairocana_Padmasana_Legs", mesh)
    link_to_col(obj, col)
    obj.data.materials.append(mat_stone)
    set_smooth(obj)
    return obj


# =============================================================================
# 4. DUAL-STATE FOREARMS: PRESENT WEATHERED STUBS vs TANG DRAPED SLEEVES & HANDS
# =============================================================================
def build_sculpted_tube(name, points, radii_xy, col, mat, zone_rgba=(0.0, 0.0, 0.0, 0.0), n_seg=40, fold_freq=0.0, fold_amp=0.0, fracture_end=False, sleeve_flare_idx=-1):
    bm = bmesh.new()
    rings = []
    m = len(points)
    for idx, (pt, (rx, ry)) in enumerate(zip(points, radii_xy)):
        p = Vector(pt)
        tang = (Vector(points[1]) - p).normalized() if idx == 0 else ((p - Vector(points[idx - 1])).normalized() if idx == m - 1 else (Vector(points[idx + 1]) - Vector(points[idx - 1])).normalized())
        up = Vector((0, 1, 0)) if abs(tang.dot(Vector((0, 0, 1)))) > 0.92 else Vector((0, 0, 1))
        bn = tang.cross(up).normalized()
        nm = bn.cross(tang).normalized()
        tu = idx / max(1, m - 1)
        ring = []
        for k in range(n_seg):
            ang = 2.0 * math.pi * k / n_seg
            ca, sa = math.cos(ang), math.sin(ang)
            dr = fold_amp * (0.55 * math.sin(tu * fold_freq + 0.4 * sa) + 0.24 * math.sin(2.0 * (tu * fold_freq + 0.4 * sa))) if fold_freq else 0.0
            # Authentic hanging Tang wide robe cuff drape (广袖下垂)!
            cuff_drop = -0.26 * max(0.0, -sa) * (1.0 + 0.35 * math.cos(ang * 3.0)) if idx == sleeve_flare_idx else 0.0
            if fracture_end and idx >= m - 2:
                dr += 0.11 * math.sin(ang * 3.0 + 0.7) * math.cos(ang * 5.0 - 0.4) + 0.05 * math.sin(ang * 7.0)
            vpos = p + bn * ((rx + dr) * ca) + nm * ((ry + dr) * sa) + Vector((0.0, 0.0, cuff_drop))
            if fracture_end and idx == m - 1:
                vpos += tang * (0.14 * math.sin(ang * 2.0 + 0.4) + 0.07 * math.cos(ang * 5.0))
            ring.append(bm.verts.new(vpos))
        rings.append(ring)

    for j in range(m - 1):
        r0, r1 = rings[j], rings[j + 1]
        for k in range(n_seg):
            kn = (k + 1) % n_seg
            bm.faces.new((r0[k], r0[kn], r1[kn], r1[k]))
    c0 = bm.verts.new(Vector(points[0]))
    c1 = bm.verts.new(Vector(points[-1]))
    for k in range(n_seg):
        kn = (k + 1) % n_seg
        bm.faces.new((rings[0][kn], rings[0][k], c0))
        bm.faces.new((rings[-1][k], rings[-1][kn], c1))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    fill_uniform_zone_attribute(mesh, zone_rgba)
    obj = bpy.data.objects.new(name, mesh)
    link_to_col(obj, col)
    obj.data.materials.append(mat)
    set_smooth(obj)
    return obj


def build_exquisite_mudra_hand(name, palm_pos, palm_rot_deg, wrist_back_vec, thumb_side, mudra_type, col, mat):
    """Voxel-welded bare golden Tang wrist + sculpted plump palm + 5 articulated fingers!"""
    bm = bmesh.new()
    # Sculpted wrist stem extending back into Kasaya sleeve cuff (eliminates any seam!)
    w_pts = [Vector(wrist_back_vec), Vector((0, 0, -0.45)), Vector((0, 0, -0.10))]
    w_rads = [(0.34, 0.30), (0.31, 0.27), (0.36, 0.23)]
    w_rings = []
    for pt, (rx, ry) in zip(w_pts, w_rads):
        w_rings.append([bm.verts.new(pt + Vector((rx * math.cos(2 * math.pi * k / 20), ry * math.sin(2 * math.pi * k / 20), 0.0))) for k in range(20)])
    for j in range(len(w_rings) - 1):
        for k in range(20):
            kn = (k + 1) % 20
            bm.faces.new((w_rings[j][k], w_rings[j][kn], w_rings[j + 1][kn], w_rings[j + 1][k]))

    # Plump Tang palm with subtle inner concavity
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
    for v in bm.verts:
        if v.co.length <= 1.01 and v not in [x for r in w_rings for x in r]:
            v.co.x *= 0.45
            v.co.y *= 0.20
            v.co.z *= 0.52
            if v.co.y > 0.0:
                v.co.y -= 0.045 * gauss(v.co.x, 0.22) * gauss(v.co.z, 0.24)
            if v.co.z < 0.0:
                v.co.x *= (1.0 - 0.16 * (-v.co.z / 0.52))

    if mudra_type == "abhaya_vitarka":
        f_specs = [
            ((0.35 * thumb_side, 0.10, -0.02), [0.26, 0.23, 0.19], [26, 30, 20], [0.122, 0.104, 0.086, 0.060], -0.42 * thumb_side),
            ((0.26 * thumb_side, 0.02, 0.44),  [0.30, 0.25, 0.21], [16, 28, 26], [0.100, 0.085, 0.070, 0.050], 0.04 * thumb_side),
            ((0.08 * thumb_side, 0.01, 0.48),  [0.34, 0.27, 0.22], [8, 12, 10],  [0.104, 0.088, 0.072, 0.052], 0.0),
            ((-0.11 * thumb_side, 0.02, 0.45), [0.31, 0.25, 0.20], [12, 16, 14], [0.098, 0.082, 0.068, 0.048], -0.04 * thumb_side),
            ((-0.28 * thumb_side, 0.04, 0.39), [0.24, 0.20, 0.17], [18, 22, 18], [0.088, 0.074, 0.060, 0.044], -0.09 * thumb_side),
        ]
    else:
        f_specs = [
            ((0.35 * thumb_side, 0.07, -0.02), [0.25, 0.22, 0.18], [14, 16, 12], [0.122, 0.104, 0.086, 0.060], 0.32 * thumb_side),
            ((0.26 * thumb_side, 0.02, 0.44),  [0.30, 0.25, 0.21], [14, 18, 14], [0.100, 0.085, 0.070, 0.050], 0.05 * thumb_side),
            ((0.08 * thumb_side, 0.01, 0.48),  [0.33, 0.26, 0.21], [16, 20, 16], [0.104, 0.088, 0.072, 0.052], 0.0),
            ((-0.11 * thumb_side, 0.02, 0.45), [0.30, 0.24, 0.19], [18, 22, 18], [0.098, 0.082, 0.068, 0.048], -0.05 * thumb_side),
            ((-0.28 * thumb_side, 0.04, 0.39), [0.24, 0.19, 0.16], [22, 24, 20], [0.088, 0.074, 0.060, 0.044], -0.10 * thumb_side),
        ]

    for base_xyz, lens, curls, rads, splay in f_specs:
        pts = [Vector(base_xyz) - Vector((0, 0, 0.10)), Vector(base_xyz)]
        cur_dir = Vector((splay, 0.0, 1.0)).normalized()
        for seg_l, curl_d in zip(lens, curls):
            cur_dir = (Matrix.Rotation(math.radians(curl_d), 3, "X") @ cur_dir).normalized()
            pts.append(pts[-1] + cur_dir * seg_l)
        pts.append(pts[-1] + cur_dir * (rads[-1] * 0.72))
        rads_full = [rads[0] * 1.1] + rads + [rads[-1] * 0.28]

        n_sf = 16
        f_rings = []
        for si, (fp, fr) in enumerate(zip(pts, rads_full)):
            tv = (pts[1] - fp).normalized() if si == 0 else ((fp - pts[si - 1]).normalized() if si == len(pts) - 1 else (pts[si + 1] - pts[si - 1]).normalized())
            bv = tv.cross(Vector((1, 0, 0))).normalized() if abs(tv.x) < 0.9 else tv.cross(Vector((0, 1, 0))).normalized()
            nv = bv.cross(tv).normalized()
            f_rings.append([bm.verts.new(fp + bv * (fr * math.cos(2 * math.pi * k / n_sf)) + nv * (fr * math.sin(2 * math.pi * k / n_sf))) for k in range(n_sf)])
        for si in range(len(f_rings) - 1):
            for k in range(n_sf):
                kn = (k + 1) % n_sf
                bm.faces.new((f_rings[si][k], f_rings[si][kn], f_rings[si + 1][kn], f_rings[si + 1][k]))
        tip_c = bm.verts.new(pts[-1] + cur_dir * 0.014)
        for k in range(n_sf):
            kn = (k + 1) % n_sf
            bm.faces.new((f_rings[-1][k], f_rings[-1][kn], tip_c))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    obj.location = Vector(palm_pos)
    obj.rotation_euler = Euler([math.radians(a) for a in palm_rot_deg], "XYZ")
    link_to_col(obj, col)
    obj.data.materials.append(mat)

    # Seamless Voxel Weld for organic monolithic stone hand & wrist!
    rm = obj.modifiers.new("HandWeld", type="REMESH")
    rm.mode = "VOXEL"
    rm.voxel_size = 0.028
    rm.use_smooth_shade = True
    sm = obj.modifiers.new("HandSmooth", type="SMOOTH")
    sm.factor = 0.5
    sm.iterations = 3
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=rm.name)
    bpy.ops.object.modifier_apply(modifier=sm.name)
    fill_uniform_zone_attribute(obj.data, (1.0, 0.0, 0.0, 0.0))  # Pure Gold-Leaf Bare Hand!
    set_smooth(obj)
    return obj


def build_master_dual_arms(col_present, col_tang, mat_stone):
    cy = PEDESTAL_CENTER_Y - 0.14

    # PRESENT-DAY ASYMMETRIC WEATHERED FRACTURE STUBS (Kasaya Sleeve Zone = 0,0,0)
    build_sculpted_tube(
        "Vairocana_Present_ArmStub_Right",
        [(-3.26, cy + 0.78, 7.98), (-3.22, cy + 1.44, 7.42), (-3.06, cy + 1.98, 7.12)],
        [(0.96, 0.94), (0.82, 0.78), (0.62, 0.56)],
        col_present, mat_stone, zone_rgba=(0.0, 0.0, 0.0, 0.0), fold_freq=10.0, fold_amp=0.045, fracture_end=True
    )
    build_sculpted_tube(
        "Vairocana_Present_ArmStub_Left",
        [(+3.26, cy + 0.78, 7.98), (+3.26, cy + 1.54, 7.36), (+3.12, cy + 2.18, 6.96)],
        [(0.96, 0.94), (0.84, 0.80), (0.64, 0.58)],
        col_present, mat_stone, zone_rgba=(0.0, 0.0, 0.0, 0.0), fold_freq=10.0, fold_amp=0.045, fracture_end=True
    )

    # TANG 675 CE RESTORED DRAPED SLEEVES WITH WIDE HANGING CUFFS (seated deeply inside torso elbows!)
    build_sculpted_tube(
        "Vairocana_Tang_Restored_Sleeve_Right",
        [
            (-2.85, cy + 0.22, 8.55),
            (-3.12, cy + 1.18, 7.82),
            (-2.68, cy + 2.18, 8.10),
            (-2.12, cy + 2.66, 8.84),
        ],
        [(0.95, 0.92), (0.88, 0.86), (0.76, 0.72), (0.60, 0.54)],
        col_tang, mat_stone, zone_rgba=(0.0, 0.0, 0.0, 0.0), fold_freq=14.0, fold_amp=0.042, sleeve_flare_idx=3
    )
    build_exquisite_mudra_hand(
        "Vairocana_Tang_Restored_Hand_Right",
        (-1.92, cy + 2.86, 9.64), (-6.0, 8.0, 16.0), (0.0, 0.0, -0.95),
        thumb_side=+1.0, mudra_type="abhaya_vitarka", col=col_tang, mat=mat_stone
    )

    build_sculpted_tube(
        "Vairocana_Tang_Restored_Sleeve_Left",
        [
            (+2.85, cy + 0.22, 8.55),
            (+3.22, cy + 1.24, 7.52),
            (+3.16, cy + 2.34, 6.76),
            (+2.88, cy + 3.20, 6.38),
        ],
        [(0.95, 0.92), (0.88, 0.86), (0.74, 0.70), (0.56, 0.50)],
        col_tang, mat_stone, zone_rgba=(0.0, 0.0, 0.0, 0.0), fold_freq=14.0, fold_amp=0.042, sleeve_flare_idx=3
    )
    build_exquisite_mudra_hand(
        "Vairocana_Tang_Restored_Hand_Left",
        (+2.62, cy + 4.02, 6.18), (-118.0, 12.0, 12.0), (0.0, 0.0, -0.92),
        thumb_side=-1.0, mudra_type="varada", col=col_tang, mat=mat_stone
    )


def setup_preview_lighting(col_studio):
    sun_d = bpy.data.lights.new("Sun_Dawn", type="SUN")
    sun_d.energy = 3.2
    sun_d.color = (1.0, 0.92, 0.80)
    sun_d.angle = math.radians(1.6)
    sun_o = bpy.data.objects.new("Sun_Dawn", sun_d)
    sun_o.rotation_euler = Euler((math.radians(48.0), math.radians(12.0), math.radians(134.0)), "XYZ")
    link_to_col(sun_o, col_studio)

    world = bpy.context.scene.world
    if not world:
        world = bpy.data.worlds.new("Longmen_World")
        bpy.context.scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out_n = nt.nodes.new("ShaderNodeOutputWorld")
    bg_n = nt.nodes.new("ShaderNodeBackground")
    bg_n.inputs["Strength"].default_value = 0.22
    sky_n = nt.nodes.new("ShaderNodeTexSky")
    try:
        sky_n.sky_type = "MULTIPLE_SCATTERING"
    except Exception:
        sky_n.sky_type = "PREETHAM"
    sky_n.sun_elevation = math.radians(26.0)
    sky_n.sun_rotation = math.radians(134.0)
    nt.links.new(sky_n.outputs["Color"], bg_n.inputs["Color"])
    nt.links.new(bg_n.outputs["Background"], out_n.inputs["Surface"])


def configure_gpu_cycles(samples=24, rx=900, ry=900):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons.get("cycles")
    if prefs:
        cprefs = prefs.preferences
        for bk in ("OPTIX", "CUDA", "HIP", "ONEAPI"):
            try:
                cprefs.compute_device_type = bk
                cprefs.get_devices()
                devs = [d for d in cprefs.devices if d.type == bk]
                if devs:
                    for d in cprefs.devices:
                        d.use = (d.type == bk)
                    scene.cycles.device = "GPU"
                    break
            except Exception:
                continue
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.use_denoising = True
    scene.render.resolution_x = rx
    scene.render.resolution_y = ry
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 90
    scene.view_settings.exposure = -0.25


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
    clear_scene_safely()
    col_cad = get_or_create_collection("CAD_Architecture")
    col_hero = get_or_create_collection("Vairocana_Hero")
    col_present = get_or_create_collection("Vairocana_Present")
    col_tang = get_or_create_collection("Vairocana_Tang_Restoration")
    col_studio = get_or_create_collection("Lighting_Studio")

    mat_stone = make_preview_sculpt_mat("Longmen_Sculpt_Clay", (0.35, 0.32, 0.28))
    mat_eye = make_preview_sculpt_mat("Tang_Glazed_Emerald_Eye", (0.015, 0.08, 0.05))

    # Import Master 48-petal CAD Sumeru Pedestal & Mandorla Backing
    import_cad_stl_fast(os.path.join(CAD_EXPORT_DIR, "cad_pedestal_lotus.stl"), "CAD_Sumeru_Lotus_Pedestal", col_cad, mat_stone)
    import_cad_stl_fast(os.path.join(CAD_EXPORT_DIR, "cad_mandorla_datum.stl"), "CAD_Mandorla_Relief_Datum", col_cad, mat_stone)

    head_o, ears, eyes = build_master_vairocana_head_and_ears(col_hero, mat_stone, mat_eye)
    torso_o, bow_o = build_master_vairocana_torso(col_hero, mat_stone)
    legs_o = build_master_padmasana_legs(col_hero, mat_stone)
    build_master_dual_arms(col_present, col_tang, mat_stone)

    setup_preview_lighting(col_studio)
    configure_gpu_cycles(samples=24, rx=900, ry=900)

    # Preview close-up face + Tang restored sleeves & hands!
    for o in col_present.objects:
        o.hide_render = True
    for o in col_tang.objects:
        o.hide_render = False
    quick_render("Master_Check_Face", (1.6, 8.8, 15.1), (0.0, 0.7, 15.0), 78.0, os.path.join(RENDER_DIR, "master_01_face.jpg"), col_studio)
    quick_render("Master_Check_TangBody", (-7.5, 20.0, 9.6), (0.0, 0.8, 9.1), 40.0, os.path.join(RENDER_DIR, "master_02_body_hands.jpg"), col_studio)

    # Restore present-day default visibility
    for o in col_present.objects:
        o.hide_render = False
    for o in col_tang.objects:
        o.hide_render = True
        o.hide_viewport = True

    blend_path = os.path.join(PROJECT_DIR, "blender", "master_stage1_vairocana.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)

    return {
        "status": "ok",
        "head_polys": len(head_o.data.polygons),
        "torso_polys": len(torso_o.data.polygons),
        "legs_polys": len(legs_o.data.polygons),
        "blend_path": blend_path,
    }


if __name__ == "__main__":
    print(main())

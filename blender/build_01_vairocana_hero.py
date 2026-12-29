"""
Longmen Grottoes — Vairocana Buddha (卢舍那大佛)
Stage 1 (Refined Pass 2) — Blender 5.3 High-Craft Hero Sculptural Builder

Constructs the 1:1 scale (17.14 m total height) Vairocana Buddha seated atop
the Build123d OpenCASCADE octagonal Sumeru Lotus Throne with:
  - Seamless monolithic Tang sculpture transitions (zero shoulder spikes,
    zero neck-collar seams, voxel-welded seamless limbs & mudra hands).
  - Refined High Tang "Oriental Mona Lisa" face (4.00 m exact head height,
    sweeping crescent eyebrows, gracefully curved downcast almond eyelids,
    noble straight nose, serene faintly smiling Cupid's-bow lips, full oval
    cheeks, crisp sweeping water-wave hair 波状发纹 & domed ushnisha 肉髻).
  - Refined 1.90 m sculpted pendulous ears (smooth U-loop earlobes, concha,
    helix rim, zero pointy cap tips).
  - Sculpted broad sloped Tang shoulders, continuous draped upper arms,
    terraced concentric parabolic Kasaya folds (通肩大衣阶梯式衣纹), and
    inner Samkakshika undergarment with knotted chest sash bow.
  - Anatomically articulated Padmasana cross-legged seated base (结跏趺坐)
    with distinct folded knees, overlapping shins, upturned feet & cascading
    lotus-rim drapery folds.
  - Dual-state forearms:
      * Present-day asymmetric weathered fractured limestone stubs.
      * Tang Dynasty 675 CE seamless voxel-welded restored forearms & graceful
        Abhaya/Vitarka (right raised forward-facing) + knee-repose Varada (left).
"""

import math
import os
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
HEAD_TOP_Z = 17.14      # Total height = 17.14 m, Head height = 4.00 m
EAR_LENGTH_M = 1.90


def clamp(x, lo, hi):
    return lo if x < lo else (hi if x > hi else x)


def smoothstep(edge0, edge1, x):
    if edge1 == edge0:
        return 0.0
    t = clamp((x - edge0) / (edge1 - edge0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def gauss(d, sigma):
    return math.exp(-0.5 * (d / sigma) ** 2)


def get_or_create_collection(name, parent=None):
    if name in bpy.data.collections:
        col = bpy.data.collections[name]
    else:
        col = bpy.data.collections.new(name)
        (parent or bpy.context.scene.collection).children.link(col)
    return col


def link_object_to_collection(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)


def clear_scene_safely():
    """Removes scene objects without calling read_factory_settings() (preserves MCP add-on!)."""
    bpy.ops.object.select_all(action="DESELECT")
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for mesh in list(bpy.data.meshes):
        if mesh.users == 0:
            bpy.data.meshes.remove(mesh)
    for mat in list(bpy.data.materials):
        if mat.users == 0:
            bpy.data.materials.remove(mat)
    for cam in list(bpy.data.cameras):
        if cam.users == 0:
            bpy.data.cameras.remove(cam)
    for lgt in list(bpy.data.lights):
        if lgt.users == 0:
            bpy.data.lights.remove(lgt)
    for col in list(bpy.data.collections):
        if col.users == 0 or col.name in (
            "Collection", "CAD_Architecture", "Vairocana_Hero",
            "Vairocana_Present", "Vairocana_Tang_Restoration",
            "Fengxian_Cliff", "Attendants", "Lighting_Studio",
        ):
            try:
                bpy.data.collections.remove(col)
            except Exception:
                pass


def set_smooth_shading(obj):
    if obj.type != "MESH" or not obj.data.polygons:
        return
    mesh = obj.data
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    mesh.update()


def join_and_remesh_seamless(objs, new_name, col, mat, voxel_size=0.055, smooth_iters=3, smooth_factor=0.5):
    """Joins multiple overlapping sculptural solids and voxel-remeshes + smooths them into one monolithic stone mesh."""
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1:
        bpy.ops.object.join()
    merged = bpy.context.active_object
    merged.name = new_name

    # Apply Voxel Remesh for clean seamless monolithic transitions
    rm = merged.modifiers.new(name="VoxelWeld", type="REMESH")
    rm.mode = "VOXEL"
    rm.voxel_size = voxel_size
    rm.use_smooth_shade = True
    bpy.ops.object.modifier_apply(modifier=rm.name)

    if smooth_iters > 0:
        sm = merged.modifiers.new(name="SculptSmooth", type="SMOOTH")
        sm.factor = smooth_factor
        sm.iterations = smooth_iters
        bpy.ops.object.modifier_apply(modifier=sm.name)

    link_object_to_collection(merged, col)
    merged.data.materials.clear()
    merged.data.materials.append(mat)
    set_smooth_shading(merged)
    return merged


def create_sculpt_clay_material(name="Longmen_Limestone_Clay", color=(0.30, 0.28, 0.25, 1.0), roughness=0.76):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    if bsdf:
        # Subtle AO-tinted clay shader so sculptural relief & facial folds read clearly during review!
        ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
        ao.samples = 8
        ao.inputs["Distance"].default_value = 0.65
        ao.inputs["Color"].default_value = color
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.blend_type = "MULTIPLY"
        mix.inputs["Factor"].default_value = 0.55
        mix.inputs[6].default_value = color
        nt.links.new(ao.outputs["AO"], mix.inputs[7])
        nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = roughness
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = 0.30
    return mat


def import_cad_stl(filepath, name, col, scale=0.001, mat=None):
    bpy.ops.wm.stl_import(filepath=filepath)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (scale, scale, scale)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    link_object_to_collection(obj, col)
    if mat:
        obj.data.materials.clear()
        obj.data.materials.append(mat)
    return obj


# =============================================================================
# 1. REFINED HIGH TANG HEAD & NECK (4.00 m EXACT) + 1.90 m PENDULOUS EARS
# =============================================================================
def build_vairocana_head_and_neck(col, mat_stone, mat_eye):
    """
    Constructs a 260 x 204 analytically sculpted High Tang Head & Neck mesh
    (exact 4.00 m head height, serene oval cheeks, lyrical arched brows,
    curved downcast almond eyes, delicate Cupid's-bow smile, flowing
    water-wave hair 波状发纹, domed ushnisha 肉髻, and smooth neck-trapezius blend).
    """
    n_theta = 260
    n_s = 204

    z_min = 11.75       # Extends cleanly into upper torso for seamless shoulder-neck union
    z_chin = HEAD_CHIN_Z
    z_top = HEAD_TOP_Z
    head_y_center = PEDESTAL_CENTER_Y - 0.14

    bm = bmesh.new()
    rings = []

    for j in range(n_s + 1):
        t = j / n_s
        if t < 0.13:
            u = t / 0.13
            z = z_min + (z_chin - 0.10 - z_min) * u
        elif t < 0.77:
            u = (t - 0.13) / 0.64
            z = (z_chin - 0.10) + 2.94 * u  # 13.04 .. 15.98 (ultra-dense facial sculpting)
        else:
            u = (t - 0.77) / 0.23
            u_eased = math.sin(u * math.pi * 0.5)
            z = 15.98 + (z_top - 15.98) * u_eased

        fz = z - z_chin  # chin = 0.00, ushnisha top = 4.00

        # Smooth anatomical silhouette envelope (true High Tang rounded oval!)
        if fz < -0.10:
            # Solid stately Tang neck flowing naturally into trapezius/collarbone (NO flat saucer lip!)
            u_n = clamp((fz - (z_min - z_chin)) / (-0.10 - (z_min - z_chin)), 0.0, 1.0)
            trapezius = (1.0 - smoothstep(0.0, 0.58, u_n)) ** 1.5
            rx = 1.16 + 0.58 * trapezius
            ry_f = 1.08 + 0.30 * trapezius
            ry_b = 1.14 + 0.38 * trapezius
            y_shift = -0.14 * (1.0 - u_n)
        elif fz < 0.0:
            # Smooth submental double-chin softness into front jaw (zero seam step!)
            u_c = smoothstep(0.0, 1.0, (fz + 0.10) / 0.10)
            rx = 1.16 * (1.0 - u_c) + 0.74 * u_c + 0.24 * math.sin(u_c * math.pi)
            ry_f = 1.08 + 0.34 * u_c
            ry_b = 1.14 + 0.02 * u_c
            y_shift = 0.0
        elif fz <= 3.32:
            # Exquisite rounded High Tang oval head (tapered temples -> no boxy upper forehead!)
            if fz < 1.25:
                u = fz / 1.25
                rx = 0.74 + 0.54 * (math.sin(u * math.pi * 0.5) ** 0.72)  # Full serene jaw to cheeks (max 1.28 m)
            elif fz < 2.45:
                u = (fz - 1.25) / 1.20
                rx = 1.28 - 0.11 * (u ** 1.55)  # Gentle classical taper at temples
            else:
                u = clamp((fz - 2.45) / 0.90, 0.0, 1.0)
                rx = 1.17 * math.sqrt(max(0.10, 1.0 - 0.80 * (u ** 2.0)))

            # Front oval projection
            if fz < 0.36:
                u = fz / 0.36
                ry_f = 1.16 + 0.32 * (math.sin(u * math.pi * 0.5) ** 0.75)
            elif fz < 2.45:
                u = (fz - 0.36) / 2.09
                ry_f = 1.48 + 0.06 * math.sin(u * math.pi) - 0.14 * (u ** 1.9)
            else:
                u = clamp((fz - 2.45) / 0.90, 0.0, 1.0)
                ry_f = 1.34 * math.sqrt(max(0.10, 1.0 - 0.82 * (u ** 2.0)))

            # Occiput fullness
            if fz < 2.40:
                u = fz / 2.40
                ry_b = 1.14 + 0.34 * math.sin(u * math.pi * 0.76)
            else:
                u = clamp((fz - 2.40) / 0.95, 0.0, 1.0)
                ry_b = 1.36 * math.sqrt(max(0.10, 1.0 - 0.82 * (u ** 2.0)))
            y_shift = 0.03 * smoothstep(0.0, 0.5, fz) * (1.0 - smoothstep(2.3, 3.3, fz))
        else:
            # High rounded domed Ushnisha (高肉髻, fz in [3.32, 4.00])
            u_u = clamp((fz - 3.32) / 0.68, 0.0, 1.0)
            r_dome = 0.76 * math.sqrt(max(1e-6, 1.0 - (u_u ** 2.02)))
            rx = r_dome
            ry_f = r_dome * 0.98
            ry_b = r_dome * 1.02
            y_shift = -0.07 * smoothstep(0.0, 0.35, u_u)

        # Gentle collar indentation between skull dome and high ushnisha
        if 3.08 < fz < 3.50:
            w_pinch = math.exp(-0.5 * ((fz - 3.29) / 0.085) ** 2)
            rx *= (1.0 - 0.09 * w_pinch)
            ry_f *= (1.0 - 0.09 * w_pinch)
            ry_b *= (1.0 - 0.09 * w_pinch)

        if j == n_s:
            v_apex = bm.verts.new((0.0, head_y_center - 0.07, z_top))
            rings.append([v_apex])
            continue

        ring_verts = []
        for i in range(n_theta):
            theta = -math.pi + (2.0 * math.pi * i) / n_theta  # 0 = +Y front
            st = math.sin(theta)
            ct = math.cos(theta)
            ry = ry_f if ct >= 0.0 else ry_b

            # Subtle oval cheek fullness (smoothly fades out above eyes so forehead stays classically rounded!)
            if 0.08 < fz < 1.75 and ct > 0.0:
                cheek_full = 0.065 * math.sin(clamp((fz - 0.08) / 1.67, 0.0, 1.0) * math.pi) * (st * st) * ct
            else:
                cheek_full = 0.0

            x = rx * st * (1.0 + cheek_full)
            y = ry * ct + y_shift

            # Rounded chin cushion & soft Tang submental contour
            if -0.15 < fz < 0.34 and ct > 0.1:
                y += 0.115 * gauss(fz - 0.17, 0.13) * (ct ** 2.4) * gauss(x, 0.40)
                y += 0.055 * gauss(fz + 0.04, 0.095) * (ct ** 2.0) * gauss(x, 0.52)

            # =================================================================
            # REFINED HIGH TANG FACIAL SCULPTING ("东方的蒙娜丽莎")
            # =================================================================
            dy = 0.0
            if ct > 0.05 and -0.08 < fz < 2.95:
                front_mask = smoothstep(0.05, 0.45, ct)
                ax = abs(x)

                # Soft facial plane shaping
                face_plane_w = smoothstep(0.0, 0.50, fz) * (1.0 - smoothstep(2.15, 2.75, fz)) * gauss(x, 0.90)
                dy -= 0.055 * face_plane_w * front_mask

                # Full plump High Tang cheekbones & lower cheek grace
                dy += 0.110 * gauss(ax - 0.66, 0.29) * gauss(fz - 1.24, 0.30) * front_mask
                dy += 0.072 * gauss(ax - 0.58, 0.28) * gauss(fz - 0.72, 0.28) * front_mask

                # Soft orbital hollows under the arched brows
                d_orb_x = (ax - 0.54) / 0.35
                d_orb_z = (fz - 1.69) / 0.23
                orb_hollow = math.exp(-0.5 * (d_orb_x ** 2 + d_orb_z ** 2))
                medial_hollow = gauss(ax - 0.29, 0.15) * gauss(fz - 1.67, 0.17)
                dy -= (0.145 * orb_hollow + 0.055 * medial_hollow) * front_mask

                # LYRICAL ARCHED CRESCENT EYEBROWS (弯眉如月 — higher graceful arc!)
                if ax < 1.15:
                    brow_u = (ax - 0.54) / 0.46
                    brow_z = 2.04 - 0.23 * (brow_u ** 2) - 0.025 * (brow_u ** 3)
                    brow_env = smoothstep(0.06, 0.17, ax) * (1.0 - smoothstep(0.84, 1.06, ax))
                    d_brow = fz - brow_z
                    brow_prof = math.exp(-0.5 * (d_brow / (0.082 if d_brow >= 0 else 0.040)) ** 2)
                    dy += 0.098 * brow_prof * brow_env * front_mask

                # NOBLE STRAIGHT TANG NOSE
                nose_v = clamp((1.88 - fz) / (1.88 - 1.13), 0.0, 1.0)
                if 0.93 < fz < 2.02 and ax < 0.52:
                    bridge_w = 0.108 + 0.062 * (nose_v ** 1.35)
                    if fz >= 1.13:
                        long_prof = smoothstep(1.98, 1.76, fz) * (0.40 + 0.60 * (nose_v ** 0.85))
                    else:
                        long_prof = smoothstep(0.94, 1.13, fz)
                    bridge_h = 0.365 * long_prof * gauss(ax, bridge_w)
                    tip_bulb = 0.072 * gauss(ax, 0.14) * gauss(fz - 1.13, 0.090)
                    alae = 0.118 * gauss(ax - 0.205, 0.088) * gauss(fz - 1.07, 0.080)
                    alar_crease = -0.026 * gauss(ax - 0.315, 0.050) * gauss(fz - 1.07, 0.085)
                    nostril_cut = -0.082 * gauss(ax - 0.130, 0.044) * gauss(fz - 0.99, 0.032)
                    dy += (bridge_h + tip_bulb + alae + alar_crease + nostril_cut) * front_mask

                # Delicate Philtrum
                if 0.78 < fz < 1.04 and ax < 0.24:
                    ph_env = smoothstep(0.78, 0.84, fz) * (1.0 - smoothstep(0.97, 1.04, fz))
                    dy += (-0.024 * gauss(ax, 0.050) + 0.015 * gauss(ax - 0.080, 0.038)) * ph_env * front_mask

                # GRACEFUL CURVED DOWNCAST ALMOND EYES (双目微垂, 弧线柔美如柳叶新月)
                if 0.20 < ax < 0.90 and 1.38 < fz < 1.90:
                    ex = (ax - 0.55) / 0.275  # -1 inner corner .. +1 outer corner
                    if abs(ex) < 1.10:
                        eye_span = smoothstep(1.06, 0.78, abs(ex))
                        # Graceful willow-leaf curved slit: dips gently at inner canthus, arches softly across center, sweeps gently up at outer corner!
                        arch = max(0.0, 1.0 - ex * ex)
                        slit_z = 1.560 + 0.048 * ex + 0.035 * arch - 0.055 * (arch ** 1.6) * (0.5 + 0.5 * ex)
                        # Sweeping upper eyelid dome curving smoothly above slit
                        upper_lid_z = slit_z + 0.052 * arch + 0.008
                        lower_lid_z = slit_z - 0.026 * arch - 0.005

                        # Plump smooth upper eyelid hood
                        upper_cushion = 0.132 * gauss(fz - (upper_lid_z + 0.068), 0.066) * eye_span
                        # Crisp delicate upper eyelid crease
                        upper_crease = -0.034 * gauss(fz - (upper_lid_z + 0.138), 0.020) * eye_span
                        # Refined subtle lower eyelid margin (softer & thinner than pass 1!)
                        lower_cushion = 0.048 * gauss(fz - (lower_lid_z - 0.032), 0.036) * eye_span
                        # Clean crescent eye slit revealing recessed eyeball
                        slit_recess = -0.098 * gauss(fz - slit_z, 0.022) * smoothstep(0.98, 0.58, abs(ex))

                        dy += (upper_cushion + upper_crease + lower_cushion + slit_recess) * front_mask

                # SERENE HIGH TANG SMILING LIPS (含笑微唇, 唇峰优雅)
                if 0.34 < fz < 0.96 and ax < 0.60:
                    mx = ax / 0.42  # total mouth width 0.84 m
                    smile_z = 0.700 - 0.015 * math.cos(min(mx, 1.0) * math.pi) + 0.046 * (min(mx, 1.15) ** 2.2)
                    lip_span = smoothstep(1.06, 0.70, mx)

                    # Refined Cupid's bow upper lip
                    cupid_lift = 0.014 * gauss(ax - 0.105, 0.055) - 0.010 * gauss(ax, 0.042)
                    upper_lip_z = smile_z + 0.052 * (1.0 - 0.58 * min(mx, 1.0) ** 2) + cupid_lift
                    upper_lip = 0.112 * gauss(fz - upper_lip_z, 0.040) * lip_span
                    upper_lip += 0.022 * gauss(ax, 0.08) * gauss(fz - (smile_z + 0.030), 0.028)

                    # Soft rounded lower lip cushion
                    lower_lip_z = smile_z - 0.068 * (1.0 - 0.52 * min(mx, 1.0) ** 2)
                    lower_lip = 0.118 * gauss(fz - lower_lip_z, 0.052) * smoothstep(0.98, 0.56, mx)

                    # Crisp serene mouth line + subtle smiling corner dimples
                    mouth_slit = -0.072 * gauss(fz - smile_z, 0.017) * smoothstep(1.04, 0.78, mx)
                    corner_dimple = -0.046 * gauss(ax - 0.425, 0.070) * gauss(fz - (smile_z + 0.012), 0.060)
                    chin_cleft = -0.054 * gauss(fz - 0.48, 0.072) * gauss(ax, 0.32)

                    dy += (upper_lip + lower_lip + mouth_slit + corner_dimple + chin_cleft) * front_mask

                # Delicate Urna (白毫)
                dy += 0.026 * gauss(ax, 0.048) * gauss(fz - 1.99, 0.048) * front_mask

            # =================================================================
            # THREE AUSPICIOUS NECK CREASES (颈部三道纹)
            # =================================================================
            if -0.82 < fz < -0.10 and ct > -0.20:
                neck_mask = smoothstep(-0.20, 0.35, ct)
                for crease_z in (-0.24, -0.48, -0.70):
                    cz = crease_z - 0.042 * max(0.0, ct)
                    fold = -0.030 * gauss(fz - cz, 0.022) + 0.018 * gauss(fz - (cz + 0.048), 0.038)
                    x += fold * st * neck_mask
                    y += fold * ct * neck_mask

            # =================================================================
            # RICHER FLOWING WATER-WAVE HAIR (水波状高发髻 — visible from front & 3/4!)
            # =================================================================
            abs_th = abs(theta)
            if abs_th < 0.72:
                u_h = abs_th / 0.72
                # Graceful Tang arched center-dipped hairline
                hairline_fz = 2.58 + 0.13 * math.sin(u_h * math.pi) - 0.06 * (u_h ** 2)
            elif abs_th < 1.38:
                u_h = (abs_th - 0.72) / 0.66
                hairline_fz = 2.52 - 0.80 * smoothstep(0.0, 1.0, u_h)
            else:
                u_h = clamp((abs_th - 1.38) / 0.65, 0.0, 1.0)
                hairline_fz = 1.72 - 1.32 * smoothstep(0.0, 1.0, u_h)

            hair_mask = smoothstep(hairline_fz - 0.035, hairline_fz + 0.065, fz)
            if hair_mask > 0.001:
                cap_step = 0.072 * hair_mask
                if fz < 3.28:
                    # Crisp rhythmic sweeping Tang water-wave ribbons across forehead crown, sides & back!
                    wave_phase = (fz - hairline_fz) * 16.5 + 1.55 * math.sin(abs_th * 5.5) + 0.45 * math.cos(abs_th * 11.0)
                    wave_rib = 0.56 * math.sin(wave_phase) + 0.24 * math.sin(2.0 * wave_phase)
                    flow_mod = 0.78 + 0.22 * math.cos(abs_th * 9.0)
                    hair_disp = cap_step + 0.044 * wave_rib * flow_mod * hair_mask
                else:
                    # Spiralling wave bands ascending cleanly around the high dome ushnisha
                    u_spiral = (fz - 3.28) * 19.5 + 0.95 * math.sin(abs_th * 4.5)
                    wave_rib = 0.56 * math.sin(u_spiral) + 0.22 * math.sin(2.0 * u_spiral)
                    pole_fade = 1.0 - smoothstep(3.86, 3.99, fz)
                    hair_disp = cap_step * 0.88 + 0.036 * wave_rib * pole_fade

                r_len = math.hypot(x, y) + 1e-6
                x += hair_disp * (x / r_len)
                y += hair_disp * (y / r_len)

            y += dy

            # Benevolent 5.5-deg forward downward gaze tilt
            tilt_rad = math.radians(5.5) * smoothstep(12.20, 13.35, z)
            py_rel = y
            pz_rel = z - 12.95
            y_tilted = py_rel * math.cos(tilt_rad) + pz_rel * math.sin(tilt_rad)
            z_tilted = -py_rel * math.sin(tilt_rad) + pz_rel * math.cos(tilt_rad) + 12.95

            ring_verts.append(bm.verts.new((x, head_y_center + y_tilted, z_tilted)))
        rings.append(ring_verts)

    for j in range(n_s - 1):
        r0, r1 = rings[j], rings[j + 1]
        for i in range(n_theta):
            i_n = (i + 1) % n_theta
            bm.faces.new((r0[i], r0[i_n], r1[i_n], r1[i]))

    last_ring = rings[n_s - 1]
    apex_v = rings[n_s][0]
    for i in range(n_theta):
        i_n = (i + 1) % n_theta
        bm.faces.new((last_ring[i], last_ring[i_n], apex_v))

    base_center = bm.verts.new((0.0, head_y_center - 0.14, z_min))
    for i in range(n_theta):
        i_n = (i + 1) % n_theta
        bm.faces.new((rings[0][i_n], rings[0][i], base_center))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    # Exact apex calibration to 17.140 m
    max_z = max(v.co.z for v in bm.verts)
    z_corr = HEAD_TOP_Z - max_z
    for v in bm.verts:
        v.co.z += z_corr * smoothstep(12.0, 13.2, v.co.z)

    mesh = bpy.data.meshes.new("Vairocana_Head_Neck_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    head_obj = bpy.data.objects.new("Vairocana_Head_Neck", mesh)
    link_object_to_collection(head_obj, col)
    head_obj.data.materials.append(mat_stone)
    set_smooth_shading(head_obj)

    # =========================================================================
    # 1B. REFINED 1.90 m SCULPTED TANG EARS (Smooth rounded U-lobe, closer to head)
    # =========================================================================
    ear_objs = []
    for side, side_name in ((+1.0, "Left"), (-1.0, "Right")):
        ebm = bmesh.new()
        nu, nv = 48, 32
        ear_z_bot = 13.20
        ear_z_top = 15.10  # EXACT 1.90 m!
        ear_y_base = head_y_center - 0.04  # Swept classically slightly behind cheek plane
        ear_x_attach = side * 1.15

        e_rings = []
        for iu in range(nu + 1):
            # Cosine spacing at both tips so earlobe & top helix are silky rounded domes (zero pointy tip!)
            u = 0.5 * (1.0 - math.cos(math.pi * iu / nu))
            z_e = ear_z_bot + (ear_z_top - ear_z_bot) * u

            # Smooth plump rounded U-loop at bottom earlobe (zero pointy tip!) and smooth top helix
            bot_round = math.sqrt(clamp(u / 0.09, 0.0, 1.0)) if u < 0.09 else 1.0
            top_round = math.sqrt(clamp((1.0 - u) / 0.12, 0.0, 1.0)) if u > 0.88 else 1.0
            tip_env = bot_round * top_round
            if u < 0.38:
                # Plump thick rounded pendulous Tang earlobe (耳垂丰厚圆润)
                t_l = u / 0.38
                breadth = (0.21 + 0.07 * math.sin(t_l * math.pi * 0.8)) * tip_env
                thick = (0.135 + 0.015 * math.sin(t_l * math.pi)) * tip_env
                out_x = 0.13 + 0.06 * t_l
                y_off = 0.04 - 0.04 * t_l
            elif u < 0.86:
                # Main sculpted auricle
                t_m = (u - 0.38) / 0.48
                breadth = (0.29 + 0.11 * math.sin(t_m * math.pi * 0.88)) * tip_env
                thick = 0.135 * tip_env
                out_x = 0.19 + 0.08 * math.sin(t_m * math.pi * 0.85)
                y_off = 0.00 - 0.13 * t_m
            else:
                # Smoothly rounded top helix crown
                t_t = (u - 0.86) / 0.14
                breadth = 0.28 * tip_env
                thick = 0.12 * tip_env
                out_x = 0.19 * (1.0 - 0.55 * t_t)
                y_off = -0.13 - 0.05 * t_t

            ring = []
            for iv in range(nv):
                ang = (2.0 * math.pi * iv) / nv
                ca, sa = math.cos(ang), math.sin(ang)
                local_x = thick * ca
                local_y = breadth * sa

                if 0.30 < u < 0.88 and ca > 0.0:
                    helix_rim = 0.048 * gauss(sa + 0.72, 0.28) * ca
                    concha = -0.078 * gauss(sa - 0.08, 0.36) * gauss(u - 0.56, 0.18) * ca
                    tragus = 0.038 * gauss(sa - 0.78, 0.20) * gauss(u - 0.45, 0.09) * ca
                    local_x += helix_rim + concha + tragus

                if 0.10 < u < 0.28:
                    pierce = -0.034 * gauss(sa, 0.26) * gauss(u - 0.19, 0.055) * abs(ca)
                    local_x += pierce * (1.0 if ca >= 0 else -1.0)

                # Sweep ear gracefully backward at 26 deg so front view looks dignified & close-set
                rot_a = math.radians(-26.0 * side)
                rx_e = local_x * math.cos(rot_a) - local_y * math.sin(rot_a)
                ry_e = local_x * math.sin(rot_a) + local_y * math.cos(rot_a)

                vx = ear_x_attach + side * (out_x + rx_e)
                vy = ear_y_base + y_off + ry_e
                ring.append(ebm.verts.new((vx, vy, z_e)))
            e_rings.append(ring)

        for iu in range(nu):
            r0, r1 = e_rings[iu], e_rings[iu + 1]
            for iv in range(nv):
                iv_n = (iv + 1) % nv
                if side > 0:
                    ebm.faces.new((r0[iv], r0[iv_n], r1[iv_n], r1[iv]))
                else:
                    ebm.faces.new((r0[iv_n], r0[iv], r1[iv], r1[iv_n]))

        bot_c = ebm.verts.new((ear_x_attach + side * 0.12, ear_y_base + 0.05, ear_z_bot))
        top_c = ebm.verts.new((ear_x_attach + side * 0.09, ear_y_base - 0.18, ear_z_top))
        for iv in range(nv):
            iv_n = (iv + 1) % nv
            ebm.faces.new((e_rings[0][iv_n], e_rings[0][iv], bot_c))
            ebm.faces.new((e_rings[nu][iv], e_rings[nu][iv_n], top_c))

        bmesh.ops.recalc_face_normals(ebm, faces=ebm.faces)
        emesh = bpy.data.meshes.new(f"Vairocana_Ear_{side_name}_Mesh")
        ebm.to_mesh(emesh)
        ebm.free()

        eobj = bpy.data.objects.new(f"Vairocana_Ear_{side_name}", emesh)
        link_object_to_collection(eobj, col)
        eobj.data.materials.append(mat_stone)
        set_smooth_shading(eobj)
        ear_objs.append(eobj)

    # =========================================================================
    # 1C. RECESSED GLAZED EYEBALLS (琉璃眼珠)
    # =========================================================================
    eye_objs = []
    for side, side_name in ((+1.0, "Left"), (-1.0, "Right")):
        bpy.ops.mesh.primitive_uv_sphere_add(
            segments=24, ring_count=16, radius=0.140,
            location=(side * 0.54, head_y_center + 1.31, 14.70 + z_corr)
        )
        ey = bpy.context.active_object
        ey.name = f"Vairocana_Eyeball_{side_name}"
        ey.scale = (1.18, 0.85, 0.92)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        link_object_to_collection(ey, col)
        ey.data.materials.append(mat_eye)
        set_smooth_shading(ey)
        eye_objs.append(ey)

    return head_obj, ear_objs, eye_objs


# =============================================================================
# 2. SEAMLESS MONOLITHIC TORSO + SLOPED SHOULDERS + DRAPED ARMS + KASAYA FOLDS
# =============================================================================
def build_vairocana_torso_and_upper_arms(col, mat_stone):
    """
    Constructs a SINGLE continuous monolithic Upper Torso + Sloped Tang Shoulders +
    Upper Draped Sleeves silhouette (Z = 6.00 .. 12.22 m) — zero shoulder spikes!
    """
    n_theta = 240
    n_z = 170
    z_bot = 5.95
    z_top = 12.22
    cy = PEDESTAL_CENTER_Y - 0.14

    bm = bmesh.new()
    rings = []

    for j in range(n_z + 1):
        t = j / n_z
        z = z_bot + (z_top - z_bot) * t

        # Majestic broad High Tang torso with smoothly integrated sloping shoulders!
        if t < 0.24:
            u = t / 0.24
            rx = 3.15 - 0.60 * smoothstep(0.0, 1.0, u)      # Waist tapers smoothly 3.15 -> 2.55 m
            ry_f = 1.98 - 0.18 * smoothstep(0.0, 1.0, u)
            ry_b = 1.82 - 0.08 * smoothstep(0.0, 1.0, u)
        elif t < 0.72:
            u = (t - 0.24) / 0.48
            # Broad powerful Tang chest & upper arms envelope (reaches rx = 3.72 m => 7.44 m draped deltoid span!)
            rx = 2.55 + 1.18 * (math.sin(u * math.pi * 0.62) ** 0.80)
            ry_f = 1.80 + 0.34 * math.sin(u * math.pi * 0.75)
            ry_b = 1.74 + 0.16 * math.sin(u * math.pi * 0.70)
        else:
            # Smoothly rounded sloping Tang shoulders & trapezius flowing seamlessly into neck base (rx = 1.24 m)!
            u = (t - 0.72) / 0.28
            # Cosine-arch deltoid shoulder cap curving smoothly inward to neck!
            s_cap = smoothstep(0.0, 1.0, u)
            shoulder_round = math.cos(u * math.pi * 0.5) ** 0.72
            rx = 1.24 + (3.68 - 1.24) * shoulder_round
            ry_f = 1.16 + (2.06 - 1.16) * (1.0 - s_cap)
            ry_b = 1.22 + (1.84 - 1.22) * (1.0 - s_cap)

        ring = []
        for i in range(n_theta):
            theta = -math.pi + (2.0 * math.pi * i) / n_theta  # 0 = +Y front
            st = math.sin(theta)
            ct = math.cos(theta)
            ry = ry_f if ct >= 0.0 else ry_b

            # Subtle sculptural arm-vs-torso separation groove along the flanks (|theta| ~ 58 deg)
            # so the draped upper arms read naturally beside the ribcage without ANY detached seams!
            arm_env = smoothstep(7.20, 8.30, z) * (1.0 - smoothstep(10.20, 11.15, z))
            arm_crease = -0.18 * gauss(abs(theta) - 0.96, 0.15) * arm_env * smoothstep(-0.2, 0.5, ct)
            arm_bulge = 0.22 * gauss(abs(theta) - 1.38, 0.26) * arm_env

            super_mod = 1.0 + 0.055 * (st ** 2) * (ct ** 2) * smoothstep(0.20, 0.72, t) * (1.0 - smoothstep(0.76, 1.0, t))
            x = (rx + arm_bulge) * st * super_mod
            y = (ry + arm_crease) * ct * super_mod

            # Natural upper-arm elbow sweep forward below Z = 9.5 m
            if abs(theta) > 0.95 and z < 9.6 and z > 6.8:
                elb_w = smoothstep(9.6, 7.6, z) * smoothstep(6.7, 7.4, z) * gauss(abs(theta) - 1.42, 0.34)
                y += 0.58 * elb_w

            # Natural Tang chest & gentle serene belly contour
            if ct > 0.0:
                y += 0.22 * gauss(z - 9.85, 1.10) * gauss(abs(x) - 0.92, 1.00) * (ct ** 1.5)
                y += 0.18 * gauss(z - 7.35, 1.00) * gauss(x, 1.50) * (ct ** 1.8)

            # =================================================================
            # ICONIC TANG KASAYA CONCENTRIC STEPPED DRAPERY (通肩大衣阶梯式衣纹)
            # =================================================================
            disp = 0.0
            collar_z = 10.38 + 0.21 * (x ** 2)

            if ct > -0.20:
                vis_mask = smoothstep(-0.20, 0.35, ct)
                # Keep outer shoulder silhouette silky smooth (soften fold amplitude near grazing |theta| > 1.05!)
                sil_soft = 1.0 - 0.62 * smoothstep(0.95, 1.55, abs(theta))
                if z < collar_z + 0.16:
                    # Raised rolled Kasaya neckline collar
                    collar_rim = 0.110 * gauss(z - collar_z, 0.110) * smoothstep(0.0, 0.45, ct)
                    # Uninterrupted continuous parabolic concentric U-drapery folds (zero cross-hatch waffle!)
                    s_fold = (collar_z - z) - 0.036 * (x ** 2) * smoothstep(0.0, 3.0, collar_z - z)
                    if s_fold > 0.0:
                        fold_fade = smoothstep(0.0, 0.22, s_fold) * smoothstep(5.98, 6.45, z)
                        phi = s_fold * (2.0 * math.pi / 0.48)
                        stepped = 0.56 * math.sin(phi) + 0.23 * math.sin(2.0 * phi - 0.35) + 0.08 * math.sin(3.0 * phi - 0.7)
                        amp = 0.086 * sil_soft * (0.68 + 0.32 * ct)
                        disp += (amp * stepped * fold_fade + collar_rim) * vis_mask
                    else:
                        disp += collar_rim * vis_mask
                else:
                    # Exposed noble upper chest + diagonal inner Samkakshika robe & knotted chest bow tie!
                    inner_line_z = 11.12 + 0.34 * x
                    inner_band = smoothstep(inner_line_z - 0.06, inner_line_z + 0.04, z)
                    if z < inner_line_z + 0.10 and ct > 0.25:
                        lapel = 0.055 * gauss(z - inner_line_z, 0.062) + 0.032 * (1.0 - inner_band)
                        sash_ribbon = 0.046 * gauss(z - 10.88, 0.052) * gauss(x + 0.16, 0.70)
                        bow_knot = 0.064 * gauss(x + 0.12, 0.13) * gauss(z - 10.88, 0.10)
                        bow_loops = 0.044 * (
                            gauss(x + 0.35, 0.11) * gauss(z - 10.84, 0.085)
                            + gauss(x - 0.11, 0.11) * gauss(z - 10.84, 0.085)
                        )
                        disp += (lapel + sash_ribbon + bow_knot + bow_loops) * smoothstep(0.25, 0.60, ct)

            r_len = math.hypot(x, y) + 1e-6
            x += disp * (x / r_len)
            y += disp * (y / r_len)

            ring.append(bm.verts.new((x, cy + y, z)))
        rings.append(ring)

    for j in range(n_z):
        r0, r1 = rings[j], rings[j + 1]
        for i in range(n_theta):
            i_n = (i + 1) % n_theta
            bm.faces.new((r0[i], r0[i_n], r1[i_n], r1[i]))

    c_bot = bm.verts.new((0.0, cy, z_bot))
    c_top = bm.verts.new((0.0, cy, z_top))
    for i in range(n_theta):
        i_n = (i + 1) % n_theta
        bm.faces.new((rings[0][i_n], rings[0][i], c_bot))
        bm.faces.new((rings[n_z][i], rings[n_z][i_n], c_top))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new("Vairocana_Torso_Kasaya_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    torso_obj = bpy.data.objects.new("Vairocana_Torso_Kasaya", mesh)
    link_object_to_collection(torso_obj, col)
    torso_obj.data.materials.append(mat_stone)
    set_smooth_shading(torso_obj)
    return torso_obj


# =============================================================================
# 3. ARTICULATED PADMASANA CROSSED LEGS & CASCADING LOTUS DRAPERY (结跏趺坐)
# =============================================================================
def build_vairocana_padmasana_legs(col, mat_stone):
    """
    Sculpts the unmistakable wide cross-legged Padmasana seated base (10.3 m span)
    with articulated twin knees, overlapping crossed shins, central lap cradle,
    and rhythmic cascading drapery folds overhanging the lotus throne lip.
    """
    n_theta = 220
    n_z = 104
    z_bot = THRONE_TOP_Z - 0.16
    z_top = 7.05
    cy = PEDESTAL_CENTER_Y + 0.36

    bm = bmesh.new()
    rings = []

    for j in range(n_z + 1):
        t = j / n_z
        z = z_bot + (z_top - z_bot) * t

        if t < 0.56:
            u = t / 0.56
            rx = 5.05 + 0.22 * math.sin(u * math.pi) - 0.40 * (u ** 2)
            ry_f = 3.30 + 0.22 * math.sin(u * math.pi * 0.85) - 0.32 * (u ** 1.8)
            ry_b = 2.65 - 0.25 * u
        else:
            u = (t - 0.56) / 0.44
            s = smoothstep(0.0, 1.0, u)
            rx = 4.65 * (1.0 - s) + 2.85 * s
            ry_f = 2.98 * (1.0 - s) + 1.85 * s
            ry_b = 2.40 * (1.0 - s) + 1.75 * s

        ring = []
        for i in range(n_theta):
            theta = -math.pi + (2.0 * math.pi * i) / n_theta
            st = math.sin(theta)
            ct = math.cos(theta)
            ry = ry_f if ct >= 0.0 else ry_b

            # Distinct broad rounded left & right knees projecting outward-forward at |theta| ~ 58 deg
            knee_l = gauss(abs(theta) - 1.00, 0.40) * math.sin(clamp(t * 1.12, 0.0, 1.0) * math.pi)
            # Clear central meditation lap indentation above the crossed shins
            lap_cradle = -0.28 * gauss(theta, 0.40) * smoothstep(0.42, 0.88, t)
            # Sculpted crossed-shin ridge rolling across front center (Z = 4.6 .. 5.7 m)
            shin_ridge = 0.24 * gauss(t - 0.34, 0.16) * gauss(theta, 0.65) * smoothstep(0.2, 0.8, ct)

            rx_loc = rx * (1.0 + 0.085 * knee_l)
            ry_loc = ry * (1.0 + 0.145 * knee_l + lap_cradle) + shin_ridge

            x = rx_loc * st
            y = ry_loc * ct

            # Sculpted cascading lotus-throne drapery folds & overlapping shin folds
            disp = 0.0
            if ct > -0.30:
                vis = smoothstep(-0.30, 0.30, ct)
                # Sweeping diagonal thigh & knee drapery channels
                r_knee = math.hypot(abs(x) * 0.58, (z - 4.35) * 1.38)
                phi_leg = r_knee * (2.0 * math.pi / 0.48) + 0.50 * math.sin(theta * 3.0)
                stepped_leg = 0.56 * math.sin(phi_leg) + 0.24 * math.sin(2.0 * phi_leg - 0.3)
                # Draped central lotus-apron cascades overhanging the front throne lip!
                apron_waves = 0.15 * (0.5 + 0.5 * math.cos(x * 1.85)) * smoothstep(5.45, 4.32, z) * smoothstep(0.15, 0.72, ct)
                disp = (0.085 * stepped_leg + apron_waves) * vis

                # Subtle authentic weathered stone fracture along lower front shin edge
                if 4.30 < z < 5.35 and ct > 0.76 and abs(x) < 2.1:
                    erode = -0.14 * gauss(x + 0.32, 0.92) * gauss(z - 4.78, 0.32) * (0.7 + 0.3 * math.sin(x * 9.0) * math.cos(z * 11.0))
                    disp += erode

            r_len = math.hypot(x, y) + 1e-6
            x += disp * (x / r_len)
            y += disp * (y / r_len)

            # Distinct knee top arch & crossed-shin contour
            z_mod = z + 0.36 * knee_l * smoothstep(0.32, 0.78, t) * (1.0 - smoothstep(0.84, 1.0, t))
            ring.append(bm.verts.new((x, cy + y, z_mod)))
        rings.append(ring)

    for j in range(n_z):
        r0, r1 = rings[j], rings[j + 1]
        for i in range(n_theta):
            i_n = (i + 1) % n_theta
            bm.faces.new((r0[i], r0[i_n], r1[i_n], r1[i]))

    c_bot = bm.verts.new((0.0, cy, z_bot))
    c_top = bm.verts.new((0.0, cy, z_top))
    for i in range(n_theta):
        i_n = (i + 1) % n_theta
        bm.faces.new((rings[0][i_n], rings[0][i], c_bot))
        bm.faces.new((rings[n_z][i], rings[n_z][i_n], c_top))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new("Vairocana_Padmasana_Legs_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    legs_obj = bpy.data.objects.new("Vairocana_Padmasana_Legs", mesh)
    link_object_to_collection(legs_obj, col)
    legs_obj.data.materials.append(mat_stone)
    set_smooth_shading(legs_obj)
    return legs_obj


# =============================================================================
# 4. DUAL-STATE FOREARMS & SEAMLESS VOXEL-WELDED TANG MUDRA HANDS
# =============================================================================
def build_tube_along_spine(name, points, radii_xy, col, mat, n_seg=36, fold_freq=0.0, fold_amp=0.0, fracture_end=False):
    bm = bmesh.new()
    rings = []
    m = len(points)
    for idx, (pt, (rx, ry)) in enumerate(zip(points, radii_xy)):
        p = Vector(pt)
        if idx == 0:
            tang = (Vector(points[1]) - p).normalized()
        elif idx == m - 1:
            tang = (p - Vector(points[idx - 1])).normalized()
        else:
            tang = (Vector(points[idx + 1]) - Vector(points[idx - 1])).normalized()

        up_ref = Vector((0.0, 1.0, 0.0)) if abs(tang.dot(Vector((0, 0, 1)))) > 0.92 else Vector((0.0, 0.0, 1.0))
        binorm = tang.cross(up_ref).normalized()
        norm = binorm.cross(tang).normalized()

        t_u = idx / max(1, m - 1)
        ring = []
        for k in range(n_seg):
            ang = 2.0 * math.pi * k / n_seg
            ca, sa = math.cos(ang), math.sin(ang)
            dr = 0.0
            if fold_freq > 0.0:
                phi = t_u * fold_freq + 0.35 * math.sin(ang)
                dr = fold_amp * (0.55 * math.sin(phi) + 0.22 * math.sin(2.0 * phi))
            if fracture_end and idx >= m - 2:
                dr += 0.08 * math.sin(ang * 3.0 + 0.9) * math.cos(ang * 5.0)
            vpos = p + binorm * ((rx + dr) * ca) + norm * ((ry + dr) * sa)
            if fracture_end and idx == m - 1:
                vpos += tang * (0.11 * math.sin(ang * 2.0 + 0.4) + 0.05 * math.cos(ang * 5.0))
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

    obj = bpy.data.objects.new(name, mesh)
    link_object_to_collection(obj, col)
    obj.data.materials.append(mat)
    set_smooth_shading(obj)
    return obj


def build_sculpted_mudra_hand_mesh(name, palm_pos, palm_rot_deg, thumb_side, mudra_type, col, mat):
    """
    Builds a graceful High Tang palm + wrist bridge + 5 curved tapering fingers.
    Local coords: +Z = fingers, +Y = palm face, thumb_side = +1 or -1 along local X.
    """
    bm = bmesh.new()

    # Smooth plump wrist & palm cushion
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
    for v in bm.verts:
        v.co.x *= 0.46
        v.co.y *= 0.21
        v.co.z *= 0.54
        if v.co.y > 0.0:
            v.co.y -= 0.04 * gauss(v.co.x, 0.22) * gauss(v.co.z, 0.25)
        if v.co.z < 0.0:
            w = 1.0 - 0.16 * (-v.co.z / 0.54)
            v.co.x *= w

    if mudra_type == "abhaya_vitarka":
        # Raised open forward-facing preaching/blessing mudra (施无畏说法印)
        # Thumb & index delicately poised, middle/ring/pinky rising gracefully!
        finger_specs = [
            ((0.35 * thumb_side, 0.10, -0.02), [0.26, 0.23, 0.19], [26, 30, 20], [0.125, 0.106, 0.088, 0.062], -0.42 * thumb_side),
            ((0.26 * thumb_side, 0.02, 0.44),  [0.30, 0.25, 0.21], [16, 28, 26], [0.104, 0.088, 0.072, 0.052], 0.04 * thumb_side),
            ((0.08 * thumb_side, 0.01, 0.48),  [0.34, 0.27, 0.22], [8, 12, 10],  [0.108, 0.092, 0.075, 0.054], 0.0),
            ((-0.11 * thumb_side, 0.02, 0.45), [0.31, 0.25, 0.20], [12, 16, 14], [0.100, 0.085, 0.070, 0.050], -0.04 * thumb_side),
            ((-0.28 * thumb_side, 0.04, 0.39), [0.24, 0.20, 0.17], [18, 22, 18], [0.090, 0.076, 0.062, 0.046], -0.09 * thumb_side),
        ]
    else:
        # Left hand resting serenely palm-down/open over the left knee (抚膝与愿印)
        finger_specs = [
            ((0.35 * thumb_side, 0.07, -0.02), [0.25, 0.22, 0.18], [14, 16, 12], [0.125, 0.106, 0.088, 0.062], 0.32 * thumb_side),
            ((0.26 * thumb_side, 0.02, 0.44),  [0.30, 0.25, 0.21], [14, 18, 14], [0.104, 0.088, 0.072, 0.052], 0.05 * thumb_side),
            ((0.08 * thumb_side, 0.01, 0.48),  [0.33, 0.26, 0.21], [16, 20, 16], [0.108, 0.092, 0.075, 0.054], 0.0),
            ((-0.11 * thumb_side, 0.02, 0.45), [0.30, 0.24, 0.19], [18, 22, 18], [0.100, 0.085, 0.070, 0.050], -0.05 * thumb_side),
            ((-0.28 * thumb_side, 0.04, 0.39), [0.24, 0.19, 0.16], [22, 24, 20], [0.090, 0.076, 0.062, 0.046], -0.10 * thumb_side),
        ]

    for base_xyz, lens, curls, rads, splay in finger_specs:
        pts = [Vector(base_xyz) - Vector((0, 0, 0.08))]  # Overlap cleanly inside palm before voxel weld!
        pts.append(Vector(base_xyz))
        cur_dir = Vector((splay, 0.0, 1.0)).normalized()
        for seg_l, curl_d in zip(lens, curls):
            rot_m = Matrix.Rotation(math.radians(curl_d), 3, "X")
            cur_dir = (rot_m @ cur_dir).normalized()
            pts.append(pts[-1] + cur_dir * seg_l)
        pts.append(pts[-1] + cur_dir * (rads[-1] * 0.7))
        rads_full = [rads[0] * 1.1] + rads + [rads[-1] * 0.3]

        n_s_f = 16
        f_rings = []
        for si, (fp, fr) in enumerate(zip(pts, rads_full)):
            t_v = (pts[1] - fp).normalized() if si == 0 else ((fp - pts[si - 1]).normalized() if si == len(pts) - 1 else (pts[si + 1] - pts[si - 1]).normalized())
            b_v = t_v.cross(Vector((1, 0, 0))).normalized() if abs(t_v.x) < 0.9 else t_v.cross(Vector((0, 1, 0))).normalized()
            n_v = b_v.cross(t_v).normalized()
            f_rings.append([
                bm.verts.new(fp + b_v * (fr * math.cos(2 * math.pi * k / n_s_f)) + n_v * (fr * math.sin(2 * math.pi * k / n_s_f)))
                for k in range(n_s_f)
            ])
        for si in range(len(f_rings) - 1):
            r0, r1 = f_rings[si], f_rings[si + 1]
            for k in range(n_s_f):
                kn = (k + 1) % n_s_f
                bm.faces.new((r0[k], r0[kn], r1[kn], r1[k]))
        tip_c = bm.verts.new(pts[-1] + cur_dir * 0.015)
        for k in range(n_s_f):
            kn = (k + 1) % n_s_f
            bm.faces.new((f_rings[-1][k], f_rings[-1][kn], tip_c))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name + "_RawMesh")
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    obj.location = Vector(palm_pos)
    obj.rotation_euler = Euler([math.radians(a) for a in palm_rot_deg], "XYZ")
    link_object_to_collection(obj, col)
    obj.data.materials.append(mat)
    return obj


def build_vairocana_dual_forearms(col_present, col_tang, mat_stone):
    """
    Builds both:
      1) Present-day weathered fractured forearm stubs (asymmetric authentic breaks)
      2) Tang Dynasty 675 CE seamless voxel-welded forearms & mudra hands!
    """
    cy = PEDESTAL_CENTER_Y - 0.14

    # --- PRESENT-DAY WEATHERED ASYMMETRIC FOREARM STUBS ---
    # Start cleanly buried inside the sculpted torso/elbow flank (Z ~ 7.75 m, X ~ ±3.28 m)
    stub_r_pts = [
        (-3.28, cy + 0.85, 7.95),
        (-3.24, cy + 1.48, 7.42),
        (-3.08, cy + 2.02, 7.12),
    ]
    stub_l_pts = [
        (+3.28, cy + 0.85, 7.95),
        (+3.26, cy + 1.56, 7.36),
        (+3.14, cy + 2.22, 6.95),
    ]
    build_tube_along_spine(
        "Vairocana_Present_ArmStub_Right", stub_r_pts,
        [(0.92, 0.90), (0.80, 0.76), (0.62, 0.56)],
        col_present, mat_stone, n_seg=36, fold_freq=10.0, fold_amp=0.045, fracture_end=True
    )
    build_tube_along_spine(
        "Vairocana_Present_ArmStub_Left", stub_l_pts,
        [(0.92, 0.90), (0.82, 0.78), (0.64, 0.58)],
        col_present, mat_stone, n_seg=36, fold_freq=10.0, fold_amp=0.045, fracture_end=True
    )

    # --- TANG DYNASTY 675 CE RESTORED SEAMLESS FOREARMS & MUDRA HANDS ---
    # RIGHT ARM (Buddha's Right, -X): curves smoothly inward and rises into Abhaya/Vitarka Preaching Mudra facing FORWARD (+Y)!
    r_arm = build_tube_along_spine(
        "Tang_Arm_Right_Raw",
        [
            (-3.15, cy + 0.55, 8.20),
            (-3.14, cy + 1.52, 7.66),
            (-2.66, cy + 2.34, 8.16),
            (-2.12, cy + 2.74, 8.92),
            (-1.96, cy + 2.84, 9.35),
        ],
        [(0.96, 0.94), (0.84, 0.82), (0.68, 0.65), (0.46, 0.43), (0.38, 0.34)],
        col_tang, mat_stone, n_seg=36, fold_freq=14.0, fold_amp=0.036
    )
    # Right hand: palm faces +Y forward (rot X=-6, Y=8, Z=+16 deg => palm faces viewer with slight inward warmth!), thumb on +X (inner side)
    r_hand = build_sculpted_mudra_hand_mesh(
        "Tang_Hand_Right_Raw", (-1.92, cy + 2.86, 9.72), (-6.0, 8.0, 16.0),
        thumb_side=+1.0, mudra_type="abhaya_vitarka", col=col_tang, mat=mat_stone
    )
    join_and_remesh_seamless(
        [r_arm, r_hand], "Vairocana_Tang_Restored_ArmHand_Right",
        col_tang, mat_stone, voxel_size=0.032, smooth_iters=3, smooth_factor=0.5
    )

    # LEFT ARM (Buddha's Left, +X): curves smoothly downward & forward, hand resting gracefully palm-down over left knee!
    l_arm = build_tube_along_spine(
        "Tang_Arm_Left_Raw",
        [
            (+3.15, cy + 0.55, 8.20),
            (+3.32, cy + 1.48, 7.38),
            (+3.22, cy + 2.45, 6.72),
            (+2.96, cy + 3.22, 6.38),
            (+2.76, cy + 3.68, 6.26),
        ],
        [(0.96, 0.94), (0.86, 0.84), (0.68, 0.65), (0.46, 0.42), (0.38, 0.34)],
        col_tang, mat_stone, n_seg=36, fold_freq=14.0, fold_amp=0.036
    )
    # Left hand draped naturally palm-down over the left knee (fingers curving gently downward over knee front!)
    l_hand = build_sculpted_mudra_hand_mesh(
        "Tang_Hand_Left_Raw", (+2.62, cy + 4.02, 6.18), (-118.0, 12.0, 12.0),
        thumb_side=-1.0, mudra_type="varada", col=col_tang, mat=mat_stone
    )
    join_and_remesh_seamless(
        [l_arm, l_hand], "Vairocana_Tang_Restored_ArmHand_Left",
        col_tang, mat_stone, voxel_size=0.032, smooth_iters=3, smooth_factor=0.5
    )


# =============================================================================
# 5. BALANCED MUSEUM LIGHTING & VERIFICATION RENDERING (NO BLOWN HIGHLIGHTS!)
# =============================================================================
def setup_museum_verification_lighting(col_studio):
    # Warm directional morning sun from East-Southeast (raking at ~35 deg azimuth to reveal carved stone depth!)
    sun_data = bpy.data.lights.new(name="Sun_YiRiver_Dawn", type="SUN")
    sun_data.energy = 2.6
    sun_data.color = (1.0, 0.92, 0.80)
    sun_data.angle = math.radians(1.8)
    sun_obj = bpy.data.objects.new(name="Sun_YiRiver_Dawn", object_data=sun_data)
    sun_obj.rotation_euler = Euler((math.radians(48.0), math.radians(12.0), math.radians(136.0)), "XYZ")
    link_object_to_collection(sun_obj, col_studio)

    # Subtle cool sky bounce fill from North-East (preserves shadow sculpt definition!)
    fill_data = bpy.data.lights.new(name="Fill_Sky_Bounce", type="AREA")
    fill_data.energy = 1600.0
    fill_data.color = (0.72, 0.84, 1.0)
    fill_data.size = 14.0
    fill_obj = bpy.data.objects.new(name="Fill_Sky_Bounce", object_data=fill_data)
    fill_obj.location = Vector((-13.0, 16.0, 13.0))
    fill_obj.rotation_euler = (Vector((0.0, 0.8, 11.0)) - fill_obj.location).to_track_quat("-Z", "Y").to_euler()
    link_object_to_collection(fill_obj, col_studio)

    world = bpy.context.scene.world
    if not world:
        world = bpy.data.worlds.new("Longmen_World")
        bpy.context.scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out_n = nt.nodes.new("ShaderNodeOutputWorld")
    bg_n = nt.nodes.new("ShaderNodeBackground")
    bg_n.inputs["Strength"].default_value = 0.18
    sky_n = nt.nodes.new("ShaderNodeTexSky")
    try:
        sky_n.sky_type = "MULTIPLE_SCATTERING"
    except Exception:
        sky_n.sky_type = "PREETHAM"
    sky_n.sun_elevation = math.radians(28.0)
    sky_n.sun_rotation = math.radians(136.0)
    nt.links.new(sky_n.outputs["Color"], bg_n.inputs["Color"])
    nt.links.new(bg_n.outputs["Background"], out_n.inputs["Surface"])


def configure_render_engine(samples=32, res_x=860, res_y=860):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons.get("cycles")
    gpu_ready = False
    if prefs:
        cprefs = prefs.preferences
        for backend in ("OPTIX", "CUDA", "HIP", "ONEAPI"):
            try:
                cprefs.compute_device_type = backend
                cprefs.get_devices()
                devs = [d for d in cprefs.devices if d.type == backend]
                if devs:
                    for d in cprefs.devices:
                        d.use = (d.type == backend)
                    scene.cycles.device = "GPU"
                    gpu_ready = True
                    break
            except Exception:
                continue
        if not gpu_ready:
            cprefs.compute_device_type = "NONE"
            scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.use_denoising = True
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX" if "AgX" in [i.identifier for i in scene.view_settings.bl_rna.properties["view_transform"].enum_items] else "Filmic"
    scene.view_settings.exposure = -0.35
    return gpu_ready


def render_camera_view(name, loc, target, lens_mm, out_path, col_studio):
    cam_data = bpy.data.cameras.new(name)
    cam_data.lens = lens_mm
    cam_data.clip_start = 0.1
    cam_data.clip_end = 500.0
    cam_obj = bpy.data.objects.new(name, cam_data)
    cam_obj.location = Vector(loc)
    cam_obj.rotation_euler = (Vector(target) - cam_obj.location).to_track_quat("-Z", "Y").to_euler()
    link_object_to_collection(cam_obj, col_studio)
    bpy.context.scene.camera = cam_obj
    bpy.context.scene.render.filepath = out_path
    bpy.ops.render.render(write_still=True)
    return cam_obj


def main():
    clear_scene_safely()

    col_cad = get_or_create_collection("CAD_Architecture")
    col_hero = get_or_create_collection("Vairocana_Hero")
    col_present = get_or_create_collection("Vairocana_Present")
    col_tang = get_or_create_collection("Vairocana_Tang_Restoration")
    col_studio = get_or_create_collection("Lighting_Studio")

    mat_stone = create_sculpt_clay_material("Longmen_Limestone_Clay", (0.31, 0.29, 0.25, 1.0), 0.78)
    mat_eye = create_sculpt_clay_material("Tang_Glazed_Eye", (0.02, 0.08, 0.05, 1.0), 0.10)

    # 1. Import 1:1 CAD Sumeru Lotus Pedestal & Mandorla Datum from Build123d
    import_cad_stl(
        os.path.join(CAD_EXPORT_DIR, "cad_pedestal_lotus.stl"),
        "CAD_Sumeru_Lotus_Pedestal", col_cad, scale=0.001, mat=mat_stone
    )
    import_cad_stl(
        os.path.join(CAD_EXPORT_DIR, "cad_mandorla_datum.stl"),
        "CAD_Mandorla_Relief_Datum", col_cad, scale=0.001, mat=mat_stone
    )

    # 2. Build Refined Hero Vairocana Sculpture
    head_obj, ear_objs, eye_objs = build_vairocana_head_and_neck(col_hero, mat_stone, mat_eye)
    torso_obj = build_vairocana_torso_and_upper_arms(col_hero, mat_stone)
    legs_obj = build_vairocana_padmasana_legs(col_hero, mat_stone)
    build_vairocana_dual_forearms(col_present, col_tang, mat_stone)

    # Present-day default visibility
    for o in col_tang.objects:
        o.hide_render = True
        o.hide_viewport = True

    setup_museum_verification_lighting(col_studio)
    gpu_ready = configure_render_engine(samples=28, res_x=860, res_y=860)

    # Render 4 sculptural inspection shots (balanced exposure!)
    render_camera_view(
        "Cam_Check_Face", (0.7, 9.2, 15.05), (0.0, 0.8, 14.95), 78.0,
        os.path.join(RENDER_DIR, "check_01_face_closeup_v2.png"), col_studio
    )
    render_camera_view(
        "Cam_Check_Front", (0.0, 23.0, 9.2), (0.0, 0.8, 9.0), 42.0,
        os.path.join(RENDER_DIR, "check_02_front_full_v2.png"), col_studio
    )
    render_camera_view(
        "Cam_Check_34", (13.5, 18.0, 10.6), (0.0, 0.8, 9.4), 45.0,
        os.path.join(RENDER_DIR, "check_03_threequarter_v2.png"), col_studio
    )
    # Shot 4: Tang Dynasty 675 CE Restored Arms & Mudra Hands!
    for o in col_present.objects:
        o.hide_render = True
    for o in col_tang.objects:
        o.hide_render = False
        o.hide_viewport = False
    render_camera_view(
        "Cam_Check_TangRestored", (-10.0, 19.0, 9.6), (0.0, 0.8, 9.1), 45.0,
        os.path.join(RENDER_DIR, "check_04_tang_hands_v2.png"), col_studio
    )
    for o in col_present.objects:
        o.hide_render = False
    for o in col_tang.objects:
        o.hide_render = True
        o.hide_viewport = True

    blend_path = os.path.join(PROJECT_DIR, "blender", "vairocana_stage1_hero.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)

    all_hero = [head_obj, torso_obj, legs_obj] + ear_objs
    z_max = max(max((o.matrix_world @ Vector(b)).z for b in o.bound_box) for o in all_hero)
    ear_z_vals = [(ear_objs[0].matrix_world @ Vector(b)).z for b in ear_objs[0].bound_box]
    ear_len = max(ear_z_vals) - min(ear_z_vals)
    return {
        "status": "ok",
        "gpu_ready": gpu_ready,
        "vairocana_total_height_m": round(z_max, 3),
        "ear_length_m": round(ear_len, 3),
        "head_polygons": len(head_obj.data.polygons),
        "torso_polygons": len(torso_obj.data.polygons),
        "legs_polygons": len(legs_obj.data.polygons),
        "blend_path": blend_path,
    }


if __name__ == "__main__":
    print(main())

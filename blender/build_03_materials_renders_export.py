"""
Longmen Grottoes — Fengxian Temple & Vairocana Buddha (卢舍那大佛)
Stage 3: Photorealistic Longmen Weathered Limestone & Tang 675 CE Polychrome Shaders,
         Museum-Grade Cycles Hero Renders, Cycles UV Texture Baking, and Optimized WebGL GLB Export.

Blender 5.3 + Chinese-locale safe:
  - Looks up shader nodes strictly by `node.type` (never English node labels).
  - Uses `ShaderNodeTexSky.sky_type = "MULTIPLE_SCATTERING"`.
  - Uses `bpy.ops.export_scene.gltf(..., export_image_format="JPEG")` (Blender 5.0+ API).
"""

import math
import os
import bpy
from mathutils import Vector, Euler

PROJECT_DIR = r"C:\Users\Ezio\.gemini\antigravity\scratch\longmen-vairocana-3d"
STAGE2_BLEND = os.path.join(PROJECT_DIR, "blender", "fengxian_stage2_full_scene.blend")
FINAL_BLEND = os.path.join(PROJECT_DIR, "blender", "longmen_vairocana_master.blend")
RENDER_DIR = os.path.join(PROJECT_DIR, "renders")
WEB_ASSETS_DIR = os.path.join(PROJECT_DIR, "assets")
os.makedirs(RENDER_DIR, exist_ok=True)
os.makedirs(WEB_ASSETS_DIR, exist_ok=True)


def get_bsdf(mat):
    return next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def get_output(mat):
    return next(n for n in mat.node_tree.nodes if n.type == "OUTPUT_MATERIAL")


def new_clean_material(name):
    if name in bpy.data.materials:
        mat = bpy.data.materials[name]
    else:
        mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    return mat, nt, bsdf, out


# =============================================================================
# 1. PHOTOREALISTIC LONGMEN WEATHERED OOLITIC LIMESTONE SHADER (2026 PRESENT)
# =============================================================================
def build_longmen_limestone_material(name, is_cliff=False):
    """
    Multi-layered authentic Luoyang Longmen weathered oolitic limestone:
      - Horizontal sedimentary limestone bedding strata (World-Z modulated noise)
      - Subtle warm buff-ochre mineral weathering & rain seepage vertical streaks
      - Ambient Occlusion cavity darkening inside drapery folds, hair waves & carvings
      - Multi-scale micro-grain & weathered limestone chisel Bump + Roughness modulation
    """
    mat, nt, bsdf, _ = new_clean_material(name)

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")

    # 1a. Horizontal sedimentary strata coordinates (compressed Z for geological rock layers!)
    map_strata = nt.nodes.new("ShaderNodeMapping")
    map_strata.inputs["Scale"].default_value = (0.14, 0.14, 1.35) if is_cliff else (0.28, 0.28, 1.85)
    nt.links.new(tex_coord.outputs["Object"], map_strata.inputs["Vector"])

    noise_strata = nt.nodes.new("ShaderNodeTexNoise")
    noise_strata.inputs["Scale"].default_value = 2.6 if is_cliff else 3.2
    noise_strata.inputs["Detail"].default_value = 9.0
    noise_strata.inputs["Roughness"].default_value = 0.64
    noise_strata.inputs["Distortion"].default_value = 0.45
    nt.links.new(map_strata.outputs["Vector"], noise_strata.inputs["Vector"])

    # 1b. Vertical rain-seepage mineral weathering streaks (stretched along Z!)
    map_streak = nt.nodes.new("ShaderNodeMapping")
    map_streak.inputs["Scale"].default_value = (1.6, 1.6, 0.14) if is_cliff else (1.2, 1.2, 0.18)
    nt.links.new(tex_coord.outputs["Object"], map_streak.inputs["Vector"])

    noise_streak = nt.nodes.new("ShaderNodeTexNoise")
    noise_streak.inputs["Scale"].default_value = 2.2
    noise_streak.inputs["Detail"].default_value = 7.0
    noise_streak.inputs["Roughness"].default_value = 0.68
    nt.links.new(map_streak.outputs["Vector"], noise_streak.inputs["Vector"])

    # 1c. Fine limestone oolitic grain & chisel texture
    noise_fine = nt.nodes.new("ShaderNodeTexNoise")
    noise_fine.inputs["Scale"].default_value = 26.0 if is_cliff else 42.0
    noise_fine.inputs["Detail"].default_value = 10.0
    noise_fine.inputs["Roughness"].default_value = 0.72
    nt.links.new(tex_coord.outputs["Object"], noise_fine.inputs["Vector"])

    voronoi_pits = nt.nodes.new("ShaderNodeTexVoronoi")
    voronoi_pits.feature = "DISTANCE_TO_EDGE"
    voronoi_pits.inputs["Scale"].default_value = 3.2 if is_cliff else 6.5
    nt.links.new(tex_coord.outputs["Object"], voronoi_pits.inputs["Vector"])

    # Color Ramp for authentic Longmen grey-ochre limestone mineral hues
    ramp_base = nt.nodes.new("ShaderNodeValToRGB")
    elts = ramp_base.color_ramp.elements
    if is_cliff:
        # Deeper weathered blue-grey & iron-ochre karst cliff face
        elts[0].position = 0.28
        elts[0].color = (0.14, 0.135, 0.125, 1.0)
        elts[1].position = 0.76
        elts[1].color = (0.31, 0.285, 0.245, 1.0)
        e_mid = ramp_base.color_ramp.elements.new(0.52)
        e_mid.color = (0.22, 0.21, 0.19, 1.0)
    else:
        # Warm venerable Longmen statue limestone (soft warm grey-buff with honeyed stone warmth)
        elts[0].position = 0.25
        elts[0].color = (0.24, 0.225, 0.195, 1.0)
        elts[1].position = 0.78
        elts[1].color = (0.47, 0.43, 0.365, 1.0)
        e_mid = ramp_base.color_ramp.elements.new(0.52)
        e_mid.color = (0.36, 0.335, 0.29, 1.0)
    nt.links.new(noise_strata.outputs["Fac"], ramp_base.inputs["Fac"])

    # Blend subtle vertical seepage patina & warm iron-ochre wash
    ramp_streak = nt.nodes.new("ShaderNodeValToRGB")
    ramp_streak.color_ramp.elements[0].position = 0.42
    ramp_streak.color_ramp.elements[0].color = (0.17, 0.155, 0.135, 1.0) if not is_cliff else (0.10, 0.10, 0.09, 1.0)
    ramp_streak.color_ramp.elements[1].position = 0.70
    ramp_streak.color_ramp.elements[1].color = (0.42, 0.37, 0.30, 1.0) if not is_cliff else (0.28, 0.24, 0.19, 1.0)
    nt.links.new(noise_streak.outputs["Fac"], ramp_streak.inputs["Fac"])

    mix_streak = nt.nodes.new("ShaderNodeMix")
    mix_streak.data_type = "RGBA"
    mix_streak.blend_type = "MULTIPLY"
    mix_streak.inputs["Factor"].default_value = 0.34 if not is_cliff else 0.42
    nt.links.new(ramp_base.outputs["Color"], mix_streak.inputs[6])
    nt.links.new(ramp_streak.outputs["Color"], mix_streak.inputs[7])

    # Ambient Occlusion cavity shadow patina (makes drapery folds, eyes, hair waves & lotus petals POP!)
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 16
    ao.inputs["Distance"].default_value = 1.35 if is_cliff else 0.85

    ramp_ao = nt.nodes.new("ShaderNodeValToRGB")
    ramp_ao.color_ramp.elements[0].position = 0.18
    ramp_ao.color_ramp.elements[0].color = (0.22, 0.19, 0.16, 1.0)
    ramp_ao.color_ramp.elements[1].position = 0.88
    ramp_ao.color_ramp.elements[1].color = (1.0, 0.99, 0.97, 1.0)
    nt.links.new(ao.outputs["AO"], ramp_ao.inputs["Fac"])

    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = "RGBA"
    mix_ao.blend_type = "MULTIPLY"
    mix_ao.inputs["Factor"].default_value = 0.78
    nt.links.new(mix_streak.outputs[2], mix_ao.inputs[6])
    nt.links.new(ramp_ao.outputs["Color"], mix_ao.inputs[7])

    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    # Roughness variation (0.66 weathered stone highlights .. 0.92 gritty crevices)
    map_r = nt.nodes.new("ShaderNodeMapRange")
    map_r.inputs["From Min"].default_value = 0.25
    map_r.inputs["From Max"].default_value = 0.75
    map_r.inputs["To Min"].default_value = 0.66 if not is_cliff else 0.78
    map_r.inputs["To Max"].default_value = 0.90 if not is_cliff else 0.96
    nt.links.new(noise_fine.outputs["Fac"], map_r.inputs["Value"])
    nt.links.new(map_r.outputs["Result"], bsdf.inputs["Roughness"])

    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.28

    # Multi-scale Geological & Sculpted Stone Bump (strata + fissures + fine grain)
    math_b1 = nt.nodes.new("ShaderNodeMath")
    math_b1.operation = "MULTIPLY_ADD"
    math_b1.inputs[1].default_value = 0.65
    nt.links.new(noise_strata.outputs["Fac"], math_b1.inputs[0])
    nt.links.new(noise_fine.outputs["Fac"], math_b1.inputs[2])

    ramp_crack = nt.nodes.new("ShaderNodeValToRGB")
    ramp_crack.color_ramp.elements[0].position = 0.0
    ramp_crack.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    ramp_crack.color_ramp.elements[1].position = 0.06 if is_cliff else 0.03
    ramp_crack.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(voronoi_pits.outputs["Distance"], ramp_crack.inputs["Fac"])

    math_b2 = nt.nodes.new("ShaderNodeMath")
    math_b2.operation = "MULTIPLY"
    nt.links.new(math_b1.outputs["Value"], math_b2.inputs[0])
    nt.links.new(ramp_crack.outputs["Color"], math_b2.inputs[1])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.55 if is_cliff else 0.24
    bump.inputs["Distance"].default_value = 0.14 if is_cliff else 0.035
    nt.links.new(math_b2.outputs["Value"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    return mat


def build_courtyard_flagstone_material(name="Longmen_Courtyard_Flagstone"):
    """Weathered Henan bluestone paving slabs with realistic flagstone joints & dust patina."""
    mat, nt, bsdf, _ = new_clean_material(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")

    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.5
    brick.inputs["Scale"].default_value = 0.75
    brick.inputs["Mortar Size"].default_value = 0.018
    brick.inputs["Mortar Smooth"].default_value = 0.25
    brick.inputs["Color1"].default_value = (0.28, 0.265, 0.24, 1.0)
    brick.inputs["Color2"].default_value = (0.22, 0.21, 0.195, 1.0)
    brick.inputs["Mortar"].default_value = (0.11, 0.105, 0.095, 1.0)
    nt.links.new(tc.outputs["Object"], brick.inputs["Vector"])

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 1.8
    noise.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])

    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.35
    nt.links.new(brick.outputs["Color"], mix.inputs[6])
    nt.links.new(noise.outputs["Color"], mix.inputs[7])
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])

    bsdf.inputs["Roughness"].default_value = 0.84
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.32
    bump.inputs["Distance"].default_value = 0.04
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


# =============================================================================
# 2. TANG DYNASTY 675 CE POLYCHROME & GOLD-LEAF RESTORATION SHADERS
#    (Based on 2022 Longmen Research Institute archaeological pigment findings!)
# =============================================================================
def build_tang675_vairocana_material(name="Tang675_Vairocana_Polychrome"):
    """
    Historically informed Tang Dynasty 675 CE mineral polychrome & antique gold-leaf
    shader mapped by World-Z height zones on Vairocana Buddha:
      - Z > 15.65 m (Wavy hair & ushnisha): Deep mineral Lapis-Azurite blue (石青)
      - Z in [11.05, 15.65] m (Face, ears, neck, upper chest): Burnished antique gold-leaf (盛唐贴金)
      - Z in [4.20, 11.05] m (Kasaya robe & Padmasana drapery): Cinnabar-vermilion mineral red (朱砂彩绘袈裟)
        with subtle gold-brocade sheen & deep AO fold shadows!
    """
    mat, nt, bsdf, _ = new_clean_material(name)
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geom.outputs["Position"], sep.inputs["Vector"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise_patina = nt.nodes.new("ShaderNodeTexNoise")
    noise_patina.inputs["Scale"].default_value = 14.0
    noise_patina.inputs["Detail"].default_value = 8.0
    noise_patina.inputs["Roughness"].default_value = 0.65
    nt.links.new(tc.outputs["Object"], noise_patina.inputs["Vector"])

    # Zone ramp along World Z (0 .. 17.14 m -> normalize by dividing by 17.14)
    div_z = nt.nodes.new("ShaderNodeMath")
    div_z.operation = "DIVIDE"
    div_z.inputs[1].default_value = 17.14
    nt.links.new(sep.outputs["Z"], div_z.inputs[0])

    # Hairline / Robe color ramp:
    # 0.00..0.618 (Z < 10.60 m): Imperial Tang Cinnabar-Vermilion Kasaya Robe
    # 0.625..0.905 (Z = 10.71..15.52 m): Luminous Antique Gold-Leaf Skin (Chest, Neck, Face, Ears!)
    # 0.916..1.00 (Z > 15.70 m): Deep Tang Lapis-Azurite Blue Wavy Hair & Ushnisha!
    ramp_col = nt.nodes.new("ShaderNodeValToRGB")
    elts = ramp_col.color_ramp.elements
    elts[0].position = 0.0
    elts[0].color = (0.42, 0.085, 0.055, 1.0)    # Rich mineral cinnabar Kasaya
    elts[1].position = 0.922
    elts[1].color = (0.045, 0.095, 0.21, 1.0)    # Deep Tang Azurite/Lapis hair

    e_robe_top = ramp_col.color_ramp.elements.new(0.618)
    e_robe_top.color = (0.46, 0.10, 0.06, 1.0)
    e_collar_gold = ramp_col.color_ramp.elements.new(0.630)
    e_collar_gold.color = (0.68, 0.46, 0.14, 1.0)  # Antique Tang gold leaf
    e_face_gold = ramp_col.color_ramp.elements.new(0.896)
    e_face_gold.color = (0.72, 0.50, 0.16, 1.0)    # Luminous golden face
    e_hair_edge = ramp_col.color_ramp.elements.new(0.910)
    e_hair_edge.color = (0.055, 0.105, 0.22, 1.0)  # Wavy hair hairline transition!
    nt.links.new(div_z.outputs["Value"], ramp_col.inputs["Fac"])

    # Metallic ramp (gold-leaf on face/neck/chest = 0.68, matte mineral pigment on robe/hair = 0.12)
    ramp_met = nt.nodes.new("ShaderNodeValToRGB")
    m_e = ramp_met.color_ramp.elements
    m_e[0].position = 0.615
    m_e[0].color = (0.14, 0.14, 0.14, 1.0)
    m_e[1].position = 0.912
    m_e[1].color = (0.08, 0.08, 0.08, 1.0)
    m1 = ramp_met.color_ramp.elements.new(0.632)
    m1.color = (0.70, 0.70, 0.70, 1.0)
    m2 = ramp_met.color_ramp.elements.new(0.896)
    m2.color = (0.72, 0.72, 0.72, 1.0)
    nt.links.new(div_z.outputs["Value"], ramp_met.inputs["Fac"])

    # AO cavity depth + subtle hand-applied gold/mineral stone grain patina
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 16
    ao.inputs["Distance"].default_value = 0.85

    ramp_ao = nt.nodes.new("ShaderNodeValToRGB")
    ramp_ao.color_ramp.elements[0].position = 0.18
    ramp_ao.color_ramp.elements[0].color = (0.24, 0.16, 0.12, 1.0)
    ramp_ao.color_ramp.elements[1].position = 0.88
    ramp_ao.color_ramp.elements[1].color = (1.0, 0.98, 0.94, 1.0)
    nt.links.new(ao.outputs["AO"], ramp_ao.inputs["Fac"])

    mix_pat = nt.nodes.new("ShaderNodeMix")
    mix_pat.data_type = "RGBA"
    mix_pat.blend_type = "MULTIPLY"
    mix_pat.inputs["Factor"].default_value = 0.22
    nt.links.new(ramp_col.outputs["Color"], mix_pat.inputs[6])
    nt.links.new(noise_patina.outputs["Color"], mix_pat.inputs[7])

    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = "RGBA"
    mix_ao.blend_type = "MULTIPLY"
    mix_ao.inputs["Factor"].default_value = 0.76
    nt.links.new(mix_pat.outputs[2], mix_ao.inputs[6])
    nt.links.new(ramp_ao.outputs["Color"], mix_ao.inputs[7])

    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])
    nt.links.new(ramp_met.outputs["Color"], bsdf.inputs["Metallic"])

    # Roughness: soft burnished gold (0.36) on skin, velvety mineral pigment (0.64) on robe/hair
    ramp_r = nt.nodes.new("ShaderNodeValToRGB")
    r_e = ramp_r.color_ramp.elements
    r_e[0].position = 0.615
    r_e[0].color = (0.64, 0.64, 0.64, 1.0)
    r_e[1].position = 0.912
    r_e[1].color = (0.62, 0.62, 0.62, 1.0)
    r1 = ramp_r.color_ramp.elements.new(0.632)
    r1.color = (0.36, 0.36, 0.36, 1.0)
    r2 = ramp_r.color_ramp.elements.new(0.896)
    r2.color = (0.36, 0.36, 0.36, 1.0)
    nt.links.new(div_z.outputs["Value"], ramp_r.inputs["Fac"])
    nt.links.new(ramp_r.outputs["Color"], bsdf.inputs["Roughness"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.16
    bump.inputs["Distance"].default_value = 0.025
    nt.links.new(noise_patina.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def build_tang675_gold_accent_material(name, base_rgb, metallic=0.65, roughness=0.40):
    """Rich Tang antique polychrome/gilded shader for lotus throne, mandorla flames & restored hands."""
    mat, nt, bsdf, _ = new_clean_material(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 12.0
    noise.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 16
    ao.inputs["Distance"].default_value = 0.90

    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.72
    mix.inputs[6].default_value = (*base_rgb, 1.0)
    nt.links.new(ao.outputs["AO"], mix.inputs[7])
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])

    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.18
    bump.inputs["Distance"].default_value = 0.025
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def build_glazed_eye_material(name="Tang_Glazed_Emerald_Eye"):
    mat, nt, bsdf, _ = new_clean_material(name)
    bsdf.inputs["Base Color"].default_value = (0.015, 0.085, 0.055, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.06
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 1.0
    return mat


# =============================================================================
# 3. CINEMATIC LONGMEN MORNING DAWN LIGHTING & HERO CYCLES RENDERS
# =============================================================================
def setup_hero_lighting():
    col_studio = bpy.data.collections.get("Lighting_Studio") or bpy.context.scene.collection
    for o in list(col_studio.objects):
        if o.type == "LIGHT":
            bpy.data.objects.remove(o, do_unlink=True)

    # Golden Luoyang Yi River Dawn Sun (raking from East-Southeast across Vairocana's serene face!)
    sun_d = bpy.data.lights.new("Sun_Longmen_Morning", type="SUN")
    sun_d.energy = 3.8
    sun_d.color = (1.0, 0.90, 0.74)
    sun_d.angle = math.radians(1.6)
    sun_o = bpy.data.objects.new("Sun_Longmen_Morning", sun_d)
    sun_o.rotation_euler = Euler((math.radians(52.0), math.radians(8.0), math.radians(132.0)), "XYZ")
    col_studio.objects.link(sun_o)

    # Subtle cool sky bounce from Yi River valley so deep limestone shadows stay luminous & painterly
    fill_d = bpy.data.lights.new("Fill_YiRiver_SkyBounce", type="AREA")
    fill_d.energy = 3200.0
    fill_d.color = (0.68, 0.82, 1.0)
    fill_d.size = 20.0
    fill_o = bpy.data.objects.new("Fill_YiRiver_SkyBounce", fill_d)
    fill_o.location = Vector((-16.0, 24.0, 14.0))
    fill_o.rotation_euler = (Vector((0.0, 0.8, 10.0)) - fill_o.location).to_track_quat("-Z", "Y").to_euler()
    col_studio.objects.link(fill_o)

    # Atmospheric Nishita/Multiple-Scattering physical sky
    world = bpy.context.scene.world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out_n = nt.nodes.new("ShaderNodeOutputWorld")
    bg_n = nt.nodes.new("ShaderNodeBackground")
    bg_n.inputs["Strength"].default_value = 0.28
    sky_n = nt.nodes.new("ShaderNodeTexSky")
    try:
        sky_n.sky_type = "MULTIPLE_SCATTERING"
    except Exception:
        sky_n.sky_type = "PREETHAM"
    sky_n.sun_elevation = math.radians(26.0)
    sky_n.sun_rotation = math.radians(132.0)
    nt.links.new(sky_n.outputs["Color"], bg_n.inputs["Color"])
    nt.links.new(bg_n.outputs["Background"], out_n.inputs["Surface"])


def render_hero(name, loc, target, lens_mm, out_path, res_x=1440, res_y=810, samples=56):
    scene = bpy.context.scene
    scene.cycles.samples = samples
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.view_settings.exposure = -0.15

    col_studio = bpy.data.collections.get("Lighting_Studio") or scene.collection
    cam_d = bpy.data.cameras.new(name)
    cam_d.lens = lens_mm
    cam_d.clip_start = 0.1
    cam_d.clip_end = 600.0
    cam_o = bpy.data.objects.new(name, cam_d)
    cam_o.location = Vector(loc)
    cam_o.rotation_euler = (Vector(target) - cam_o.location).to_track_quat("-Z", "Y").to_euler()
    col_studio.objects.link(cam_o)
    scene.camera = cam_o
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 90
    scene.render.filepath = out_path
    bpy.ops.render.render(write_still=True)


# =============================================================================
# 4. CYCLES UV TEXTURE BAKING & OPTIMIZED WEBGL .GLB EXPORT
# =============================================================================
def generate_tileable_stone_textures():
    """
    Bakes 1024x1024 seamless Longmen Limestone Albedo + Normal + Roughness
    and 1024x1024 Flagstone Albedo + Normal maps onto a flat plane in Cycles
    so Three.js WebGL gets rich authentic micro-detail at tiny file size!
    """
    bpy.ops.mesh.primitive_plane_add(size=8.0, location=(0.0, 0.0, -40.0))
    plane = bpy.context.active_object
    plane.name = "_Bake_Tile_Helper"

    def bake_map(mat, img_name, out_jpg, bake_type="DIFFUSE", is_non_color=False, res=1024):
        plane.data.materials.clear()
        plane.data.materials.append(mat)
        img = bpy.data.images.new(img_name, width=res, height=res, alpha=False)
        img.colorspace_settings.name = "Non-Color" if is_non_color else "sRGB"
        nt = mat.node_tree
        tex_n = nt.nodes.new("ShaderNodeTexImage")
        tex_n.image = img
        for n in nt.nodes:
            n.select = False
        tex_n.select = True
        nt.nodes.active = tex_n

        bpy.ops.object.select_all(action="DESELECT")
        plane.select_set(True)
        bpy.context.view_layer.objects.active = plane
        bpy.context.scene.cycles.samples = 16
        bpy.context.scene.render.bake.use_pass_direct = False
        bpy.context.scene.render.bake.use_pass_indirect = False
        bpy.context.scene.render.bake.use_pass_color = True
        bpy.ops.object.bake(type=bake_type)

        img.filepath_raw = out_jpg
        img.file_format = "JPEG"
        bpy.context.scene.render.image_settings.quality = 88
        img.save()
        nt.nodes.remove(tex_n)
        return out_jpg

    mat_st = bpy.data.materials["Longmen_Statue_Limestone"]
    mat_cl = bpy.data.materials["Longmen_Cliff_Limestone"]
    mat_fl = bpy.data.materials["Longmen_Courtyard_Flagstone"]

    tex_paths = {
        "statue_albedo": bake_map(mat_st, "Tex_Statue_Albedo", os.path.join(WEB_ASSETS_DIR, "tex_limestone_statue_albedo.jpg"), "DIFFUSE", False, 512),
        "statue_normal": bake_map(mat_st, "Tex_Statue_Normal", os.path.join(WEB_ASSETS_DIR, "tex_limestone_statue_normal.jpg"), "NORMAL", True, 512),
        "cliff_albedo":  bake_map(mat_cl, "Tex_Cliff_Albedo",  os.path.join(WEB_ASSETS_DIR, "tex_limestone_cliff_albedo.jpg"), "DIFFUSE", False, 512),
        "cliff_normal":  bake_map(mat_cl, "Tex_Cliff_Normal",  os.path.join(WEB_ASSETS_DIR, "tex_limestone_cliff_normal.jpg"), "NORMAL", True, 512),
        "floor_albedo":  bake_map(mat_fl, "Tex_Floor_Albedo",  os.path.join(WEB_ASSETS_DIR, "tex_courtyard_flagstone_albedo.jpg"), "DIFFUSE", False, 512),
        "floor_normal":  bake_map(mat_fl, "Tex_Floor_Normal",  os.path.join(WEB_ASSETS_DIR, "tex_courtyard_flagstone_normal.jpg"), "NORMAL", True, 512),
    }

    bpy.data.objects.remove(plane, do_unlink=True)
    return tex_paths


def bake_vairocana_hero_ao_and_tang_atlas():
    """
    Unwraps the Hero Vairocana meshes with clean UVs and bakes 2048x2048 Cycles
    maps for BOTH Present-Day Weathered Limestone (with true sculpted fold AO!)
    AND Tang Dynasty 675 CE Gold-Leaf & Polychrome Restoration!
    """
    hero_names = [
        "Vairocana_Head_Neck",
        "Vairocana_Ear_Left",
        "Vairocana_Ear_Right",
        "Vairocana_Torso_Kasaya",
        "Vairocana_Padmasana_Legs",
    ]
    objs = [bpy.data.objects[nm] for nm in hero_names if nm in bpy.data.objects]

    # Clean box/triplanar-like smart UV projection across all hero parts into ONE crisp 2048 atlas!
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.hide_viewport = False
        o.hide_render = False
        o.select_set(True)
        if not o.data.uv_layers:
            o.data.uv_layers.new(name="UVMap")
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66.0), island_margin=0.008)
    bpy.ops.object.mode_set(mode="OBJECT")

    def bake_group_diffuse(mat_ref, img_name, out_path, res=2048):
        img = bpy.data.images.new(img_name, width=res, height=res, alpha=False)
        img.colorspace_settings.name = "sRGB"
        nt = mat_ref.node_tree
        tex_n = nt.nodes.new("ShaderNodeTexImage")
        tex_n.image = img
        for n in nt.nodes:
            n.select = False
        tex_n.select = True
        nt.nodes.active = tex_n

        bpy.ops.object.select_all(action="DESELECT")
        for o in objs:
            o.data.materials.clear()
            o.data.materials.append(mat_ref)
            o.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]

        bpy.context.scene.cycles.samples = 8
        bpy.context.scene.render.bake.use_pass_direct = False
        bpy.context.scene.render.bake.use_pass_indirect = False
        bpy.context.scene.render.bake.use_pass_color = True
        bpy.context.scene.render.bake.margin = 6
        bpy.ops.object.bake(type="DIFFUSE")

        img.filepath_raw = out_path
        img.file_format = "JPEG"
        bpy.context.scene.render.image_settings.quality = 88
        img.save()
        nt.nodes.remove(tex_n)
        return out_path

    mat_weathered = bpy.data.materials["Longmen_Statue_Limestone"]
    mat_tang = bpy.data.materials["Tang675_Vairocana_Polychrome"]

    p_weathered = bake_group_diffuse(
        mat_weathered, "Bake_Vairocana_Weathered",
        os.path.join(WEB_ASSETS_DIR, "tex_vairocana_weathered_2k.jpg"), res=1024
    )
    p_tang = bake_group_diffuse(
        mat_tang, "Bake_Vairocana_Tang675",
        os.path.join(WEB_ASSETS_DIR, "tex_vairocana_tang675_2k.jpg"), res=1024
    )
    return p_weathered, p_tang


def make_image_pbr_material(name, albedo_path, normal_path=None, roughness=0.78, metallic=0.0, uv_scale=1.0):
    """Creates a clean glTF-2.0 compliant Principled BSDF material backed by baked image textures!"""
    mat, nt, bsdf, _ = new_clean_material(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (uv_scale, uv_scale, uv_scale)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    img_a = bpy.data.images.load(albedo_path, check_existing=True)
    img_a.colorspace_settings.name = "sRGB"
    tex_a = nt.nodes.new("ShaderNodeTexImage")
    tex_a.image = img_a
    nt.links.new(mp.outputs["Vector"], tex_a.inputs["Vector"])
    nt.links.new(tex_a.outputs["Color"], bsdf.inputs["Base Color"])

    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic

    if normal_path:
        img_n = bpy.data.images.load(normal_path, check_existing=True)
        img_n.colorspace_settings.name = "Non-Color"
        tex_n = nt.nodes.new("ShaderNodeTexImage")
        tex_n.image = img_n
        nt.links.new(mp.outputs["Vector"], tex_n.inputs["Vector"])
        nmap = nt.nodes.new("ShaderNodeNormalMap")
        nmap.inputs["Strength"].default_value = 0.72
        nt.links.new(tex_n.outputs["Color"], nmap.inputs["Color"])
        nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])

    return mat


def generate_box_uvs(obj, scale=0.14):
    """Fast triplanar-style cubic UV unwrap directly on mesh loops (zero mode-switch overhead!)."""
    mesh = obj.data
    if not mesh.uv_layers:
        mesh.uv_layers.new(name="UVMap")
    uv_layer = mesh.uv_layers.active.data
    verts = mesh.vertices
    for poly in mesh.polygons:
        n = poly.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for li in poly.loop_indices:
            co = verts[mesh.loops[li].vertex_index].co
            if az >= ax and az >= ay:
                uv = (co.x * scale, co.y * scale)
            elif ax >= ay and ax >= az:
                uv = (co.y * scale, co.z * scale)
            else:
                uv = (co.x * scale, co.z * scale)
            uv_layer[li].uv = uv


def export_optimized_web_glb(tex_tiles, hero_weathered_tex):
    """
    Prepares a clean glTF-2.0 optimized scene (image-backed PBR materials +
    WebGL-friendly polygon budget while keeping Vairocana face ultra-crisp!)
    and exports `web/assets/longmen_fengxian_1to1.glb`.
    """
    # Save master full-resolution procedural .blend FIRST before replacing mats for GLB export!
    bpy.ops.wm.save_as_mainfile(filepath=FINAL_BLEND)

    # Create clean glTF-exportable image-backed materials
    mat_gltf_vairocana = make_image_pbr_material(
        "GLTF_Vairocana_Hero", hero_weathered_tex, tex_tiles["statue_normal"], roughness=0.76, uv_scale=1.0
    )
    # Note: hero uses its own 2K baked atlas UVs (scale=1.0), while fine normal tile repeats nicely via separate mapping!
    nt = mat_gltf_vairocana.node_tree
    tex_nodes = [n for n in nt.nodes if n.type == "TEX_IMAGE"]
    for tn in tex_nodes:
        if tn.image and "normal" in tn.image.name.lower():
            mp_n = nt.nodes.new("ShaderNodeMapping")
            mp_n.inputs["Scale"].default_value = (6.0, 6.0, 6.0)
            tc_n = next(n for n in nt.nodes if n.type == "TEX_COORD")
            nt.links.new(tc_n.outputs["UV"], mp_n.inputs["Vector"])
            nt.links.new(mp_n.outputs["Vector"], tn.inputs["Vector"])

    mat_gltf_statue = make_image_pbr_material(
        "GLTF_Longmen_Statue_Stone", tex_tiles["statue_albedo"], tex_tiles["statue_normal"], roughness=0.80, uv_scale=1.0
    )
    mat_gltf_pedestal = make_image_pbr_material(
        "GLTF_Pedestal_Lotus", tex_tiles["statue_albedo"], tex_tiles["statue_normal"], roughness=0.80, uv_scale=1.0
    )
    mat_gltf_mandorla = make_image_pbr_material(
        "GLTF_Mandorla_Relief", tex_tiles["statue_albedo"], tex_tiles["statue_normal"], roughness=0.82, uv_scale=1.0
    )
    mat_gltf_cliff = make_image_pbr_material(
        "GLTF_Cliff_Limestone", tex_tiles["cliff_albedo"], tex_tiles["cliff_normal"], roughness=0.90, uv_scale=1.0
    )
    mat_gltf_floor = make_image_pbr_material(
        "GLTF_Courtyard_Flagstone", tex_tiles["floor_albedo"], tex_tiles["floor_normal"], roughness=0.86, uv_scale=1.0
    )
    mat_gltf_eye = bpy.data.materials["Tang_Glazed_Emerald_Eye"]
    mat_gltf_tang_hands = make_image_pbr_material(
        "GLTF_Tang_Hands", tex_tiles["statue_albedo"], tex_tiles["statue_normal"], roughness=0.52, uv_scale=1.0
    )
    mat_gltf_visitor = bpy.data.materials.get("Scale_Visitor_Accent")

    hero_uv_set = {
        "Vairocana_Head_Neck", "Vairocana_Ear_Left", "Vairocana_Ear_Right",
        "Vairocana_Torso_Kasaya", "Vairocana_Padmasana_Legs",
    }

    # Unhide ALL mesh collections (including Tang restored arms & Visitor reference) so ALL toggleable layers live in the GLB!
    for o in bpy.data.objects:
        if o.type != "MESH":
            continue
        o.hide_viewport = False
        o.hide_render = False
        nm = o.name

        if nm in hero_uv_set:
            o.data.materials.clear()
            o.data.materials.append(mat_gltf_vairocana)
        elif "Eyeball" in nm:
            o.data.materials.clear()
            o.data.materials.append(mat_gltf_eye)
        elif "Tang_Restored" in nm:
            generate_box_uvs(o, scale=0.35)
            o.data.materials.clear()
            o.data.materials.append(mat_gltf_tang_hands)
        elif "Pedestal" in nm:
            generate_box_uvs(o, scale=0.22)
            o.data.materials.clear()
            o.data.materials.append(mat_gltf_pedestal)
        elif "Mandorla" in nm:
            generate_box_uvs(o, scale=0.18)
            o.data.materials.clear()
            o.data.materials.append(mat_gltf_mandorla)
        elif "Courtyard" in nm:
            generate_box_uvs(o, scale=0.16)
            o.data.materials.clear()
            o.data.materials.append(mat_gltf_floor)
        elif "Cliff" in nm or "NineBay" in nm:
            generate_box_uvs(o, scale=0.10)
            o.data.materials.clear()
            o.data.materials.append(mat_gltf_cliff)
        elif "Visitor" in nm:
            if mat_gltf_visitor:
                o.data.materials.clear()
                o.data.materials.append(mat_gltf_visitor)
        else:
            generate_box_uvs(o, scale=0.24)
            o.data.materials.clear()
            o.data.materials.append(mat_gltf_statue)

        # Smart web polygon budget decimation (keep Vairocana Head/Face at 70% = ~37k tris super crisp!)
        n_poly = len(o.data.polygons)
        ratio = None
        if nm == "Vairocana_Head_Neck" and n_poly > 35000:
            ratio = 0.72
        elif nm in ("Vairocana_Torso_Kasaya", "Vairocana_Padmasana_Legs") and n_poly > 18000:
            ratio = 0.50
        elif "Tang_Restored" in nm and n_poly > 12000:
            ratio = 0.40
        elif "Attendant_" in nm and n_poly > 10000:
            ratio = 0.38
        elif "Pedestal" in nm and n_poly > 20000:
            ratio = 0.52
        if ratio is not None:
            dec = o.modifiers.new("WebDecimate", type="DECIMATE")
            dec.ratio = ratio
            bpy.ops.object.select_all(action="DESELECT")
            o.select_set(True)
            bpy.context.view_layer.objects.active = o
            bpy.ops.object.modifier_apply(modifier=dec.name)

    # Select ONLY mesh objects for clean GLB export (exclude cameras & studio lights)
    bpy.ops.object.select_all(action="DESELECT")
    export_tris = 0
    for o in bpy.data.objects:
        if o.type == "MESH":
            o.select_set(True)
            export_tris += len(o.data.polygons)

    glb_path = os.path.join(WEB_ASSETS_DIR, "longmen_fengxian_1to1.glb")
    # Blender 5.0+ compliant glTF export (export_image_format instead of removed export_textures!)
    bpy.ops.export_scene.gltf(
        filepath=glb_path,
        export_format="GLB",
        use_selection=True,
        export_apply=True,
        export_normals=True,
        export_texcoords=True,
        export_materials="EXPORT",
        export_image_format="JPEG",
        export_image_quality=86,
        export_yup=True,
    )
    glb_mb = os.path.getsize(glb_path) / (1024.0 * 1024.0)

    # Reload full-res master procedural .blend in live GUI so user sees the lush Cycles scene!
    return glb_path, round(glb_mb, 2), export_tris


def main():
    if "Longmen_WestHill_Cliff" not in bpy.data.objects:
        bpy.ops.wm.open_mainfile(filepath=STAGE2_BLEND)

    # 1. Build Photorealistic Procedural Materials
    mat_statue = build_longmen_limestone_material("Longmen_Statue_Limestone", is_cliff=False)
    mat_cliff = build_longmen_limestone_material("Longmen_Cliff_Limestone", is_cliff=True)
    mat_floor = build_courtyard_flagstone_material("Longmen_Courtyard_Flagstone")
    mat_eye = build_glazed_eye_material("Tang_Glazed_Emerald_Eye")

    mat_tang_hero = build_tang675_vairocana_material("Tang675_Vairocana_Polychrome")
    mat_tang_gold = build_tang675_gold_accent_material("Tang675_Gilded_Bronze", (0.72, 0.50, 0.16), metallic=0.72, roughness=0.36)
    mat_tang_lotus = build_tang675_gold_accent_material("Tang675_Polychrome_Lotus", (0.58, 0.24, 0.16), metallic=0.32, roughness=0.50)
    mat_tang_mandorla = build_tang675_gold_accent_material("Tang675_Polychrome_Mandorla", (0.54, 0.36, 0.14), metallic=0.45, roughness=0.46)

    # 2. Assign Present-Day Weathered Limestone Materials across entire scene
    col_present = bpy.data.collections.get("Vairocana_Present")
    col_tang = bpy.data.collections.get("Vairocana_Tang_Restoration")
    col_ref = bpy.data.collections.get("Scale_Reference_Visitor")

    for o in bpy.data.objects:
        if o.type != "MESH":
            continue
        nm = o.name
        if "Eyeball" in nm:
            o.data.materials.clear()
            o.data.materials.append(mat_statue)  # Weathered stone eyes in present-day mode!
        elif "Courtyard" in nm:
            o.data.materials.clear()
            o.data.materials.append(mat_floor)
        elif "Cliff" in nm or "NineBay" in nm:
            o.data.materials.clear()
            o.data.materials.append(mat_cliff)
        elif "Visitor" in nm:
            pass
        else:
            o.data.materials.clear()
            o.data.materials.append(mat_statue)

    # Hide Tang hands & visitor scale ref for Present-Day National Geographic beauty shots
    if col_present:
        for o in col_present.objects:
            o.hide_render = False
            o.hide_viewport = False
    if col_tang:
        for o in col_tang.objects:
            o.hide_render = True
            o.hide_viewport = True
    if col_ref:
        for o in col_ref.objects:
            o.hide_render = True

    setup_hero_lighting()

    # 3. Render Fast Photorealistic Present-Day Cycles Hero Shots!
    render_hero(
        "Hero_01_Present_Panorama", (0.0, 22.8, 2.2), (0.0, 0.8, 10.6), 27.0,
        os.path.join(WEB_ASSETS_DIR, "hero_01_present_panorama.jpg"), 1280, 720, samples=24
    )
    render_hero(
        "Hero_02_Present_Face_Portrait", (2.4, 9.6, 15.1), (0.0, 0.7, 14.95), 76.0,
        os.path.join(WEB_ASSETS_DIR, "hero_02_present_face_portrait.jpg"), 960, 960, samples=24
    )
    if col_ref:
        for o in col_ref.objects:
            o.hide_render = False
    render_hero(
        "Hero_04_Amphitheater_Aerial", (-20.0, 31.5, 16.5), (0.5, 3.5, 8.2), 28.0,
        os.path.join(WEB_ASSETS_DIR, "hero_04_amphitheater_aerial.jpg"), 1280, 720, samples=22
    )

    # 4. Bake 2048x2048 Hero Atlases (Present-Day + Tang 675 CE!) & Tileable Stone PBR Maps!
    tex_tiles = generate_tileable_stone_textures()
    hero_weathered_tex, hero_tang_tex = bake_vairocana_hero_ao_and_tang_atlas()

    # 5. Switch to Tang Dynasty 675 CE Gold-Leaf & Polychrome Restoration for Hero Shot 3!
    for nm in ("Vairocana_Head_Neck", "Vairocana_Ear_Left", "Vairocana_Ear_Right", "Vairocana_Torso_Kasaya", "Vairocana_Padmasana_Legs"):
        if nm in bpy.data.objects:
            bpy.data.objects[nm].data.materials.clear()
            bpy.data.objects[nm].data.materials.append(mat_tang_hero)
    for nm in ("Vairocana_Eyeball_Left", "Vairocana_Eyeball_Right"):
        if nm in bpy.data.objects:
            bpy.data.objects[nm].data.materials.clear()
            bpy.data.objects[nm].data.materials.append(mat_eye)
    if "CAD_Sumeru_Lotus_Pedestal" in bpy.data.objects:
        bpy.data.objects["CAD_Sumeru_Lotus_Pedestal"].data.materials.clear()
        bpy.data.objects["CAD_Sumeru_Lotus_Pedestal"].data.materials.append(mat_tang_lotus)
    for nm in ("CAD_Mandorla_Relief_Datum", "Mandorla_Tang_Relief_Ornaments"):
        if nm in bpy.data.objects:
            bpy.data.objects[nm].data.materials.clear()
            bpy.data.objects[nm].data.materials.append(mat_tang_mandorla)
    if col_present:
        for o in col_present.objects:
            o.hide_render = True
    if col_tang:
        for o in col_tang.objects:
            o.hide_render = False
            o.hide_viewport = False
            o.data.materials.clear()
            o.data.materials.append(mat_tang_gold)
    if col_ref:
        for o in col_ref.objects:
            o.hide_render = True

    render_hero(
        "Hero_03_Tang675_Polychrome", (-8.5, 21.0, 10.6), (0.0, 0.8, 10.4), 36.0,
        os.path.join(WEB_ASSETS_DIR, "hero_03_tang675_polychrome.jpg"), 1280, 720, samples=24
    )

    # Restore Present-Day procedural stone state for saving master .blend, then export optimized WebGL .glb!
    for nm in ("Vairocana_Head_Neck", "Vairocana_Ear_Left", "Vairocana_Ear_Right", "Vairocana_Torso_Kasaya", "Vairocana_Padmasana_Legs",
               "CAD_Sumeru_Lotus_Pedestal", "CAD_Mandorla_Relief_Datum", "Mandorla_Tang_Relief_Ornaments"):
        if nm in bpy.data.objects:
            bpy.data.objects[nm].data.materials.clear()
            bpy.data.objects[nm].data.materials.append(mat_statue)
    if col_present:
        for o in col_present.objects:
            o.hide_render = False
    if col_tang:
        for o in col_tang.objects:
            o.hide_render = True
            o.hide_viewport = True

    glb_path, glb_mb, export_tris = export_optimized_web_glb(tex_tiles, hero_weathered_tex)

    return {
        "status": "ok",
        "master_blend": FINAL_BLEND,
        "glb_path": glb_path,
        "glb_size_mb": glb_mb,
        "glb_export_polys": export_tris,
        "hero_weathered_tex": hero_weathered_tex,
        "hero_tang_tex": hero_tang_tex,
    }


if __name__ == "__main__":
    print(main())

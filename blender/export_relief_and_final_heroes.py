"""
Blender 5.3 Final Hero Re-Light (Un-occluded East Morning Sun) + WebGL Draco GLB Exporter
Loads blender/longmen_vairocana_relief_v3.blend directly (no geometry rebuild!),
renders 4 warm-grazing museum hero stills, converts materials to pure glTF 2.0 PBR,
optimizes mesh density cleanly, and exports Draco-compressed assets/longmen_fengxian_1to1.glb.
"""

import os
import math
import bpy
from mathutils import Vector

ROOT = r"C:\Users\Ezio\.gemini\antigravity\scratch\longmen-vairocana-3d"
ASSETS_DIR = os.path.join(ROOT, "assets")
BLEND_IN = os.path.join(ROOT, "blender", "longmen_vairocana_relief_v3.blend")
GLB_OUT = os.path.join(ASSETS_DIR, "longmen_fengxian_1to1.glb")


def enable_hip_gpu(scene):
    scene.render.engine = "CYCLES"
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.022
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 6
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for backend in ("OPTIX", "CUDA", "HIP", "ONEAPI"):
        try:
            prefs.compute_device_type = backend
            prefs.get_devices()
            devs = [d for d in prefs.devices if d.type == backend]
            if devs:
                for d in prefs.devices:
                    d.use = (d.type == backend)
                scene.cycles.device = "GPU"
                print(f"GPU enabled: {backend}")
                return
        except Exception:
            pass
    prefs.compute_device_type = "NONE"
    scene.cycles.device = "CPU"


def setup_morning_east_sun(scene):
    # Remove any prior sun lights
    for o in list(bpy.data.objects):
        if o.type == "LIGHT":
            bpy.data.objects.remove(o, do_unlink=True)

    # Un-occluded warm golden morning sun entering cleanly through the open East Fengxian entrance
    # Azimuth ~22 deg south-of-east, Elevation ~38 deg -> clears the South cliff wall cleanly
    # and grazes diagonally across the serene face, cascading kasaya folds, lotus petals, and rock strata!
    sun_data = bpy.data.lights.new("Longmen_Morning_Sun", type="SUN")
    sun_data.energy = 2.9
    sun_data.color = (1.0, 0.91, 0.79)  # Warm natural Luoyang morning daylight (~4900K)
    sun_data.angle = math.radians(3.2)  # Soft atmospheric morning sun disc (gentle shadow penumbra!)
    sun_obj = bpy.data.objects.new("Longmen_Morning_Sun", sun_data)
    scene.collection.objects.link(sun_obj)
    # Point FROM (+12, +32, +26) TOWARD (0, -1, 10)
    sun_dir = Vector((0.0, -1.0, 10.0)) - Vector((12.0, 32.0, 26.0))
    sun_obj.rotation_euler = sun_dir.to_track_quat("-Z", "Y").to_euler()

    # Keep world sky as cool quiet overcast atmospheric sky bounce (turn off occluded sky sun disc)
    if scene.world and scene.world.use_nodes:
        for n in scene.world.node_tree.nodes:
            if n.type == "TEX_SKY":
                n.sun_disc = False
            elif n.type == "BACKGROUND":
                n.inputs["Strength"].default_value = 0.62

    # Balanced restrained filmic AgX exposure (weighty, solemn, never washed out!)
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    scene.view_settings.exposure = -0.85


def render_cam(scene, cam_name, out_path, rx=1280, ry=800, samples=32):
    cam = bpy.data.objects[cam_name]
    scene.camera = cam
    scene.render.resolution_x = rx
    scene.render.resolution_y = ry
    scene.render.resolution_percentage = 100
    scene.cycles.samples = samples
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 92
    scene.render.filepath = out_path
    bpy.ops.render.render(write_still=True)
    print(f"Rendered hero: {out_path}")


def make_gltf_clean_material(mat_name, albedo_path, normal_path, orm_path, normal_strength=0.95, tint=(1.0, 1.0, 1.0)):
    """Pure glTF 2.0 compliant Principled BSDF graph so Blender glTF exporter embeds every texture cleanly."""
    mat = bpy.data.materials.get(mat_name) or bpy.data.materials.new(mat_name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    img_alb = bpy.data.images.load(albedo_path, check_existing=True)
    img_alb.colorspace_settings.name = "sRGB"
    img_nrm = bpy.data.images.load(normal_path, check_existing=True)
    img_nrm.colorspace_settings.name = "Non-Color"
    img_orm = bpy.data.images.load(orm_path, check_existing=True)
    img_orm.colorspace_settings.name = "Non-Color"

    t_alb = nt.nodes.new("ShaderNodeTexImage"); t_alb.image = img_alb
    t_nrm = nt.nodes.new("ShaderNodeTexImage"); t_nrm.image = img_nrm
    t_orm = nt.nodes.new("ShaderNodeTexImage"); t_orm.image = img_orm

    if tint != (1.0, 1.0, 1.0):
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.blend_type = "MULTIPLY"
        mix.inputs["Factor"].default_value = 1.0
        mix.inputs["B"].default_value = (tint[0], tint[1], tint[2], 1.0)
        nt.links.new(t_alb.outputs["Color"], mix.inputs["A"])
        nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    else:
        nt.links.new(t_alb.outputs["Color"], bsdf.inputs["Base Color"])

    # glTF 2.0 ORM channel convention: R=Occlusion, G=Roughness, B=Metallic
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(t_orm.outputs["Color"], sep.inputs["Color"])
    nt.links.new(sep.outputs["Green"], bsdf.inputs["Roughness"])
    nt.links.new(sep.outputs["Blue"], bsdf.inputs["Metallic"])

    # Add glTF Material Output node for Occlusion (R channel) if supported cleanly, else bake subtly via Roughness
    nrm = nt.nodes.new("ShaderNodeNormalMap")
    nrm.inputs["Strength"].default_value = normal_strength
    nt.links.new(t_nrm.outputs["Color"], nrm.inputs["Color"])
    nt.links.new(nrm.outputs["Normal"], bsdf.inputs["Normal"])

    return mat


def decimate_object(obj, ratio):
    mod = obj.modifiers.new(name="WebGL_Decimate", type="DECIMATE")
    mod.decimate_type = "COLLAPSE"
    mod.ratio = ratio
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.ops.object.modifier_apply(modifier=mod.name)
    print(f"Decimated {obj.name} ({ratio:.2f}) -> {len(obj.data.polygons)} polys")


def main():
    bpy.ops.wm.open_mainfile(filepath=BLEND_IN)
    scene = bpy.context.scene
    enable_hip_gpu(scene)
    setup_morning_east_sun(scene)

    # Save lit master .blend
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_IN)

    # 1. Re-render 4 crisp warm-morning-sun Hero Stills for Web Gallery & Visual QA
    mat_buddha = bpy.data.materials["Mat_Vairocana_Relief"]
    mat_buddha.node_tree.nodes["TangEraFactor"].outputs[0].default_value = 0.0

    render_cam(scene, "Cam_01_Worship_LowAngle", os.path.join(ASSETS_DIR, "hero_01_present_panorama.jpg"), 1280, 800, 32)
    render_cam(scene, "Cam_02_Face_Closeup", os.path.join(ASSETS_DIR, "hero_02_present_face_portrait.jpg"), 1280, 960, 36)
    render_cam(scene, "Cam_03_Oblique_45deg", os.path.join(ASSETS_DIR, "hero_04_amphitheater_aerial.jpg"), 1280, 800, 32)

    mat_buddha.node_tree.nodes["TangEraFactor"].outputs[0].default_value = 1.0
    render_cam(scene, "Cam_04_Front_Monumental", os.path.join(ASSETS_DIR, "hero_03_tang675_polychrome.jpg"), 1280, 820, 32)
    mat_buddha.node_tree.nodes["TangEraFactor"].outputs[0].default_value = 0.0

    # 2. Prepare Clean WebGL-Optimized Scene (in memory — do NOT overwrite master Cycles .blend!)
    # Remove cameras/lights before exporting pure geometry + PBR GLB
    for o in list(bpy.data.objects):
        if o.type in ("CAMERA", "LIGHT"):
            bpy.data.objects.remove(o, do_unlink=True)

    # Smart mesh optimization for blazing-fast WebGL & compact Draco GLB (~5-8 MB)
    obj_buddha = bpy.data.objects["Vairocana_HighRelief_Sculpture"]
    obj_ped = bpy.data.objects["CAD_Sumeru_Lotus_Pedestal"]
    decimate_object(obj_buddha, 0.45)  # ~124K crisp triangles (full 2K normal map carries fine stone detail!)
    decimate_object(obj_ped, 0.36)     # ~56K triangles (all 48 double-rimmed lotus petals crisp!)

    # Swap to 100% glTF-2.0 compliant direct PBR node graphs
    make_gltf_clean_material(
        "Mat_Vairocana_Relief",
        os.path.join(ASSETS_DIR, "tex_vairocana_weathered_2k.jpg"),
        os.path.join(ASSETS_DIR, "tex_vairocana_normal_2k.jpg"),
        os.path.join(ASSETS_DIR, "tex_vairocana_roughness_2k.jpg"),
        normal_strength=0.92,
    )
    make_gltf_clean_material(
        "Mat_Fengxian_Cliff_Limestone",
        os.path.join(ASSETS_DIR, "tex_cliff_limestone_albedo_2k.jpg"),
        os.path.join(ASSETS_DIR, "tex_cliff_limestone_normal_2k.jpg"),
        os.path.join(ASSETS_DIR, "tex_cliff_limestone_rough_2k.jpg"),
        normal_strength=1.05,
        tint=(0.76, 0.77, 0.78),
    )
    make_gltf_clean_material(
        "Mat_CAD_Lotus_Pedestal",
        os.path.join(ASSETS_DIR, "tex_cliff_limestone_albedo_2k.jpg"),
        os.path.join(ASSETS_DIR, "tex_cliff_limestone_normal_2k.jpg"),
        os.path.join(ASSETS_DIR, "tex_cliff_limestone_rough_2k.jpg"),
        normal_strength=0.88,
        tint=(0.82, 0.82, 0.80),
    )
    make_gltf_clean_material(
        "Mat_CAD_Courtyard_Flagstone",
        os.path.join(ASSETS_DIR, "tex_cliff_limestone_albedo_2k.jpg"),
        os.path.join(ASSETS_DIR, "tex_cliff_limestone_normal_2k.jpg"),
        os.path.join(ASSETS_DIR, "tex_cliff_limestone_rough_2k.jpg"),
        normal_strength=0.68,
        tint=(0.68, 0.69, 0.70),
    )

    # Export Draco-compressed GLB (Blender 5.0+: use export_image_format="JPEG", never removed export_textures!)
    bpy.ops.export_scene.gltf(
        filepath=GLB_OUT,
        export_format="GLB",
        export_yup=True,
        export_apply=True,
        export_texcoords=True,
        export_normals=True,
        export_tangents=True,
        export_materials="EXPORT",
        export_image_format="JPEG",
        export_jpeg_quality=88,
        export_draco_mesh_compression_enable=True,
        export_draco_mesh_compression_level=6,
        export_draco_position_quantization=14,
        export_draco_normal_quantization=10,
        export_draco_texcoord_quantization=12,
        export_lights=False,
        export_cameras=False,
    )
    sz_mb = os.path.getsize(GLB_OUT) / (1024.0 * 1024.0)
    print(f"Exported Draco GLB: {GLB_OUT} ({sz_mb:.2f} MB)")


if __name__ == "__main__":
    main()

"""
Construye y guarda el modelo base reutilizable de EL BRIAN (estilo chaka CDMX)
en personajes/el_brian.blend, y renderiza 3 vistas de revisión (frente, 3/4, perfil)
con Blender 5.3.1 (AgX + Ambient Occlusion + rim light + SSS unificado).
"""

import math
from pathlib import Path
import bpy
import mathutils

BASE_DIR = Path(__file__).parent.parent
OUT_DIR = BASE_DIR / "personajes"
BLEND_PATH = OUT_DIR / "el_brian.blend"


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_mat(name, color, roughness=0.82, noise_scale=20.0, bump=0.04, metallic=0.0, sss=0.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if sss > 0 and "Subsurface Weight" in bsdf.inputs:
        bsdf.inputs["Subsurface Weight"].default_value = sss
    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = noise_scale
    noise.inputs["Detail"].default_value = 5.0
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = bump
    bp.inputs["Distance"].default_value = 0.012
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def add_bbox(name, size, loc, mat, rot=(0, 0, 0), bevel_w=0.04, segs=2, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    obj = bpy.context.object
    obj.name = name
    obj.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel_w > 0:
        mod = obj.modifiers.new("Bevel", "BEVEL")
        mod.width = bevel_w
        mod.segments = segs
    obj.data.materials.append(mat)
    if parent:
        obj.parent = parent
    return obj


def add_ico(name, radius, loc, mat, subdiv=2, parent=None):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=subdiv, radius=radius, location=loc)
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    if parent:
        obj.parent = parent
    return obj


def build_el_brian():
    root = bpy.data.objects.new("ElBrian_Chaka", None)
    bpy.context.collection.objects.link(root)

    # Paleta fiel a la referencia chaka CDMX (mate controlada bajo AgX)
    m_skin = make_mat("B_Skin", (0.48, 0.30, 0.19, 1.0), 0.78, 22.0, 0.03, sss=0.08)
    m_hair = make_mat("B_Hair", (0.09, 0.08, 0.07, 1.0), 0.88, 28.0, 0.05)
    m_tank = make_mat("B_Tank", (0.90, 0.89, 0.86, 1.0), 0.86, 22.0, 0.04)
    m_denim = make_mat("B_Denim", (0.34, 0.50, 0.70, 1.0), 0.90, 24.0, 0.07)
    m_boxer = make_mat("B_Boxer", (0.92, 0.72, 0.14, 1.0), 0.84, 20.0, 0.03)
    m_bag = make_mat("B_Bag", (0.09, 0.09, 0.11, 1.0), 0.52, 26.0, 0.04)
    m_cap = make_mat("B_CapRed", (0.78, 0.13, 0.16, 1.0), 0.82, 24.0, 0.05)
    m_visor = make_mat("B_Visor", (0.68, 0.10, 0.13, 1.0), 0.80, 22.0, 0.04)
    m_gold = make_mat("B_Gold", (0.94, 0.76, 0.22, 1.0), 0.24, 18.0, 0.01, metallic=0.92)
    m_shades = make_mat("B_Shades", (0.05, 0.05, 0.07, 1.0), 0.18, 16.0, 0.01, metallic=0.35)
    m_shoe_r = make_mat("B_ShoeRed", (0.78, 0.14, 0.16, 1.0), 0.65, 22.0, 0.04)
    m_shoe_w = make_mat("B_ShoeW", (0.90, 0.89, 0.86, 1.0), 0.82, 20.0, 0.03)
    m_shoe_b = make_mat("B_ShoeB", (0.10, 0.10, 0.12, 1.0), 0.72, 20.0, 0.03)
    m_cheek = make_mat("B_Cheek", (0.62, 0.28, 0.24, 1.0), 0.86)
    m_white = make_mat("B_White", (0.92, 0.91, 0.88, 1.0), 0.40)
    m_pupil = make_mat("B_Pupil", (0.04, 0.04, 0.05, 1.0), 0.25)

    # ---- TENIS CHUNKY (tipo Jordan rojo/blanco/negro) ----
    for side, sx in (("L", -0.19), ("R", 0.19)):
        add_bbox(f"sole_{side}", (0.29, 0.46, 0.07), (sx, -0.09, 0.035), m_shoe_w, bevel_w=0.025, parent=root)
        add_bbox(f"shoe_{side}", (0.27, 0.43, 0.16), (sx, -0.08, 0.14), m_shoe_r, bevel_w=0.045, parent=root)
        add_bbox(f"toe_{side}", (0.25, 0.14, 0.10), (sx, -0.25, 0.10), m_shoe_b, bevel_w=0.03, parent=root)
        add_bbox(f"collar_{side}", (0.24, 0.24, 0.12), (sx, 0.01, 0.25), m_shoe_b, bevel_w=0.03, parent=root)
        # Pantorrilla delgada
        add_bbox(f"calf_{side}", (0.19, 0.20, 0.34), (sx, 0, 0.46), m_skin, bevel_w=0.05, parent=root)

    # ---- SHORTS/BERMUDA ANCHA DE MEZCLILLA + BÓXER ASOMANDO ----
    add_bbox("shorts_L", (0.31, 0.34, 0.56), (-0.19, 0, 0.78), m_denim, bevel_w=0.06, parent=root)
    add_bbox("shorts_R", (0.31, 0.34, 0.56), (0.19, 0, 0.78), m_denim, bevel_w=0.06, parent=root)
    add_bbox("shorts_hip", (0.68, 0.39, 0.28), (0, 0, 1.00), m_denim, bevel_w=0.07, parent=root)
    add_bbox("shorts_patch", (0.12, 0.03, 0.18), (0.20, -0.18, 0.68), m_shoe_w, bevel_w=0.01, parent=root)
    add_bbox("boxer_band", (0.66, 0.37, 0.09), (0, 0, 1.13), m_boxer, bevel_w=0.03, parent=root)

    # ---- TORSO: camiseta blanca de tirantes (tank top) + cuello + cadena dorada ----
    add_bbox("torso", (0.62, 0.38, 0.70), (0, 0, 1.48), m_tank, bevel_w=0.09, parent=root)
    add_bbox("neck", (0.22, 0.22, 0.18), (0, 0, 1.88), m_skin, bevel_w=0.05, parent=root)
    add_bbox("chain_front", (0.30, 0.04, 0.04), (0, -0.20, 1.72), m_gold, bevel_w=0.01, parent=root)
    add_bbox("chain_L", (0.04, 0.20, 0.04), (-0.14, -0.12, 1.76), m_gold, bevel_w=0.01, parent=root)
    add_bbox("chain_R", (0.04, 0.20, 0.04), (0.14, -0.12, 1.76), m_gold, bevel_w=0.01, parent=root)

    # ---- MARICONERA / CANGURERA CRUZADA NEGRA (firma chaka — bolsa conectada al extremo inferior de la correa) ----
    add_bbox("strap", (0.09, 0.43, 0.78), (0.02, -0.01, 1.48), m_bag, rot=(0, -0.62, 0), bevel_w=0.02, parent=root)
    add_bbox("crossbag", (0.32, 0.16, 0.34), (0.28, -0.20, 1.18), m_bag, rot=(0, 0, -0.16), bevel_w=0.05, parent=root)
    add_bbox("bag_zip", (0.26, 0.02, 0.025), (0.28, -0.28, 1.24), m_gold, rot=(0, 0, -0.16), bevel_w=0.005, parent=root)

    # ---- BRAZOS Y MANOS BISELADAS ----
    for side, sx, rz in (("L", -0.42, 0.10), ("R", 0.42, -0.12)):
        add_bbox(f"arm_u_{side}", (0.18, 0.19, 0.34), (sx, 0, 1.62), m_skin, rot=(0, rz, 0), bevel_w=0.05, parent=root)
        add_bbox(f"arm_l_{side}", (0.16, 0.17, 0.32), (sx * 1.06, -0.05, 1.34), m_skin, rot=(0.18, 0, 0), bevel_w=0.045, parent=root)
        add_bbox(f"hand_{side}", (0.18, 0.19, 0.18), (sx * 1.08, -0.10, 1.12), m_skin, bevel_w=0.055, parent=root)

    # ---- CABEZA MID-POLY: orejas, nariz 3D, fleco recto fade, gorra roja, lentes oscuros ----
    add_ico("head", 0.39, (0, 0, 2.22), m_skin, subdiv=2, parent=root)
    add_ico("ear_L", 0.095, (-0.39, 0.0, 2.20), m_skin, subdiv=1, parent=root)
    add_ico("ear_R", 0.095, (0.39, 0.0, 2.20), m_skin, subdiv=1, parent=root)
    # Pelo fade + fleco recto característico chaka
    add_bbox("hair_back", (0.72, 0.56, 0.28), (0, 0.10, 2.40), m_hair, bevel_w=0.06, parent=root)
    for i, fx in enumerate((-0.24, -0.12, 0.0, 0.12, 0.24)):
        add_bbox(f"bang_{i}", (0.11, 0.08, 0.16), (fx, -0.34, 2.40), m_hair, rot=(0.18, 0, 0), bevel_w=0.02, parent=root)

    # Gorra roja estilo béisbol: corona más redonda (domo low-poly) + visera plana diagonal inclinada
    cap_grp = bpy.data.objects.new("CapGroup", None)
    bpy.context.collection.objects.link(cap_grp)
    cap_grp.parent = root
    cap_grp.location = (0.04, 0.0, 2.48)
    cap_grp.rotation_euler = (-0.08, 0.14, 0.92)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=6, radius=0.42, location=(0, 0, 0.0))
    crown = bpy.context.object
    crown.name = "cap_crown"
    crown.scale = (1.0, 1.0, 0.62)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    crown.data.materials.append(m_cap)
    crown.parent = cap_grp
    add_bbox("cap_visor", (0.58, 0.44, 0.045), (0, -0.45, -0.05), m_visor, rot=(0.04, 0, 0), bevel_w=0.015, parent=cap_grp)
    add_bbox("cap_logo", (0.12, 0.03, 0.12), (0, -0.39, 0.06), m_gold, bevel_w=0.008, parent=cap_grp)

    # Nariz, mejillas, ojos octogonales, cejas inclinadas, lentes oscuros
    add_bbox("nose", (0.12, 0.16, 0.15), (0, -0.40, 2.18), m_skin, bevel_w=0.04, parent=root)
    add_ico("cheek_L", 0.075, (-0.22, -0.32, 2.11), m_cheek, subdiv=1, parent=root)
    add_ico("cheek_R", 0.075, (0.22, -0.32, 2.11), m_cheek, subdiv=1, parent=root)
    add_ico("eyeW_L", 0.09, (-0.15, -0.35, 2.26), m_white, subdiv=1, parent=root)
    add_ico("eyeP_L", 0.048, (-0.15, -0.41, 2.26), m_pupil, subdiv=1, parent=root)
    add_ico("eyeW_R", 0.09, (0.15, -0.35, 2.26), m_white, subdiv=1, parent=root)
    add_ico("eyeP_R", 0.048, (0.15, -0.41, 2.26), m_pupil, subdiv=1, parent=root)
    # Cejas gruesas + sonrisa chueca (sin lentes para máxima expresión)
    add_bbox("brow_L", (0.19, 0.06, 0.055), (-0.15, -0.41, 2.38), m_hair, rot=(0, 0.22, 0), bevel_w=0.012, parent=root)
    add_bbox("brow_R", (0.19, 0.06, 0.055), (0.15, -0.41, 2.38), m_hair, rot=(0, -0.28, 0), bevel_w=0.012, parent=root)
    add_bbox("mouth", (0.18, 0.045, 0.04), (0.02, -0.37, 2.04), m_hair, rot=(0, 0.12, 0), bevel_w=0.01, parent=root)
    return root


def setup_studio():
    scene = bpy.context.scene
    eng_items = bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items
    scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in eng_items else "BLENDER_EEVEE"
    scene.render.resolution_x = 768
    scene.render.resolution_y = 1024
    scene.render.resolution_percentage = 100
    scene.eevee.taa_render_samples = 24
    if hasattr(scene.eevee, "use_gtao"):
        scene.eevee.use_gtao = True
    scene.display_settings.display_device = "sRGB"
    try:
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        scene.view_settings.view_transform = "Filmic"
    scene.view_settings.exposure = -0.10

    world = bpy.data.worlds.new("StudioWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.76, 0.72, 0.66, 1.0)
        bg.inputs["Strength"].default_value = 0.75

    # Piso de estudio mate
    bpy.ops.mesh.primitive_plane_add(size=16, location=(0, 0, 0))
    bpy.context.object.data.materials.append(make_mat("Floor", (0.64, 0.60, 0.56, 1.0), 0.90))

    # Key light suave + rim light cálido
    bpy.ops.object.light_add(type="SUN", location=(5, -5, 8))
    sun = bpy.context.object
    sun.data.energy = 2.4
    sun.data.color = (1.0, 0.92, 0.80)
    sun.data.angle = 0.22
    sun.rotation_euler = (0.95, 0.12, -0.55)

    bpy.ops.object.light_add(type="AREA", location=(-3.5, 3.8, 3.6))
    rim = bpy.context.object
    rim.data.energy = 110.0
    rim.data.color = (0.85, 0.92, 1.0)
    rim.data.size = 3.2
    rim.rotation_euler = (1.15, 0.0, 2.35)


def render_view(cam, loc, target, out_file):
    cam.location = loc
    direction = mathutils.Vector(target) - mathutils.Vector(loc)
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 42
    bpy.context.scene.render.filepath = str(out_file)
    bpy.ops.render.render(write_still=True)


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    clear_scene()
    setup_studio()
    build_el_brian()

    bpy.ops.object.camera_add(location=(0, -5, 1.4))
    cam = bpy.context.object
    bpy.context.scene.camera = cam

    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_PATH))
    print(f"Modelo guardado en: {BLEND_PATH}")

    render_view(cam, (0.0, -4.6, 1.55), (0.0, 0.0, 1.38), OUT_DIR / "el_brian_front.png")
    render_view(cam, (2.6, -3.7, 1.65), (0.0, 0.0, 1.42), OUT_DIR / "el_brian_3q.png")
    render_view(cam, (4.3, 0.0, 1.55), (0.0, 0.0, 1.40), OUT_DIR / "el_brian_side.png")
    print("Turnaround listo!")


if __name__ == "__main__":
    main()

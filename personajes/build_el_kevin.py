"""
Construye y guarda el modelo base reutilizable de EL KEVIN (más chaparro, más gordito,
estilo chaka CDMX) en personajes/el_kevin.blend, con colecciones separadas (Base + Outfit_Chaka),
y renderiza 3 vistas de revisión (frente, 3/4, perfil) con Blender 5.3.1 (AgX + AO + rim light).
"""

from pathlib import Path
import bpy
import mathutils

BASE_DIR = Path(__file__).parent.parent
OUT_DIR = BASE_DIR / "personajes"
BLEND_PATH = OUT_DIR / "el_kevin.blend"


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_collection(name, parent=None):
    col = bpy.data.collections.new(name)
    (parent or bpy.context.scene.collection).children.link(col)
    return col


def link_to(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)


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


def add_bbox(name, size, loc, mat, col, rot=(0, 0, 0), bevel_w=0.045, segs=2, parent=None):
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
    link_to(obj, col)
    if parent:
        obj.parent = parent
    return obj


def add_ico(name, radius, loc, mat, col, subdiv=2, parent=None):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=subdiv, radius=radius, location=loc)
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    link_to(obj, col)
    if parent:
        obj.parent = parent
    return obj


def build_el_kevin():
    c_base = make_collection("Base")
    c_outfit = make_collection("Outfit_Chaka")

    root = bpy.data.objects.new("ElKevin_Chaka", None)
    c_base.objects.link(root)
    root.scale = (0.88, 0.88, 0.86)  # más chaparro que Brian

    m_skin = make_mat("K_Skin", (0.56, 0.36, 0.23, 1.0), 0.78, 22.0, 0.03, sss=0.08)
    m_hair = make_mat("K_Hair", (0.11, 0.09, 0.08, 1.0), 0.88, 28.0, 0.05)
    m_hood = make_mat("K_Hoodie", (0.90, 0.72, 0.20, 1.0), 0.88, 22.0, 0.05)
    m_pants = make_mat("K_Pants", (0.11, 0.12, 0.15, 1.0), 0.88, 24.0, 0.06)
    m_stripe = make_mat("K_Stripe", (0.90, 0.89, 0.86, 1.0), 0.84)
    m_cap = make_mat("K_CapBlue", (0.18, 0.42, 0.74, 1.0), 0.82, 24.0, 0.05)
    m_visor = make_mat("K_VisorBlue", (0.14, 0.34, 0.62, 1.0), 0.80, 22.0, 0.04)
    m_bag = make_mat("K_Bag", (0.09, 0.09, 0.11, 1.0), 0.55, 24.0, 0.04)
    m_silver = make_mat("K_Silver", (0.78, 0.80, 0.82, 1.0), 0.28, 18.0, 0.01, metallic=0.88)
    m_shoe_w = make_mat("K_ShoeW", (0.90, 0.89, 0.86, 1.0), 0.82)
    m_shoe_b = make_mat("K_ShoeB", (0.10, 0.11, 0.13, 1.0), 0.72)
    m_cheek = make_mat("K_Cheek", (0.76, 0.38, 0.35, 1.0), 0.86)
    m_white = make_mat("K_White", (0.92, 0.91, 0.88, 1.0), 0.40)
    m_pupil = make_mat("K_Pupil", (0.04, 0.04, 0.05, 1.0), 0.25)

    # ---- BASE: cuerpo más llenito, cabeza redonda, fleco chaka, ojos nerviosos ----
    for side, sx in (("L", -0.22), ("R", 0.22)):
        add_bbox(f"calf_{side}", (0.24, 0.25, 0.44), (sx, 0, 0.36), m_skin, c_base, bevel_w=0.06, parent=root)
        add_bbox(f"arm_u_{side}", (0.23, 0.24, 0.34), (sx * 2.22, 0, 1.54), m_skin, c_base, bevel_w=0.06, parent=root)
        add_bbox(f"arm_l_{side}", (0.21, 0.22, 0.30), (sx * 2.30, -0.05, 1.28), m_skin, c_base, bevel_w=0.055, parent=root)
        add_bbox(f"hand_{side}", (0.21, 0.21, 0.19), (sx * 2.32, -0.09, 1.07), m_skin, c_base, bevel_w=0.06, parent=root)

    add_bbox("neck", (0.28, 0.28, 0.16), (0, 0, 1.84), m_skin, c_base, bevel_w=0.06, parent=root)
    add_ico("head", 0.44, (0, 0, 2.20), m_skin, c_base, subdiv=2, parent=root)
    add_ico("ear_L", 0.10, (-0.43, 0.0, 2.18), m_skin, c_base, subdiv=1, parent=root)
    add_ico("ear_R", 0.10, (0.43, 0.0, 2.18), m_skin, c_base, subdiv=1, parent=root)
    add_bbox("hair_back", (0.70, 0.50, 0.24), (0, 0.14, 2.38), m_hair, c_base, bevel_w=0.06, parent=root)
    for i, fx in enumerate((-0.24, -0.12, 0.0, 0.12, 0.24)):
        add_bbox(f"bang_{i}", (0.11, 0.08, 0.15), (fx, -0.37, 2.38), m_hair, c_base, rot=(0.18, 0, 0), bevel_w=0.02, parent=root)

    add_bbox("nose", (0.14, 0.16, 0.15), (0, -0.44, 2.16), m_skin, c_base, bevel_w=0.045, parent=root)
    add_ico("cheek_L", 0.095, (-0.26, -0.34, 2.09), m_cheek, c_base, subdiv=1, parent=root)
    add_ico("cheek_R", 0.095, (0.26, -0.34, 2.09), m_cheek, c_base, subdiv=1, parent=root)
    add_ico("eyeW_L", 0.10, (-0.16, -0.39, 2.24), m_white, c_base, subdiv=1, parent=root)
    add_ico("eyeP_L", 0.052, (-0.16, -0.45, 2.24), m_pupil, c_base, subdiv=1, parent=root)
    add_ico("eyeW_R", 0.10, (0.16, -0.39, 2.24), m_white, c_base, subdiv=1, parent=root)
    add_ico("eyeP_R", 0.052, (0.16, -0.45, 2.24), m_pupil, c_base, subdiv=1, parent=root)
    # Cejas nerviosas ligeramente arqueadas hacia el centro
    add_bbox("brow_L", (0.20, 0.06, 0.055), (-0.16, -0.44, 2.36), m_hair, c_base, rot=(0, -0.22, 0), bevel_w=0.012, parent=root)
    add_bbox("brow_R", (0.20, 0.06, 0.055), (0.16, -0.44, 2.36), m_hair, c_base, rot=(0, 0.22, 0), bevel_w=0.012, parent=root)
    add_bbox("mouth", (0.16, 0.045, 0.04), (0, -0.40, 2.01), m_hair, c_base, bevel_w=0.01, parent=root)

    # ---- OUTFIT_CHAKA: pants negros con franja blanca, hoodie amarilla holgada, gorra azul atrás, mariconera ----
    for side, sx in (("L", -0.22), ("R", 0.22)):
        add_bbox(f"sole_{side}", (0.31, 0.46, 0.07), (sx, -0.09, 0.035), m_shoe_w, c_outfit, bevel_w=0.025, parent=root)
        add_bbox(f"shoe_{side}", (0.29, 0.43, 0.16), (sx, -0.08, 0.14), m_shoe_b, c_outfit, bevel_w=0.045, parent=root)
        add_bbox(f"toe_{side}", (0.26, 0.15, 0.10), (sx, -0.25, 0.10), m_shoe_w, c_outfit, bevel_w=0.03, parent=root)
        add_bbox(f"pant_{side}", (0.35, 0.38, 0.56), (sx, 0, 0.76), m_pants, c_outfit, bevel_w=0.07, parent=root)
        add_bbox(f"pstripe_{side}", (0.04, 0.39, 0.54), (sx + (-0.17 if sx < 0 else 0.17), 0, 0.76), m_stripe, c_outfit, bevel_w=0.01, parent=root)

    add_bbox("hip", (0.80, 0.48, 0.30), (0, 0, 0.98), m_pants, c_outfit, bevel_w=0.08, parent=root)
    # Torso más gordito (sudadera/hoodie amarilla con panza, bolsa canguro y cordones)
    add_bbox("torso", (0.84, 0.54, 0.76), (0, -0.02, 1.44), m_hood, c_outfit, bevel_w=0.14, parent=root)
    add_ico("belly", 0.30, (0, -0.05, 1.32), m_hood, c_outfit, subdiv=2, parent=root)
    add_bbox("pocket", (0.50, 0.08, 0.24), (0, -0.29, 1.24), m_hood, c_outfit, bevel_w=0.03, parent=root)
    add_bbox("ds_L", (0.035, 0.035, 0.30), (-0.12, -0.29, 1.60), m_stripe, c_outfit, bevel_w=0.008, parent=root)
    add_bbox("ds_R", (0.035, 0.035, 0.28), (0.12, -0.29, 1.61), m_stripe, c_outfit, bevel_w=0.008, parent=root)

    # Mariconera negra conectada al extremo inferior de la correa
    add_bbox("strap", (0.09, 0.60, 0.80), (0.02, -0.06, 1.44), m_bag, c_outfit, rot=(0, -0.60, 0), bevel_w=0.02, parent=root)
    add_bbox("crossbag", (0.32, 0.16, 0.34), (0.33, -0.32, 1.15), m_bag, c_outfit, rot=(0, 0, -0.14), bevel_w=0.05, parent=root)
    add_bbox("bag_zip", (0.26, 0.02, 0.025), (0.33, -0.40, 1.21), m_silver, c_outfit, rot=(0, 0, -0.14), bevel_w=0.005, parent=root)

    # Gorra azul redondeada con visera plana hacia atrás/diagonal (sin banda cuadrada)
    cap_grp = bpy.data.objects.new("CapGroup", None)
    c_outfit.objects.link(cap_grp)
    cap_grp.parent = root
    cap_grp.location = (-0.03, 0.02, 2.47)
    cap_grp.rotation_euler = (0.06, -0.12, 2.45)  # hacia atrás en diagonal
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=6, radius=0.45, location=(0, 0, 0))
    crown = bpy.context.object
    crown.name = "cap_crown"
    crown.scale = (1.0, 1.0, 0.62)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    crown.data.materials.append(m_cap)
    link_to(crown, c_outfit)
    crown.parent = cap_grp
    add_bbox("cap_visor", (0.58, 0.44, 0.045), (0, -0.47, -0.05), m_visor, c_outfit, rot=(0.04, 0, 0), bevel_w=0.015, parent=cap_grp)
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

    bpy.ops.mesh.primitive_plane_add(size=16, location=(0, 0, 0))
    bpy.context.object.data.materials.append(make_mat("Floor", (0.64, 0.60, 0.56, 1.0), 0.90))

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
    build_el_kevin()

    bpy.ops.object.camera_add(location=(0, -5, 1.3))
    cam = bpy.context.object
    bpy.context.scene.camera = cam

    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_PATH))
    render_view(cam, (0.0, -4.4, 1.35), (0.0, 0.0, 1.20), OUT_DIR / "el_kevin_front.png")
    render_view(cam, (2.5, -3.5, 1.45), (0.0, 0.0, 1.24), OUT_DIR / "el_kevin_3q.png")
    render_view(cam, (4.1, 0.0, 1.35), (0.0, 0.0, 1.22), OUT_DIR / "el_kevin_side.png")
    print(f"Modelo guardado en: {BLEND_PATH}")


if __name__ == "__main__":
    main()

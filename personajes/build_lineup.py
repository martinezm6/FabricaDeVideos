"""
Construye el elenco completo de 5 personajes variados (tonos de piel, estaturas,
complexión, peinados y ropa distinta) y renderiza una imagen LINEUP lado a lado:
  personajes/lineup_5_personajes.png

1. El Brian (moreno, 12 años, chaka, gorra roja diagonal, mariconera negra)
2. El Kevin (trigueño claro, chaparro y llenito, gorra azul atrás, MOCHILA gris/roja)
3. Doña Lety (trigueña, 50 años, mandil azul, chongo, lentes, trapo rojo)
4. Mamá de Brian (morena clara, 38 años, blusa coral, mandil oliva, cola de caballo)
5. El Güero (güero/piel clara, alto y flaco, pelo castaño claro, hoodie verde oliva)
"""

import math
import sys
from pathlib import Path
import bpy
import mathutils

OUT_DIR = Path(__file__).parent
if str(OUT_DIR) not in sys.path:
    sys.path.insert(0, str(OUT_DIR))
import cabeza_accesorios as cab
import ropa_y_mangas as rm


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_mat(name, color, roughness=0.84, noise_scale=20.0, bump=0.04, metallic=0.0, sss=0.0):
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


def add_bbox(name, size, loc, mat, rot=(0, 0, 0), bevel_w=0.04, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    obj = bpy.context.object
    obj.name = name
    obj.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel_w > 0:
        mod = obj.modifiers.new("Bevel", "BEVEL")
        mod.width = bevel_w
        mod.segments = 2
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


def make_char(
    name, loc, scale, width_x,
    skin_col, hair_col, shirt_col, pants_col, shoe_col,
    cap_col=None, cap_rot_z=0.92,
    crossbag=False, backpack=False, apron_col=None,
    bun=False, ponytail=False, glasses=False, dishcloth=False,
    gold_chain=False, santos_jersey=False, chivas_jersey=False, chubby=False, dress=False, crooked_teeth=False, glam=False, bangs=True, brow_tilt=(0.18, -0.22),
    sleeve_style="short", pants_style="shorts", torso_detail="crew_neck", cuff_col=None,
):
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    root.location = loc
    root.scale = (scale * width_x, scale, scale)

    m_skin = make_mat(f"{name}_sk", skin_col, 0.78, 22.0, 0.03, sss=0.08)
    m_hair = make_mat(f"{name}_ha", hair_col, 0.88, 26.0, 0.05)
    m_shirt = make_mat(f"{name}_sh", shirt_col, 0.86)
    m_pants = make_mat(f"{name}_pa", pants_col, 0.90)
    m_shoe = make_mat(f"{name}_sho", shoe_col, 0.72)
    m_white = make_mat(f"{name}_wh", (0.92, 0.91, 0.88, 1.0), 0.42)
    m_pupil = make_mat(f"{name}_pu", (0.04, 0.04, 0.05, 1.0), 0.25)
    m_cheek = make_mat(f"{name}_ch", (min(1.0, skin_col[0] + 0.14), max(0.18, skin_col[1] - 0.02), max(0.18, skin_col[2] - 0.02), 1.0), 0.86)

    # Tenis con suela + piernas
    for side, sx in (("L", -0.19), ("R", 0.19)):
        add_bbox(f"{name}_sole_{side}", (0.29, 0.46, 0.07), (sx, -0.09, 0.035), m_white, bevel_w=0.02, parent=root)
        add_bbox(f"{name}_shoe_{side}", (0.27, 0.43, 0.15), (sx, -0.08, 0.135), m_shoe, bevel_w=0.04, parent=root)
        add_bbox(f"{name}_calf_{side}", (0.20, 0.21, 0.42), (sx, 0, 0.38), m_skin, bevel_w=0.05, parent=root)
        add_bbox(f"{name}_pant_{side}", (0.31, 0.34, 0.56), (sx, 0, 0.78), m_pants, bevel_w=0.06, parent=root)

    add_bbox(f"{name}_hip", (0.68, 0.39, 0.28), (0, 0, 1.00), m_pants, bevel_w=0.07, parent=root)
    add_bbox(f"{name}_torso", (0.64, 0.40, 0.72), (0, 0, 1.48), m_shirt, bevel_w=0.10, parent=root)

    if apron_col:
        add_bbox(f"{name}_apron", (0.58, 0.44, 0.88), (0, -0.02, 1.24), make_mat(f"{name}_ap", apron_col, 0.88), bevel_w=0.05, parent=root)
    if dishcloth:
        add_bbox(f"{name}_cloth", (0.22, 0.46, 0.42), (0.30, 0, 1.66), make_mat(f"{name}_cl", (0.86, 0.20, 0.24, 1.0), 0.9), bevel_w=0.03, parent=root)
    if chivas_jersey:
        # Playera clásica de Chivas: franjas verticales rojo y blanco + cuello azul marino
        m_cr = make_mat(f"{name}_cr", (0.78, 0.14, 0.16, 1.0), 0.84)
        m_cw = make_mat(f"{name}_cw", (0.93, 0.93, 0.90, 1.0), 0.84)
        m_cn = make_mat(f"{name}_cn", (0.10, 0.20, 0.44, 1.0), 0.82)
        for cx in (-0.21, -0.07, 0.07, 0.21):
            add_bbox(f"{name}_cv_{cx}", (0.075, 0.415, 0.71), (cx, 0, 1.48), m_cw if cx in (-0.07, 0.21) else m_cr, bevel_w=0.01, parent=root)
        add_bbox(f"{name}_ccol", (0.34, 0.42, 0.07), (0, 0, 1.82), m_cn, bevel_w=0.015, parent=root)
        add_bbox(f"{name}_ccr", (0.11, 0.035, 0.13), (0.18, -0.22, 1.62), m_cn, bevel_w=0.01, parent=root)
    if chubby:
        add_ico(f"{name}_belly", 0.34, (0, -0.08, 1.32), m_shirt, subdiv=2, parent=root)
        add_ico(f"{name}_hip_w", 0.38, (0, 0.02, 1.02), m_pants, subdiv=2, parent=root)
    if dress:
        add_bbox(f"{name}_dr_waist", (0.54, 0.40, 0.24), (0, 0, 1.24), m_shirt, bevel_w=0.07, parent=root)
        add_bbox(f"{name}_dr_skirt", (0.72, 0.52, 0.64), (0, 0.0, 0.86), m_shirt, bevel_w=0.09, parent=root)
        add_ico(f"{name}_dr_bustL", 0.16, (-0.14, -0.20, 1.54), m_shirt, subdiv=2, parent=root)
        add_ico(f"{name}_dr_bustR", 0.16, (0.14, -0.20, 1.54), m_shirt, subdiv=2, parent=root)
        add_ico(f"{name}_dr_hipL", 0.22, (-0.16, 0.16, 1.02), m_shirt, subdiv=2, parent=root)
        add_ico(f"{name}_dr_hipR", 0.22, (0.16, 0.16, 1.02), m_shirt, subdiv=2, parent=root)
    if gold_chain:
        m_gold = make_mat(f"{name}_gd", (0.94, 0.76, 0.22, 1.0), 0.24, metallic=0.92)
        add_bbox(f"{name}_ch", (0.28, 0.04, 0.04), (0, -0.21, 1.73), m_gold, bevel_w=0.01, parent=root)
    if santos_jersey:
        # Playera icónica de Santos Laguna: franjas horizontales verde y blanco + escudo dorado
        m_sg = make_mat(f"{name}_sg", (0.06, 0.44, 0.24, 1.0), 0.84)
        m_sw = make_mat(f"{name}_sw", (0.93, 0.93, 0.90, 1.0), 0.84)
        m_sd = make_mat(f"{name}_sd", (0.94, 0.76, 0.16, 1.0), 0.45, metallic=0.55)
        for sz in (1.20, 1.38, 1.56, 1.74):
            add_bbox(f"{name}_swh_{sz}", (0.65, 0.41, 0.085), (0, 0, sz), m_sw, bevel_w=0.01, parent=root)
        add_bbox(f"{name}_scol", (0.32, 0.42, 0.07), (0, 0, 1.82), m_sg, bevel_w=0.015, parent=root)
        add_bbox(f"{name}_scr", (0.12, 0.03, 0.14), (0.18, -0.22, 1.59), m_sd, bevel_w=0.01, parent=root)
    if crossbag:
        m_bag = make_mat(f"{name}_bag", (0.09, 0.09, 0.11, 1.0), 0.52)
        m_g = make_mat(f"{name}_bz", (0.94, 0.76, 0.22, 1.0), 0.24, metallic=0.92)
        add_bbox(f"{name}_strap", (0.09, 0.44, 0.78), (0.02, -0.01, 1.48), m_bag, rot=(0, -0.62, 0), bevel_w=0.02, parent=root)
        add_bbox(f"{name}_cbag", (0.32, 0.16, 0.34), (0.28, -0.20, 1.18), m_bag, rot=(0, 0, -0.16), bevel_w=0.05, parent=root)
        add_bbox(f"{name}_bzip", (0.26, 0.02, 0.025), (0.28, -0.28, 1.24), m_g, rot=(0, 0, -0.16), bevel_w=0.005, parent=root)
    if backpack:
        m_bp = make_mat(f"{name}_bp", (0.38, 0.42, 0.48, 1.0), 0.88)
        m_st = make_mat(f"{name}_st", (0.76, 0.22, 0.20, 1.0), 0.84)
        add_bbox(f"{name}_bp_body", (0.56, 0.26, 0.66), (0, 0.30, 1.44), m_bp, bevel_w=0.07, parent=root)
        add_bbox(f"{name}_bp_pkt", (0.44, 0.12, 0.28), (0, 0.42, 1.28), m_st, bevel_w=0.04, parent=root)
        add_bbox(f"{name}_stL", (0.08, 0.44, 0.56), (-0.22, -0.02, 1.50), m_st, bevel_w=0.02, parent=root)
        add_bbox(f"{name}_stR", (0.08, 0.44, 0.56), (0.22, -0.02, 1.50), m_st, bevel_w=0.02, parent=root)

    # Brazos y manos + mangas, pantalón largo/falda y detalles de prenda
    for side, sx in (("L", -0.43), ("R", 0.43)):
        add_bbox(f"{name}_arm_{side}", (0.18, 0.19, 0.54), (sx, 0, 1.46), m_skin, bevel_w=0.05, parent=root)
        add_bbox(f"{name}_hand_{side}", (0.19, 0.19, 0.18), (sx, -0.02, 1.13), m_skin, bevel_w=0.055, parent=root)

    m_cuff = make_mat(f"{name}_cf", cuff_col, 0.84) if cuff_col else None
    if santos_jersey and m_cuff is None:
        m_cuff = make_mat(f"{name}_cf", (0.93, 0.93, 0.90, 1.0), 0.84)
    elif chivas_jersey and m_cuff is None:
        m_cuff = make_mat(f"{name}_cf", (0.10, 0.20, 0.44, 1.0), 0.82)
    rm.add_base_sleeves(root, name, sleeve_style, m_shirt, mat_cuff=m_cuff)
    if not dress:
        rm.add_base_bottoms(root, name, pants_style, m_pants)
    if not (santos_jersey or chivas_jersey or dress):
        rm.add_torso_detail(root, name, torso_detail, m_shirt)

    # Cabeza + cabello completo 360° (sin huecos en coronilla, sienes, laterales ni nuca)
    add_bbox(f"{name}_neck", (0.22, 0.22, 0.18), (0, 0, 1.88), m_skin, bevel_w=0.05, parent=root)
    add_ico(f"{name}_head", 0.40, (0, 0, 2.22), m_skin, subdiv=2, parent=root)
    add_ico(f"{name}_earL", 0.095, (-0.40, 0, 2.20), m_skin, subdiv=1, parent=root)
    add_ico(f"{name}_earR", 0.095, (0.40, 0, 2.20), m_skin, subdiv=1, parent=root)
    cab.build_hair_system(
        root, name, m_hair,
        head_center=(0.0, 0.0, 2.22), head_r=0.40,
        bangs=bangs, bun=bun, ponytail=ponytail, long_hair=False,
        glam=glam, has_headwear=bool(cap_col),
    )

    add_bbox(f"{name}_nose", (0.12, 0.16, 0.15), (0, -0.41, 2.18), m_skin, bevel_w=0.04, parent=root)
    add_ico(f"{name}_ckL", 0.075, (-0.23, -0.32, 2.11), m_cheek, subdiv=1, parent=root)
    add_ico(f"{name}_ckR", 0.075, (0.23, -0.32, 2.11), m_cheek, subdiv=1, parent=root)
    add_ico(f"{name}_eWL", 0.09, (-0.15, -0.36, 2.26), m_white, subdiv=1, parent=root)
    add_ico(f"{name}_ePL", 0.048, (-0.15, -0.42, 2.26), m_pupil, subdiv=1, parent=root)
    add_ico(f"{name}_eWR", 0.09, (0.15, -0.36, 2.26), m_white, subdiv=1, parent=root)
    add_ico(f"{name}_ePR", 0.048, (0.15, -0.42, 2.26), m_pupil, subdiv=1, parent=root)
    if glasses:
        cab.build_glasses(root, name, head_center=(0.0, 0.0, 2.22), head_r=0.40, z_off=0.03)
    add_bbox(f"{name}_brL", (0.19, 0.06, 0.055), (-0.15, -0.42, 2.38), m_hair, rot=(0, brow_tilt[0], 0), bevel_w=0.012, parent=root)
    add_bbox(f"{name}_brR", (0.19, 0.06, 0.055), (0.15, -0.42, 2.38), m_hair, rot=(0, brow_tilt[1], 0), bevel_w=0.012, parent=root)
    add_bbox(f"{name}_m", (0.18, 0.045, 0.04), (0, -0.38, 2.04), m_hair, bevel_w=0.01, parent=root)
    if glam:
        # Sombra de ojos marcada, pestañas largas y labial rojo intenso
        m_es = make_mat(f"{name}_es", (0.52, 0.16, 0.42, 1.0), 0.72)
        m_lash = make_mat(f"{name}_lsh", (0.04, 0.03, 0.03, 1.0), 0.5)
        m_lip = make_mat(f"{name}_lip", (0.82, 0.10, 0.18, 1.0), 0.32)
        for sx_e, tilt in ((-0.15, -0.28), (0.15, 0.28)):
            add_bbox(f"{name}_es_{sx_e}", (0.20, 0.03, 0.055), (sx_e, -0.40, 2.33), m_es, bevel_w=0.008, parent=root)
            add_bbox(f"{name}_lsh1_{sx_e}", (0.20, 0.03, 0.025), (sx_e, -0.43, 2.31), m_lash, rot=(0, tilt * 0.4, 0), bevel_w=0.004, parent=root)
            add_bbox(f"{name}_lsh2_{sx_e}", (0.08, 0.03, 0.022), (sx_e + (-0.11 if sx_e < 0 else 0.11), -0.42, 2.33), m_lash, rot=(0, tilt * 1.4, 0), bevel_w=0.004, parent=root)
        add_bbox(f"{name}_lips", (0.19, 0.055, 0.068), (0, -0.40, 2.04), m_lip, bevel_w=0.015, parent=root)
    if crooked_teeth:
        add_bbox(f"{name}_t1", (0.045, 0.03, 0.055), (-0.045, -0.41, 2.015), m_white, rot=(0.12, 0.22, 0), bevel_w=0.008, parent=root)
        add_bbox(f"{name}_t2", (0.045, 0.03, 0.05), (0.035, -0.41, 2.02), m_white, rot=(-0.08, -0.26, 0), bevel_w=0.008, parent=root)

    if cap_col:
        cab.build_baseball_cap(
            root, name, cap_col,
            head_center=(0.0, 0.0, 2.22), head_r=0.40,
            cap_rot_z=cap_rot_z, tilt_x=-0.06, tilt_y=0.08,
        )
    return root


def main():
    clear_scene()
    scene = bpy.context.scene
    eng_items = bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items
    scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in eng_items else "BLENDER_EEVEE"
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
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

    world = bpy.data.worlds.new("LineupWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.76, 0.72, 0.66, 1.0)
        bg.inputs["Strength"].default_value = 0.78

    bpy.ops.mesh.primitive_plane_add(size=24, location=(0, 0, 0))
    bpy.context.object.data.materials.append(make_mat("Floor", (0.64, 0.60, 0.56, 1.0), 0.90))

    bpy.ops.object.light_add(type="SUN", location=(6, -6, 9))
    sun = bpy.context.object
    sun.data.energy = 2.4
    sun.data.color = (1.0, 0.92, 0.80)
    sun.data.angle = 0.22
    sun.rotation_euler = (0.95, 0.12, -0.52)

    bpy.ops.object.light_add(type="AREA", location=(-5, 5, 4.5))
    rim = bpy.context.object
    rim.data.energy = 160.0
    rim.data.color = (0.85, 0.92, 1.0)
    rim.data.size = 5.0
    rim.rotation_euler = (1.15, 0.0, 2.35)

    # 1. EL BRIAN (moreno cálido, chaka, mariconera)
    make_char("ElBrian", (-5.6, 0, 0), 1.00, 1.00,
              skin_col=(0.48, 0.30, 0.19, 1), hair_col=(0.09, 0.08, 0.07, 1),
              shirt_col=(0.90, 0.89, 0.86, 1), pants_col=(0.34, 0.50, 0.70, 1),
              shoe_col=(0.78, 0.14, 0.16, 1), cap_col=(0.78, 0.13, 0.16, 1), cap_rot_z=0.92,
              crossbag=True, gold_chain=True, brow_tilt=(0.22, -0.28))

    # 2. EL KEVIN (trigueño claro, más chaparro y llenito, MOCHILA diferente)
    make_char("ElKevin", (-4.0, 0, 0), 0.86, 1.22,
              skin_col=(0.64, 0.44, 0.29, 1), hair_col=(0.14, 0.10, 0.08, 1),
              shirt_col=(0.90, 0.72, 0.20, 1), pants_col=(0.12, 0.13, 0.16, 1),
              shoe_col=(0.12, 0.13, 0.16, 1), cap_col=(0.18, 0.42, 0.74, 1), cap_rot_z=2.45,
              backpack=True, brow_tilt=(-0.22, 0.22))

    # 3. DOÑA LETY (trigueña, 50 años, blusa vino manga 3/4, falda oscura, mandil crema y trapo rojo)
    make_char("DonaLety", (-2.4, 0, 0), 1.06, 1.12,
              skin_col=(0.60, 0.40, 0.26, 1), hair_col=(0.15, 0.11, 0.09, 1),
              shirt_col=(0.56, 0.16, 0.24, 1), pants_col=(0.16, 0.18, 0.26, 1),
              shoe_col=(0.14, 0.12, 0.11, 1), apron_col=(0.88, 0.84, 0.74, 1),
              bun=True, glasses=True, dishcloth=True, bangs=False, brow_tilt=(0.12, -0.14),
              sleeve_style="rolled", pants_style="skirt")

    # 4. MAMÁ DE BRIAN (morena clara, 38 años, blusa coral manga 3/4, pantalón largo, mandil oliva)
    make_char("Mama", (-0.8, 0, 0), 1.03, 1.04,
              skin_col=(0.54, 0.35, 0.22, 1), hair_col=(0.12, 0.08, 0.07, 1),
              shirt_col=(0.82, 0.46, 0.42, 1), pants_col=(0.24, 0.26, 0.34, 1),
              shoe_col=(0.48, 0.34, 0.24, 1), apron_col=(0.34, 0.46, 0.26, 1),
              ponytail=True, bangs=False, brow_tilt=(0.06, -0.06),
              sleeve_style="rolled", pants_style="long")

    # 5. EL GÜERO (piel güera/clara, alto y flaco, playera de SANTOS LAGUNA con mangas)
    make_char("ElGuero", (0.8, 0, 0), 1.10, 0.90,
              skin_col=(0.88, 0.69, 0.54, 1), hair_col=(0.46, 0.32, 0.18, 1),
              shirt_col=(0.06, 0.44, 0.24, 1), pants_col=(0.20, 0.24, 0.30, 1),
              shoe_col=(0.84, 0.82, 0.78, 1), cap_col=(0.18, 0.18, 0.20, 1), cap_rot_z=-0.65,
              santos_jersey=True, brow_tilt=(0.14, -0.14), sleeve_style="short", pants_style="shorts")

    # 6. EL MIKE (piel oscura, alto y atlético, playera de las CHIVAS con mangas, cadena dorada)
    make_char("ElMike", (2.4, 0, 0), 1.12, 0.98,
              skin_col=(0.09, 0.055, 0.038, 1), hair_col=(0.03, 0.025, 0.025, 1),
              shirt_col=(0.78, 0.14, 0.16, 1), pants_col=(0.12, 0.20, 0.38, 1),
              shoe_col=(0.90, 0.89, 0.86, 1), gold_chain=True, chivas_jersey=True, bangs=False, brow_tilt=(0.10, -0.14),
              sleeve_style="short", pants_style="shorts")

    # 7. LA CHAYO (trigueña, pelo largo, blusa morada manga corta abombada, pantalón largo)
    make_char("LaChayo", (4.0, 0, 0), 0.86, 1.50,
              skin_col=(0.62, 0.42, 0.28, 1), hair_col=(0.10, 0.08, 0.07, 1),
              shirt_col=(0.62, 0.30, 0.62, 1), pants_col=(0.24, 0.24, 0.30, 1),
              shoe_col=(0.76, 0.28, 0.42, 1), ponytail=True, chubby=True, crooked_teeth=True, bangs=False, brow_tilt=(-0.06, 0.06),
              sleeve_style="puff", pants_style="long")

    # 8. LA VALERIA (pelirrojo intenso, vestido rosa casual con tirantes)
    make_char("LaValeria", (5.6, 0, 0), 1.06, 0.90,
              skin_col=(0.74, 0.52, 0.36, 1), hair_col=(0.74, 0.14, 0.08, 1),
              shirt_col=(0.86, 0.22, 0.34, 1), pants_col=(0.74, 0.52, 0.36, 1),
              shoe_col=(0.92, 0.90, 0.88, 1), ponytail=True, dress=True, glam=True, bangs=False, brow_tilt=(0.12, -0.16),
              sleeve_style="straps", pants_style="dress")

    bpy.ops.object.camera_add(location=(0.0, -13.2, 1.72))
    cam = bpy.context.object
    bpy.context.scene.camera = cam
    direction = mathutils.Vector((0.0, 0.0, 1.38)) - cam.location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 35

    out_img = OUT_DIR / "lineup_8_personajes.png"
    scene.render.filepath = str(out_img)
    bpy.ops.render.render(write_still=True)
    print(f"Lineup guardado en: {out_img}")


if __name__ == "__main__":
    main()

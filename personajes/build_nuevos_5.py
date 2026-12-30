"""
Construye 5 personajes nuevos súper variados + 2 mascotas (Pitbull de Brian y Chihuahua de Valeria)
y renderiza: personajes/lineup_nuevos_5_y_mascotas.png
"""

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


def make_mat(name, color, roughness=0.84, metallic=0.0, sss=0.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if sss > 0 and "Subsurface Weight" in bsdf.inputs:
        bsdf.inputs["Subsurface Weight"].default_value = sss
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


def make_person(
    name, loc, scale, width_x,
    skin_col, hair_col, shirt_col, pants_col, shoe_col,
    mustache=False, belly=False, cap_col=None, hat_col=None,
    glasses=False, long_hair=False, streak_col=None, bun=False,
    cap_rot_z=0.0, receding=False, short_lady=False, bangs=False,
    sleeve_style="short", pants_style="long", torso_detail="crew_neck",
    cuff_col=None, inner_col=None,
):
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    root.location = loc
    root.scale = (scale * width_x, scale, scale)

    m_skin = make_mat(f"{name}_sk", skin_col, 0.78, sss=0.08)
    m_hair = make_mat(f"{name}_ha", hair_col, 0.88)
    m_shirt = make_mat(f"{name}_sh", shirt_col, 0.86)
    m_pants = make_mat(f"{name}_pa", pants_col, 0.90)
    m_shoe = make_mat(f"{name}_sho", shoe_col, 0.75)
    m_white = make_mat(f"{name}_wh", (0.92, 0.91, 0.88, 1.0), 0.42)
    m_pupil = make_mat(f"{name}_pu", (0.04, 0.04, 0.05, 1.0), 0.25)
    m_cheek = make_mat(f"{name}_ch", (min(1.0, skin_col[0] + 0.14), max(0.18, skin_col[1] - 0.02), max(0.18, skin_col[2] - 0.02), 1.0), 0.86)

    for side, sx in (("L", -0.19), ("R", 0.19)):
        add_bbox(f"{name}_so_{side}", (0.29, 0.46, 0.07), (sx, -0.09, 0.035), m_white, bevel_w=0.02, parent=root)
        add_bbox(f"{name}_sho_{side}", (0.27, 0.43, 0.15), (sx, -0.08, 0.135), m_shoe, bevel_w=0.04, parent=root)
        add_bbox(f"{name}_cf_{side}", (0.20, 0.21, 0.42), (sx, 0, 0.38), m_skin, bevel_w=0.05, parent=root)
        add_bbox(f"{name}_pt_{side}", (0.31, 0.34, 0.56), (sx, 0, 0.78), m_pants, bevel_w=0.06, parent=root)
    add_bbox(f"{name}_hip", (0.68, 0.39, 0.28), (0, 0, 1.00), m_pants, bevel_w=0.07, parent=root)
    add_bbox(f"{name}_tor", (0.64, 0.40, 0.72), (0, 0, 1.48), m_shirt, bevel_w=0.10, parent=root)
    if belly:
        add_ico(f"{name}_bl", 0.34, (0, -0.09, 1.32), m_shirt, subdiv=2, parent=root)
    for side, sx in (("L", -0.43), ("R", 0.43)):
        add_bbox(f"{name}_ar_{side}", (0.18, 0.19, 0.54), (sx, 0, 1.46), m_skin, bevel_w=0.05, parent=root)
        add_bbox(f"{name}_hd_{side}", (0.19, 0.19, 0.18), (sx, -0.02, 1.13), m_skin, bevel_w=0.055, parent=root)

    m_cuff = make_mat(f"{name}_cf", cuff_col, 0.84) if cuff_col else None
    m_inner = make_mat(f"{name}_in", inner_col, 0.84) if inner_col else None
    rm.add_base_sleeves(root, name, sleeve_style, m_shirt, mat_cuff=m_cuff)
    rm.add_base_bottoms(root, name, pants_style, m_pants)
    rm.add_torso_detail(root, name, torso_detail, m_shirt, mat_accent=m_cuff, mat_inner=m_inner)

    add_bbox(f"{name}_nk", (0.22, 0.22, 0.18), (0, 0, 1.88), m_skin, bevel_w=0.05, parent=root)
    add_ico(f"{name}_head", 0.40, (0, 0, 2.22), m_skin, subdiv=2, parent=root)
    add_ico(f"{name}_eL", 0.095, (-0.40, 0, 2.20), m_skin, subdiv=1, parent=root)
    add_ico(f"{name}_eR", 0.095, (0.40, 0, 2.20), m_skin, subdiv=1, parent=root)
    m_stk = make_mat(f"{name}_stk", streak_col, 0.82) if streak_col else None
    cab.build_hair_system(
        root, name, m_hair,
        head_center=(0.0, 0.0, 2.22), head_r=0.40,
        bangs=bangs, bun=bun, ponytail=False, long_hair=long_hair,
        streak_mat=m_stk, receding=receding, short_lady=short_lady,
        has_headwear=bool(cap_col or hat_col),
    )

    add_bbox(f"{name}_ns", (0.12, 0.16, 0.15), (0, -0.41, 2.18), m_skin, bevel_w=0.04, parent=root)
    add_ico(f"{name}_ckL", 0.075, (-0.23, -0.32, 2.11), m_cheek, subdiv=1, parent=root)
    add_ico(f"{name}_ckR", 0.075, (0.23, -0.32, 2.11), m_cheek, subdiv=1, parent=root)
    add_ico(f"{name}_ewL", 0.09, (-0.15, -0.36, 2.26), m_white, subdiv=1, parent=root)
    add_ico(f"{name}_epL", 0.048, (-0.15, -0.42, 2.26), m_pupil, subdiv=1, parent=root)
    add_ico(f"{name}_ewR", 0.09, (0.15, -0.36, 2.26), m_white, subdiv=1, parent=root)
    add_ico(f"{name}_epR", 0.048, (0.15, -0.42, 2.26), m_pupil, subdiv=1, parent=root)
    add_bbox(f"{name}_brL", (0.19, 0.06, 0.055), (-0.15, -0.42, 2.38), m_hair, bevel_w=0.012, parent=root)
    add_bbox(f"{name}_brR", (0.19, 0.06, 0.055), (0.15, -0.42, 2.38), m_hair, bevel_w=0.012, parent=root)
    add_bbox(f"{name}_m", (0.18, 0.045, 0.04), (0, -0.38, 2.04), m_hair, bevel_w=0.01, parent=root)
    if mustache:
        add_bbox(f"{name}_must", (0.34, 0.09, 0.09), (0, -0.42, 2.09), m_hair, bevel_w=0.02, parent=root)
    if glasses:
        cab.build_glasses(root, name, head_center=(0.0, 0.0, 2.22), head_r=0.40, z_off=0.04)
    if cap_col:
        cab.build_baseball_cap(
            root, name, cap_col,
            head_center=(0.0, 0.0, 2.22), head_r=0.40,
            cap_rot_z=cap_rot_z, tilt_x=-0.05, tilt_y=0.02,
        )
    if hat_col:
        cab.build_sombrero(
            root, name, hat_col,
            head_center=(0.0, 0.0, 2.22), head_r=0.40,
        )
    return root


def make_pitbull(name, loc):
    """El Tyson: Pitbull blue-nose musculoso con pecho blanco y collar rojo."""
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    root.location = loc
    m_fur = make_mat("PB_Fur", (0.34, 0.37, 0.42, 1.0), 0.88)
    m_w = make_mat("PB_W", (0.88, 0.87, 0.84, 1.0), 0.88)
    m_col = make_mat("PB_Col", (0.78, 0.14, 0.16, 1.0), 0.72)
    m_gold = make_mat("PB_Gold", (0.94, 0.76, 0.18, 1.0), 0.25, metallic=0.9)
    m_bk = make_mat("PB_Bk", (0.05, 0.05, 0.06, 1.0), 0.45)

    # Cuerpo ancho + pecho blanco
    add_bbox("pb_body", (0.56, 0.96, 0.48), (0, 0, 0.56), m_fur, bevel_w=0.09, parent=root)
    add_bbox("pb_chest", (0.42, 0.24, 0.40), (0, -0.44, 0.56), m_w, bevel_w=0.06, parent=root)
    # 4 patas musculosas
    for lx, ly in ((-0.20, -0.34), (0.20, -0.34), (-0.20, 0.34), (0.20, 0.34)):
        add_bbox(f"pb_leg_{lx}_{ly}", (0.16, 0.17, 0.42), (lx, ly, 0.21), m_fur, bevel_w=0.04, parent=root)
    # Collar negro con picos metalicos + placa dorada
    m_silver = make_mat("PB_Silver", (0.82, 0.84, 0.88, 1.0), 0.25, metallic=0.92)
    add_bbox("pb_collar", (0.50, 0.18, 0.13), (0, -0.46, 0.76), m_bk, bevel_w=0.03, parent=root)
    spike_specs = [
        ((-0.26, -0.46, 0.76), (0, -1.57, 0)),
        ((0.26, -0.46, 0.76), (0, 1.57, 0)),
        ((-0.18, -0.56, 0.76), (1.57, 0, -0.45)),
        ((0.18, -0.56, 0.76), (1.57, 0, 0.45)),
        ((-0.09, -0.58, 0.78), (1.57, 0, -0.18)),
        ((0.09, -0.58, 0.78), (1.57, 0, 0.18)),
    ]
    for i, (sloc, srot) in enumerate(spike_specs):
        bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.032, radius2=0.0, depth=0.10, location=sloc, rotation=srot)
        sp = bpy.context.object
        sp.name = f"pb_spike_{i}"
        sp.data.materials.append(m_silver)
        sp.parent = root
    add_ico("pb_tag", 0.06, (0, -0.57, 0.68), m_gold, subdiv=1, parent=root)
    # Cabeza ancha + hocico cuadrado + orejas cortas paradas + ojos
    add_bbox("pb_head", (0.46, 0.44, 0.40), (0, -0.58, 0.90), m_fur, bevel_w=0.08, parent=root)
    add_bbox("pb_snout", (0.28, 0.28, 0.22), (0, -0.84, 0.82), m_w, bevel_w=0.05, parent=root)
    add_bbox("pb_nose", (0.12, 0.08, 0.09), (0, -0.97, 0.86), m_bk, bevel_w=0.02, parent=root)
    add_bbox("pb_earL", (0.10, 0.10, 0.20), (-0.20, -0.54, 1.15), m_fur, rot=(0, 0.2, 0), bevel_w=0.02, parent=root)
    add_bbox("pb_earR", (0.10, 0.10, 0.20), (0.20, -0.54, 1.15), m_fur, rot=(0, -0.2, 0), bevel_w=0.02, parent=root)
    add_ico("pb_eyeL", 0.045, (-0.12, -0.80, 0.95), m_bk, subdiv=1, parent=root)
    add_ico("pb_eyeR", 0.045, (0.12, -0.80, 0.95), m_bk, subdiv=1, parent=root)
    # Cola corta musculosa articulable con rig_animal.py
    add_bbox("pb_tail", (0.11, 0.11, 0.34), (0, 0.50, 0.72), m_fur, rot=(-0.55, 0, 0), bevel_w=0.03, parent=root)
    return root


def make_chihuahua(name, loc):
    """La Princesa: Chihuahua chiquita beige con orejotas paradas y collar rosa."""
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    root.location = loc
    m_fur = make_mat("CH_Fur", (0.82, 0.66, 0.46, 1.0), 0.88)
    m_pink = make_mat("CH_Pink", (0.90, 0.36, 0.56, 1.0), 0.72)
    m_bk = make_mat("CH_Bk", (0.04, 0.04, 0.05, 1.0), 0.35)

    add_bbox("ch_body", (0.24, 0.44, 0.22), (0, 0, 0.28), m_fur, bevel_w=0.06, parent=root)
    for lx, ly in ((-0.08, -0.15), (0.08, -0.15), (-0.08, 0.15), (0.08, 0.15)):
        add_bbox(f"ch_leg_{lx}_{ly}", (0.065, 0.07, 0.20), (lx, ly, 0.10), m_fur, bevel_w=0.02, parent=root)
    add_bbox("ch_collar", (0.22, 0.08, 0.06), (0, -0.22, 0.38), m_pink, bevel_w=0.015, parent=root)
    add_ico("ch_head", 0.18, (0, -0.25, 0.48), m_fur, subdiv=2, parent=root)
    add_bbox("ch_snout", (0.10, 0.12, 0.09), (0, -0.42, 0.44), m_fur, bevel_w=0.025, parent=root)
    add_ico("ch_nose", 0.032, (0, -0.48, 0.46), m_bk, subdiv=1, parent=root)
    # Orejas ENORMES paradas
    add_bbox("ch_earL", (0.11, 0.05, 0.26), (-0.14, -0.22, 0.66), m_fur, rot=(0, 0.28, 0), bevel_w=0.015, parent=root)
    add_bbox("ch_earR", (0.11, 0.05, 0.26), (0.14, -0.22, 0.66), m_fur, rot=(0, -0.28, 0), bevel_w=0.015, parent=root)
    add_ico("ch_eyeL", 0.04, (-0.07, -0.40, 0.51), m_bk, subdiv=1, parent=root)
    add_ico("ch_eyeR", 0.04, (0.07, -0.40, 0.51), m_bk, subdiv=1, parent=root)
    # Colita curva articulable con rig_animal.py
    add_bbox("ch_tail", (0.055, 0.055, 0.24), (0, 0.24, 0.38), m_fur, rot=(-0.48, 0, 0), bevel_w=0.015, parent=root)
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
    scene.view_settings.exposure = -0.08

    world = bpy.data.worlds.new("New5World")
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
    rim.data.energy = 150.0
    rim.data.color = (0.85, 0.92, 1.0)
    rim.data.size = 5.0
    rim.rotation_euler = (1.15, 0.0, 2.35)

    # 5 nuevos personajes variados (con mangas, pantalones largos/faldas y detalles de prenda)
    make_person("DonChepe", (-4.2, 0, 0), 0.98, 1.00,
                (0.56, 0.36, 0.23, 1), (0.68, 0.66, 0.64, 1),
                (0.36, 0.42, 0.28, 1), (0.28, 0.24, 0.20, 1), (0.26, 0.18, 0.12, 1),
                mustache=True, hat_col=(0.56, 0.42, 0.26, 1), receding=True,
                sleeve_style="long", pants_style="long", torso_detail="collar_buttons", cuff_col=(0.28, 0.34, 0.22, 1))

    make_person("TioBeto", (-2.6, 0, 0), 1.06, 1.32,
                (0.52, 0.34, 0.21, 1), (0.14, 0.10, 0.08, 1),
                (0.14, 0.34, 0.72, 1), (0.20, 0.22, 0.26, 1), (0.16, 0.16, 0.18, 1),
                mustache=True, belly=True, cap_col=(0.14, 0.34, 0.72, 1),
                sleeve_style="short", pants_style="long", torso_detail="polo_collar", cuff_col=(0.10, 0.26, 0.58, 1))

    make_person("AbueLupita", (-1.0, 0, 0), 0.84, 1.08,
                (0.60, 0.40, 0.26, 1), (0.86, 0.85, 0.82, 1),
                (0.60, 0.44, 0.68, 1), (0.24, 0.22, 0.28, 1), (0.30, 0.22, 0.18, 1),
                bun=True, long_hair=True,
                sleeve_style="long", pants_style="skirt", torso_detail="cardigan", cuff_col=(0.48, 0.34, 0.56, 1))

    make_person("ElSanti", (0.6, 0, 0), 0.86, 0.92,
                (0.88, 0.70, 0.56, 1), (0.36, 0.24, 0.14, 1),
                (0.24, 0.52, 0.74, 1), (0.72, 0.64, 0.46, 1), (0.88, 0.86, 0.82, 1),
                glasses=True,
                sleeve_style="short", pants_style="shorts", torso_detail="polo_collar", cuff_col=(0.18, 0.42, 0.62, 1))

    make_person("LaYuli", (2.2, 0, 0), 1.02, 0.94,
                (0.46, 0.29, 0.18, 1), (0.09, 0.08, 0.08, 1),
                (0.12, 0.12, 0.14, 1), (0.48, 0.50, 0.54, 1), (0.92, 0.90, 0.88, 1),
                long_hair=True, streak_col=(0.90, 0.26, 0.56, 1),
                sleeve_style="long", pants_style="long", torso_detail="jacket_open", cuff_col=(0.20, 0.20, 0.24, 1), inner_col=(0.90, 0.26, 0.56, 1.0))

    # 2 Mascotas
    make_pitbull("Tyson_Pitbull", (3.7, -0.25, 0))
    make_chihuahua("Princesa_Chihuahua", (4.8, -0.25, 0))

    bpy.ops.object.camera_add(location=(0.2, -11.8, 1.58))
    cam = bpy.context.object
    bpy.context.scene.camera = cam
    direction = mathutils.Vector((0.2, 0.0, 1.25)) - cam.location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 36

    out_img = OUT_DIR / "lineup_nuevos_5_y_mascotas.png"
    scene.render.filepath = str(out_img)
    bpy.ops.render.render(write_still=True)
    print(f"Lineup nuevos 5 + mascotas guardado en: {out_img}")


if __name__ == "__main__":
    main()

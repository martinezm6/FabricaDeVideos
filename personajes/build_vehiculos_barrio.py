"""
Vehiculos iconicos para la serie "El Brian" (estilo mid-poly @babymisha.notes):
  - Motoneta tuneada/chaka de El Brian (negro + turquesa, parabrisas y cubrepuños verde neon,
    doble faro LED, sliders amarillo/negro, llantas anchas).
  - Taxi CDMX tuneado tipo Tsuru (blanco con toldo/cofre rosa mexicano, rines deportivos rojos,
    faldones y postura bajita).
Renderiza: personajes/vehiculos_barrio.png
"""

from pathlib import Path
import math
import bpy
import mathutils

OUT_DIR = Path(__file__).parent


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_mat(name, color, roughness=0.55, metallic=0.0, emission=0.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if emission > 0 and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = color
        bsdf.inputs["Emission Strength"].default_value = emission
    return mat


def add_bbox(name, size, loc, mat, rot=(0, 0, 0), bevel_w=0.03, parent=None):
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


def add_cyl(name, radius, depth, loc, mat, rot=(0, 0, 0), verts=16, parent=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=loc, rotation=rot)
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    if parent:
        obj.parent = parent
    return obj


def make_motoneta_brian(loc):
    r = bpy.data.objects.new("MotonetaBrian", None)
    bpy.context.collection.objects.link(r)
    r.location = loc

    m_blk = make_mat("MB_Blk", (0.07, 0.07, 0.08, 1), 0.45)
    m_tire = make_mat("MB_Tire", (0.09, 0.09, 0.10, 1), 0.88)
    m_cyan = make_mat("MB_Cyan", (0.06, 0.72, 0.82, 1), 0.35)
    m_neon_g = make_mat("MB_NG", (0.28, 0.88, 0.32, 1), 0.30, emission=0.25)
    m_yel = make_mat("MB_Yel", (0.95, 0.82, 0.12, 1), 0.45)
    m_led = make_mat("MB_LED", (0.95, 1.0, 0.90, 1), 0.15, emission=3.5)
    m_metal = make_mat("MB_Met", (0.72, 0.74, 0.78, 1), 0.30, metallic=0.85)

    # Llantas anchas (delantera y trasera)
    for wy in (-0.72, 0.68):
        add_cyl(f"mb_tire_{wy}", 0.28, 0.18, (0, wy, 0.28), m_tire, rot=(0, math.pi / 2, 0), verts=18, parent=r)
        add_cyl(f"mb_rim_{wy}", 0.16, 0.20, (0, wy, 0.28), m_metal, rot=(0, math.pi / 2, 0), verts=12, parent=r)

    # Plataforma y chasis
    add_bbox("mb_deck", (0.44, 0.86, 0.12), (0, -0.02, 0.34), m_blk, bevel_w=0.03, parent=r)
    add_bbox("mb_rear_body", (0.48, 0.76, 0.38), (0, 0.44, 0.62), m_cyan, rot=(0.12, 0, 0), bevel_w=0.05, parent=r)
    add_bbox("mb_seat", (0.38, 0.72, 0.14), (0, 0.38, 0.84), m_blk, bevel_w=0.04, parent=r)

    # Frente / carenado turquesa y horquilla
    add_bbox("mb_front_shield", (0.50, 0.26, 0.56), (0, -0.44, 0.72), m_cyan, rot=(-0.22, 0, 0), bevel_w=0.05, parent=r)
    add_bbox("mb_fender", (0.26, 0.44, 0.10), (0, -0.72, 0.56), m_blk, rot=(-0.18, 0, 0), bevel_w=0.03, parent=r)
    add_bbox("mb_fork_L", (0.07, 0.08, 0.48), (-0.15, -0.66, 0.46), m_yel, rot=(-0.18, 0, 0), bevel_w=0.015, parent=r)
    add_bbox("mb_fork_R", (0.07, 0.08, 0.48), (0.15, -0.66, 0.46), m_yel, rot=(-0.18, 0, 0), bevel_w=0.015, parent=r)

    # Doble faro LED estilo BWS
    for fx in (-0.12, 0.12):
        add_cyl(f"mb_head_housing_{fx}", 0.10, 0.14, (fx, -0.62, 0.82), m_blk, rot=(math.pi / 2, 0, 0), verts=14, parent=r)
        add_cyl(f"mb_head_led_{fx}", 0.075, 0.04, (fx, -0.68, 0.82), m_led, rot=(math.pi / 2, 0, 0), verts=12, parent=r)

    # Defensa / sliders amarillo y negro
    add_bbox("mb_bar", (0.64, 0.07, 0.07), (0, -0.72, 0.68), m_blk, bevel_w=0.02, parent=r)
    for sx in (-0.20, -0.07, 0.07, 0.20):
        add_bbox(f"mb_stripe_{sx}", (0.05, 0.08, 0.08), (sx, -0.72, 0.68), m_yel, bevel_w=0.01, parent=r)

    # Manubrio, parabrisas verde neon y cubrepuños
    add_bbox("mb_stem", (0.12, 0.12, 0.28), (0, -0.44, 1.06), m_blk, bevel_w=0.02, parent=r)
    add_bbox("mb_handlebar", (0.86, 0.07, 0.07), (0, -0.42, 1.16), m_blk, bevel_w=0.02, parent=r)
    add_bbox("mb_windshield", (0.42, 0.04, 0.24), (0, -0.50, 1.24), m_neon_g, rot=(-0.38, 0, 0), bevel_w=0.015, parent=r)
    for hx in (-0.34, 0.34):
        add_bbox(f"mb_guard_{hx}", (0.24, 0.10, 0.12), (hx, -0.47, 1.17), m_neon_g, bevel_w=0.025, parent=r)
        add_cyl(f"mb_mirror_stem_{hx}", 0.018, 0.24, (hx * 0.9, -0.44, 1.32), m_blk, rot=(0, 0.25 if hx > 0 else -0.25, 0), verts=8, parent=r)
        add_bbox(f"mb_mirror_{hx}", (0.14, 0.05, 0.10), (hx * 1.02, -0.44, 1.44), m_blk, bevel_w=0.02, parent=r)

    # Escape
    add_cyl("mb_exhaust", 0.055, 0.56, (0.26, 0.52, 0.34), m_metal, rot=(math.pi / 2 + 0.15, 0, 0), verts=10, parent=r)


def make_taxi_cdmx(loc):
    r = bpy.data.objects.new("TaxiCDMX", None)
    bpy.context.collection.objects.link(r)
    r.location = loc

    m_white = make_mat("TX_W", (0.94, 0.93, 0.90, 1), 0.35)
    m_pink = make_mat("TX_P", (0.94, 0.22, 0.44, 1), 0.32)
    m_glass = make_mat("TX_G", (0.12, 0.16, 0.20, 1), 0.12, metallic=0.2)
    m_blk = make_mat("TX_Blk", (0.07, 0.07, 0.08, 1), 0.78)
    m_red_rim = make_mat("TX_Rim", (0.80, 0.12, 0.16, 1), 0.28, metallic=0.75)
    m_chrome = make_mat("TX_Chr", (0.82, 0.84, 0.86, 1), 0.22, metallic=0.9)
    m_amber = make_mat("TX_Amb", (0.95, 0.55, 0.08, 1), 0.25, emission=0.8)
    m_head = make_mat("TX_Head", (0.96, 0.96, 0.90, 1), 0.15, emission=1.2)
    m_tail = make_mat("TX_Tail", (0.88, 0.10, 0.12, 1), 0.25, emission=0.9)

    # Carroceria baja blanca (estilo Tsuru tuneado)
    add_bbox("tx_lower", (1.68, 3.85, 0.56), (0, 0, 0.46), m_white, bevel_w=0.07, parent=r)
    # Faldones laterales y defensa baja
    add_bbox("tx_skirt_L", (1.76, 2.20, 0.16), (0, 0, 0.20), m_white, bevel_w=0.03, parent=r)
    add_bbox("tx_bumper_F", (1.72, 0.32, 0.28), (0, -1.90, 0.30), m_white, bevel_w=0.05, parent=r)

    # Franja superior / cofre / toldo / cajuela rosa mexicano CDMX
    add_bbox("tx_hood_pink", (1.64, 1.18, 0.12), (0, -1.26, 0.75), m_pink, rot=(-0.05, 0, 0), bevel_w=0.04, parent=r)
    add_bbox("tx_belt_pink", (1.70, 3.80, 0.20), (0, 0, 0.72), m_pink, bevel_w=0.04, parent=r)
    add_bbox("tx_cabin", (1.46, 1.85, 0.54), (0, 0.18, 1.04), m_pink, bevel_w=0.08, parent=r)

    # Parabrisas y ventanas oscuras
    add_bbox("tx_windshield", (1.36, 0.10, 0.46), (0, -0.74, 1.02), m_glass, rot=(0.55, 0, 0), bevel_w=0.02, parent=r)
    add_bbox("tx_rear_win", (1.34, 0.10, 0.44), (0, 1.08, 1.02), m_glass, rot=(-0.55, 0, 0), bevel_w=0.02, parent=r)
    add_bbox("tx_side_win", (1.50, 1.50, 0.36), (0, 0.16, 1.03), m_glass, bevel_w=0.02, parent=r)

    # Parrilla, faros y direccionales ambar
    add_bbox("tx_grille", (0.76, 0.08, 0.18), (0, -1.94, 0.54), m_blk, bevel_w=0.02, parent=r)
    for fx in (-0.54, 0.54):
        add_bbox(f"tx_hl_{fx}", (0.30, 0.08, 0.18), (fx, -1.94, 0.54), m_head, bevel_w=0.02, parent=r)
        add_bbox(f"tx_amb_{fx}", (0.14, 0.09, 0.18), (fx * 1.32, -1.93, 0.54), m_amber, bevel_w=0.02, parent=r)
        add_bbox(f"tx_tl_{fx}", (0.34, 0.08, 0.18), (fx, 1.94, 0.56), m_tail, bevel_w=0.02, parent=r)

    # Placa delantera CDMX
    add_bbox("tx_plate", (0.34, 0.04, 0.16), (0, -2.07, 0.32), m_white, bevel_w=0.01, parent=r)

    # Espejos rosas
    for mx in (-0.88, 0.88):
        add_bbox(f"tx_mirror_{mx}", (0.18, 0.14, 0.11), (mx, -0.62, 0.84), m_pink, bevel_w=0.03, parent=r)

    # 4 llantas perfil bajo con rines deportivos rojos
    for wx in (-0.82, 0.82):
        for wy in (-1.22, 1.18):
            add_cyl(f"tx_tire_{wx}_{wy}", 0.32, 0.22, (wx, wy, 0.30), m_blk, rot=(0, math.pi / 2, 0), verts=20, parent=r)
            add_cyl(f"tx_lip_{wx}_{wy}", 0.25, 0.24, (wx, wy, 0.30), m_chrome, rot=(0, math.pi / 2, 0), verts=16, parent=r)
            add_cyl(f"tx_rim_{wx}_{wy}", 0.19, 0.26, (wx, wy, 0.30), m_red_rim, rot=(0, math.pi / 2, 0), verts=5, parent=r)


def main():
    clear_scene()
    scene = bpy.context.scene
    eng_items = bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items
    scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in eng_items else "BLENDER_EEVEE"
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.eevee.taa_render_samples = 24
    try:
        scene.view_settings.view_transform = "AgX"
    except Exception:
        pass

    world = bpy.data.worlds.new("W")
    scene.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.76, 0.72, 0.66, 1.0)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.82

    bpy.ops.mesh.primitive_plane_add(size=24, location=(0, 0, 0))
    bpy.context.object.data.materials.append(make_mat("Floor", (0.58, 0.56, 0.53, 1.0), 0.90))
    bpy.ops.object.light_add(type="SUN", location=(6, -7, 9))
    bpy.context.object.data.energy = 2.6

    make_motoneta_brian((-1.95, -0.35, 0))
    bpy.data.objects["MotonetaBrian"].rotation_euler = (0, 0, 0.42)

    make_taxi_cdmx((1.25, 0.45, 0))
    bpy.data.objects["TaxiCDMX"].rotation_euler = (0, 0, -0.46)

    bpy.ops.object.camera_add(location=(0.0, -7.2, 2.05))
    cam = bpy.context.object
    bpy.context.scene.camera = cam
    cam.rotation_euler = (mathutils.Vector((-0.05, 0.1, 0.75)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 30

    out_img = OUT_DIR / "vehiculos_barrio.png"
    scene.render.filepath = str(out_img)
    bpy.ops.render.render(write_still=True)
    print(f"Vehiculos guardados en: {out_img}")


if __name__ == "__main__":
    main()

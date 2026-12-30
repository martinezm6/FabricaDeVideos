"""
Pack de assets/props iconicos de barrio CDMX para la serie "El Brian" (estilo mid-poly @babymisha.notes):
  1. Tinaco negro (Rotoplas)
  2. Poste de luz con transformador
  3. Tambor / bote de basura metalico
  4. Silla de plastico blanca + huacal rojo de refrescos
  5. Diablito de carga rojo
  6. Olla tamalera de acero inoxidable sobre mesa/carrito
  7. Garrafon de agua azul
  8. Cilindro de gas LP
  9. Cono naranja de trafico + tope amarillo
  10. Maquinita arcade de la tiendita (de El Guicho)
Renderiza: personajes/assets_barrio_pack.png
"""

from pathlib import Path
import math
import bpy
import mathutils

OUT_DIR = Path(__file__).parent


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_mat(name, color, roughness=0.72, metallic=0.0, emission=0.0):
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


def add_bbox(name, size, loc, mat, rot=(0, 0, 0), bevel_w=0.025, parent=None):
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

    bpy.ops.mesh.primitive_plane_add(size=28, location=(0, 0, 0))
    bpy.context.object.data.materials.append(make_mat("Floor", (0.60, 0.57, 0.54, 1.0), 0.90))
    bpy.ops.object.light_add(type="SUN", location=(6, -7, 9))
    bpy.context.object.data.energy = 2.5

    m_blk = make_mat("Blk", (0.09, 0.09, 0.10, 1), 0.65)
    m_gray = make_mat("Gry", (0.50, 0.52, 0.54, 1), 0.78)
    m_metal = make_mat("Met", (0.74, 0.76, 0.80, 1), 0.28, metallic=0.88)
    m_red = make_mat("Red", (0.80, 0.16, 0.16, 1), 0.55)
    m_white = make_mat("Wht", (0.92, 0.91, 0.88, 1), 0.60)
    m_blue = make_mat("Blu", (0.14, 0.42, 0.80, 1), 0.45)
    m_agua = make_mat("Agua", (0.28, 0.66, 0.92, 1), 0.22)
    m_orange = make_mat("Org", (0.95, 0.36, 0.08, 1), 0.50)
    m_yel = make_mat("Yel", (0.94, 0.78, 0.14, 1), 0.55)
    m_scr = make_mat("Scr", (0.18, 0.86, 0.72, 1), 0.20, emission=1.8)
    m_teal = make_mat("Teal", (0.12, 0.38, 0.48, 1), 0.55)

    # 1. Tinaco negro (Rotoplas)
    add_cyl("tinaco_body", 0.52, 1.05, (-4.2, 0.6, 0.52), m_blk, verts=16)
    add_cyl("tinaco_lid", 0.24, 0.12, (-4.2, 0.6, 1.08), m_blk, verts=12)

    # 2. Poste de luz con transformador
    add_cyl("poste", 0.10, 3.6, (-2.8, 0.8, 1.8), m_gray, verts=10)
    add_bbox("poste_arm", (1.1, 0.10, 0.10), (-2.8, 0.8, 3.2), m_gray, bevel_w=0.015)
    add_cyl("transformador", 0.22, 0.52, (-2.8, 0.52, 2.55), m_gray, verts=12)

    # 3. Tambor / bote de basura metalico
    add_cyl("tambor", 0.34, 0.88, (-1.6, 0.5, 0.44), m_teal, verts=14)
    add_cyl("tambor_rim", 0.36, 0.06, (-1.6, 0.5, 0.88), m_metal, verts=14)

    # 4. Silla de plastico blanca + huacal rojo
    add_bbox("silla_seat", (0.46, 0.46, 0.06), (-0.4, 0.5, 0.46), m_white, bevel_w=0.015)
    add_bbox("silla_back", (0.46, 0.06, 0.46), (-0.4, 0.70, 0.72), m_white, bevel_w=0.015)
    for lx in (-0.18, 0.18):
        for ly in (-0.18, 0.18):
            add_bbox(f"silla_l_{lx}_{ly}", (0.05, 0.05, 0.46), (-0.4 + lx, 0.5 + ly, 0.23), m_white, bevel_w=0.008)
    add_bbox("huacal", (0.48, 0.34, 0.28), (0.45, 0.5, 0.14), m_red, bevel_w=0.02)

    # 5. Diablito de carga rojo
    add_bbox("diablito_frame", (0.44, 0.06, 1.18), (1.35, 0.5, 0.62), m_red, rot=(-0.12, 0, 0), bevel_w=0.015)
    add_bbox("diablito_plate", (0.46, 0.32, 0.05), (1.35, 0.30, 0.08), m_red, bevel_w=0.01)
    for wx in (-0.24, 0.24):
        add_cyl(f"diablito_w_{wx}", 0.12, 0.06, (1.35 + wx, 0.58, 0.12), m_blk, rot=(0, math.pi / 2, 0), verts=12)

    # 6. Olla tamalera de acero inoxidable sobre carrito
    add_bbox("tamal_cart", (0.72, 0.56, 0.62), (2.45, 0.5, 0.31), m_blue, bevel_w=0.02)
    add_cyl("tamal_pot", 0.26, 0.46, (2.45, 0.5, 0.85), m_metal, verts=16)
    add_cyl("tamal_lid", 0.28, 0.06, (2.45, 0.5, 1.10), m_metal, verts=16)

    # 7. Garrafon de agua azul
    add_cyl("garrafon", 0.19, 0.54, (-3.1, -0.7, 0.27), m_agua, verts=14)
    add_cyl("garrafon_neck", 0.07, 0.14, (-3.1, -0.7, 0.60), m_agua, verts=10)

    # 8. Cilindro de gas LP
    add_cyl("gas_lp", 0.22, 0.82, (-1.9, -0.7, 0.41), m_gray, verts=14)
    add_cyl("gas_cap", 0.10, 0.16, (-1.9, -0.7, 0.86), m_red, verts=10)

    # 9. Cono naranja + tope amarillo
    bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.18, radius2=0.04, depth=0.58, location=(-0.6, -0.7, 0.29))
    bpy.context.object.data.materials.append(m_orange)
    add_bbox("cono_base", (0.40, 0.40, 0.05), (-0.6, -0.7, 0.025), m_blk, bevel_w=0.01)
    add_bbox("tope", (0.95, 0.26, 0.10), (0.65, -0.7, 0.05), m_yel, bevel_w=0.03)

    # 10. Maquinita arcade de la tiendita (El Guicho)
    add_bbox("arc_base", (0.66, 0.62, 1.65), (3.85, 0.35, 0.825), m_red, bevel_w=0.03)
    add_bbox("arc_screen", (0.52, 0.08, 0.44), (3.85, 0.04, 1.18), m_scr, rot=(-0.18, 0, 0), bevel_w=0.015)
    add_bbox("arc_ctrl", (0.62, 0.26, 0.10), (3.85, -0.06, 0.84), m_blk, bevel_w=0.015)
    add_bbox("arc_marq", (0.64, 0.14, 0.20), (3.85, 0.02, 1.56), m_yel, bevel_w=0.015)

    bpy.ops.object.camera_add(location=(0.0, -9.2, 2.7))
    cam = bpy.context.object
    bpy.context.scene.camera = cam
    cam.rotation_euler = (mathutils.Vector((-0.1, 0.2, 0.78)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 28

    out_img = OUT_DIR / "assets_barrio_pack.png"
    scene.render.filepath = str(out_img)
    bpy.ops.render.render(write_still=True)
    print(f"Assets guardados en: {out_img}")


if __name__ == "__main__":
    main()

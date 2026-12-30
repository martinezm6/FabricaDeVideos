"""
Variedades de perros callejeros y gatos de barrio mexicano (estilo mid-poly @babymisha.notes):
  - El Flaco (mestizo cafe / solovino)
  - El Guero (callejero crema peludo, una oreja arriba y una caida)
  - El Prieto (negro "cuatro ojos" con cejas y patas cafe)
  - El Chaparro (bajito manchado blanco y cafe)
  - El Micho (gato atigrado gris y blanco)
  - La Manchitas (gata calico: blanco, naranja y negro)
Renderiza: personajes/perros_y_gatos_barrio.png
"""

from pathlib import Path
import bpy
import mathutils

OUT_DIR = Path(__file__).parent


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_mat(name, color, roughness=0.84):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Roughness"].default_value = roughness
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


def add_ico(name, radius, loc, mat, subdiv=2, parent=None):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=subdiv, radius=radius, location=loc)
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    if parent:
        obj.parent = parent
    return obj


def make_perro(name, loc, body_size, leg_h, fur_mat, accent_mat, nose_mat, eye_mat,
               ear_style="floppy", tail_rot=(0.55, 0, 0), patches=None):
    r = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(r)
    r.location = loc

    bw, bl, bh = body_size
    bz = leg_h + bh * 0.45
    add_bbox(f"{name}_body", (bw, bl, bh), (0, 0, bz), fur_mat, bevel_w=0.06, parent=r)

    lx_off = bw * 0.34
    ly_off = bl * 0.34
    for lx, ly in ((-lx_off, -ly_off), (lx_off, -ly_off), (-lx_off, ly_off), (lx_off, ly_off)):
        add_bbox(f"{name}_leg_{lx:.2f}_{ly:.2f}", (0.10, 0.10, leg_h), (lx, ly, leg_h * 0.5),
                 accent_mat if ear_style == "cuatro_ojos" else fur_mat, bevel_w=0.025, parent=r)
        add_bbox(f"{name}_paw_{lx:.2f}_{ly:.2f}", (0.11, 0.14, 0.06), (lx, ly - 0.03, 0.03),
                 accent_mat, bevel_w=0.015, parent=r)

    # Cabeza y hocico
    hy = -bl * 0.52
    hz = bz + bh * 0.48
    add_ico(f"{name}_head", 0.21, (0, hy, hz), fur_mat, subdiv=2, parent=r)
    add_bbox(f"{name}_snout", (0.16, 0.22, 0.12), (0, hy - 0.18, hz - 0.05), fur_mat, bevel_w=0.035, parent=r)
    add_ico(f"{name}_nose", 0.045, (0, hy - 0.29, hz - 0.03), nose_mat, subdiv=1, parent=r)
    add_ico(f"{name}_eL", 0.032, (-0.08, hy - 0.17, hz + 0.05), eye_mat, subdiv=1, parent=r)
    add_ico(f"{name}_eR", 0.032, (0.08, hy - 0.17, hz + 0.05), eye_mat, subdiv=1, parent=r)

    if ear_style == "floppy":
        add_bbox(f"{name}_earL", (0.06, 0.12, 0.18), (-0.19, hy + 0.02, hz - 0.02), accent_mat, rot=(0.15, 0.25, 0), bevel_w=0.015, parent=r)
        add_bbox(f"{name}_earR", (0.06, 0.12, 0.18), (0.19, hy + 0.02, hz - 0.02), accent_mat, rot=(0.15, -0.25, 0), bevel_w=0.015, parent=r)
    elif ear_style == "mixed":
        add_bbox(f"{name}_earL", (0.07, 0.08, 0.20), (-0.14, hy + 0.02, hz + 0.20), accent_mat, rot=(0, 0.18, 0), bevel_w=0.015, parent=r)
        add_bbox(f"{name}_earR", (0.06, 0.12, 0.17), (0.19, hy + 0.02, hz - 0.01), accent_mat, rot=(0.15, -0.28, 0), bevel_w=0.015, parent=r)
    elif ear_style == "cuatro_ojos":
        add_bbox(f"{name}_earL", (0.07, 0.09, 0.18), (-0.14, hy + 0.02, hz + 0.18), fur_mat, rot=(0, 0.2, 0), bevel_w=0.015, parent=r)
        add_bbox(f"{name}_earR", (0.07, 0.09, 0.18), (0.14, hy + 0.02, hz + 0.18), fur_mat, rot=(0, -0.2, 0), bevel_w=0.015, parent=r)
        # Cejas cafe ("cuatro ojos")
        add_bbox(f"{name}_browL", (0.06, 0.04, 0.035), (-0.08, hy - 0.17, hz + 0.10), accent_mat, bevel_w=0.008, parent=r)
        add_bbox(f"{name}_browR", (0.06, 0.04, 0.035), (0.08, hy - 0.17, hz + 0.10), accent_mat, bevel_w=0.008, parent=r)
    else:
        add_bbox(f"{name}_earL", (0.07, 0.10, 0.16), (-0.17, hy + 0.02, hz + 0.06), accent_mat, rot=(0.2, 0.45, 0), bevel_w=0.015, parent=r)
        add_bbox(f"{name}_earR", (0.07, 0.10, 0.16), (0.17, hy + 0.02, hz + 0.06), accent_mat, rot=(0.2, -0.45, 0), bevel_w=0.015, parent=r)

    # Cola
    add_bbox(f"{name}_tail", (0.08, 0.08, 0.34), (0, bl * 0.54, bz + bh * 0.36), accent_mat, rot=tail_rot, bevel_w=0.02, parent=r)

    # Manchas opcionales
    if patches:
        for idx, (ps, pl, pm) in enumerate(patches):
            add_bbox(f"{name}_patch_{idx}", ps, pl, pm, bevel_w=0.02, parent=r)
    return r


def make_gato(name, loc, body_mat, patch_mat, patch2_mat, eye_mat, nose_mat, tail_rot=(-0.4, 0, 0)):
    r = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(r)
    r.location = loc

    add_bbox(f"{name}_body", (0.32, 0.60, 0.28), (0, 0, 0.36), body_mat, bevel_w=0.07, parent=r)
    for lx, ly in ((-0.11, -0.20), (0.11, -0.20), (-0.11, 0.20), (0.11, 0.20)):
        add_bbox(f"{name}_leg_{lx:.2f}_{ly:.2f}", (0.09, 0.09, 0.26), (lx, ly, 0.13), patch_mat, bevel_w=0.022, parent=r)
    add_ico(f"{name}_head", 0.20, (0, -0.34, 0.56), body_mat, subdiv=2, parent=r)
    add_bbox(f"{name}_earL", (0.09, 0.06, 0.16), (-0.12, -0.32, 0.76), patch2_mat, rot=(0, 0.24, 0), bevel_w=0.015, parent=r)
    add_bbox(f"{name}_earR", (0.09, 0.06, 0.16), (0.12, -0.32, 0.76), patch_mat, rot=(0, -0.24, 0), bevel_w=0.015, parent=r)
    add_ico(f"{name}_eL", 0.032, (-0.075, -0.52, 0.59), eye_mat, subdiv=1, parent=r)
    add_ico(f"{name}_eR", 0.032, (0.075, -0.52, 0.59), eye_mat, subdiv=1, parent=r)
    add_ico(f"{name}_nose", 0.024, (0, -0.535, 0.53), nose_mat, subdiv=1, parent=r)
    add_bbox(f"{name}_tail", (0.075, 0.075, 0.46), (0, 0.36, 0.53), patch2_mat, rot=tail_rot, bevel_w=0.02, parent=r)
    # Rayas o manchas en el lomo
    add_bbox(f"{name}_spot1", (0.33, 0.14, 0.16), (0, -0.05, 0.43), patch2_mat, bevel_w=0.03, parent=r)
    add_bbox(f"{name}_spot2", (0.28, 0.14, 0.14), (0.03, 0.16, 0.42), patch_mat, bevel_w=0.03, parent=r)
    return r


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
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.80

    bpy.ops.mesh.primitive_plane_add(size=22, location=(0, 0, 0))
    bpy.context.object.data.materials.append(make_mat("Floor", (0.64, 0.60, 0.56, 1.0), 0.90))
    bpy.ops.object.light_add(type="SUN", location=(5, -6, 8))
    bpy.context.object.data.energy = 2.4

    m_black = make_mat("Blk", (0.06, 0.06, 0.07, 1))
    m_brown = make_mat("Brn", (0.52, 0.34, 0.19, 1))
    m_dark_brn = make_mat("DBrn", (0.28, 0.18, 0.10, 1))
    m_cream = make_mat("Crm", (0.86, 0.76, 0.58, 1))
    m_ochre = make_mat("Och", (0.72, 0.56, 0.34, 1))
    m_charcoal = make_mat("Chr", (0.14, 0.14, 0.16, 1))
    m_tan = make_mat("Tan", (0.68, 0.44, 0.22, 1))
    m_white = make_mat("Wht", (0.93, 0.90, 0.86, 1))
    m_gray = make_mat("Gry", (0.48, 0.50, 0.52, 1))
    m_dgray = make_mat("DGry", (0.24, 0.25, 0.27, 1))
    m_orange = make_mat("Org", (0.86, 0.46, 0.16, 1))
    m_pink = make_mat("Pnk", (0.85, 0.52, 0.54, 1))

    # 4 perros callejeros
    make_perro("ElFlaco", (-3.1, 0, 0), (0.34, 0.76, 0.32), 0.38, m_brown, m_dark_brn, m_black, m_black,
               ear_style="floppy", tail_rot=(-0.55, 0, 0))
    make_perro("ElGuero", (-1.8, 0, 0), (0.40, 0.74, 0.36), 0.34, m_cream, m_ochre, m_dark_brn, m_black,
               ear_style="mixed", tail_rot=(-0.35, 0, 0))
    make_perro("ElPrieto", (-0.5, 0, 0), (0.38, 0.76, 0.34), 0.36, m_charcoal, m_tan, m_black, m_black,
               ear_style="cuatro_ojos", tail_rot=(-0.60, 0, 0))
    make_perro("ElChaparro", (0.8, 0, 0), (0.38, 0.86, 0.30), 0.19, m_white, m_brown, m_black, m_black,
               ear_style="short", tail_rot=(-0.45, 0, 0),
               patches=[((0.40, 0.28, 0.18), (0, -0.05, 0.38), m_brown)])

    # 2 gatos callejeros
    make_gato("ElMicho", (2.05, 0, 0), m_gray, m_white, m_dgray, m_black, m_pink, tail_rot=(-0.35, 0, 0))
    make_gato("LaManchitas", (3.15, 0, 0), m_white, m_orange, m_charcoal, m_black, m_pink, tail_rot=(-0.55, 0, 0))

    bpy.ops.object.camera_add(location=(0.0, -7.8, 1.9))
    cam = bpy.context.object
    bpy.context.scene.camera = cam
    cam.rotation_euler = (mathutils.Vector((0.0, 0.0, 0.45)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 30

    out_img = OUT_DIR / "perros_y_gatos_barrio.png"
    scene.render.filepath = str(out_img)
    bpy.ops.render.render(write_still=True)
    print(f"Perros y gatos guardados en: {out_img}")


if __name__ == "__main__":
    main()

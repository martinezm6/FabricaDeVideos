"""
Crea los extras cómicos de fondo para la serie:
  - La Rata de Barrio (corre al fondo en escenas)
  - Moscas zumbando (con alitas translúcidas)
Renderiza: personajes/extras_rata_y_moscas.png
"""

from pathlib import Path
import bpy
import mathutils

OUT_DIR = Path(__file__).parent


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_mat(name, color, roughness=0.82, alpha=1.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Roughness"].default_value = roughness
    if alpha < 1.0 and "Alpha" in bsdf.inputs:
        bsdf.inputs["Alpha"].default_value = alpha
    return mat


def add_bbox(name, size, loc, mat, rot=(0, 0, 0), bevel_w=0.02, parent=None):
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


def add_ico(name, radius, loc, mat, subdiv=1, parent=None):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=subdiv, radius=radius, location=loc)
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    if parent:
        obj.parent = parent
    return obj


def make_rata(loc=(-0.5, 0, 0)):
    root = bpy.data.objects.new("Rata_Barrio", None)
    bpy.context.collection.objects.link(root)
    root.location = loc
    m_fur = make_mat("R_Fur", (0.30, 0.27, 0.25, 1.0), 0.90)
    m_pink = make_mat("R_Pink", (0.86, 0.56, 0.58, 1.0), 0.80)
    m_bk = make_mat("R_Bk", (0.04, 0.04, 0.05, 1.0), 0.35)

    add_bbox("r_body", (0.28, 0.56, 0.22), (0, 0, 0.16), m_fur, bevel_w=0.07, parent=root)
    add_bbox("r_head", (0.20, 0.28, 0.16), (0, -0.34, 0.18), m_fur, bevel_w=0.05, parent=root)
    add_ico("r_nose", 0.04, (0, -0.49, 0.16), m_pink, subdiv=1, parent=root)
    add_ico("r_earL", 0.065, (-0.10, -0.24, 0.29), m_pink, subdiv=1, parent=root)
    add_ico("r_earR", 0.065, (0.10, -0.24, 0.29), m_pink, subdiv=1, parent=root)
    add_ico("r_eyeL", 0.03, (-0.08, -0.40, 0.22), m_bk, subdiv=1, parent=root)
    add_ico("r_eyeR", 0.03, (0.08, -0.40, 0.22), m_bk, subdiv=1, parent=root)
    # Cola larga rosa
    add_bbox("r_tail1", (0.045, 0.34, 0.04), (0, 0.42, 0.12), m_pink, rot=(0.08, 0, 0.15), bevel_w=0.01, parent=root)
    add_bbox("r_tail2", (0.035, 0.32, 0.03), (0.06, 0.70, 0.10), m_pink, rot=(0, 0, -0.22), bevel_w=0.008, parent=root)
    # Patitas
    for lx, ly in ((-0.11, -0.18), (0.11, -0.18), (-0.11, 0.18), (0.11, 0.18)):
        add_bbox(f"r_leg_{lx}_{ly}", (0.06, 0.07, 0.09), (lx, ly, 0.045), m_pink, bevel_w=0.015, parent=root)
    return root


def make_mosca(name, loc):
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    root.location = loc
    m_bk = make_mat(f"{name}_bk", (0.06, 0.06, 0.07, 1.0), 0.35)
    m_wg = make_mat(f"{name}_wg", (0.88, 0.92, 0.96, 1.0), 0.2, alpha=0.42)
    add_ico(f"{name}_b", 0.045, (0, 0, 0), m_bk, subdiv=1, parent=root)
    add_bbox(f"{name}_wL", (0.09, 0.04, 0.01), (-0.07, 0.01, 0.035), m_wg, rot=(0, -0.4, 0.25), bevel_w=0.003, parent=root)
    add_bbox(f"{name}_wR", (0.09, 0.04, 0.01), (0.07, 0.01, 0.035), m_wg, rot=(0, 0.4, -0.25), bevel_w=0.003, parent=root)
    return root


def main():
    clear_scene()
    scene = bpy.context.scene
    eng_items = bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items
    scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in eng_items else "BLENDER_EEVEE"
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.eevee.taa_render_samples = 24
    try:
        scene.view_settings.view_transform = "AgX"
    except Exception:
        pass
    world = bpy.data.worlds.new("W")
    scene.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.76, 0.72, 0.66, 1.0)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.78

    bpy.ops.mesh.primitive_plane_add(size=10, location=(0, 0, 0))
    bpy.context.object.data.materials.append(make_mat("Floor", (0.64, 0.60, 0.56, 1.0), 0.90))
    bpy.ops.object.light_add(type="SUN", location=(4, -4, 6))
    bpy.context.object.data.energy = 2.4

    make_rata((-0.35, 0, 0))
    make_mosca("Mosca_1", (0.55, -0.1, 0.45))
    make_mosca("Mosca_2", (0.75, 0.1, 0.60))
    make_mosca("Mosca_3", (0.45, 0.15, 0.65))

    bpy.ops.object.camera_add(location=(0.6, -2.2, 0.85))
    cam = bpy.context.object
    bpy.context.scene.camera = cam
    cam.rotation_euler = (mathutils.Vector((0.05, 0.0, 0.30)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 45

    out_img = OUT_DIR / "extras_rata_y_moscas.png"
    scene.render.filepath = str(out_img)
    bpy.ops.render.render(write_still=True)
    print(f"Extras guardados en: {out_img}")


if __name__ == "__main__":
    main()

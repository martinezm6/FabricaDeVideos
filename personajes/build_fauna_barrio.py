"""
Fauna icónica de barrio mexicano para darle vida al fondo de todos los episodios:
  - Gallo de Azotea
  - Gato Callejero Naranja
  - Paloma de la CDMX
  - Cucaracha
  - Grillo / Chapulín (cameo en silencios incómodos)
  - Perro Callejero Dormido
Renderiza: personajes/fauna_barrio.png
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


def add_ico(name, radius, loc, mat, subdiv=1, parent=None):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=subdiv, radius=radius, location=loc)
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    if parent:
        obj.parent = parent
    return obj


def make_gallo(loc):
    r = bpy.data.objects.new("Gallo", None)
    bpy.context.collection.objects.link(r)
    r.location = loc
    mw = make_mat("G_W", (0.92, 0.90, 0.86, 1))
    mr = make_mat("G_R", (0.82, 0.16, 0.18, 1))
    my = make_mat("G_Y", (0.92, 0.72, 0.16, 1))
    mg = make_mat("G_G", (0.14, 0.44, 0.28, 1))
    add_bbox("g_body", (0.36, 0.56, 0.36), (0, 0, 0.42), mw, bevel_w=0.08, parent=r)
    add_bbox("g_neck", (0.20, 0.22, 0.34), (0, -0.22, 0.68), mw, bevel_w=0.05, parent=r)
    add_bbox("g_comb", (0.07, 0.20, 0.14), (0, -0.24, 0.90), mr, bevel_w=0.02, parent=r)
    add_bbox("g_beak", (0.09, 0.16, 0.08), (0, -0.38, 0.76), my, bevel_w=0.02, parent=r)
    add_bbox("g_tail", (0.16, 0.28, 0.38), (0, 0.34, 0.62), mg, rot=(0.45, 0, 0), bevel_w=0.04, parent=r)
    add_bbox("g_legL", (0.06, 0.06, 0.24), (-0.10, -0.02, 0.12), my, bevel_w=0.01, parent=r)
    add_bbox("g_legR", (0.06, 0.06, 0.24), (0.10, -0.02, 0.12), my, bevel_w=0.01, parent=r)


def make_gato(loc):
    r = bpy.data.objects.new("Gato", None)
    bpy.context.collection.objects.link(r)
    r.location = loc
    mo = make_mat("C_O", (0.86, 0.48, 0.18, 1))
    mw = make_mat("C_W", (0.94, 0.90, 0.84, 1))
    mb = make_mat("C_B", (0.06, 0.06, 0.07, 1))
    add_bbox("c_body", (0.34, 0.66, 0.30), (0, 0, 0.36), mo, bevel_w=0.07, parent=r)
    for lx, ly in ((-0.12, -0.22), (0.12, -0.22), (-0.12, 0.22), (0.12, 0.22)):
        add_bbox(f"c_l_{lx}_{ly}", (0.10, 0.10, 0.26), (lx, ly, 0.13), mw, bevel_w=0.025, parent=r)
    add_ico("c_head", 0.22, (0, -0.36, 0.56), mo, subdiv=2, parent=r)
    add_bbox("c_earL", (0.09, 0.06, 0.16), (-0.13, -0.34, 0.78), mo, rot=(0, 0.25, 0), bevel_w=0.015, parent=r)
    add_bbox("c_earR", (0.09, 0.06, 0.16), (0.13, -0.34, 0.78), mo, rot=(0, -0.25, 0), bevel_w=0.015, parent=r)
    add_ico("c_eL", 0.036, (-0.08, -0.55, 0.59), mb, parent=r)
    add_ico("c_eR", 0.036, (0.08, -0.55, 0.59), mb, parent=r)
    add_bbox("c_tail", (0.08, 0.08, 0.48), (0, 0.38, 0.54), mo, rot=(-0.45, 0, 0), bevel_w=0.02, parent=r)


def make_paloma(loc):
    r = bpy.data.objects.new("Paloma", None)
    bpy.context.collection.objects.link(r)
    r.location = loc
    mg = make_mat("P_G", (0.48, 0.52, 0.58, 1))
    mn = make_mat("P_N", (0.20, 0.42, 0.44, 1))
    mo = make_mat("P_O", (0.82, 0.42, 0.32, 1))
    add_ico("p_body", 0.18, (0, 0, 0.24), mg, subdiv=2, parent=r)
    add_ico("p_neck", 0.11, (0, -0.14, 0.40), mn, subdiv=1, parent=r)
    add_bbox("p_beak", (0.05, 0.09, 0.04), (0, -0.26, 0.40), mo, bevel_w=0.01, parent=r)
    add_bbox("p_legL", (0.035, 0.035, 0.14), (-0.06, 0, 0.07), mo, bevel_w=0.008, parent=r)
    add_bbox("p_legR", (0.035, 0.035, 0.14), (0.06, 0, 0.07), mo, bevel_w=0.008, parent=r)


def make_cucaracha(loc):
    r = bpy.data.objects.new("Cucaracha", None)
    bpy.context.collection.objects.link(r)
    r.location = loc
    mb = make_mat("CU_B", (0.26, 0.14, 0.08, 1), 0.45)
    add_bbox("cu_body", (0.16, 0.32, 0.08), (0, 0, 0.06), mb, bevel_w=0.03, parent=r)
    add_bbox("cu_aL", (0.02, 0.24, 0.02), (-0.05, -0.24, 0.09), mb, rot=(0.2, 0, 0.35), bevel_w=0.005, parent=r)
    add_bbox("cu_aR", (0.02, 0.24, 0.02), (0.05, -0.24, 0.09), mb, rot=(0.2, 0, -0.35), bevel_w=0.005, parent=r)


def make_grillo(loc):
    r = bpy.data.objects.new("Grillo", None)
    bpy.context.collection.objects.link(r)
    r.location = loc
    mgr = make_mat("GR_G", (0.28, 0.68, 0.24, 1), 0.62)
    add_bbox("gr_body", (0.14, 0.34, 0.12), (0, 0, 0.12), mgr, bevel_w=0.04, parent=r)
    add_bbox("gr_legL", (0.04, 0.22, 0.18), (-0.11, 0.04, 0.18), mgr, rot=(0.45, 0, 0), bevel_w=0.01, parent=r)
    add_bbox("gr_legR", (0.04, 0.22, 0.18), (0.11, 0.04, 0.18), mgr, rot=(0.45, 0, 0), bevel_w=0.01, parent=r)


def make_perro_dormido(loc):
    r = bpy.data.objects.new("PerroDormido", None)
    bpy.context.collection.objects.link(r)
    r.location = loc
    mf = make_mat("PD_F", (0.56, 0.38, 0.22, 1))
    md = make_mat("PD_D", (0.28, 0.18, 0.10, 1))
    add_bbox("pd_body", (0.86, 0.50, 0.30), (0, 0, 0.15), mf, bevel_w=0.09, parent=r)
    add_ico("pd_head", 0.20, (-0.42, -0.10, 0.18), mf, subdiv=2, parent=r)
    add_bbox("pd_ear", (0.09, 0.14, 0.14), (-0.46, -0.24, 0.22), md, bevel_w=0.02, parent=r)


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
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.78

    bpy.ops.mesh.primitive_plane_add(size=18, location=(0, 0, 0))
    bpy.context.object.data.materials.append(make_mat("Floor", (0.64, 0.60, 0.56, 1.0), 0.90))
    bpy.ops.object.light_add(type="SUN", location=(5, -5, 8))
    bpy.context.object.data.energy = 2.4

    make_gallo((-3.0, 0, 0))
    make_gato((-1.7, 0, 0))
    make_paloma((-0.6, 0, 0))
    make_cucaracha((0.35, -0.1, 0))
    make_grillo((1.15, -0.1, 0))
    make_perro_dormido((2.5, 0, 0))

    bpy.ops.object.camera_add(location=(0.0, -7.2, 1.8))
    cam = bpy.context.object
    bpy.context.scene.camera = cam
    cam.rotation_euler = (mathutils.Vector((-0.15, 0.0, 0.38)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 32

    out_img = OUT_DIR / "fauna_barrio.png"
    scene.render.filepath = str(out_img)
    bpy.ops.render.render(write_still=True)
    print(f"Fauna guardada en: {out_img}")


if __name__ == "__main__":
    main()

"""
Personajes terciarios CDMX con mas detalle + su vehiculo correspondiente (estilo mid-poly @babymisha.notes):
  Fila de atras:
    - Basura + Camion de la basura verde/blanco
    - Mercado Libre + Van amarilla de reparto
    - CFE (Luz) + Camioneta blanca con franja verde y escalera
  Fila de adelante:
    - Rappi + Moto de reparto con caja naranja
    - Coca / Refrescos + Camion refresquero rojo
    - Gas LP + Camioneta de redilas con cilindros
Renderiza: personajes/terciarios_con_vehiculos.png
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


def add_cyl(name, radius, depth, loc, mat, rot=(0, 0, 0), verts=14, parent=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=loc, rotation=rot)
    obj = bpy.context.object
    obj.name = name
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


def make_worker(name, loc, shirt_mat, pants_mat, hat_mat, skin_mat, vest_mat=None, prop=None, scale=0.82):
    r = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(r)
    r.location = loc
    r.scale = (scale, scale, scale)
    m_blk = make_mat(f"{name}_bk", (0.07, 0.07, 0.08, 1), 0.7)
    m_refl = make_mat(f"{name}_rf", (0.94, 0.96, 0.88, 1), 0.3, emission=0.4)

    for sx in (-0.14, 0.14):
        add_bbox(f"{name}_l_{sx}", (0.20, 0.22, 0.68), (sx, 0, 0.40), pants_mat, bevel_w=0.04, parent=r)
        add_bbox(f"{name}_s_{sx}", (0.21, 0.32, 0.14), (sx, -0.04, 0.07), m_blk, bevel_w=0.03, parent=r)
    add_bbox(f"{name}_t", (0.56, 0.34, 0.70), (0, 0, 1.06), shirt_mat, bevel_w=0.06, parent=r)
    if vest_mat:
        add_bbox(f"{name}_v", (0.58, 0.36, 0.48), (0, 0, 1.05), vest_mat, bevel_w=0.04, parent=r)
        add_bbox(f"{name}_rf1", (0.59, 0.37, 0.07), (0, 0, 0.96), m_refl, bevel_w=0.01, parent=r)
        add_bbox(f"{name}_rf2", (0.59, 0.37, 0.07), (0, 0, 1.18), m_refl, bevel_w=0.01, parent=r)
    for sx in (-0.36, 0.36):
        add_bbox(f"{name}_a_{sx}", (0.16, 0.16, 0.54), (sx, 0, 1.05), shirt_mat, bevel_w=0.04, parent=r)
        add_bbox(f"{name}_h_{sx}", (0.13, 0.13, 0.13), (sx, 0, 0.74), skin_mat, bevel_w=0.03, parent=r)
    add_ico(f"{name}_hd", 0.28, (0, 0, 1.70), skin_mat, subdiv=2, parent=r)
    add_bbox(f"{name}_ns", (0.08, 0.12, 0.10), (0, -0.28, 1.69), skin_mat, bevel_w=0.02, parent=r)
    for ex in (-0.10, 0.10):
        add_ico(f"{name}_e_{ex}", 0.036, (ex, -0.25, 1.74), m_blk, subdiv=1, parent=r)
    add_ico(f"{name}_hat", 0.29, (0, 0, 1.90), hat_mat, subdiv=2, parent=r)
    add_bbox(f"{name}_brm", (0.36, 0.22, 0.05), (0, -0.24, 1.84), hat_mat, bevel_w=0.015, parent=r)

    if prop == "box":
        add_bbox(f"{name}_bx", (0.44, 0.34, 0.30), (0, -0.34, 0.96), make_mat("ML_Bx", (0.68, 0.50, 0.28, 1)), bevel_w=0.02, parent=r)
    elif prop == "rappi_bag":
        add_bbox(f"{name}_bp", (0.58, 0.44, 0.62), (0, 0.36, 1.16), make_mat("RP_Bg", (0.95, 0.34, 0.12, 1)), bevel_w=0.04, parent=r)
    elif prop == "crate":
        add_bbox(f"{name}_cr", (0.44, 0.34, 0.28), (0.46, -0.05, 0.86), make_mat("CC_Cr", (0.82, 0.12, 0.14, 1)), bevel_w=0.02, parent=r)
    elif prop == "gas":
        add_cyl(f"{name}_gs", 0.19, 0.68, (0.44, -0.02, 0.44), make_mat("GS_Cl", (0.58, 0.60, 0.64, 1)), verts=12, parent=r)


def make_wheels(parent, xs, ys, rad, m_blk, m_rim):
    for wx in xs:
        for wy in ys:
            add_cyl(f"{parent.name}_w_{wx}_{wy}", rad, 0.22, (wx, wy, rad), m_blk, rot=(0, math.pi / 2, 0), verts=14, parent=parent)
            add_cyl(f"{parent.name}_r_{wx}_{wy}", rad * 0.52, 0.24, (wx, wy, rad), m_rim, rot=(0, math.pi / 2, 0), verts=10, parent=parent)


def make_pair_camion_basura(loc, skin):
    v = bpy.data.objects.new("V_Basura", None)
    bpy.context.collection.objects.link(v)
    v.location = loc
    mg = make_mat("VB_G", (0.14, 0.50, 0.24, 1), 0.55)
    mw = make_mat("VB_W", (0.92, 0.91, 0.88, 1), 0.50)
    mgl = make_mat("VB_Gl", (0.14, 0.18, 0.22, 1), 0.15)
    mb = make_mat("VB_B", (0.08, 0.08, 0.09, 1), 0.85)
    my = make_mat("VB_Y", (0.95, 0.72, 0.12, 1), 0.35, emission=0.8)
    add_bbox("vb_cab", (1.65, 1.25, 1.45), (0, -1.35, 1.10), mw, bevel_w=0.07, parent=v)
    add_bbox("vb_win", (1.46, 0.08, 0.58), (0, -1.98, 1.38), mgl, bevel_w=0.02, parent=v)
    add_bbox("vb_bcn", (0.28, 0.18, 0.14), (0, -1.35, 1.88), my, bevel_w=0.03, parent=v)
    add_bbox("vb_box", (1.76, 2.70, 1.72), (0, 0.65, 1.24), mg, bevel_w=0.08, parent=v)
    add_bbox("vb_str", (1.78, 2.72, 0.18), (0, 0.65, 1.15), my, bevel_w=0.02, parent=v)
    make_wheels(v, (-0.82, 0.82), (-1.28, 0.95), 0.38, mb, mw)
    make_worker("W_Basura", (loc[0] - 1.35, loc[1] - 1.35, 0),
                make_mat("WB_O", (0.90, 0.38, 0.10, 1)), make_mat("WB_P", (0.16, 0.20, 0.28, 1)),
                make_mat("WB_H", (0.90, 0.38, 0.10, 1)), skin, vest_mat=make_mat("WB_V", (0.66, 0.92, 0.18, 1)))


def make_pair_ml(loc, skin):
    v = bpy.data.objects.new("V_ML", None)
    bpy.context.collection.objects.link(v)
    v.location = loc
    my = make_mat("ML_Y", (0.96, 0.84, 0.14, 1), 0.45)
    mbl = make_mat("ML_B", (0.14, 0.24, 0.48, 1), 0.55)
    mgl = make_mat("ML_Gl", (0.14, 0.18, 0.22, 1), 0.15)
    mb = make_mat("ML_Bk", (0.08, 0.08, 0.09, 1), 0.85)
    ms = make_mat("ML_S", (0.76, 0.78, 0.82, 1), 0.3, metallic=0.8)
    add_bbox("ml_body", (1.65, 3.45, 1.62), (0, 0, 1.12), my, bevel_w=0.09, parent=v)
    add_bbox("ml_stripe", (1.68, 3.47, 0.20), (0, 0, 0.72), mbl, bevel_w=0.02, parent=v)
    add_bbox("ml_win", (1.44, 0.10, 0.56), (0, -1.73, 1.40), mgl, bevel_w=0.02, parent=v)
    make_wheels(v, (-0.80, 0.80), (-1.12, 1.05), 0.34, mb, ms)
    make_worker("W_ML", (loc[0] - 1.32, loc[1] - 1.25, 0), my, mbl, mbl, skin, prop="box")


def make_pair_cfe(loc, skin):
    v = bpy.data.objects.new("V_CFE", None)
    bpy.context.collection.objects.link(v)
    v.location = loc
    mw = make_mat("CF_W", (0.94, 0.94, 0.92, 1), 0.48)
    mg = make_mat("CF_G", (0.12, 0.56, 0.28, 1), 0.50)
    mgl = make_mat("CF_Gl", (0.14, 0.18, 0.22, 1), 0.15)
    mb = make_mat("CF_Bk", (0.08, 0.08, 0.09, 1), 0.85)
    my = make_mat("CF_Y", (0.95, 0.78, 0.12, 1), 0.50)
    add_bbox("cf_body", (1.62, 3.30, 0.72), (0, 0, 0.70), mw, bevel_w=0.06, parent=v)
    add_bbox("cf_str", (1.65, 3.32, 0.18), (0, 0, 0.70), mg, bevel_w=0.02, parent=v)
    add_bbox("cf_cab", (1.50, 1.35, 0.64), (0, -0.58, 1.36), mw, bevel_w=0.06, parent=v)
    add_bbox("cf_win", (1.36, 0.08, 0.46), (0, -1.26, 1.36), mgl, bevel_w=0.02, parent=v)
    # Escalera amarilla en el toldo
    add_bbox("cf_ladder", (0.48, 2.35, 0.08), (0, 0.15, 1.76), my, bevel_w=0.015, parent=v)
    make_wheels(v, (-0.78, 0.78), (-1.08, 1.02), 0.34, mb, mw)
    make_worker("W_CFE", (loc[0] - 1.32, loc[1] - 1.25, 0),
                make_mat("CF_S", (0.24, 0.40, 0.58, 1)), make_mat("CF_P", (0.48, 0.44, 0.36, 1)), my, skin)


def make_pair_rappi(loc, skin):
    v = bpy.data.objects.new("V_Rappi", None)
    bpy.context.collection.objects.link(v)
    v.location = loc
    mo = make_mat("RP_O", (0.95, 0.34, 0.12, 1), 0.42)
    mb = make_mat("RP_B", (0.09, 0.09, 0.10, 1), 0.75)
    ms = make_mat("RP_S", (0.76, 0.78, 0.82, 1), 0.3, metallic=0.8)
    for wy in (-0.65, 0.65):
        add_cyl(f"rp_w_{wy}", 0.26, 0.14, (0, wy, 0.26), mb, rot=(0, math.pi / 2, 0), verts=14, parent=v)
        add_cyl(f"rp_r_{wy}", 0.14, 0.16, (0, wy, 0.26), ms, rot=(0, math.pi / 2, 0), verts=10, parent=v)
    add_bbox("rp_body", (0.36, 1.25, 0.44), (0, 0.05, 0.56), mb, bevel_w=0.05, parent=v)
    add_bbox("rp_bar", (0.68, 0.08, 0.08), (0, -0.48, 0.98), mb, bevel_w=0.02, parent=v)
    add_bbox("rp_stem", (0.10, 0.10, 0.40), (0, -0.50, 0.78), mo, bevel_w=0.02, parent=v)
    # Caja cuadrada naranja de Rappi
    add_bbox("rp_box", (0.58, 0.56, 0.56), (0, 0.68, 1.02), mo, bevel_w=0.04, parent=v)
    make_worker("W_Rappi", (loc[0] - 0.95, loc[1] - 0.55, 0), mb, make_mat("RP_P", (0.18, 0.22, 0.28, 1)), mo, skin, prop="rappi_bag")


def make_pair_coca(loc, skin):
    v = bpy.data.objects.new("V_Coca", None)
    bpy.context.collection.objects.link(v)
    v.location = loc
    mr = make_mat("CC_R", (0.82, 0.12, 0.14, 1), 0.42)
    mw = make_mat("CC_W", (0.94, 0.93, 0.90, 1), 0.45)
    mgl = make_mat("CC_Gl", (0.14, 0.18, 0.22, 1), 0.15)
    mb = make_mat("CC_Bk", (0.08, 0.08, 0.09, 1), 0.85)
    add_bbox("cc_cab", (1.65, 1.25, 1.48), (0, -1.25, 1.10), mr, bevel_w=0.07, parent=v)
    add_bbox("cc_win", (1.46, 0.08, 0.56), (0, -1.88, 1.38), mgl, bevel_w=0.02, parent=v)
    add_bbox("cc_box", (1.76, 2.55, 1.65), (0, 0.68, 1.22), mr, bevel_w=0.06, parent=v)
    add_bbox("cc_wave", (1.78, 2.57, 0.24), (0, 0.68, 1.18), mw, bevel_w=0.02, parent=v)
    make_wheels(v, (-0.82, 0.82), (-1.18, 0.96), 0.36, mb, mw)
    make_worker("W_Coca", (loc[0] - 1.32, loc[1] - 1.25, 0), mr, make_mat("CC_P", (0.16, 0.20, 0.28, 1)), mr, skin, prop="crate")


def make_pair_gas(loc, skin):
    v = bpy.data.objects.new("V_Gas", None)
    bpy.context.collection.objects.link(v)
    v.location = loc
    mb_u = make_mat("GS_B", (0.14, 0.26, 0.48, 1), 0.55)
    m_cyl = make_mat("GS_C", (0.62, 0.64, 0.68, 1), 0.45, metallic=0.6)
    mr = make_mat("GS_R", (0.82, 0.16, 0.16, 1), 0.55)
    mgl = make_mat("GS_Gl", (0.14, 0.18, 0.22, 1), 0.15)
    mb = make_mat("GS_Bk", (0.08, 0.08, 0.09, 1), 0.85)
    add_bbox("gs_cab", (1.58, 1.20, 1.40), (0, -1.20, 1.06), mb_u, bevel_w=0.06, parent=v)
    add_bbox("gs_win", (1.40, 0.08, 0.52), (0, -1.80, 1.32), mgl, bevel_w=0.02, parent=v)
    add_bbox("gs_bed", (1.68, 2.25, 0.24), (0, 0.58, 0.68), mb_u, bevel_w=0.03, parent=v)
    for cx in (-0.42, 0.0, 0.42):
        for cy in (0.18, 0.82):
            add_cyl(f"gs_t_{cx}_{cy}", 0.19, 0.82, (cx, cy, 1.20), m_cyl, verts=12, parent=v)
            add_cyl(f"gs_c_{cx}_{cy}", 0.09, 0.14, (cx, cy, 1.66), mr, verts=10, parent=v)
    make_wheels(v, (-0.78, 0.78), (-1.12, 0.90), 0.34, mb, m_cyl)
    make_worker("W_Gas", (loc[0] - 1.28, loc[1] - 1.20, 0), mb_u, make_mat("GS_P", (0.16, 0.20, 0.28, 1)), mb_u, skin, prop="gas")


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

    bpy.ops.mesh.primitive_plane_add(size=42, location=(0, 0, 0))
    bpy.context.object.data.materials.append(make_mat("Floor", (0.58, 0.56, 0.53, 1.0), 0.90))
    bpy.ops.object.light_add(type="SUN", location=(8, -10, 12))
    bpy.context.object.data.energy = 2.6

    skin = make_mat("Skin", (0.58, 0.40, 0.28, 1), 0.82)

    # Fila de atras (3 vehiculos grandes)
    make_pair_camion_basura((-4.8, 3.0, 0), skin)
    make_pair_ml((0.2, 3.0, 0), skin)
    make_pair_cfe((5.2, 3.0, 0), skin)

    # Fila de adelante (3 vehiculos)
    make_pair_rappi((-4.6, -2.0, 0), skin)
    make_pair_coca((0.2, -2.0, 0), skin)
    make_pair_gas((5.2, -2.0, 0), skin)

    bpy.ops.object.camera_add(location=(0.2, -13.8, 4.8))
    cam = bpy.context.object
    bpy.context.scene.camera = cam
    cam.rotation_euler = (mathutils.Vector((0.1, 0.6, 0.95)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 28

    out_img = OUT_DIR / "terciarios_con_vehiculos.png"
    scene.render.filepath = str(out_img)
    bpy.ops.render.render(write_still=True)
    print(f"Terciarios con vehiculos guardados en: {out_img}")


if __name__ == "__main__":
    main()

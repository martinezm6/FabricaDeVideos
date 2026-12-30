"""
Grupo de personajes callejeros (borrachitos / homeless de la esquina) para el fondo de la serie "El Brian":
  - Don Beto (el borrachito de la esquina, con botella en bolsa de papel)
  - El Flaco (el de la banqueta, hoodie gris con gorro y barba descuidada)
  - El Chuy (el dormilon del carton, camisa a cuadros roja y gorra gastada)
  - El Guicho (el platicador del parque, chaleco oscuro sobre playera mostaza)
Estilo mid-poly @babymisha.notes, mates y desaturados.
Renderiza: personajes/lineup_homeless_barrio.png
"""

import sys
from pathlib import Path
import bpy
import mathutils

OUT_DIR = Path(__file__).parent
if str(OUT_DIR) not in sys.path:
    sys.path.insert(0, str(OUT_DIR))
import cabeza_accesorios as cab


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_mat(name, color, roughness=0.86):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Roughness"].default_value = roughness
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


def add_ico(name, radius, loc, mat, subdiv=2, parent=None):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=subdiv, radius=radius, location=loc)
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    if parent:
        obj.parent = parent
    return obj


def make_homeless(name, loc, skin_mat, hair_mat, shirt_mat, pants_mat, shoe_mat,
                  beard_mat=None, hat_mat=None, cap_col=None, jacket_mat=None, bottle=False,
                  cardboard=False, torso_w=0.58, torso_d=0.34, height=1.0, receding=False):
    """Personaje homeless/adicto de barrio CDMX con alto detalle y extremidades articulables (codos, rodillas, pupilas, boca)."""
    r = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(r)
    r.location = loc
    r.scale = (height, height, height)

    m_eye = make_mat(f"{name}_eye", (0.04, 0.04, 0.05, 1), 0.22)
    m_white = make_mat(f"{name}_ew", (0.94, 0.90, 0.85, 1), 0.45)
    m_mouth = make_mat(f"{name}_mo", (0.14, 0.06, 0.06, 1), 0.72)
    m_bag = make_mat(f"{name}_bag", (0.56, 0.42, 0.26, 1), 0.94)
    m_glass = make_mat(f"{name}_gls", (0.18, 0.44, 0.20, 1), 0.22)
    m_card = make_mat(f"{name}_crd", (0.50, 0.37, 0.22, 1), 0.95)
    m_dirt = make_mat(f"{name}_dirt", (0.20, 0.15, 0.10, 1), 0.96)
    m_patch = make_mat(f"{name}_ptch", (0.28, 0.24, 0.18, 1), 0.94)
    m_rope = make_mat(f"{name}_rp", (0.64, 0.56, 0.40, 1), 0.92)
    m_sole = make_mat(f"{name}_sl", (0.76, 0.72, 0.66, 1), 0.86)
    m_bag_eye = make_mat(f"{name}_ebg", (0.30, 0.20, 0.16, 1), 0.88)

    # Cadera + cinturon de mecate/lazo
    add_bbox(f"{name}_hip", (torso_w * 0.96, torso_d * 0.98, 0.20), (0, 0, 0.74), pants_mat, bevel_w=0.05, parent=r)
    add_bbox(f"{name}_belt", (torso_w * 1.00, torso_d * 1.04, 0.055), (0, 0, 0.82), m_rope, bevel_w=0.015, parent=r)

    # Piernas divididas en MUSLO + RODILLA/PANTORRILLA + TENIS (para doblar rodillas reales!)
    for side, sx in (("L", -0.15), ("R", 0.15)):
        add_bbox(f"{name}_pant_{side}", (0.21, 0.23, 0.36), (sx, 0, 0.58), pants_mat, bevel_w=0.04, parent=r)
        add_bbox(f"{name}_calf_{side}", (0.19, 0.21, 0.34), (sx, 0, 0.27), pants_mat, bevel_w=0.038, parent=r)
        add_bbox(f"{name}_knee_d_{side}", (0.13, 0.04, 0.12), (sx, -0.105, 0.39), m_dirt, bevel_w=0.015, parent=r)
        add_bbox(f"{name}_sole_{side}", (0.23, 0.36, 0.05), (sx, -0.05, 0.025), m_sole, bevel_w=0.015, parent=r)
        add_bbox(f"{name}_shoe_{side}", (0.22, 0.34, 0.11), (sx, -0.05, 0.095), shoe_mat, bevel_w=0.03, parent=r)

    # Torso con detalles de barrio: camisa gastada, cuello roto, bolsillo, manchas, parche y chamarra abierta
    add_bbox(f"{name}_torso", (torso_w, torso_d, 0.66), (0, 0.01, 1.12), shirt_mat, bevel_w=0.06, parent=r)
    add_bbox(f"{name}_collar", (0.26, 0.22, 0.06), (0, -0.03, 1.44), m_dirt, bevel_w=0.02, parent=r)
    add_bbox(f"{name}_pocket", (0.14, 0.04, 0.14), (0.15, -torso_d * 0.50, 1.24), m_patch, bevel_w=0.012, parent=r)
    add_bbox(f"{name}_stain1", (0.20, 0.035, 0.15), (0.08, -torso_d * 0.50, 1.00), m_dirt, rot=(0, 0, 0.2), bevel_w=0.012, parent=r)
    add_bbox(f"{name}_stain2", (0.15, 0.035, 0.12), (-0.14, -torso_d * 0.50, 1.20), m_patch, rot=(0, 0, -0.15), bevel_w=0.012, parent=r)
    if jacket_mat:
        add_bbox(f"{name}_jkL", (0.16, torso_d + 0.05, 0.66), (-torso_w * 0.38, 0.01, 1.11), jacket_mat, bevel_w=0.04, parent=r)
        add_bbox(f"{name}_jkR", (0.16, torso_d + 0.05, 0.66), (torso_w * 0.38, 0.01, 1.11), jacket_mat, bevel_w=0.04, parent=r)

    # Brazos divididos en BRAZO SUPERIOR + ANTEBRAZO + MANO (para doblar codos reales!)
    arm_mat = jacket_mat if jacket_mat else shirt_mat
    for side, sx in (("L", -torso_w * 0.62), ("R", torso_w * 0.62)):
        add_bbox(f"{name}_uarm_{side}", (0.17, 0.17, 0.30), (sx, 0.0, 1.24), arm_mat, bevel_w=0.04, parent=r)
        add_bbox(f"{name}_farm_{side}", (0.15, 0.15, 0.28), (sx, 0.0, 0.96), arm_mat, bevel_w=0.038, parent=r)
        add_bbox(f"{name}_hand_{side}", (0.14, 0.14, 0.14), (sx, -0.02, 0.77), skin_mat, bevel_w=0.035, parent=r)

    # Props atados a las manos para que se muevan con el codo!
    if bottle:
        rx = torso_w * 0.62
        add_bbox(f"{name}_bag", (0.12, 0.12, 0.26), (rx, -0.13, 0.84), m_bag, bevel_w=0.02, parent=r)
        add_bbox(f"{name}_btl", (0.055, 0.055, 0.11), (rx, -0.13, 1.00), m_glass, bevel_w=0.01, parent=r)
    if cardboard:
        lx = -torso_w * 0.62
        add_bbox(f"{name}_card", (0.14, 0.64, 0.14), (lx - 0.10, -0.02, 0.96), m_card, rot=(0.12, 0, 0), bevel_w=0.03, parent=r)

    # Cuello, cabeza detallada, orejas 3D, nariz grande, ojeras, ojos con pupilas y BOCA ANIMABLE
    add_bbox(f"{name}_neck", (0.20, 0.20, 0.16), (0, -0.01, 1.48), skin_mat, bevel_w=0.03, parent=r)
    add_ico(f"{name}_head", 0.31, (0, -0.03, 1.75), skin_mat, subdiv=2, parent=r)
    add_ico(f"{name}_earL", 0.075, (-0.31, -0.02, 1.74), skin_mat, subdiv=1, parent=r)
    add_ico(f"{name}_earR", 0.075, (0.31, -0.02, 1.74), skin_mat, subdiv=1, parent=r)
    add_bbox(f"{name}_nose", (0.10, 0.15, 0.12), (0, -0.34, 1.74), skin_mat, bevel_w=0.03, parent=r)
    add_bbox(f"{name}_smudgeL", (0.10, 0.035, 0.065), (-0.17, -0.26, 1.69), m_dirt, rot=(0, 0.25, 0), bevel_w=0.015, parent=r)
    add_bbox(f"{name}_smudgeR", (0.095, 0.035, 0.06), (0.17, -0.25, 1.72), m_dirt, rot=(0, -0.2, 0), bevel_w=0.015, parent=r)

    # Ojos con nombres estandar (eWL/ePL/eWR/ePR + brL/brR) para rig_vivo.py (parpadeo + pupilas moviles!)
    for side, ex in (("L", -0.11), ("R", 0.11)):
        add_ico(f"{name}_eW{side}", 0.068, (ex, -0.28, 1.80), m_white, subdiv=1, parent=r)
        add_ico(f"{name}_eP{side}", 0.036, (ex, -0.340, 1.798), m_eye, subdiv=1, parent=r)
        add_bbox(f"{name}_ebg{side}", (0.11, 0.04, 0.025), (ex, -0.31, 1.745), m_bag_eye, bevel_w=0.008, parent=r)
        add_bbox(f"{name}_br{side}", (0.14, 0.045, 0.042), (ex, -0.31, 1.885), hair_mat, rot=(0, 0.16 if ex < 0 else -0.16, 0), bevel_w=0.01, parent=r)

    # Boca animable estandar ({name}_m) para Rhubarb Lip Sync 2D!
    add_bbox(f"{name}_m", (0.15, 0.05, 0.04), (0, -0.315, 1.61), m_mouth, bevel_w=0.012, parent=r)

    # Cabello completo 360° desarreglado + barba/bigote sin tapar la boca
    has_hw = bool(hat_mat is not None or cap_col is not None)
    cab.build_hair_system(
        r, name, hair_mat,
        head_center=(0.0, -0.03, 1.75), head_r=0.31,
        messy=True, receding=receding, has_headwear=has_hw,
    )
    if beard_mat:
        add_bbox(f"{name}_must", (0.28, 0.08, 0.065), (0, -0.325, 1.665), beard_mat, bevel_w=0.02, parent=r)
        add_bbox(f"{name}_beard", (0.34, 0.20, 0.12), (0, -0.22, 1.53), beard_mat, bevel_w=0.04, parent=r)

    # Gorro tejido completo (El Flaco) o gorra gastada completa con visera (El Chuy)
    if cap_col is not None:
        cab.build_baseball_cap(
            r, name, cap_col,
            head_center=(0.0, -0.03, 1.75), head_r=0.31,
            cap_rot_z=-0.22, tilt_x=-0.05, tilt_y=0.04, worn=True,
        )
    elif hat_mat is not None:
        cab.build_beanie(r, name, hat_mat, head_center=(0.0, -0.03, 1.75), head_r=0.31)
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

    s_moreno = make_mat("S_M", (0.52, 0.34, 0.22, 1))
    s_trig = make_mat("S_T", (0.66, 0.46, 0.32, 1))
    s_osc = make_mat("S_O", (0.42, 0.27, 0.18, 1))

    h_gris = make_mat("H_G", (0.36, 0.34, 0.32, 1))
    h_neg = make_mat("H_N", (0.10, 0.09, 0.09, 1))
    h_cafe = make_mat("H_C", (0.24, 0.16, 0.10, 1))

    make_homeless(
        "DonBeto", (-2.1, 0, 0), s_moreno, h_gris,
        make_mat("B_S", (0.28, 0.36, 0.26, 1)),
        make_mat("B_P", (0.48, 0.44, 0.36, 1)),
        make_mat("B_Sh", (0.22, 0.18, 0.15, 1)),
        beard_mat=h_gris, bottle=True, torso_w=0.62, torso_d=0.38, height=1.0, receding=True
    )
    make_homeless(
        "ElFlaco", (-0.7, 0, 0), s_trig, h_neg,
        make_mat("F_S", (0.34, 0.35, 0.37, 1)),
        make_mat("F_P", (0.18, 0.22, 0.28, 1)),
        make_mat("F_Sh", (0.25, 0.24, 0.23, 1)),
        beard_mat=h_neg, hat_mat=make_mat("F_H", (0.22, 0.24, 0.22, 1)),
        torso_w=0.52, torso_d=0.30, height=0.97
    )
    make_homeless(
        "ElChuy", (0.7, 0, 0), s_osc, h_cafe,
        make_mat("C_S", (0.56, 0.22, 0.20, 1)),
        make_mat("C_P", (0.28, 0.26, 0.24, 1)),
        make_mat("C_Sh", (0.18, 0.15, 0.12, 1)),
        beard_mat=h_cafe, cap_col=(0.24, 0.30, 0.38, 1.0),
        jacket_mat=make_mat("C_J", (0.30, 0.24, 0.18, 1)),
        cardboard=True, torso_w=0.64, torso_d=0.40, height=0.96
    )
    make_homeless(
        "ElGuicho", (2.1, 0, 0), s_moreno, h_neg,
        make_mat("G_S", (0.72, 0.58, 0.24, 1)),
        make_mat("G_P", (0.22, 0.20, 0.20, 1)),
        make_mat("G_Sh", (0.52, 0.24, 0.20, 1)),
        beard_mat=h_neg, jacket_mat=make_mat("G_J", (0.18, 0.20, 0.22, 1)),
        bottle=True, torso_w=0.56, torso_d=0.34, height=1.02
    )

    bpy.ops.object.camera_add(location=(0.0, -7.6, 1.85))
    cam = bpy.context.object
    bpy.context.scene.camera = cam
    cam.rotation_euler = (mathutils.Vector((0.0, 0.0, 1.05)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 30

    out_img = OUT_DIR / "lineup_homeless_barrio.png"
    scene.render.filepath = str(out_img)
    bpy.ops.render.render(write_still=True)
    print(f"Lineup homeless guardado en: {out_img}")


if __name__ == "__main__":
    main()

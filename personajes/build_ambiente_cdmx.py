"""
Assets ambientales vivos para las calles y cables de la Colonia CDMX:
  - Pájaros en los cables (palomas grises y zanates negros) + ave volando con alas
  - Papel picado / banderines de fiesta cruzando la calle
  - Tendedero de ropa de azotea con colores aleatorios
  - Bolsas negras de basura amarradas
  - Maceta en llanta pintada (clásica CDMX)
  - Cono vial naranja de tránsito / bache
  - Diablito de carga con cajas
  - Puesto clásico de periódicos
  - Bicicleta urbana estacionada
  - Banca de parque / kiosco
"""

import math
import random
from pathlib import Path
import bpy
import bmesh
import mathutils

OUT_DIR = Path(__file__).parent


def _mat(name, color, roughness=0.78, metallic=0.0):
    ex = bpy.data.materials.get(name)
    if ex:
        return ex
    m = bpy.data.materials.new(name=name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    return m


def _box(name, size, loc, mat, rot=(0, 0, 0), bevel_w=0.02, parent=None):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if bevel_w > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(bevel_w, min(size) * 0.35), segments=2, affect="EDGES")
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = rot
    ob.data.materials.append(mat)
    if parent:
        ob.parent = parent
    return ob


def _ico(name, r, loc, mat, subdiv=1, parent=None, scale=(1, 1, 1)):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=r)
    bmesh.ops.scale(bm, vec=scale, verts=bm.verts)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(ob)
    ob.location = loc
    ob.data.materials.append(mat)
    if parent:
        ob.parent = parent
    return ob


def _cyl(name, r1, r2, depth, loc, mat, rot=(0, 0, 0), segs=10, parent=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=depth)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = rot
    ob.data.materials.append(mat)
    if parent:
        ob.parent = parent
    return ob


# -------------------- PÁJAROS EN CABLES Y VOLANDO --------------------
def make_pajaro(name="Pajaro", loc=(0, 0, 0), tipo="paloma", rot_z=0.0, volando=False):
    """Paloma gris de CDMX o zanate negro posado en un cable (o con alas abiertas)."""
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    root.location = loc
    root.rotation_euler = (0.0, 0.0, rot_z)

    if tipo == "zanate":
        m_body = _mat("AMB_Zanate", (0.08, 0.09, 0.12, 1.0), 0.45, 0.25)
        m_wing = _mat("AMB_ZanateW", (0.12, 0.14, 0.20, 1.0), 0.42, 0.25)
        m_beak = _mat("AMB_BeakD", (0.18, 0.16, 0.14, 1.0), 0.6)
    elif tipo == "gorrión":
        m_body = _mat("AMB_Gorrion", (0.52, 0.36, 0.22, 1.0), 0.85)
        m_wing = _mat("AMB_GorrionW", (0.36, 0.24, 0.14, 1.0), 0.85)
        m_beak = _mat("AMB_BeakY", (0.90, 0.68, 0.18, 1.0), 0.6)
    else:
        m_body = _mat("AMB_Paloma", (0.64, 0.66, 0.70, 1.0), 0.80)
        m_wing = _mat("AMB_PalomaW", (0.42, 0.44, 0.48, 1.0), 0.80)
        m_beak = _mat("AMB_BeakO", (0.88, 0.46, 0.18, 1.0), 0.6)
    m_leg = _mat("AMB_BirdLeg", (0.76, 0.42, 0.32, 1.0), 0.75)

    # Patitas sujetando el cable (en z=0 del root)
    _box(f"{name}_lL", (0.018, 0.018, 0.09), (-0.032, 0, 0.045), m_leg, bevel_w=0.004, parent=root)
    _box(f"{name}_lR", (0.018, 0.018, 0.09), (0.032, 0, 0.045), m_leg, bevel_w=0.004, parent=root)
    # Cuerpo, cabeza, pico y cola
    _ico(f"{name}_body", 0.095, (0, 0.02, 0.14), m_body, subdiv=1, parent=root, scale=(0.82, 1.32, 0.92))
    _ico(f"{name}_head", 0.062, (0, -0.08, 0.24), m_body, subdiv=1, parent=root)
    _cyl(f"{name}_beak", 0.020, 0.002, 0.075, (0, -0.155, 0.235), m_beak, rot=(math.pi * 0.5, 0, 0), segs=6, parent=root)
    _box(f"{name}_tail", (0.085, 0.18, 0.022), (0, 0.19, 0.12), m_wing, rot=(-0.22, 0, 0), bevel_w=0.005, parent=root)

    if volando:
        _box(f"{name}_wL", (0.28, 0.13, 0.022), (-0.18, 0.0, 0.20), m_wing, rot=(0, -0.32, 0.15), bevel_w=0.006, parent=root)
        _box(f"{name}_wR", (0.28, 0.13, 0.022), (0.18, 0.0, 0.20), m_wing, rot=(0, 0.32, -0.15), bevel_w=0.006, parent=root)
    else:
        _box(f"{name}_wL", (0.032, 0.18, 0.09), (-0.078, 0.03, 0.14), m_wing, bevel_w=0.008, parent=root)
        _box(f"{name}_wR", (0.032, 0.18, 0.09), (0.078, 0.03, 0.14), m_wing, bevel_w=0.008, parent=root)
    return root


def poblar_pajaros_cables(y=2.3, z=4.85, x_min=-18.0, x_max=18.0, count=12, seed=42):
    """Reparte palomas, zanates y gorriones posados sobre un cable horizontal."""
    rng = random.Random(seed)
    birds = []
    for i in range(count):
        bx = rng.uniform(x_min, x_max)
        tipo = rng.choice(["paloma", "paloma", "zanate", "gorrión"])
        rz = rng.choice([0.0, math.pi]) + rng.uniform(-0.25, 0.25)
        birds.append(make_pajaro(f"Bird_{i}", (bx, y, z), tipo=tipo, rot_z=rz, volando=False))
    return birds


# -------------------- PROPS DE AMBIENTE CDMX --------------------
def make_papel_picado(name="PapelPicado", loc=(0, 0, 4.2), span=6.0, rot_z=0.0, seed=7):
    """Tira de banderines / papel picado de fiesta mexicana."""
    rng = random.Random(seed)
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    root.location = loc
    root.rotation_euler = (0.0, 0.0, rot_z)
    m_rope = _mat("AMB_Rope", (0.18, 0.16, 0.14, 1.0), 0.9)
    pal = [
        _mat("PP_Rosa", (0.94, 0.18, 0.54, 1.0), 0.72),
        _mat("PP_Amar", (0.96, 0.80, 0.10, 1.0), 0.72),
        _mat("PP_Verde", (0.12, 0.72, 0.30, 1.0), 0.72),
        _mat("PP_Nar", (0.96, 0.42, 0.08, 1.0), 0.72),
        _mat("PP_Azul", (0.16, 0.52, 0.92, 1.0), 0.72),
    ]
    _box(f"{name}_rope", (span, 0.025, 0.025), (0, 0, 0), m_rope, bevel_w=0.0, parent=root)
    n = max(4, int(span / 0.55))
    for i in range(n):
        u = (i + 0.5) / n
        x = (u - 0.5) * span
        sag = -math.sin(u * math.pi) * 0.24
        _box(f"{name}_f{i}", (0.38, 0.015, 0.34), (x, 0, sag - 0.18), rng.choice(pal),
             rot=(0.06 * rng.uniform(-1, 1), 0, 0), bevel_w=0.0, parent=root)
    return root


def make_tendedero(name="Tendedero", loc=(0, 0, 0), span=3.2, seed=11):
    """Tendedero de azotea con ropa colgada de colores."""
    rng = random.Random(seed)
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    root.location = loc
    m_post = _mat("AMB_PostM", (0.34, 0.36, 0.38, 1.0), 0.65, 0.55)
    pal = [
        _mat("TD_W", (0.94, 0.94, 0.92, 1.0), 0.88),
        _mat("TD_B", (0.20, 0.42, 0.76, 1.0), 0.88),
        _mat("TD_R", (0.82, 0.20, 0.24, 1.0), 0.88),
        _mat("TD_Y", (0.92, 0.78, 0.20, 1.0), 0.88),
        _mat("TD_G", (0.24, 0.66, 0.42, 1.0), 0.88),
    ]
    _cyl(f"{name}_pL", 0.04, 0.04, 1.9, (-span * 0.5, 0, 0.95), m_post, parent=root)
    _cyl(f"{name}_pR", 0.04, 0.04, 1.9, (span * 0.5, 0, 0.95), m_post, parent=root)
    _box(f"{name}_line", (span, 0.02, 0.02), (0, 0, 1.78), m_post, bevel_w=0.0, parent=root)
    for i in range(4):
        x = -span * 0.34 + i * (span * 0.23)
        h = rng.uniform(0.55, 0.82)
        _box(f"{name}_cl{i}", (0.48, 0.04, h), (x, 0, 1.76 - h * 0.5), rng.choice(pal), bevel_w=0.01, parent=root)
    return root


def make_bolsas_basura(name="BolsasBasura", loc=(0, 0, 0)):
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    root.location = loc
    m_bag = _mat("AMB_TrashBag", (0.07, 0.07, 0.08, 1.0), 0.38)
    _ico(f"{name}_b1", 0.28, (0, 0, 0.22), m_bag, subdiv=1, parent=root, scale=(1.05, 0.95, 0.85))
    _ico(f"{name}_b2", 0.24, (0.34, 0.08, 0.19), m_bag, subdiv=1, parent=root, scale=(1.0, 1.0, 0.82))
    _ico(f"{name}_b3", 0.20, (0.14, -0.24, 0.16), m_bag, subdiv=1, parent=root, scale=(1.1, 0.9, 0.78))
    return root


def make_maceta_llanta(name="MacetaLlanta", loc=(0, 0, 0), seed=3):
    rng = random.Random(seed)
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    root.location = loc
    col = rng.choice([(0.92, 0.78, 0.12, 1.0), (0.90, 0.36, 0.58, 1.0), (0.18, 0.68, 0.82, 1.0), (0.94, 0.94, 0.92, 1.0)])
    m_tire = _mat(f"AMB_MacT_{seed}", col, 0.78)
    m_soil = _mat("AMB_Soil", (0.28, 0.19, 0.12, 1.0), 0.95)
    m_leaf = _mat("AMB_Leaf", (0.18, 0.56, 0.22, 1.0), 0.78)
    _cyl(f"{name}_t", 0.36, 0.36, 0.28, (0, 0, 0.14), m_tire, segs=12, parent=root)
    _cyl(f"{name}_s", 0.26, 0.26, 0.29, (0, 0, 0.15), m_soil, segs=10, parent=root)
    _ico(f"{name}_p", 0.24, (0, 0, 0.42), m_leaf, subdiv=1, parent=root, scale=(1.1, 1.1, 0.9))
    return root


def make_cono_vial(name="ConoVial", loc=(0, 0, 0)):
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    root.location = loc
    m_o = _mat("AMB_ConoO", (0.96, 0.36, 0.04, 1.0), 0.55)
    m_w = _mat("AMB_ConoW", (0.94, 0.94, 0.92, 1.0), 0.45)
    _box(f"{name}_base", (0.38, 0.38, 0.06), (0, 0, 0.03), m_o, bevel_w=0.01, parent=root)
    _cyl(f"{name}_c", 0.14, 0.04, 0.62, (0, 0, 0.34), m_o, segs=10, parent=root)
    _cyl(f"{name}_st", 0.098, 0.072, 0.16, (0, 0, 0.40), m_w, segs=10, parent=root)
    return root


def make_diablito(name="Diablito", loc=(0, 0, 0)):
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    root.location = loc
    m_r = _mat("AMB_DiabR", (0.80, 0.14, 0.14, 1.0), 0.50, 0.45)
    m_k = _mat("AMB_DiabK", (0.10, 0.10, 0.12, 1.0), 0.85)
    m_c = _mat("AMB_DiabC", (0.76, 0.58, 0.38, 1.0), 0.88)
    _box(f"{name}_base", (0.42, 0.34, 0.04), (0, -0.08, 0.10), m_r, bevel_w=0.008, parent=root)
    _box(f"{name}_fL", (0.04, 0.04, 1.12), (-0.18, 0.12, 0.64), m_r, bevel_w=0.008, parent=root)
    _box(f"{name}_fR", (0.04, 0.04, 1.12), (0.18, 0.12, 0.64), m_r, bevel_w=0.008, parent=root)
    _box(f"{name}_bar", (0.40, 0.04, 0.04), (0, 0.12, 1.18), m_r, bevel_w=0.008, parent=root)
    _cyl(f"{name}_wL", 0.11, 0.11, 0.06, (-0.24, 0.16, 0.11), m_k, rot=(0, math.pi * 0.5, 0), segs=10, parent=root)
    _cyl(f"{name}_wR", 0.11, 0.11, 0.06, (0.24, 0.16, 0.11), m_k, rot=(0, math.pi * 0.5, 0), segs=10, parent=root)
    _box(f"{name}_box", (0.38, 0.34, 0.42), (0, -0.06, 0.34), m_c, bevel_w=0.015, parent=root)
    return root


def make_bicicleta(name="Bicicleta", loc=(0, 0, 0), rot_z=0.0, color=(0.14, 0.56, 0.78, 1.0)):
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    root.location = loc
    root.rotation_euler = (0.0, 0.0, rot_z)
    m_f = _mat(f"AMB_Bike_{int(color[0]*255)}", color, 0.38, 0.45)
    m_k = _mat("AMB_BikeK", (0.08, 0.08, 0.09, 1.0), 0.85)
    _cyl(f"{name}_wF", 0.34, 0.34, 0.06, (0, -0.54, 0.34), m_k, rot=(0, math.pi * 0.5, 0), segs=14, parent=root)
    _cyl(f"{name}_wB", 0.34, 0.34, 0.06, (0, 0.54, 0.34), m_k, rot=(0, math.pi * 0.5, 0), segs=14, parent=root)
    _box(f"{name}_top", (0.05, 0.68, 0.05), (0, -0.02, 0.76), m_f, bevel_w=0.01, parent=root)
    _box(f"{name}_dn", (0.05, 0.72, 0.05), (0, -0.18, 0.54), m_f, rot=(-0.62, 0, 0), bevel_w=0.01, parent=root)
    _box(f"{name}_st", (0.20, 0.24, 0.07), (0, 0.24, 0.86), m_k, bevel_w=0.02, parent=root)
    _box(f"{name}_bar", (0.56, 0.05, 0.05), (0, -0.38, 0.94), m_k, bevel_w=0.01, parent=root)
    return root


def make_banca_parque(name="BancaParque", loc=(0, 0, 0), rot_z=0.0):
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    root.location = loc
    root.rotation_euler = (0.0, 0.0, rot_z)
    m_wood = _mat("AMB_Wood", (0.56, 0.36, 0.18, 1.0), 0.82)
    m_iron = _mat("AMB_Iron", (0.14, 0.22, 0.16, 1.0), 0.55, 0.65)
    _box(f"{name}_seat", (1.65, 0.46, 0.08), (0, 0, 0.46), m_wood, bevel_w=0.015, parent=root)
    _box(f"{name}_back", (1.65, 0.08, 0.42), (0, 0.22, 0.76), m_wood, rot=(-0.12, 0, 0), bevel_w=0.015, parent=root)
    _box(f"{name}_lL", (0.08, 0.44, 0.46), (-0.68, 0, 0.23), m_iron, bevel_w=0.01, parent=root)
    _box(f"{name}_lR", (0.08, 0.44, 0.46), (0.68, 0, 0.23), m_iron, bevel_w=0.01, parent=root)
    return root


def make_puesto_periodicos(name="PuestoPeriodicos", loc=(0, 0, 0), rot_z=0.0):
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    root.location = loc
    root.rotation_euler = (0.0, 0.0, rot_z)
    m_g = _mat("AMB_PuestoG", (0.12, 0.42, 0.26, 1.0), 0.52, 0.35)
    m_r = _mat("AMB_PuestoR", (0.86, 0.78, 0.62, 1.0), 0.80)
    m_y = _mat("AMB_PuestoY", (0.94, 0.78, 0.16, 1.0), 0.72)
    _box(f"{name}_base", (1.85, 1.15, 0.92), (0, 0, 0.46), m_g, bevel_w=0.02, parent=root)
    _box(f"{name}_top", (1.75, 1.05, 0.95), (0, 0.05, 1.38), m_g, bevel_w=0.02, parent=root)
    _box(f"{name}_roof", (2.15, 1.55, 0.14), (0, -0.10, 1.92), m_g, bevel_w=0.02, parent=root)
    for i in range(4):
        _box(f"{name}_mag{i}", (0.30, 0.05, 0.38), (-0.56 + i * 0.38, -0.58, 0.62), m_r if i % 2 == 0 else m_y, bevel_w=0.005, parent=root)
    return root


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    eng = bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items
    scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in eng else "BLENDER_EEVEE"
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
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.72, 0.80, 0.90, 1.0)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.85

    bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0))
    bpy.context.object.data.materials.append(_mat("EnvFloor", (0.60, 0.58, 0.55, 1.0), 0.92))
    bpy.ops.object.light_add(type="SUN", location=(6, -8, 10))
    bpy.context.object.data.energy = 2.6
    bpy.context.object.rotation_euler = (0.92, 0.14, -0.45)

    # Cable horizontal con pájaros posados + 2 volando
    m_cab = _mat("AMB_Cab", (0.06, 0.06, 0.07, 1.0), 0.6)
    _box("cable_demo", (11.0, 0.035, 0.035), (0, 0.6, 2.55), m_cab, bevel_w=0.0)
    poblar_pajaros_cables(y=0.6, z=2.55, x_min=-3.8, x_max=3.8, count=9, seed=19)
    make_pajaro("BirdFly_1", (-2.1, -0.6, 3.25), tipo="paloma", rot_z=0.6, volando=True)
    make_pajaro("BirdFly_2", (1.9, -0.4, 3.40), tipo="zanate", rot_z=-0.5, volando=True)

    make_papel_picado("PapelDemo", loc=(0, 1.6, 3.1), span=6.8)
    make_tendedero("TendederoDemo", loc=(-3.2, 2.2, 0.0))
    make_puesto_periodicos("PuestoDemo", loc=(2.6, 1.8, 0.0))
    make_banca_parque("BancaDemo", loc=(-1.2, 0.2, 0.0))
    make_bicicleta("BiciDemo", loc=(0.8, 0.3, 0.0), rot_z=0.45)
    make_diablito("DiablitoDemo", loc=(2.1, -0.4, 0.0))
    make_bolsas_basura("BasuraDemo", loc=(-2.8, -0.2, 0.0))
    make_maceta_llanta("MacetaDemo", loc=(-0.3, -0.8, 0.0), seed=5)
    make_cono_vial("ConoDemo", loc=(0.7, -0.9, 0.0))

    bpy.ops.object.camera_add(location=(0.0, -7.8, 2.2))
    cam = bpy.context.object
    scene.camera = cam
    cam.rotation_euler = (mathutils.Vector((0.0, 0.6, 1.35)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 30

    out_img = OUT_DIR / "catalogo_ambiente_cdmx.png"
    scene.render.filepath = str(out_img)
    bpy.ops.render.render(write_still=True)
    print(f"OK! Catálogo de ambiente guardado en: {out_img}")

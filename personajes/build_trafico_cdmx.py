"""
Catálogo de 20 vehículos de tráfico para CDMX (15 autos/camionetas + 5 motos)
con colores aleatorios reales de México.
Todos orientados mirando a -Y con yaw=0 (igual que el resto del estudio).
Incluye ruedas con sufijo _whl_ para poder girarlas al animar tráfico.
"""

import math
import random
from pathlib import Path
import bpy
import bmesh
import mathutils

OUT_DIR = Path(__file__).parent

# Paletas auténticas de calles de la CDMX
PALETA_AUTOS_MX = [
    ("Blanco",       (0.92, 0.92, 0.90, 1.0)),
    ("Plata",        (0.72, 0.74, 0.76, 1.0)),
    ("GrisOxford",   (0.24, 0.26, 0.29, 1.0)),
    ("Negro",        (0.06, 0.06, 0.07, 1.0)),
    ("RojoVino",     (0.56, 0.09, 0.11, 1.0)),
    ("RojoFerrari",  (0.78, 0.12, 0.10, 1.0)),
    ("AzulRey",      (0.11, 0.27, 0.62, 1.0)),
    ("AzulCielo",    (0.32, 0.60, 0.80, 1.0)),
    ("VerdeBotella", (0.09, 0.30, 0.20, 1.0)),
    ("AmarilloTaxi", (0.94, 0.76, 0.12, 1.0)),
    ("Arena",        (0.76, 0.68, 0.54, 1.0)),
    ("Cobre",        (0.68, 0.34, 0.16, 1.0)),
    ("RosaCDMX",     (0.86, 0.24, 0.52, 1.0)),
    ("Guinda",       (0.42, 0.08, 0.16, 1.0)),
]

PALETA_MOTOS_MX = [
    ("NegroMate",  (0.08, 0.08, 0.09, 1.0)),
    ("RojoVivo",   (0.82, 0.11, 0.12, 1.0)),
    ("AzulElec",   (0.10, 0.34, 0.82, 1.0)),
    ("Amarillo",   (0.94, 0.78, 0.10, 1.0)),
    ("Naranja",    (0.92, 0.42, 0.08, 1.0)),
    ("Blanco",     (0.92, 0.92, 0.90, 1.0)),
    ("VerdeLima",  (0.28, 0.76, 0.18, 1.0)),
]

LISTA_AUTOS = [
    "chevy_pop", "bocho", "pointer", "versa", "tsuru",
    "jetta", "aveo", "spark", "march", "gol",
    "crv", "urvan", "pickup_np300", "suburban", "camion_caja",
]
LISTA_MOTOS = [
    "moto_italika", "moto_motoneta", "moto_chopper", "moto_deportiva", "moto_cargo",
]
TODOS_VEHICULOS = LISTA_AUTOS + LISTA_MOTOS


def _mat(name, color, roughness=0.45, metallic=0.0):
    existing = bpy.data.materials.get(name)
    if existing:
        return existing
    m = bpy.data.materials.new(name=name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    return m


def _paint_mat(prefix, color):
    tag = f"{prefix}_{int(color[0]*255)}_{int(color[1]*255)}_{int(color[2]*255)}"
    return _mat(tag, color, roughness=0.28, metallic=0.22)


def _common_mats():
    return {
        "tire":   _mat("TF_Tire", (0.07, 0.07, 0.08, 1.0), 0.88),
        "rim":    _mat("TF_Rim", (0.76, 0.78, 0.80, 1.0), 0.28, 0.85),
        "glass":  _mat("TF_Glass", (0.14, 0.22, 0.30, 1.0), 0.14, 0.15),
        "blk":    _mat("TF_Blk", (0.10, 0.10, 0.12, 1.0), 0.72),
        "chrome": _mat("TF_Chrome", (0.86, 0.88, 0.90, 1.0), 0.18, 0.95),
        "head":   _mat("TF_Head", (0.98, 0.96, 0.82, 1.0), 0.15),
        "tail":   _mat("TF_Tail", (0.82, 0.08, 0.08, 1.0), 0.22),
        "white":  _mat("TF_White", (0.93, 0.93, 0.91, 1.0), 0.38),
        "plate":  _mat("TF_Plate", (0.92, 0.90, 0.84, 1.0), 0.55),
        "box_o":  _mat("TF_CargoOrg", (0.94, 0.42, 0.08, 1.0), 0.45),
    }


def _box(name, size, loc, mat, rot=(0, 0, 0), bevel_w=0.04, parent=None):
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


def _wheel(name, radius, width, loc, mats, parent):
    """Rueda orientada sobre eje X para girar rodando hacia -Y / +Y."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=12, radius1=radius, radius2=radius, depth=width)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = (0.0, math.pi * 0.5, 0.0)
    ob.data.materials.append(mats["tire"])
    ob.parent = parent
    # Rin central
    rb = bmesh.new()
    bmesh.ops.create_cone(rb, cap_ends=True, cap_tris=False, segments=10, radius1=radius * 0.56, radius2=radius * 0.56, depth=width + 0.025)
    rm = bpy.data.meshes.new(name + "_rim")
    rb.to_mesh(rm)
    rb.free()
    ro = bpy.data.objects.new(name + "_rim", rm)
    bpy.context.collection.objects.link(ro)
    ro.parent = ob
    ro.data.materials.append(mats["rim"])
    return ob


def _add_lights_and_plates(name, w, half_l, z_head, mats, parent):
    _box(f"{name}_hlL", (0.28, 0.08, 0.14), (-w * 0.34, -half_l, z_head), mats["head"], bevel_w=0.02, parent=parent)
    _box(f"{name}_hlR", (0.28, 0.08, 0.14), (w * 0.34, -half_l, z_head), mats["head"], bevel_w=0.02, parent=parent)
    _box(f"{name}_tlL", (0.28, 0.08, 0.14), (-w * 0.34, half_l, z_head + 0.04), mats["tail"], bevel_w=0.02, parent=parent)
    _box(f"{name}_tlR", (0.28, 0.08, 0.14), (w * 0.34, half_l, z_head + 0.04), mats["tail"], bevel_w=0.02, parent=parent)
    _box(f"{name}_plF", (0.34, 0.04, 0.16), (0.0, -half_l - 0.02, z_head - 0.20), mats["plate"], bevel_w=0.005, parent=parent)
    _box(f"{name}_plB", (0.34, 0.04, 0.16), (0.0, half_l + 0.02, z_head - 0.16), mats["plate"], bevel_w=0.005, parent=parent)


def _add_4_wheels(name, wx, wy_f, wy_b, wr, ww, mats, parent):
    _wheel(f"{name}_whl_FL", wr, ww, (-wx, wy_f, wr), mats, parent)
    _wheel(f"{name}_whl_FR", wr, ww, (wx, wy_f, wr), mats, parent)
    _wheel(f"{name}_whl_BL", wr, ww, (-wx, wy_b, wr), mats, parent)
    _wheel(f"{name}_whl_BR", wr, ww, (wx, wy_b, wr), mats, parent)


def pick_random_color(tipo, seed=None):
    rng = random.Random(seed)
    pal = PALETA_MOTOS_MX if tipo in LISTA_MOTOS else PALETA_AUTOS_MX
    return rng.choice(pal)[1]


def make_vehiculo(tipo, name=None, loc=(0, 0, 0), rot_z=0.0, color=None, seed=None):
    """Construye cualquiera de los 20 vehículos de tráfico CDMX con color personalizado o aleatorio."""
    if tipo not in TODOS_VEHICULOS:
        raise ValueError(f"Vehículo desconocido '{tipo}'. Opciones: {TODOS_VEHICULOS}")
    if color is None:
        color = pick_random_color(tipo, seed=seed)
    nm = name or f"Veh_{tipo}"
    root = bpy.data.objects.new(nm, None)
    bpy.context.collection.objects.link(root)
    root.location = loc
    root.rotation_euler = (0.0, 0.0, rot_z)

    mats = _common_mats()
    paint = _paint_mat(f"Paint_{nm}", color)

    # ---------------- AUTOS Y CAMIONETAS (15) ----------------
    if tipo == "chevy_pop":
        # Hatchback compacto 3p clásico (Chevy Pop)
        _box(f"{nm}_body", (1.62, 3.55, 0.58), (0, 0, 0.58), paint, bevel_w=0.09, parent=root)
        _box(f"{nm}_cab", (1.42, 2.05, 0.56), (0, 0.36, 1.12), paint, bevel_w=0.11, parent=root)
        _box(f"{nm}_glass", (1.46, 1.88, 0.36), (0, 0.36, 1.13), mats["glass"], bevel_w=0.05, parent=root)
        _box(f"{nm}_bumF", (1.66, 0.18, 0.22), (0, -1.76, 0.42), mats["blk"], bevel_w=0.04, parent=root)
        _box(f"{nm}_bumB", (1.66, 0.18, 0.22), (0, 1.76, 0.42), mats["blk"], bevel_w=0.04, parent=root)
        _add_lights_and_plates(nm, 1.56, 1.78, 0.64, mats, root)
        _add_4_wheels(nm, 0.78, -1.16, 1.16, 0.29, 0.20, mats, root)

    elif tipo == "bocho":
        # VW Sedán / Vocho clásico redondeado
        _box(f"{nm}_body", (1.56, 3.70, 0.56), (0, 0, 0.58), paint, bevel_w=0.16, parent=root)
        _box(f"{nm}_cab", (1.36, 1.98, 0.62), (0, 0.12, 1.14), paint, bevel_w=0.22, parent=root)
        _box(f"{nm}_glass", (1.40, 1.66, 0.38), (0, 0.12, 1.15), mats["glass"], bevel_w=0.08, parent=root)
        _box(f"{nm}_fendL", (0.28, 0.90, 0.32), (-0.72, -1.18, 0.56), paint, bevel_w=0.10, parent=root)
        _box(f"{nm}_fendR", (0.28, 0.90, 0.32), (0.72, -1.18, 0.56), paint, bevel_w=0.10, parent=root)
        _box(f"{nm}_chrF", (1.62, 0.12, 0.10), (0, -1.86, 0.42), mats["chrome"], bevel_w=0.03, parent=root)
        _box(f"{nm}_chrB", (1.62, 0.12, 0.10), (0, 1.86, 0.42), mats["chrome"], bevel_w=0.03, parent=root)
        _add_lights_and_plates(nm, 1.48, 1.86, 0.66, mats, root)
        _add_4_wheels(nm, 0.78, -1.18, 1.18, 0.31, 0.19, mats, root)

    elif tipo == "pointer":
        # VW Pointer hatchback cuadrado de los 2000s
        _box(f"{nm}_body", (1.68, 3.85, 0.58), (0, 0, 0.58), paint, bevel_w=0.07, parent=root)
        _box(f"{nm}_cab", (1.46, 2.25, 0.55), (0, 0.34, 1.12), paint, bevel_w=0.08, parent=root)
        _box(f"{nm}_glass", (1.50, 2.04, 0.36), (0, 0.34, 1.13), mats["glass"], bevel_w=0.04, parent=root)
        _box(f"{nm}_grl", (0.86, 0.08, 0.18), (0, -1.92, 0.58), mats["blk"], bevel_w=0.02, parent=root)
        _add_lights_and_plates(nm, 1.62, 1.93, 0.62, mats, root)
        _add_4_wheels(nm, 0.81, -1.26, 1.24, 0.30, 0.21, mats, root)

    elif tipo == "versa":
        # Nissan Versa sedán moderno (Uber clásico)
        _box(f"{nm}_body", (1.72, 4.35, 0.60), (0, 0, 0.60), paint, bevel_w=0.09, parent=root)
        _box(f"{nm}_cab", (1.50, 2.20, 0.58), (0, -0.05, 1.16), paint, bevel_w=0.12, parent=root)
        _box(f"{nm}_glass", (1.54, 1.98, 0.38), (0, -0.05, 1.17), mats["glass"], bevel_w=0.06, parent=root)
        _box(f"{nm}_grl", (0.98, 0.08, 0.22), (0, -2.18, 0.58), mats["chrome"], bevel_w=0.02, parent=root)
        _add_lights_and_plates(nm, 1.68, 2.18, 0.66, mats, root)
        _add_4_wheels(nm, 0.84, -1.38, 1.38, 0.31, 0.22, mats, root)

    elif tipo in ("tsuru", "jetta", "aveo"):
        # Sedanes clásicos de CDMX con proporciones distintas
        spec = {
            "tsuru": (1.66, 4.18, 0.55, 1.95, 0.52, 0.05, 0.29),
            "jetta": (1.74, 4.38, 0.60, 2.15, 0.57, 0.08, 0.31),
            "aveo":  (1.70, 4.26, 0.59, 2.12, 0.56, 0.09, 0.30),
        }[tipo]
        w, l, bh, cl, ch, bv, wr = spec
        _box(f"{nm}_body", (w, l, bh), (0, 0, wr + bh * 0.5), paint, bevel_w=bv, parent=root)
        _box(f"{nm}_cab", (w - 0.20, cl, ch), (0, 0.06, wr + bh + ch * 0.45), paint, bevel_w=bv * 1.2, parent=root)
        _box(f"{nm}_glass", (w - 0.16, cl - 0.20, ch * 0.66), (0, 0.06, wr + bh + ch * 0.46), mats["glass"], bevel_w=0.04, parent=root)
        _box(f"{nm}_grl", (w * 0.54, 0.08, 0.18), (0, -l * 0.50, wr + bh * 0.50), mats["blk"] if tipo == "tsuru" else mats["chrome"], bevel_w=0.02, parent=root)
        _add_lights_and_plates(nm, w - 0.04, l * 0.50, wr + bh * 0.56, mats, root)
        _add_4_wheels(nm, w * 0.48, -l * 0.32, l * 0.32, wr, 0.21, mats, root)

    elif tipo in ("spark", "march", "gol"):
        # Compactos / hatchbacks modernos
        spec = {
            "spark": (1.58, 3.45, 0.60, 2.12, 0.60, 0.10, 0.28),
            "march": (1.64, 3.68, 0.60, 2.18, 0.58, 0.14, 0.29),
            "gol":   (1.68, 3.88, 0.58, 2.28, 0.55, 0.08, 0.30),
        }[tipo]
        w, l, bh, cl, ch, bv, wr = spec
        _box(f"{nm}_body", (w, l, bh), (0, 0, wr + bh * 0.5), paint, bevel_w=bv, parent=root)
        _box(f"{nm}_cab", (w - 0.18, cl, ch), (0, 0.36, wr + bh + ch * 0.44), paint, bevel_w=bv * 1.1, parent=root)
        _box(f"{nm}_glass", (w - 0.14, cl - 0.18, ch * 0.66), (0, 0.36, wr + bh + ch * 0.46), mats["glass"], bevel_w=0.04, parent=root)
        _add_lights_and_plates(nm, w - 0.04, l * 0.50, wr + bh * 0.58, mats, root)
        _add_4_wheels(nm, w * 0.49, -l * 0.33, l * 0.33, wr, 0.20, mats, root)

    elif tipo == "crv":
        # Honda CR-V camioneta SUV mediana
        _box(f"{nm}_body", (1.86, 4.55, 0.72), (0, 0, 0.72), paint, bevel_w=0.10, parent=root)
        _box(f"{nm}_cab", (1.70, 2.95, 0.70), (0, 0.38, 1.40), paint, bevel_w=0.11, parent=root)
        _box(f"{nm}_glass", (1.74, 2.70, 0.46), (0, 0.38, 1.42), mats["glass"], bevel_w=0.05, parent=root)
        _box(f"{nm}_bumF", (1.90, 0.22, 0.26), (0, -2.26, 0.48), mats["blk"], bevel_w=0.04, parent=root)
        _add_lights_and_plates(nm, 1.82, 2.28, 0.80, mats, root)
        _add_4_wheels(nm, 0.90, -1.42, 1.42, 0.36, 0.24, mats, root)

    elif tipo == "suburban":
        # SUV grande tipo Suburban / Tahoe
        _box(f"{nm}_body", (2.02, 5.20, 0.80), (0, 0, 0.80), paint, bevel_w=0.09, parent=root)
        _box(f"{nm}_cab", (1.88, 3.65, 0.76), (0, 0.42, 1.54), paint, bevel_w=0.10, parent=root)
        _box(f"{nm}_glass", (1.92, 3.40, 0.48), (0, 0.42, 1.56), mats["glass"], bevel_w=0.04, parent=root)
        _box(f"{nm}_grl", (1.28, 0.10, 0.32), (0, -2.60, 0.86), mats["chrome"], bevel_w=0.02, parent=root)
        _add_lights_and_plates(nm, 1.98, 2.61, 0.90, mats, root)
        _add_4_wheels(nm, 0.98, -1.68, 1.68, 0.39, 0.26, mats, root)

    elif tipo == "urvan":
        # Nissan Urvan / combi de pasajeros o carga
        _box(f"{nm}_body", (1.84, 4.78, 1.46), (0, 0, 1.06), paint, bevel_w=0.10, parent=root)
        _box(f"{nm}_glass", (1.88, 3.70, 0.56), (0, 0.10, 1.44), mats["glass"], bevel_w=0.05, parent=root)
        _box(f"{nm}_frg", (1.76, 0.12, 0.56), (0, -2.36, 1.42), mats["glass"], bevel_w=0.03, parent=root)
        _box(f"{nm}_bumF", (1.88, 0.20, 0.24), (0, -2.38, 0.46), mats["blk"], bevel_w=0.03, parent=root)
        _add_lights_and_plates(nm, 1.80, 2.40, 0.72, mats, root)
        _add_4_wheels(nm, 0.88, -1.55, 1.50, 0.34, 0.23, mats, root)

    elif tipo == "pickup_np300":
        # Pickup Nissan NP300 con batea trasera
        _box(f"{nm}_cab", (1.82, 2.08, 1.18), (0, -1.10, 1.02), paint, bevel_w=0.08, parent=root)
        _box(f"{nm}_glass", (1.86, 1.50, 0.46), (0, -1.12, 1.32), mats["glass"], bevel_w=0.04, parent=root)
        _box(f"{nm}_bed_f", (1.82, 2.35, 0.56), (0, 1.18, 0.74), paint, bevel_w=0.05, parent=root)
        _box(f"{nm}_bed_in", (1.60, 2.10, 0.24), (0, 1.18, 0.94), mats["blk"], bevel_w=0.02, parent=root)
        _box(f"{nm}_grl", (1.12, 0.10, 0.26), (0, -2.14, 0.74), mats["chrome"], bevel_w=0.02, parent=root)
        _add_lights_and_plates(nm, 1.78, 2.34, 0.78, mats, root)
        _add_4_wheels(nm, 0.88, -1.42, 1.48, 0.36, 0.24, mats, root)

    elif tipo == "camion_caja":
        # Camioneta repartidora caja seca 3.5 ton
        _box(f"{nm}_cab", (1.92, 1.75, 1.36), (0, -1.78, 1.14), paint, bevel_w=0.08, parent=root)
        _box(f"{nm}_glass", (1.96, 1.12, 0.52), (0, -1.86, 1.46), mats["glass"], bevel_w=0.04, parent=root)
        _box(f"{nm}_box", (2.12, 3.25, 2.10), (0, 0.85, 1.66), mats["white"], bevel_w=0.05, parent=root)
        _box(f"{nm}_stripe", (2.16, 3.20, 0.28), (0, 0.85, 1.45), paint, bevel_w=0.01, parent=root)
        _add_lights_and_plates(nm, 1.88, 2.66, 0.78, mats, root)
        _add_4_wheels(nm, 0.94, -1.85, 1.50, 0.38, 0.26, mats, root)

    # ---------------- MOTOS DIFERENTES (5) ----------------
    elif tipo == "moto_italika":
        # Italika FT150 clásica de trabajo
        _box(f"{nm}_frame", (0.28, 1.38, 0.36), (0, 0.0, 0.62), mats["blk"], bevel_w=0.04, parent=root)
        _box(f"{nm}_tank", (0.34, 0.56, 0.28), (0, -0.22, 0.86), paint, bevel_w=0.07, parent=root)
        _box(f"{nm}_seat", (0.28, 0.66, 0.14), (0, 0.34, 0.78), mats["blk"], bevel_w=0.04, parent=root)
        _box(f"{nm}_fork", (0.14, 0.14, 0.78), (0, -0.62, 0.66), mats["chrome"], rot=(0.30, 0, 0), bevel_w=0.02, parent=root)
        _box(f"{nm}_bar", (0.74, 0.06, 0.06), (0, -0.52, 1.04), mats["blk"], bevel_w=0.01, parent=root)
        _box(f"{nm}_hl", (0.20, 0.14, 0.18), (0, -0.74, 0.86), mats["head"], bevel_w=0.04, parent=root)
        _wheel(f"{nm}_whl_F", 0.30, 0.11, (0, -0.74, 0.30), mats, root)
        _wheel(f"{nm}_whl_B", 0.30, 0.12, (0, 0.68, 0.30), mats, root)

    elif tipo == "moto_motoneta":
        # Motoneta urbana tipo scooter
        _box(f"{nm}_deck", (0.44, 0.96, 0.18), (0, 0.04, 0.36), mats["blk"], bevel_w=0.04, parent=root)
        _box(f"{nm}_front", (0.46, 0.36, 0.64), (0, -0.46, 0.66), paint, rot=(0.18, 0, 0), bevel_w=0.07, parent=root)
        _box(f"{nm}_body", (0.48, 0.78, 0.42), (0, 0.38, 0.56), paint, bevel_w=0.08, parent=root)
        _box(f"{nm}_seat", (0.38, 0.68, 0.16), (0, 0.36, 0.80), mats["blk"], bevel_w=0.05, parent=root)
        _box(f"{nm}_bar", (0.68, 0.08, 0.08), (0, -0.44, 1.04), mats["blk"], bevel_w=0.02, parent=root)
        _box(f"{nm}_hl", (0.24, 0.10, 0.16), (0, -0.66, 0.78), mats["head"], bevel_w=0.03, parent=root)
        _wheel(f"{nm}_whl_F", 0.24, 0.12, (0, -0.58, 0.24), mats, root)
        _wheel(f"{nm}_whl_B", 0.24, 0.13, (0, 0.54, 0.24), mats, root)

    elif tipo == "moto_chopper":
        # Chopper / cruiser baja con manubrio alto
        _box(f"{nm}_frame", (0.30, 1.66, 0.28), (0, 0.06, 0.50), mats["blk"], bevel_w=0.04, parent=root)
        _box(f"{nm}_tank", (0.36, 0.56, 0.26), (0, -0.18, 0.72), paint, bevel_w=0.08, parent=root)
        _box(f"{nm}_seat", (0.32, 0.52, 0.12), (0, 0.36, 0.56), mats["blk"], bevel_w=0.04, parent=root)
        _box(f"{nm}_fork", (0.16, 0.12, 0.94), (0, -0.72, 0.68), mats["chrome"], rot=(0.48, 0, 0), bevel_w=0.02, parent=root)
        _box(f"{nm}_bar", (0.86, 0.06, 0.06), (0, -0.46, 1.18), mats["chrome"], bevel_w=0.01, parent=root)
        _box(f"{nm}_hl", (0.18, 0.14, 0.18), (0, -0.84, 0.80), mats["head"], bevel_w=0.04, parent=root)
        _wheel(f"{nm}_whl_F", 0.32, 0.11, (0, -0.88, 0.32), mats, root)
        _wheel(f"{nm}_whl_B", 0.29, 0.18, (0, 0.78, 0.29), mats, root)

    elif tipo == "moto_deportiva":
        # Deportiva con carenado aerodinámico
        _box(f"{nm}_fair", (0.42, 1.18, 0.52), (0, -0.18, 0.68), paint, bevel_w=0.08, parent=root)
        _box(f"{nm}_wind", (0.32, 0.36, 0.28), (0, -0.58, 0.98), mats["glass"], rot=(0.55, 0, 0), bevel_w=0.04, parent=root)
        _box(f"{nm}_tail", (0.30, 0.58, 0.22), (0, 0.56, 0.82), paint, rot=(-0.18, 0, 0), bevel_w=0.05, parent=root)
        _box(f"{nm}_seat", (0.28, 0.44, 0.10), (0, 0.24, 0.76), mats["blk"], bevel_w=0.03, parent=root)
        _box(f"{nm}_bar", (0.64, 0.06, 0.06), (0, -0.44, 0.92), mats["blk"], bevel_w=0.01, parent=root)
        _box(f"{nm}_hl", (0.30, 0.10, 0.10), (0, -0.78, 0.74), mats["head"], bevel_w=0.02, parent=root)
        _wheel(f"{nm}_whl_F", 0.30, 0.13, (0, -0.72, 0.30), mats, root)
        _wheel(f"{nm}_whl_B", 0.30, 0.17, (0, 0.68, 0.30), mats, root)

    elif tipo == "moto_cargo":
        # Moto de reparto con caja térmica grande atrás
        _box(f"{nm}_frame", (0.28, 1.38, 0.34), (0, 0.0, 0.58), mats["blk"], bevel_w=0.04, parent=root)
        _box(f"{nm}_tank", (0.32, 0.50, 0.24), (0, -0.22, 0.82), paint, bevel_w=0.06, parent=root)
        _box(f"{nm}_seat", (0.28, 0.46, 0.12), (0, 0.18, 0.74), mats["blk"], bevel_w=0.04, parent=root)
        _box(f"{nm}_cargo", (0.52, 0.52, 0.52), (0, 0.68, 1.00), mats["box_o"], bevel_w=0.04, parent=root)
        _box(f"{nm}_bar", (0.72, 0.06, 0.06), (0, -0.50, 1.02), mats["blk"], bevel_w=0.01, parent=root)
        _box(f"{nm}_hl", (0.20, 0.12, 0.16), (0, -0.72, 0.84), mats["head"], bevel_w=0.03, parent=root)
        _wheel(f"{nm}_whl_F", 0.29, 0.11, (0, -0.72, 0.29), mats, root)
        _wheel(f"{nm}_whl_B", 0.29, 0.13, (0, 0.68, 0.29), mats, root)

    return root


def spawn_random_vehicle(tipo=None, loc=(0, 0, 0), rot_z=0.0, seed=None, only_autos=False, only_motos=False):
    """Genera un vehículo aleatorio (o del tipo pedido) con color aleatorio mexicano."""
    rng = random.Random(seed)
    if tipo is None:
        pool = LISTA_AUTOS if only_autos else (LISTA_MOTOS if only_motos else TODOS_VEHICULOS)
        tipo = rng.choice(pool)
    return make_vehiculo(tipo, name=f"Veh_{tipo}_{rng.randint(100,999)}", loc=loc, rot_z=rot_z, seed=seed)


if __name__ == "__main__":
    # Render de catálogo 4x5 con los 20 vehículos en colores variados
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    eng = bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items
    scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in eng else "BLENDER_EEVEE"
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1280
    scene.eevee.taa_render_samples = 24
    try:
        scene.view_settings.view_transform = "AgX"
    except Exception:
        pass
    world = bpy.data.worlds.new("W")
    scene.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.76, 0.80, 0.86, 1.0)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.85

    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0))
    bpy.context.object.data.materials.append(_mat("CatFloor", (0.58, 0.58, 0.56, 1.0), 0.90))
    bpy.ops.object.light_add(type="SUN", location=(10, -14, 18))
    bpy.context.object.data.energy = 2.8
    bpy.context.object.rotation_euler = (0.95, 0.14, -0.45)

    pal_autos = [c[1] for c in PALETA_AUTOS_MX]
    pal_motos = [c[1] for c in PALETA_MOTOS_MX]
    rng_cat = random.Random(2026)
    rng_cat.shuffle(pal_autos)
    rng_cat.shuffle(pal_motos)

    for idx, tipo in enumerate(TODOS_VEHICULOS):
        col = idx % 5
        row = idx // 5
        x = (col - 2.0) * 4.2
        y = (row - 0.5) * 5.8 if row < 3 else -8.2
        if tipo in LISTA_MOTOS:
            clr = pal_motos[(idx - 15) % len(pal_motos)]
        else:
            clr = pal_autos[idx % len(pal_autos)]
        make_vehiculo(tipo, name=f"Cat_{tipo}", loc=(x, y, 0.0), rot_z=0.58, color=clr)

    bpy.ops.object.camera_add(location=(0.0, -24.5, 13.8))
    cam = bpy.context.object
    scene.camera = cam
    cam.rotation_euler = (mathutils.Vector((0.0, 1.2, 0.7)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 30

    out_img = OUT_DIR / "catalogo_trafico_20.png"
    scene.render.filepath = str(out_img)
    bpy.ops.render.render(write_still=True)
    print(f"OK! Catálogo de 20 vehículos guardado en: {out_img}")

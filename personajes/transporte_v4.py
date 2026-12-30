"""
Biblioteca interactiva de 20 vehiculos y transporte urbano mexicano v4.0 para "El Brian".
Cada vehiculo es low-poly/mid-poly facetado con bevel suave y soporta:
  - Interiores simplificados (asientos + tablero)
  - Apertura de puerta animable (`abrir_puerta(veh, angulo_rad)`)
  - Activacion de faros y torretas (`activar_luces(veh, encendido=True)`)
  - Giro sincronizado de ruedas (`rotar_ruedas(veh, distancia_m)`)
  - Colocacion de personajes como pasajeros (`colocar_pasajero(veh, rig, asiento_idx=0)`)

Vehiculos (20):
  microbus, combi, taxi, auto_familiar_antiguo, auto_compacto, camioneta_lujo,
  moto_reparto, bicicleta, mototaxi, camion_basura, pipa_agua, camion_repartidor,
  ambulancia, patrulla_ficticia, camion_mudanzas, vehiculo_perifoneo,
  metro, metrobus, cablebus, transporte_escolar.
"""

import math
import bpy
import bmesh

VEHICULOS_20 = {
    "microbus":              {"dims": (2.25, 6.20, 2.55), "col": (0.94, 0.94, 0.92, 1.0), "stripe": (0.08, 0.56, 0.28, 1.0), "wheels": 4, "siren": False},
    "combi":                 {"dims": (1.85, 4.70, 2.05), "col": (0.94, 0.94, 0.92, 1.0), "stripe": (0.08, 0.56, 0.28, 1.0), "wheels": 4, "siren": False},
    "taxi":                  {"dims": (1.76, 4.25, 1.48), "col": (0.94, 0.22, 0.54, 1.0), "stripe": (0.95, 0.95, 0.94, 1.0), "wheels": 4, "siren": False},
    "auto_familiar_antiguo": {"dims": (1.78, 4.55, 1.46), "col": (0.58, 0.44, 0.28, 1.0), "stripe": (0.44, 0.34, 0.22, 1.0), "wheels": 4, "siren": False},
    "auto_compacto":         {"dims": (1.68, 3.80, 1.44), "col": (0.82, 0.16, 0.18, 1.0), "stripe": (0.14, 0.14, 0.16, 1.0), "wheels": 4, "siren": False},
    "camioneta_lujo":        {"dims": (2.05, 5.20, 1.92), "col": (0.09, 0.09, 0.11, 1.0), "stripe": (0.82, 0.84, 0.88, 1.0), "wheels": 4, "siren": False},
    "moto_reparto":          {"dims": (0.78, 2.05, 1.18), "col": (0.84, 0.14, 0.16, 1.0), "stripe": (0.96, 0.52, 0.10, 1.0), "wheels": 2, "siren": False},
    "bicicleta":             {"dims": (0.56, 1.75, 1.06), "col": (0.16, 0.62, 0.88, 1.0), "stripe": (0.12, 0.12, 0.14, 1.0), "wheels": 2, "siren": False},
    "mototaxi":              {"dims": (1.28, 2.55, 1.72), "col": (0.14, 0.54, 0.82, 1.0), "stripe": (0.96, 0.78, 0.14, 1.0), "wheels": 3, "siren": False},
    "camion_basura":         {"dims": (2.35, 6.80, 2.75), "col": (0.92, 0.44, 0.10, 1.0), "stripe": (0.95, 0.95, 0.94, 1.0), "wheels": 4, "siren": False},
    "pipa_agua":             {"dims": (2.30, 6.40, 2.65), "col": (0.16, 0.48, 0.86, 1.0), "stripe": (0.94, 0.94, 0.93, 1.0), "wheels": 4, "siren": False},
    "camion_repartidor":     {"dims": (2.25, 5.80, 2.60), "col": (0.95, 0.95, 0.94, 1.0), "stripe": (0.82, 0.16, 0.18, 1.0), "wheels": 4, "siren": False},
    "ambulancia":            {"dims": (2.15, 5.50, 2.40), "col": (0.96, 0.96, 0.95, 1.0), "stripe": (0.86, 0.12, 0.14, 1.0), "wheels": 4, "siren": True},
    "patrulla_ficticia":     {"dims": (1.88, 4.75, 1.62), "col": (0.14, 0.24, 0.38, 1.0), "stripe": (0.94, 0.94, 0.92, 1.0), "wheels": 4, "siren": True},
    "camion_mudanzas":       {"dims": (2.35, 6.60, 2.90), "col": (0.88, 0.72, 0.24, 1.0), "stripe": (0.18, 0.24, 0.38, 1.0), "wheels": 4, "siren": False},
    "vehiculo_perifoneo":    {"dims": (1.80, 4.65, 1.85), "col": (0.28, 0.56, 0.42, 1.0), "stripe": (0.96, 0.82, 0.18, 1.0), "wheels": 4, "siren": False},
    "metro":                 {"dims": (2.55, 11.5, 3.30), "col": (0.94, 0.42, 0.08, 1.0), "stripe": (0.95, 0.95, 0.94, 1.0), "wheels": 4, "siren": False},
    "metrobus":              {"dims": (2.45, 9.80, 2.95), "col": (0.82, 0.12, 0.16, 1.0), "stripe": (0.95, 0.95, 0.94, 1.0), "wheels": 4, "siren": False},
    "cablebus":              {"dims": (2.10, 2.30, 2.25), "col": (0.16, 0.68, 0.88, 1.0), "stripe": (0.95, 0.95, 0.94, 1.0), "wheels": 0, "siren": False},
    "transporte_escolar":    {"dims": (2.20, 6.00, 2.50), "col": (0.96, 0.74, 0.10, 1.0), "stripe": (0.10, 0.10, 0.12, 1.0), "wheels": 4, "siren": False},
}


def _mat(name, col, rough=0.45, met=0.1, em=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    if b:
        b.inputs["Base Color"].default_value = col
        b.inputs["Roughness"].default_value = rough
        b.inputs["Metallic"].default_value = met
        if "Emission Strength" in b.inputs:
            b.inputs["Emission Color"].default_value = col
            b.inputs["Emission Strength"].default_value = em
    return m


def _box(name, size, loc, mat, rot=(0, 0, 0), bw=0.05, parent=None):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if bw > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(bw, min(size) * 0.3), segments=2, affect="EDGES")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = rot
    ob.data.materials.append(mat)
    if parent:
        ob.parent = parent
    return ob


def _wheel(name, r, w, loc, parent):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=14, radius1=r, radius2=r, depth=w)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = (0.0, math.pi * 0.5, 0.0)
    ob.data.materials.append(_mat("TR_Tire", (0.09, 0.09, 0.10, 1.0), 0.88, 0.0))
    ob.parent = parent
    return ob


def build_vehiculo(tipo: str, name: str | None = None, loc=(0, 0, 0), rot_z=0.0, color_override=None):
    """Construye cualquiera de los 20 vehiculos interactivos y devuelve un diccionario de control."""
    if tipo not in VEHICULOS_20:
        raise ValueError(f"Vehiculo desconocido: '{tipo}'. Disponibles: {list(VEHICULOS_20)}")
    spec = VEHICULOS_20[tipo]
    W, L, H = spec["dims"]
    nm = name or f"Veh_{tipo}"
    root = bpy.data.objects.new(nm, None)
    bpy.context.collection.objects.link(root)
    root.location = loc
    root.rotation_euler = (0.0, 0.0, rot_z)

    col_main = color_override or spec["col"]
    m_main = _mat(f"TR_{nm}_M", col_main, 0.42, 0.15)
    m_str  = _mat(f"TR_{nm}_S", spec["stripe"], 0.45, 0.10)
    m_gls  = _mat(f"TR_{nm}_G", (0.20, 0.30, 0.38, 1.0), 0.12, 0.15)
    m_int  = _mat(f"TR_{nm}_I", (0.24, 0.24, 0.28, 1.0), 0.86, 0.0)
    m_hl   = _mat(f"TR_{nm}_HL", (1.0, 0.96, 0.80, 1.0), 0.15, 0.0, em=0.5)

    wr = 0.36 if H > 1.35 else 0.30
    base_z = wr * 0.85 if spec["wheels"] > 0 else 0.15
    body_h = (H - base_z) * 0.56
    cab_h  = (H - base_z) * 0.44

    # Chasis / carroceria inferior + franja de identidad
    _box(f"{nm}_body", (W, L, body_h), (0, 0, base_z + body_h * 0.5), m_main, bw=0.06, parent=root)
    _box(f"{nm}_stripe", (W + 0.03, L * 0.98, body_h * 0.28), (0, 0, base_z + body_h * 0.58), m_str, bw=0.015, parent=root)

    # Cabina + interior simplificado (piso interior + 2 asientos)
    if spec["wheels"] >= 3 or tipo == "cablebus":
        _box(f"{nm}_cab", (W * 0.90, L * 0.62, cab_h), (0, L * 0.04, base_z + body_h + cab_h * 0.45), m_gls, bw=0.06, parent=root)
        _box(f"{nm}_roof", (W * 0.92, L * 0.64, 0.12), (0, L * 0.04, base_z + body_h + cab_h * 0.92), m_main, bw=0.03, parent=root)
        _box(f"{nm}_seat0", (W * 0.35, 0.48, 0.52), (-W * 0.22, -L * 0.05, base_z + body_h * 0.45), m_int, bw=0.03, parent=root)
        _box(f"{nm}_seat1", (W * 0.35, 0.48, 0.52), ( W * 0.22, -L * 0.05, base_z + body_h * 0.45), m_int, bw=0.03, parent=root)

    # Detalles unicos por tipo (pipa, megafono perifoneo, caja moto reparto, torreta)
    if tipo == "pipa_agua":
        bm_t = bmesh.new(); bmesh.ops.create_cone(bm_t, cap_ends=True, segments=14, radius1=0.95, radius2=0.95, depth=L * 0.65)
        me_t = bpy.data.meshes.new(f"{nm}_tank"); bm_t.to_mesh(me_t); bm_t.free()
        ob_t = bpy.data.objects.new(f"{nm}_tank", me_t); bpy.context.collection.objects.link(ob_t)
        ob_t.location = (0, L * 0.14, base_z + body_h + 0.55); ob_t.rotation_euler = (math.pi * 0.5, 0, 0)
        ob_t.data.materials.append(m_str); ob_t.parent = root
    elif tipo == "vehiculo_perifoneo":
        _box(f"{nm}_mega", (0.55, 0.72, 0.38), (0, -0.2, H + 0.22), m_str, bw=0.04, parent=root)
    elif tipo == "moto_reparto":
        _box(f"{nm}_boxrep", (0.56, 0.56, 0.56), (0, 0.55, base_z + body_h + 0.28), m_str, bw=0.04, parent=root)

    # Puerta derecha con pivote giratorio animable!
    p_door = bpy.data.objects.new(f"{nm}_pDoor", None)
    bpy.context.collection.objects.link(p_door)
    p_door.parent = root
    p_door.location = (W * 0.50, -L * 0.16, base_z + body_h * 0.55)
    _box(f"{nm}_door", (0.08, 0.85, body_h * 0.88), (0.02, 0.42, 0.0), m_main, bw=0.02, parent=p_door)

    # Faros frontales + torreta opcional
    for sx in (-W * 0.34, W * 0.34):
        _box(f"{nm}_hl_{sx:.1f}", (0.24, 0.08, 0.16), (sx, -L * 0.505, base_z + body_h * 0.55), m_hl, bw=0.02, parent=root)
    m_sir = None
    if spec["siren"]:
        m_sir = _mat(f"TR_{nm}_Sir", (0.12, 0.48, 0.98, 1.0), 0.15, 0.0, em=1.2)
        _box(f"{nm}_siren", (0.72, 0.24, 0.16), (0, -0.1, H + 0.08), m_sir, bw=0.03, parent=root)

    # Ruedas giratorias
    wheels = []
    if spec["wheels"] == 4:
        for sx in (-W * 0.48, W * 0.48):
            for sy in (-L * 0.32, L * 0.32):
                wheels.append(_wheel(f"{nm}_w_{sx:.1f}_{sy:.1f}", wr, 0.24, (sx, sy, wr), root))
    elif spec["wheels"] == 3:
        wheels.append(_wheel(f"{nm}_wF", wr, 0.20, (0, -L * 0.36, wr), root))
        for sx in (-W * 0.45, W * 0.45):
            wheels.append(_wheel(f"{nm}_wR_{sx:.1f}", wr, 0.20, (sx, L * 0.34, wr), root))
    elif spec["wheels"] == 2:
        for sy in (-L * 0.36, L * 0.36):
            wheels.append(_wheel(f"{nm}_w_{sy:.1f}", wr, 0.14, (0, sy, wr), root))

    seats = [
        (-W * 0.22, -L * 0.05, base_z + body_h * 0.25),
        ( W * 0.22, -L * 0.05, base_z + body_h * 0.25),
    ]
    return {"root": root, "tipo": tipo, "wheels": wheels, "wheel_r": wr, "door": p_door, "hl_mat": m_hl, "siren_mat": m_sir, "seats": seats}


def abrir_puerta(veh: dict, angulo_rad: float = 1.15, frame: int | None = None):
    veh["door"].rotation_euler = (0.0, 0.0, -abs(angulo_rad))
    if frame is not None:
        veh["door"].keyframe_insert("rotation_euler", frame=frame)


def rotar_ruedas(veh: dict, distancia_m: float, frame: int | None = None):
    ang = distancia_m / max(0.15, veh["wheel_r"])
    for w in veh["wheels"]:
        w.rotation_euler = (ang, math.pi * 0.5, 0.0)
        if frame is not None:
            w.keyframe_insert("rotation_euler", frame=frame)


def activar_luces(veh: dict, encendido: bool = True, siren_em: float = 4.5):
    b = veh["hl_mat"].node_tree.nodes.get("Principled BSDF")
    if b and "Emission Strength" in b.inputs:
        b.inputs["Emission Strength"].default_value = 4.2 if encendido else 0.0
    if veh.get("siren_mat"):
        bs = veh["siren_mat"].node_tree.nodes.get("Principled BSDF")
        if bs and "Emission Strength" in bs.inputs:
            bs.inputs["Emission Strength"].default_value = siren_em if encendido else 0.0


def colocar_pasajero(veh: dict, rig: dict, asiento_idx: int = 0):
    """Coloca un personaje riggeado como pasajero dentro del vehiculo (emparentado al root del vehiculo)."""
    root_p = rig["root"] if isinstance(rig, dict) else rig
    seat = veh["seats"][asiento_idx % len(veh["seats"])]
    root_p.parent = veh["root"]
    root_p.location = seat
    root_p.rotation_euler = (0.0, 0.0, 0.0)

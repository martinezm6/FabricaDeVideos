"""
Biblioteca ampliada de 50+ props y accesorios con agarres calibrados v4.0 para "El Brian".
Se integra automaticamente con rig_vivo.PROP_GRIPS y rig_vivo.attach_prop(),
respetando las manos tipo manopla low-poly (cero flotacion, cero dedos individuales).

Incluye todos los props solicitados en Seccion 15 + props de los nuevos personajes:
  billete, monedas, billetera, bolsa_papas, paleta, dulces, taco, torta, esquite, elote,
  tamal, vaso, refresco, bolsa_mandado, mochila, balon, cuaderno, examen, boleta, lapiz,
  plumon, cartulina, celular, audifonos, bocina, microfono, tripie, control_tv, consola,
  control_videojuego, periodico, carpeta, credencial, megafono, silbato, trofeo, medalla,
  cubeta, escoba, silla_plegable, mesa_plastico, sombrilla, caja_carton, cinta_adhesiva,
  herramientas_juguete, juguete, objeto_reciclado, paquete_compra, lona, portafolio,
  botella_agua, laptop, tijeras_gigantes, boletos_rifa, libreta, caja_dinero.
"""

import math
import bpy
import bmesh
import rig_vivo


def _mat(name, col, rough=0.78, met=0.0, em=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    if b:
        b.inputs["Base Color"].default_value = col
        b.inputs["Roughness"].default_value = rough
        b.inputs["Metallic"].default_value = met
        if em > 0 and "Emission Strength" in b.inputs:
            b.inputs["Emission Color"].default_value = col
            b.inputs["Emission Strength"].default_value = em
    return m


def _box(name, size, loc=(0, 0, 0), mat=None, rot=(0, 0, 0), bw=0.012, parent=None):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if bw > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(bw, min(size) * 0.35), segments=2, affect="EDGES")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = rot
    if mat:
        ob.data.materials.append(mat)
    if parent:
        ob.parent = parent
    return ob


def _cyl(name, r1, r2, h, loc=(0, 0, 0), mat=None, segs=12, rot=(0, 0, 0), parent=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=h)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = rot
    if mat:
        ob.data.materials.append(mat)
    if parent:
        ob.parent = parent
    return ob


def _ico(name, r, loc=(0, 0, 0), mat=None, subdiv=2, parent=None):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=r)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    ob.location = loc
    if mat:
        ob.data.materials.append(mat)
    if parent:
        ob.parent = parent
    return ob


# Catalogo maestro de 56 props (forma, dimensiones, colores, agarre y superficie)
PROPS_CATALOG = {
    "billete":              {"shape": "box",  "size": (0.24, 0.025, 0.12), "col": (0.22, 0.68, 0.30, 1.0), "grip": "hand_R"},
    "monedas":              {"shape": "cyl",  "r1": 0.04, "r2": 0.04, "h": 0.04, "col": (0.94, 0.78, 0.22, 1.0), "met": 0.85, "grip": "hand_R"},
    "billetera":            {"shape": "box",  "size": (0.13, 0.03, 0.10), "col": (0.28, 0.16, 0.09, 1.0), "grip": "hand_R"},
    "bolsa_papas":          {"shape": "box",  "size": (0.18, 0.07, 0.24), "col": (0.94, 0.76, 0.12, 1.0), "grip": "hand_R"},
    "paleta":               {"shape": "pop",  "col": (0.90, 0.16, 0.24, 1.0), "grip": "hand_R"},
    "dulces":               {"shape": "box",  "size": (0.14, 0.06, 0.12), "col": (0.94, 0.34, 0.56, 1.0), "grip": "hand_R"},
    "taco":                 {"shape": "box",  "size": (0.14, 0.07, 0.07), "col": (0.90, 0.78, 0.42, 1.0), "grip": "hand_R"},
    "torta":                {"shape": "box",  "size": (0.18, 0.10, 0.09), "col": (0.84, 0.64, 0.34, 1.0), "grip": "hand_R"},
    "esquite":              {"shape": "cyl",  "r1": 0.045, "r2": 0.06, "h": 0.14, "col": (0.96, 0.94, 0.84, 1.0), "grip": "hand_R"},
    "elote":                {"shape": "cyl",  "r1": 0.04, "r2": 0.035, "h": 0.22, "col": (0.96, 0.82, 0.22, 1.0), "grip": "hand_R"},
    "tamal":                {"shape": "box",  "size": (0.16, 0.08, 0.06), "col": (0.86, 0.78, 0.46, 1.0), "grip": "hand_R"},
    "vaso":                 {"shape": "cyl",  "r1": 0.045, "r2": 0.055, "h": 0.15, "col": (0.84, 0.92, 0.96, 1.0), "grip": "hand_R"},
    "refresco":             {"shape": "cyl",  "r1": 0.045, "r2": 0.042, "h": 0.22, "col": (0.16, 0.06, 0.04, 1.0), "grip": "hand_R"},
    "bolsa_mandado":        {"shape": "box",  "size": (0.28, 0.12, 0.32), "col": (0.92, 0.28, 0.56, 1.0), "grip": "hand_R"},
    "mochila":              {"shape": "box",  "size": (0.44, 0.20, 0.50), "col": (0.16, 0.46, 0.62, 1.0), "grip": "back"},
    "balon":                {"shape": "ball", "r": 0.17, "col": (0.94, 0.94, 0.92, 1.0), "grip": "hand_R"},
    "cuaderno":             {"shape": "box",  "size": (0.22, 0.03, 0.28), "col": (0.94, 0.46, 0.12, 1.0), "grip": "hand_L"},
    "libreta":              {"shape": "box",  "size": (0.18, 0.03, 0.24), "col": (0.96, 0.50, 0.12, 1.0), "grip": "hand_L"},
    "examen":               {"shape": "box",  "size": (0.22, 0.01, 0.29), "col": (0.96, 0.95, 0.92, 1.0), "grip": "hand_L"},
    "boleta":               {"shape": "box",  "size": (0.24, 0.015, 0.30), "col": (0.96, 0.90, 0.86, 1.0), "grip": "hand_L"},
    "lapiz":                {"shape": "cyl",  "r1": 0.012, "r2": 0.012, "h": 0.20, "col": (0.96, 0.78, 0.14, 1.0), "grip": "hand_R"},
    "plumon":               {"shape": "cyl",  "r1": 0.018, "r2": 0.018, "h": 0.18, "col": (0.14, 0.36, 0.88, 1.0), "grip": "hand_R"},
    "cartulina":            {"shape": "box",  "size": (0.56, 0.015, 0.42), "col": (0.96, 0.92, 0.18, 1.0), "grip": "hand_L"},
    "celular":              {"shape": "box",  "size": (0.09, 0.02, 0.16), "col": (0.10, 0.12, 0.16, 1.0), "grip": "hand_R"},
    "audifonos":            {"shape": "box",  "size": (0.22, 0.08, 0.22), "col": (0.94, 0.94, 0.96, 1.0), "grip": "hand_R"},
    "bocina":               {"shape": "box",  "size": (0.26, 0.16, 0.34), "col": (0.10, 0.10, 0.12, 1.0), "grip": "hand_R"},
    "microfono":            {"shape": "mic",  "col": (0.14, 0.14, 0.16, 1.0), "grip": "hand_R"},
    "tripie":               {"shape": "trip", "col": (0.12, 0.12, 0.14, 1.0), "grip": "ground"},
    "control_tv":           {"shape": "box",  "size": (0.06, 0.025, 0.19), "col": (0.12, 0.12, 0.14, 1.0), "grip": "hand_R"},
    "consola":              {"shape": "box",  "size": (0.34, 0.24, 0.09), "col": (0.14, 0.15, 0.18, 1.0), "grip": "ground"},
    "control_videojuego":   {"shape": "box",  "size": (0.18, 0.06, 0.11), "col": (0.16, 0.18, 0.22, 1.0), "grip": "hand_R"},
    "periodico":            {"shape": "box",  "size": (0.32, 0.03, 0.38), "col": (0.88, 0.86, 0.80, 1.0), "grip": "hand_L"},
    "carpeta":              {"shape": "box",  "size": (0.25, 0.035, 0.33), "col": (0.84, 0.66, 0.34, 1.0), "grip": "hand_L"},
    "credencial":           {"shape": "box",  "size": (0.10, 0.012, 0.14), "col": (0.94, 0.94, 0.92, 1.0), "grip": "hand_R"},
    "megafono":             {"shape": "mega", "col": (0.88, 0.14, 0.16, 1.0), "grip": "hand_R"},
    "silbato":              {"shape": "box",  "size": (0.05, 0.09, 0.05), "col": (0.96, 0.82, 0.14, 1.0), "grip": "hand_R"},
    "trofeo":               {"shape": "cyl",  "r1": 0.07, "r2": 0.12, "h": 0.30, "col": (0.96, 0.78, 0.16, 1.0), "met": 0.88, "grip": "hand_R"},
    "medalla":              {"shape": "cyl",  "r1": 0.055, "r2": 0.055, "h": 0.02, "col": (0.96, 0.78, 0.16, 1.0), "met": 0.88, "grip": "hand_R"},
    "cubeta":               {"shape": "cyl",  "r1": 0.17, "r2": 0.22, "h": 0.36, "col": (0.94, 0.44, 0.10, 1.0), "grip": "ground"},
    "escoba":               {"shape": "broom","col": (0.86, 0.70, 0.26, 1.0), "grip": "hand_R"},
    "silla_plegable":       {"shape": "box",  "size": (0.50, 0.50, 0.82), "col": (0.18, 0.36, 0.72, 1.0), "grip": "ground"},
    "mesa_plastico":        {"shape": "box",  "size": (1.20, 0.80, 0.76), "col": (0.94, 0.94, 0.92, 1.0), "grip": "ground"},
    "sombrilla":            {"shape": "cyl",  "r1": 0.95, "r2": 0.12, "h": 0.45, "col": (0.86, 0.18, 0.22, 1.0), "grip": "ground"},
    "caja_carton":          {"shape": "box",  "size": (0.45, 0.40, 0.38), "col": (0.68, 0.50, 0.30, 1.0), "grip": "ground"},
    "cinta_adhesiva":       {"shape": "cyl",  "r1": 0.08, "r2": 0.08, "h": 0.055, "col": (0.64, 0.66, 0.70, 1.0), "met": 0.35, "grip": "hand_R"},
    "herramientas_juguete": {"shape": "box",  "size": (0.28, 0.16, 0.18), "col": (0.88, 0.18, 0.18, 1.0), "grip": "hand_R"},
    "juguete":              {"shape": "box",  "size": (0.22, 0.14, 0.12), "col": (0.94, 0.52, 0.14, 1.0), "grip": "hand_R"},
    "objeto_reciclado":     {"shape": "box",  "size": (0.24, 0.18, 0.16), "col": (0.46, 0.52, 0.48, 1.0), "grip": "hand_R"},
    "paquete_compra":       {"shape": "box",  "size": (0.32, 0.24, 0.22), "col": (0.72, 0.56, 0.36, 1.0), "grip": "hand_R"},
    "lona":                 {"shape": "box",  "size": (3.20, 0.05, 1.35), "col": (0.95, 0.95, 0.94, 1.0), "grip": "ground"},
    "portafolio":           {"shape": "box",  "size": (0.38, 0.11, 0.30), "col": (0.26, 0.16, 0.10, 1.0), "grip": "hand_R"},
    "botella_agua":         {"shape": "cyl",  "r1": 0.06, "r2": 0.05, "h": 0.28, "col": (0.22, 0.86, 0.32, 1.0), "grip": "hand_R"},
    "laptop":               {"shape": "box",  "size": (0.34, 0.24, 0.04), "col": (0.76, 0.78, 0.82, 1.0), "met": 0.65, "grip": "hand_L"},
    "tijeras_gigantes":     {"shape": "sciss","col": (0.86, 0.88, 0.92, 1.0), "grip": "hand_R"},
    "boletos_rifa":         {"shape": "box",  "size": (0.16, 0.02, 0.10), "col": (0.96, 0.78, 0.22, 1.0), "grip": "hand_R"},
    "caja_dinero":          {"shape": "box",  "size": (0.26, 0.18, 0.14), "col": (0.16, 0.46, 0.26, 1.0), "grip": "hand_L"},
}


def register_grips_into_rig_vivo():
    """Registra todos los agarres calibrados v4 en rig_vivo.PROP_GRIPS sin sobreescribir los existentes."""
    rig_vivo.PROP_GRIPS.setdefault("billete", {
        "slot": "hand_R", "offset": (0.06, -0.10, -0.14), "rot": (0.20, 0.0, 0.25),
        "arm_r": (-0.62, 0.14, 0.0), "elbow_r": (-0.98, 0.0, 0.0),
    })
    for pid, spec in PROPS_CATALOG.items():
        if pid in rig_vivo.PROP_GRIPS:
            continue
        sl = spec["grip"]
        if sl == "hand_R":
            rig_vivo.PROP_GRIPS[pid] = {
                "slot": "hand_R", "offset": (0.0, -0.10, -0.02), "rot": (math.pi * 0.46, 0.0, 0.0),
                "arm_r": (-0.48, -0.04, 0.0), "elbow_r": (-0.98, 0.0, 0.0),
            }
        elif sl == "hand_L":
            rig_vivo.PROP_GRIPS[pid] = {
                "slot": "hand_L", "offset": (0.04, -0.09, -0.02), "rot": (math.pi * 0.45, 0.18, 0.0),
                "arm_l": (-0.44, 0.14, 0.0), "elbow_l": (-1.04, 0.0, 0.0),
            }
        elif sl == "back":
            rig_vivo.PROP_GRIPS[pid] = {"slot": "back", "offset": (0.0, 0.02, 0.0), "rot": (0.0, 0.0, 0.0)}


register_grips_into_rig_vivo()


def build_prop(prop_id: str, name: str | None = None, loc=(0, 0, 0)):
    """Construye cualquiera de los 56 props low-poly facetados listo para attach_prop o escena."""
    if prop_id not in PROPS_CATALOG:
        raise ValueError(f"Prop desconocido: '{prop_id}'. Disponibles: {len(PROPS_CATALOG)} props.")
    spec = PROPS_CATALOG[prop_id]
    nm = name or f"Prop_{prop_id}"
    m = _mat(f"PR4_{prop_id}", spec["col"], rough=0.72, met=spec.get("met", 0.0))
    sh = spec["shape"]

    if sh == "box":
        ob = _box(nm, spec["size"], loc=loc, mat=m)
    elif sh == "cyl":
        ob = _cyl(nm, spec["r1"], spec["r2"], spec["h"], loc=loc, mat=m)
    elif sh == "ball":
        ob = _ico(nm, spec["r"], loc=loc, mat=m, subdiv=2)
    elif sh == "pop":
        ob = _cyl(nm, 0.01, 0.01, 0.14, loc=loc, mat=_mat("PR4_Stck", (0.94, 0.94, 0.92, 1.0)))
        _ico(f"{nm}_head", 0.045, (0, 0, 0.09), m, subdiv=1, parent=ob)
    elif sh == "mic":
        ob = _cyl(nm, 0.022, 0.028, 0.22, loc=loc, mat=m)
        _ico(f"{nm}_cap", 0.042, (0, 0, 0.12), _mat("PR4_MicG", (0.68, 0.70, 0.74, 1.0), 0.35, 0.8), subdiv=1, parent=ob)
    elif sh == "mega":
        ob = _cyl(nm, 0.04, 0.14, 0.28, loc=loc, mat=m, rot=(math.pi * 0.5, 0, 0))
        _box(f"{nm}_hdl", (0.04, 0.05, 0.14), (0, -0.04, -0.10), _mat("PR4_MgW", (0.95, 0.95, 0.94, 1.0)), parent=ob)
    elif sh == "broom":
        ob = _cyl(nm, 0.022, 0.022, 1.30, loc=loc, mat=_mat("PR4_BrH", (0.62, 0.42, 0.22, 1.0)))
        _box(f"{nm}_brist", (0.34, 0.09, 0.22), (0, 0, -0.68), m, parent=ob)
    elif sh == "trip":
        ob = _cyl(nm, 0.025, 0.025, 1.35, loc=(loc[0], loc[1], loc[2] + 0.68), mat=m)
        _box(f"{nm}_ph", (0.10, 0.03, 0.18), (0, 0, 0.72), _mat("PR4_TrPh", (0.08, 0.10, 0.14, 1.0)), parent=ob)
    elif sh == "sciss":
        ob = _box(nm, (0.06, 0.02, 0.48), loc=loc, mat=_mat("PR4_ScM", (0.86, 0.88, 0.92, 1.0), 0.25, 0.9))
        _box(f"{nm}_b2", (0.06, 0.02, 0.48), (0.08, 0.02, 0.02), _mat("PR4_ScM", (0.86, 0.88, 0.92, 1.0), 0.25, 0.9), rot=(0, 0.25, 0), parent=ob)
        _box(f"{nm}_hdl", (0.18, 0.03, 0.12), (0.04, 0, -0.24), _mat("PR4_ScR", (0.86, 0.14, 0.16, 1.0)), parent=ob)
    else:
        ob = _box(nm, (0.2, 0.2, 0.2), loc=loc, mat=m)

    return ob


def attach_prop_v4(rig: dict, prop_id: str, name: str | None = None):
    """Construye el prop v4 y lo ancla a la mano/espalda del personaje con rig_vivo.attach_prop()."""
    ob = build_prop(prop_id, name=name)
    if prop_id in rig_vivo.PROP_GRIPS:
        rig_vivo.attach_prop(rig, ob, tipo=prop_id)
    return ob

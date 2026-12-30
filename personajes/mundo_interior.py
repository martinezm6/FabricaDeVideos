"""
Sistema de Pensamientos y Mundo Interior v3.0 para "El Brian" (Sección 5).

Escenario modular 3D low-poly/mid-poly facetado representando el interior de la mente
de cualquier personaje:
  - modo='sala_control' : Consola semicircular de botones, botón rojo de emergencia,
    alarmas rojas giratorias, medidor de inteligencia 3D, pantalla gigante de visión,
    computadora mental (opción `bsod=True` bloqueada!), estantería "Archivo de Excusas"
    y "Biblioteca de Recuerdos", y mesa de junta de emergencia.
  - modo='vacia'        : Sala completamente vacía (cuando el personaje se queda en blanco
    sin excusa alguna, con un único foco parpadeante y una bolita de paja/polvo).

Helper `spawn_copias_mentales()` para crear 2–5 copias independientes del personaje
con `universos_temporales.RealidadTemporal` actuando distinto al mismo tiempo
(ej. Brian Decisiones, Brian Recuerdos, Brian Pánico, Brian Dormido).
"""

import math
import bpy
import bmesh


def _mat(name, col, rough=0.78, met=0.0, em=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = col
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = met
    if em > 0 and "Emission Color" in b.inputs:
        b.inputs["Emission Color"].default_value = col
        b.inputs["Emission Strength"].default_value = em
    return m


def _box(col, name, size, loc, mat, rot=(0, 0, 0), bw=0.025, parent=None):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if bw > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(bw, min(size) * 0.35), segments=2, affect="EDGES")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    col.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = rot
    ob.data.materials.append(mat)
    if parent:
        ob.parent = parent
    return ob


def _cyl(col, name, r1, r2, h, loc, mat, rot=(0, 0, 0), segs=12, parent=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=h)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    col.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = rot
    ob.data.materials.append(mat)
    if parent:
        ob.parent = parent
    return ob


def build_mente_interior(
    origin=(260.0, 0.0, 0.0),
    modo: str = "sala_control",
    alerta_roja: bool = False,
    bsod: bool = False,
    inteligencia_pct: float = 18.0,
):
    """
    Construye el set modular del mundo interior en `origin` (sin tocar la colonia).
    Retorna `(root, collection, handles)` con referencias a la aguja del medidor,
    las alarmas y el botón de emergencia para animarlos fácilmente.
    """
    cname = f"MIND_{modo}"
    c = bpy.data.collections.get(cname) or bpy.data.collections.new(cname)
    if c.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(c)

    root = bpy.data.objects.new(f"Root_Mente_{modo}", None)
    c.objects.link(root)
    root.location = origin

    # Paleta cálida-estilizada de sala mental low-poly (o gris vacía)
    wall_c = (0.16, 0.22, 0.34, 1.0) if modo == "sala_control" else (0.76, 0.74, 0.70, 1.0)
    flr_c  = (0.24, 0.28, 0.36, 1.0) if modo == "sala_control" else (0.68, 0.66, 0.62, 1.0)
    m_wall = _mat("MIND_Wall", wall_c, 0.85)
    m_flr  = _mat("MIND_Flr",  flr_c, 0.82)
    m_met  = _mat("MIND_Met",  (0.58, 0.62, 0.68, 1.0), 0.38, 0.70)
    m_red  = _mat("MIND_Red",  (0.95, 0.14, 0.14, 1.0), 0.35, em=3.5 if alerta_roja else 0.8)
    m_yel  = _mat("MIND_Yel",  (0.98, 0.82, 0.14, 1.0), 0.45, em=1.2)
    m_grn  = _mat("MIND_Grn",  (0.16, 0.86, 0.36, 1.0), 0.40, em=1.1)
    m_blu  = _mat("MIND_Blu",  (0.16, 0.56, 0.98, 1.0), 0.30, em=1.8)
    m_bsod = _mat("MIND_BSOD", (0.04, 0.24, 0.82, 1.0), 0.25, em=2.6)
    m_wood = _mat("MIND_Wood", (0.58, 0.38, 0.20, 1.0), 0.82)
    m_pap  = _mat("MIND_Pap",  (0.94, 0.91, 0.82, 1.0), 0.88)

    w, d, h = 9.0, 8.2, 4.4
    _box(c, "mind_floor", (w, d, 0.16), (0, 0, -0.08), m_flr, bw=0.0, parent=root)
    _box(c, "mind_ceil",  (w, d, 0.16), (0, 0, h + 0.08), m_wall, bw=0.0, parent=root)
    _box(c, "mind_wBack", (w, 0.20, h), (0, d * 0.5, h * 0.5), m_wall, bw=0.0, parent=root)
    _box(c, "mind_wLeft", (0.20, d, h), (-w * 0.5, 0, h * 0.5), m_wall, bw=0.0, parent=root)
    _box(c, "mind_wRight",(0.20, d, h), ( w * 0.5, 0, h * 0.5), m_wall, bw=0.0, parent=root)

    # Iluminación propia de la sala mental
    ld = bpy.data.lights.new("MIND_Key", type="AREA")
    ld.energy = 210.0 if modo == "sala_control" else 130.0
    ld.color = (1.0, 0.72, 0.72) if alerta_roja else (0.94, 0.96, 1.0)
    ld.size = 3.8
    lo = bpy.data.objects.new("MIND_Key", ld)
    c.objects.link(lo)
    lo.location = (origin[0], origin[1] - 1.2, origin[2] + 3.9)
    lo.rotation_euler = (0.25, 0.0, 0.0)

    handles = {"key_light": lo}

    if modo == "vacia":
        # Sala completamente vacía salvo una bolita de polvo/paja al centro
        m_dust = _mat("MIND_Dust", (0.76, 0.64, 0.44, 1.0), 0.95)
        for i, (dx, dz) in enumerate(((0.0, 0.24), (0.14, 0.20), (-0.12, 0.28))):
            _cyl(c, f"mind_tumble_{i}", 0.18, 0.15, 0.22, (dx, 0.5, dz), m_dust, rot=(i * 0.8, i * 0.6, 0), segs=7, parent=root)
        return root, c, handles

    # 1. Pantalla gigante de visión (lo que el personaje está viendo)
    _box(c, "mind_scr_frame", (4.6, 0.18, 2.3), (0.0, 3.85, 2.65), m_met, bw=0.04, parent=root)
    _box(c, "mind_scr_panel", (4.2, 0.08, 1.95), (0.0, 3.74, 2.65), m_bsod if bsod else m_blu, bw=0.01, parent=root)

    # 2. Consola de control con botones de colores + BOTÓN GIGANTE DE EMERGENCIA
    _box(c, "mind_console", (4.2, 1.15, 1.02), (0.0, 1.55, 0.51), m_met, bw=0.05, parent=root)
    btn_mats = (m_grn, m_yel, m_blu, m_red)
    for i in range(8):
        bx = -1.55 + i * 0.44
        _cyl(c, f"mind_btn_{i}", 0.09, 0.09, 0.08, (bx, 1.35, 1.06), btn_mats[i % len(btn_mats)], segs=8, parent=root)
    btn_emerg = _cyl(c, "mind_btn_emerg", 0.22, 0.20, 0.16, (0.0, 1.72, 1.10), m_red, segs=12, parent=root)
    handles["boton_emergencia"] = btn_emerg

    # 3. Alarmas rojas superiores (izquierda y derecha de la pantalla)
    al_l = _cyl(c, "mind_alarm_L", 0.18, 0.14, 0.28, (-2.65, 3.80, 3.65), m_red, segs=10, parent=root)
    al_r = _cyl(c, "mind_alarm_R", 0.18, 0.14, 0.28, ( 2.65, 3.80, 3.65), m_red, segs=10, parent=root)
    handles["alarmas"] = (al_l, al_r)

    # 4. Medidor de inteligencia 3D en pared izquierda (barra que sube/baja)
    _box(c, "mind_iq_bg", (0.14, 1.55, 1.95), (-4.32, 1.6, 2.35), m_met, bw=0.02, parent=root)
    frac = max(0.05, min(1.0, inteligencia_pct / 100.0))
    iq_bar = _box(c, "mind_iq_bar", (0.16, 0.45, 1.55 * frac), (-4.24, 1.6, 1.55 + 0.77 * frac), m_grn if frac > 0.45 else m_red, bw=0.01, parent=root)
    handles["medidor_iq"] = iq_bar

    # 5. Estantería derecha: "Biblioteca de Recuerdos" & "Archivo de Excusas"
    _box(c, "mind_shelf", (0.65, 2.8, 2.8), (4.05, 1.8, 1.4), m_wood, bw=0.02, parent=root)
    folder_mats = (m_yel, m_red, m_blu, m_grn, m_pap)
    for rz in (0.75, 1.45, 2.15):
        for j in range(5):
            _box(c, f"mind_arch_{rz:.1f}_{j}", (0.42, 0.36, 0.42), (3.86, 0.8 + j * 0.48, rz), folder_mats[(j + int(rz * 2)) % len(folder_mats)], bw=0.01, parent=root)

    # 6. Computadora mental (a un costado de la consola)
    _box(c, "mind_pc_mon", (0.92, 0.55, 0.72), (-2.65, 1.65, 1.38), m_met, rot=(0, 0, -0.35), bw=0.03, parent=root)
    _box(c, "mind_pc_scr", (0.76, 0.08, 0.56), (-2.55, 1.42, 1.38), m_bsod if bsod else m_grn, rot=(0, 0, -0.35), bw=0.01, parent=root)
    _box(c, "mind_pc_dsk", (1.25, 0.85, 0.98), (-2.65, 1.65, 0.49), m_wood, rot=(0, 0, -0.35), bw=0.02, parent=root)

    return root, c, handles


def spawn_copias_mentales(realidad_temporal, char_id: str, origin=(260.0, 0.0, 0.0), roles=None):
    """
    Crea copias independientes de un personaje dentro de `realidad_temporal` para actuar
    simultáneamente en la Sala de Control Mental (se eliminan automáticamente al salir de la realidad).
    """
    if roles is None:
        roles = [
            {"alias": f"{char_id}_Mente_Jefe",      "loc": (origin[0] + 0.0,  origin[1] + 0.35, origin[2]), "scale": 0.86, "emocion": "reclamar"},
            {"alias": f"{char_id}_Mente_Panico",    "loc": (origin[0] - 1.45, origin[1] + 0.55, origin[2]), "scale": 0.84, "emocion": "reaccion_exagerada"},
            {"alias": f"{char_id}_Mente_Recuerdos", "loc": (origin[0] + 1.55, origin[1] + 0.65, origin[2]), "scale": 0.84, "emocion": "confusion"},
            {"alias": f"{char_id}_Mente_Dormido",   "loc": (origin[0] - 2.30, origin[1] - 0.80, origin[2]), "scale": 0.82, "emocion": "tener_sueno"},
        ]
    copias = []
    for item in roles:
        rg = realidad_temporal.duplicar_personaje(
            char_id, item["alias"], loc=item["loc"], scale_mult=item.get("scale", 0.85), do_rig=True
        )
        copias.append({"alias": item["alias"], "rig": rg, "loc": item["loc"], "emocion": item.get("emocion", "reposo")})
    return copias

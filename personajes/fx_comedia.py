"""
Efectos comicos 3D/2D reutilizables para la serie "El Brian":
  - Gota de sudor anime/comedia (panico / pena)
  - Signos flotantes (! y ?) sobre la cabeza
  - Nube de polvo low-poly (al arrancar a correr o frenar)
"""
import math
import bpy
import bmesh


def _mk_mat(name, color, roughness=0.25, emission=0.0):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Roughness"].default_value = roughness
    if emission > 0 and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = color
        bsdf.inputs["Emission Strength"].default_value = emission
    return mat


def _link(name, bm, loc, mat, parent=None):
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


def add_gota_sudor(name="FX_Sudor", loc=(0, 0, 2.3), parent=None):
    """Gota azul brillante de nervios/panico junto a la sien."""
    m = _mk_mat("FX_Mat_Sudor", (0.22, 0.72, 1.0, 1.0), roughness=0.12, emission=0.4)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.075, radius2=0.01, depth=0.20)
    return _link(name, bm, loc, m, parent=parent)


def add_signo_exclamacion(name="FX_Alert", loc=(0, 0, 2.95), parent=None):
    """Signo '!' amarillo brillante sobre la cabeza (sorpresa/descubierto)."""
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    root.location = loc
    if parent:
        root.parent = parent
    m = _mk_mat("FX_Mat_Alert", (1.0, 0.84, 0.12, 1.0), roughness=0.3, emission=0.8)
    bm1 = bmesh.new()
    bmesh.ops.create_cube(bm1, size=1.0)
    bmesh.ops.scale(bm1, vec=(0.09, 0.09, 0.34), verts=bm1.verts)
    _link(f"{name}_bar", bm1, (0, 0, 0.24), m, parent=root)
    bm2 = bmesh.new()
    bmesh.ops.create_icosphere(bm2, subdivisions=1, radius=0.06)
    _link(f"{name}_dot", bm2, (0, 0, 0.0), m, parent=root)
    return root


def add_nube_polvo(name="FX_Polvo", loc=(0, 0, 0.2)):
    """Nube de polvo low-poly para arranques rapidos o caidas."""
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    root.location = loc
    m = _mk_mat("FX_Mat_Polvo", (0.86, 0.82, 0.74, 1.0), roughness=0.95)
    for i, (dx, dy, dz, r) in enumerate(((0, 0, 0.12, 0.24), (-0.22, 0.08, 0.08, 0.17), (0.20, -0.06, 0.10, 0.18))):
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r)
        _link(f"{name}_p{i}", bm, (dx, dy, dz), m, parent=root)
    return root


def add_signo_interrogacion(name="FX_Question", loc=(0, 0, 2.95), parent=None):
    """Signo '?' azul/celeste estilizado low-poly sobre la cabeza (duda/confusión)."""
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    root.location = loc
    if parent:
        root.parent = parent
    m = _mk_mat("FX_Mat_Q", (0.22, 0.78, 1.0, 1.0), roughness=0.3, emission=0.8)
    segs = [((0.20, 0.08, 0.08), (0.0, 0, 0.42)), ((0.08, 0.08, 0.14), (0.08, 0, 0.32)),
            ((0.14, 0.08, 0.08), (0.03, 0, 0.24)), ((0.08, 0.08, 0.12), (0.0, 0, 0.16))]
    for i, (sz, lc) in enumerate(segs):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=sz, verts=bm.verts)
        _link(f"{name}_s{i}", bm, lc, m, parent=root)
    bm2 = bmesh.new()
    bmesh.ops.create_icosphere(bm2, subdivisions=1, radius=0.055)
    _link(f"{name}_dot", bm2, (0, 0, 0.0), m, parent=root)
    return root


def add_lineas_sorpresa(name="FX_Sorpresa", loc=(0, 0, 2.75), parent=None):
    """3 rayos radiales estilizados de sorpresa junto a la cabeza."""
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    root.location = loc
    if parent:
        root.parent = parent
    m = _mk_mat("FX_Mat_Sorp", (1.0, 0.88, 0.20, 1.0), roughness=0.25, emission=0.9)
    for i, (ang, dx, dz) in enumerate(((-0.45, -0.26, 0.10), (0.0, 0.0, 0.24), (0.45, 0.26, 0.10))):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(0.05, 0.05, 0.26), verts=bm.verts)
        ob = _link(f"{name}_r{i}", bm, (dx, 0, dz), m, parent=root)
        ob.rotation_euler = (0.0, ang, 0.0)
    return root


def add_estrellas_comicas(name="FX_Estrellas", loc=(0, 0, 2.85), parent=None):
    """3 estrellas/diamantes low-poly orbitando sobre la cabeza (golpe o mareo leve)."""
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    root.location = loc
    if parent:
        root.parent = parent
    m = _mk_mat("FX_Mat_Star", (1.0, 0.84, 0.10, 1.0), roughness=0.22, emission=1.1)
    for i in range(3):
        ang = i * (2.0 * math.pi / 3.0)
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.085)
        bmesh.ops.scale(bm, vec=(1.0, 0.45, 1.0), verts=bm.verts)
        _link(f"{name}_st{i}", bm, (math.cos(ang) * 0.34, math.sin(ang) * 0.34, 0.0), m, parent=root)
    return root


def add_indicador_confusion(name="FX_Confusion", loc=(0, 0, 2.95), parent=None):
    """Espiral/anillo quebrado low-poly de confusión."""
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    root.location = loc
    if parent:
        root.parent = parent
    m = _mk_mat("FX_Mat_Conf", (0.96, 0.46, 0.18, 1.0), roughness=0.35, emission=0.7)
    for i in range(6):
        ang = i * 0.85
        r = 0.08 + i * 0.042
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(0.06, 0.06, 0.06), verts=bm.verts)
        _link(f"{name}_c{i}", bm, (math.cos(ang) * r, 0.0, math.sin(ang) * r), m, parent=root)
    return root


# -------------------- EXPANSIÓN V3.0 (Sección 4: 17 Efectos de Reacción) --------------------

def add_triple_interrogacion(name="FX_TripleQ", loc=(0, 0, 3.05), parent=None):
    """Triple signo '???' escalonado sobre la cabeza para desconcierto absoluto."""
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    root.location = loc
    if parent:
        root.parent = parent
    for i, (dx, dz, sc, ang) in enumerate(((-0.34, -0.05, 0.78, 0.22), (0.0, 0.06, 0.96, 0.0), (0.34, -0.05, 0.78, -0.22))):
        q = add_signo_interrogacion(f"{name}_q{i}", loc=(dx, 0.0, dz), parent=root)
        q.scale = (sc, sc, sc)
        q.rotation_euler = (0.0, ang, 0.0)
    return root


def add_lineas_preocupacion(name="FX_Preocupacion", loc=(0, -0.35, 2.52), parent=None):
    """Líneas verticales azuladas de agobio/estrés cayendo sobre la frente."""
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    root.location = loc
    if parent:
        root.parent = parent
    m = _mk_mat("FX_Mat_Gloom", (0.18, 0.28, 0.56, 1.0), roughness=0.45, emission=0.35)
    for i, dx in enumerate((-0.24, -0.12, 0.0, 0.12, 0.24)):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(0.025, 0.025, 0.30 + (i % 2) * 0.08), verts=bm.verts)
        _link(f"{name}_g{i}", bm, (dx, 0.0, 0.0), m, parent=root)
    return root


def add_lineas_velocidad(name="FX_Velocidad", loc=(0, 0.3, 1.4), yaw=0.0, parent=None):
    """Líneas cinéticas horizontales de velocidad detrás de un personaje que corre."""
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    root.location = loc
    root.rotation_euler = (0.0, 0.0, yaw)
    if parent:
        root.parent = parent
    m = _mk_mat("FX_Mat_Spd", (0.98, 0.98, 0.96, 1.0), roughness=0.25, emission=1.1)
    for i, (dx, dz, ln) in enumerate(((-0.55, 0.55, 1.1), (-0.75, 0.10, 1.45), (-0.50, -0.35, 0.95), (-0.85, -0.70, 1.25))):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(ln, 0.03, 0.035), verts=bm.verts)
        _link(f"{name}_s{i}", bm, (dx, 0.0, dz), m, parent=root)
    return root


def add_lineas_impacto(name="FX_Impacto", loc=(0, 0, 1.6), parent=None):
    """Rayos radiales blancos/amarillos de golpe o revelación brusca."""
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    root.location = loc
    if parent:
        root.parent = parent
    m = _mk_mat("FX_Mat_Imp", (1.0, 0.94, 0.32, 1.0), roughness=0.2, emission=1.4)
    for i in range(8):
        ang = i * (2.0 * math.pi / 8.0)
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.04, radius2=0.005, depth=0.45)
        ob = _link(f"{name}_i{i}", bm, (math.cos(ang) * 0.42, 0.0, math.sin(ang) * 0.42), m, parent=root)
        ob.rotation_euler = (0.0, ang - math.pi * 0.5, 0.0)
    return root


def set_ojos_reaccion(rig: dict, modo: str = "normal", frame: int | None = None):
    """
    Altera escala de ojos y pupilas para comedia visual:
      - 'normal'            : escala 1.0
      - 'ojos_abiertos'     : ojos exageradamente abiertos (1.42x)
      - 'pupilas_reducidas' : pupilas diminutas de pánico/shock (0.45x)
      - 'mirada_perdida'    : pupilas ligeramente separadas mirando al vacío
    """
    nm = rig["root"].name
    ew_s = 1.42 if modo == "ojos_abiertos" else 1.0
    ep_s = 0.45 if modo == "pupilas_reducidas" else (0.75 if modo == "mirada_perdida" else 1.0)
    for k in ("eWL", "eWR", "ewL", "ewR"):
        ob = bpy.data.objects.get(f"{nm}_{k}")
        if ob:
            ob.scale = (ew_s, ew_s, ew_s)
            if frame is not None:
                ob.keyframe_insert(data_path="scale", frame=frame)
    for idx, k in enumerate(("ePL", "ePR", "epL", "epR")):
        ob = bpy.data.objects.get(f"{nm}_{k}")
        if ob:
            ob.scale = (ep_s, ep_s, ep_s)
            if frame is not None:
                ob.keyframe_insert(data_path="scale", frame=frame)


def add_sombra_rostro(rig: dict, name="FX_SombraRostro", intensidad: float = 0.85):
    """Crea una visera/velo sombreado oscuro sobre la frente y ojos (efecto shock dramático)."""
    p_head = rig.get("head") or rig.get("pHead") or rig["root"]
    m = _mk_mat(f"{name}_mat", (0.02, 0.02, 0.05, 1.0), roughness=0.95)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(0.74, 0.14, 0.26), verts=bm.verts)
    return _link(name, bm, (0.0, -0.37, 0.44), m, parent=p_head)


def set_color_facial_temporal(rig: dict, tono: str = "sonrojo"):
    """
    Cambia temporalmente el tinte facial (usar dentro de RealidadTemporal para revertir limpio):
      - 'sonrojo' : rojo vergüenza
      - 'palido'  : pálido susto/pánico
      - 'morado'  : aguantando la respiración/coraje
      - 'verde'   : mareo/asco cómico
    """
    nm = rig["root"].name
    head = bpy.data.objects.get(f"{nm}_head")
    if head is None or not head.data.materials:
        return None
    pal = {
        "sonrojo": (0.78, 0.24, 0.20, 1.0),
        "palido":  (0.86, 0.84, 0.80, 1.0),
        "morado":  (0.46, 0.28, 0.56, 1.0),
        "verde":   (0.46, 0.68, 0.36, 1.0),
    }
    col = pal.get(tono, pal["sonrojo"])
    m = head.data.materials[0]
    if m and m.use_nodes:
        bsdf = m.node_tree.nodes.get("Principled BSDF")
        if bsdf:
            bsdf.inputs["Base Color"].default_value = col
    return col


def add_fondo_dramatico(name="FX_FondoDramatico", tipo: str = "oscuro", loc=(0.0, 1.6, 1.6), yaw=0.0):
    """
    Coloca un telón/fondo dramático 3D detrás del personaje:
      - 'oscuro' : fondo negro absoluto de revelación/culpa
      - 'blanco' : fondo blanco de sorpresa total
      - 'radial' : fondo radial naranja/amarillo de revelación estilo anime/cómic
    """
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    root.location = loc
    root.rotation_euler = (0.0, 0.0, yaw)
    if tipo == "oscuro":
        m = _mk_mat("FX_BgDark", (0.01, 0.01, 0.015, 1.0), roughness=1.0)
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(8.5, 0.08, 12.0), verts=bm.verts)
        _link(f"{name}_plane", bm, (0, 0, 0), m, parent=root)
    elif tipo == "blanco":
        m = _mk_mat("FX_BgWhite", (0.98, 0.98, 0.97, 1.0), roughness=0.9, emission=1.15)
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(8.5, 0.08, 12.0), verts=bm.verts)
        _link(f"{name}_plane", bm, (0, 0, 0), m, parent=root)
    else:
        m_bg = _mk_mat("FX_BgRad1", (0.96, 0.56, 0.08, 1.0), roughness=0.8, emission=0.95)
        m_ry = _mk_mat("FX_BgRad2", (1.00, 0.88, 0.22, 1.0), roughness=0.8, emission=1.25)
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(8.5, 0.08, 12.0), verts=bm.verts)
        _link(f"{name}_plane", bm, (0, 0.05, 0), m_bg, parent=root)
        for i in range(12):
            ang = i * (2.0 * math.pi / 12.0)
            bm2 = bmesh.new()
            bmesh.ops.create_cone(bm2, cap_ends=True, segments=4, radius1=0.35, radius2=0.04, depth=5.2)
            ob = _link(f"{name}_ray{i}", bm2, (math.cos(ang) * 2.1, -0.02, math.sin(ang) * 2.1), m_ry, parent=root)
            ob.rotation_euler = (0.0, ang - math.pi * 0.5, 0.0)
    return root


def apply_temblor_comico(rig: dict, base_loc, frame: int, intensidad: float = 0.045):
    """Aplica vibración corporal rápida de susto/nerviosismo en el frame indicado."""
    dx = intensidad * math.sin(frame * 2.8)
    dy = intensidad * 0.5 * math.cos(frame * 3.5)
    ob = rig["root"]
    ob.location = (base_loc[0] + dx, base_loc[1] + dy, base_loc[2])
    ob.keyframe_insert(data_path="location", frame=frame)

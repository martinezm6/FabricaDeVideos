"""
Sistema modular de mangas, variedad de ropa, jerseys oficiales por equipo Liga MX
y uniformes escolares de la CDMX (Secundaria Diurna y CONALEP) para "El Brian".

Diseñado 100% en estilo low-poly/mid-poly facetado con bevel suave y totalmente
compatible con rig_vivo.py v2.1 (codos pEL/pER, rodillas pKL/pKR, hombros pAL/pAR).
"""

import math
import bpy
import bmesh


def _mat(name, col, rough=0.84, met=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    if b:
        b.inputs["Base Color"].default_value = col
        b.inputs["Roughness"].default_value = rough
        b.inputs["Metallic"].default_value = met
    return m


def _bm_box(name, size, loc, mat, rot=(0.0, 0.0, 0.0), bw=0.025, parent=None):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if bw > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(bw, min(size) * 0.35), segments=2, affect="EDGES")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = rot
    ob.data.materials.append(mat)
    if parent:
        ob.parent = parent
    return ob


def _bm_skirt(name, w_top, d_top, w_bot, d_bot, height, loc, mat, parent=None):
    """Falda trapecial facetada low-poly que envuelve cadera/muslos sin romper la caminata."""
    bm = bmesh.new()
    segs = 12
    ht = height * 0.5
    ring_t = []
    ring_b = []
    for i in range(segs):
        a = (i / segs) * 2.0 * math.pi
        ca, sa = math.cos(a), math.sin(a)
        ring_t.append(bm.verts.new((ca * w_top * 0.5, sa * d_top * 0.5, ht)))
        ring_b.append(bm.verts.new((ca * w_bot * 0.5, sa * d_bot * 0.5, -ht)))
    for i in range(segs):
        j = (i + 1) % segs
        bm.faces.new((ring_t[i], ring_t[j], ring_b[j], ring_b[i]))
    bm.faces.new(ring_t)
    bm.faces.new(list(reversed(ring_b)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.015, segments=1, affect="EDGES")
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    ob.location = loc
    ob.data.materials.append(mat)
    if parent:
        ob.parent = parent
    return ob


# ---------------------------------------------------------------------------
# 1. EQUIPOS OFICIALES LIGA MX POR PERSONAJE (coinciden con universo_canon.json)
# ---------------------------------------------------------------------------
EQUIPOS_PERSONAJES = {
    "ElBrian":        "America",
    "Mama":           "America",
    "DonRicardo":     "America",
    "Ximena":         "America",
    "ElKevin":        "Pumas",
    "TioRafa":        "Pumas",
    "DonaLety":       "CruzAzul",
    "DonChepe":       "CruzAzul",
    "DonaMeche":      "CruzAzul",
    "AbueLupita":     "CruzAzul",
    "ElGuero":        "Santos",
    "ElMike":         "Chivas",
    "DonTono":        "Chivas",
    "TioBeto":        "Chivas",
    "LaChayo":        "Toluca",
    # Resto de vecinos / callejón -> Selección Mexicana por defecto
    "ElSanti":        "SeleccionMX",
    "LaValeria":      "SeleccionMX",
    "LaYuli":         "SeleccionMX",
    "MaestraVero":    "SeleccionMX",
    "SenoraPatricia": "SeleccionMX",
    "DonBeto":        "SeleccionMX",
    "ElFlaco":        "SeleccionMX",
    "ElChuy":         "SeleccionMX",
    "ElGuicho":       "SeleccionMX",
}

EQUIPOS_PALETA = {
    "America": {
        "nombre": "Club América",
        "base":   (0.96, 0.80, 0.14, 1.0),  # amarillo crema Águilas
        "accent": (0.07, 0.15, 0.38, 1.0),  # azul marino
        "accent2":(0.80, 0.12, 0.14, 1.0),  # rojo
        "shorts": (0.07, 0.15, 0.38, 1.0),
        "style":  "america_v",
    },
    "Pumas": {
        "nombre": "Pumas UNAM",
        "base":   (0.94, 0.93, 0.90, 1.0),  # blanco universitario
        "accent": (0.06, 0.15, 0.38, 1.0),  # azul marino UNAM
        "accent2":(0.84, 0.66, 0.16, 1.0),  # oro UNAM
        "shorts": (0.06, 0.15, 0.38, 1.0),
        "style":  "pumas_emblem",
    },
    "CruzAzul": {
        "nombre": "Cruz Azul",
        "base":   (0.07, 0.30, 0.78, 1.0),  # azul rey máquina
        "accent": (0.94, 0.94, 0.92, 1.0),  # blanco
        "accent2":(0.82, 0.12, 0.14, 1.0),  # rojo
        "shorts": (0.94, 0.94, 0.92, 1.0),
        "style":  "cruz_azul",
    },
    "Santos": {
        "nombre": "Santos Laguna",
        "base":   (0.06, 0.44, 0.24, 1.0),  # verde lagunero
        "accent": (0.93, 0.93, 0.90, 1.0),  # franjas horizontales blancas
        "accent2":(0.94, 0.76, 0.16, 1.0),  # escudo dorado
        "shorts": (0.06, 0.44, 0.24, 1.0),
        "style":  "santos_hstripes",
    },
    "Chivas": {
        "nombre": "Chivas Guadalajara",
        "base":   (0.80, 0.12, 0.14, 1.0),  # rojo rojiblanco
        "accent": (0.94, 0.94, 0.92, 1.0),  # franjas verticales blancas
        "accent2":(0.08, 0.18, 0.44, 1.0),  # cuello/puños azul marino
        "shorts": (0.08, 0.18, 0.44, 1.0),
        "style":  "chivas_vstripes",
    },
    "Toluca": {
        "nombre": "Diablos Rojos del Toluca",
        "base":   (0.82, 0.10, 0.14, 1.0),  # rojo escarlata
        "accent": (0.94, 0.94, 0.92, 1.0),  # blanco
        "accent2":(0.92, 0.76, 0.16, 1.0),  # dorado escudo
        "shorts": (0.82, 0.10, 0.14, 1.0),
        "style":  "toluca_red",
    },
    "SeleccionMX": {
        "nombre": "Selección Mexicana",
        "base":   (0.05, 0.42, 0.22, 1.0),  # verde bandera
        "accent": (0.94, 0.94, 0.92, 1.0),  # blanco
        "accent2":(0.80, 0.12, 0.14, 1.0),  # rojo
        "shorts": (0.94, 0.94, 0.92, 1.0),
        "style":  "tri_mx",
    },
}

# Personajes femeninos (para falda escolar gris tableada opcional en uniforme escolar)
PERSONAJES_FEMENINOS = {
    "LaChayo", "Ximena", "LaValeria", "LaYuli",
    "DonaLety", "Mama", "DonaMeche", "AbueLupita", "MaestraVero", "SenoraPatricia",
}


# ---------------------------------------------------------------------------
# 2. CONSTRUCTORES BASE (usados por build_lineup.py, build_nuevos_5.py, build_nuevos_7_canon.py)
#    Se colocan en coordenadas de root ANTES de rig_vivo() para que rig_vivo() emparente:
#      _slvU_* -> pAL/pAR (hombro/brazo superior)
#      _slvF_*, _cuff_* -> pEL/pER (codo/antebrazo)
#      _pleg_*, _sock_* -> pKL/pKR (rodilla/pantorrilla)
#      _collar, _skirt, _card*, _jkt*, _btns, _strp* -> pTorso
# ---------------------------------------------------------------------------
def add_base_sleeves(root, name, sleeve_style, mat_sleeve, mat_cuff=None, arm_x=0.43):
    """Agrega mangas estilizadas (short | puff | rolled | long | straps | none) antes de rig_vivo()."""
    if not sleeve_style or sleeve_style == "none":
        return []
    created = []
    mc = mat_cuff if mat_cuff is not None else mat_sleeve

    if sleeve_style == "straps":
        # Tirantes de vestido de verano (ej. Valeria)
        for side, sx in (("L", -0.22), ("R", 0.22)):
            created.append(_bm_box(f"{name}_strp_{side}", (0.085, 0.42, 0.12), (sx, 0.0, 1.80), mat_sleeve, bw=0.015, parent=root))
        return created

    for side, sx in (("L", -arm_x), ("R", arm_x)):
        if sleeve_style == "short":
            created.append(_bm_box(f"{name}_slvU_{side}", (0.23, 0.24, 0.22), (sx, 0.0, 1.64), mat_sleeve, bw=0.035, parent=root))
            if mat_cuff is not None:
                created.append(_bm_box(f"{name}_slvU2_{side}", (0.24, 0.25, 0.045), (sx, 0.0, 1.545), mc, bw=0.01, parent=root))
        elif sleeve_style == "puff":
            created.append(_bm_box(f"{name}_slvU_{side}", (0.265, 0.265, 0.23), (sx, 0.0, 1.64), mat_sleeve, bw=0.055, parent=root))
        elif sleeve_style == "rolled":
            created.append(_bm_box(f"{name}_slvU_{side}", (0.225, 0.235, 0.295), (sx, 0.0, 1.60), mat_sleeve, bw=0.035, parent=root))
            created.append(_bm_box(f"{name}_slvF_{side}", (0.215, 0.225, 0.155), (sx, 0.0, 1.40), mat_sleeve, bw=0.03, parent=root))
            created.append(_bm_box(f"{name}_cuff_{side}", (0.238, 0.248, 0.055), (sx, 0.0, 1.325), mc, bw=0.015, parent=root))
        elif sleeve_style == "long":
            created.append(_bm_box(f"{name}_slvU_{side}", (0.225, 0.235, 0.295), (sx, 0.0, 1.60), mat_sleeve, bw=0.035, parent=root))
            created.append(_bm_box(f"{name}_slvF_{side}", (0.215, 0.225, 0.275), (sx, 0.0, 1.345), mat_sleeve, bw=0.03, parent=root))
            created.append(_bm_box(f"{name}_cuff_{side}", (0.230, 0.240, 0.050), (sx, 0.0, 1.215), mc, bw=0.012, parent=root))
    return created


def add_base_bottoms(root, name, pants_style, mat_pants, leg_x=0.19):
    """Agrega pantalón largo (`long`) o falda (`skirt`) en coordenadas de root antes de rig_vivo()."""
    if not pants_style or pants_style in ("shorts", "dress"):
        return []
    created = []
    if pants_style == "long":
        for side, sx in (("L", -leg_x), ("R", leg_x)):
            created.append(_bm_box(f"{name}_pleg_{side}", (0.265, 0.285, 0.40), (sx, 0.0, 0.395), mat_pants, bw=0.04, parent=root))
    elif pants_style == "skirt":
        created.append(_bm_skirt(f"{name}_skirt", 0.70, 0.44, 0.84, 0.56, 0.62, (0.0, 0.0, 0.80), mat_pants, parent=root))
    return created


def add_torso_detail(root, name, detail_style, mat_main, mat_accent=None, mat_inner=None):
    """Agrega variaciones de prendas en el torso (cuello camisero, polo, cárdigan, chamarra abierta, cuello redondo)."""
    if not detail_style or detail_style == "none":
        return []
    created = []
    m_acc = mat_accent or mat_main
    m_in = mat_inner or _mat(f"{name}_inW", (0.93, 0.92, 0.89, 1.0), 0.84)

    if detail_style == "collar_buttons":
        created.append(_bm_box(f"{name}_collar", (0.34, 0.26, 0.085), (0.0, -0.04, 1.825), m_acc, bw=0.015, parent=root))
        created.append(_bm_box(f"{name}_plack", (0.06, 0.03, 0.58), (0.0, -0.205, 1.50), m_acc, bw=0.008, parent=root))
        m_bt = _mat(f"{name}_btnm", (0.92, 0.90, 0.86, 1.0), 0.45)
        for i, bz in enumerate((1.68, 1.54, 1.40, 1.26)):
            created.append(_bm_box(f"{name}_btn{i}", (0.032, 0.025, 0.032), (0.0, -0.218, bz), m_bt, bw=0.005, parent=root))
    elif detail_style == "polo_collar":
        created.append(_bm_box(f"{name}_collar", (0.34, 0.27, 0.085), (0.0, -0.04, 1.825), m_acc, bw=0.015, parent=root))
        created.append(_bm_box(f"{name}_plack", (0.075, 0.035, 0.22), (0.0, -0.205, 1.69), m_acc, bw=0.008, parent=root))
    elif detail_style == "crew_neck":
        created.append(_bm_box(f"{name}_collar", (0.30, 0.28, 0.065), (0.0, -0.02, 1.82), m_acc, bw=0.015, parent=root))
    elif detail_style == "cardigan":
        # Cárdigan abierto con frente blanco y botones
        created.append(_bm_box(f"{name}_cardIn", (0.26, 0.04, 0.66), (0.0, -0.195, 1.48), m_in, bw=0.01, parent=root))
        created.append(_bm_box(f"{name}_cardL", (0.22, 0.43, 0.70), (-0.23, -0.005, 1.47), mat_main, bw=0.04, parent=root))
        created.append(_bm_box(f"{name}_cardR", (0.22, 0.43, 0.70), ( 0.23, -0.005, 1.47), mat_main, bw=0.04, parent=root))
        m_bt = _mat(f"{name}_cbtn", (0.22, 0.16, 0.26, 1.0), 0.45)
        for i, bz in enumerate((1.62, 1.46, 1.30)):
            created.append(_bm_box(f"{name}_btn{i}", (0.036, 0.03, 0.036), (-0.13, -0.22, bz), m_bt, bw=0.006, parent=root))
    elif detail_style == "jacket_open":
        # Chamarra/sudadera abierta con playera interior contrastante y cuello alto
        created.append(_bm_box(f"{name}_jktIn", (0.28, 0.045, 0.64), (0.0, -0.195, 1.48), m_in, bw=0.01, parent=root))
        created.append(_bm_box(f"{name}_jktL", (0.22, 0.435, 0.71), (-0.235, -0.005, 1.48), mat_main, bw=0.045, parent=root))
        created.append(_bm_box(f"{name}_jktR", (0.22, 0.435, 0.71), ( 0.235, -0.005, 1.48), mat_main, bw=0.045, parent=root))
        created.append(_bm_box(f"{name}_collar", (0.36, 0.30, 0.10), (0.0, 0.01, 1.83), m_acc, bw=0.02, parent=root))
    return created


# ---------------------------------------------------------------------------
# 3. OVERLAYS DINÁMICOS PARA VARIANTES TEMPORALES (sobre personajes ya riggeados!)
#    Todos los objetos creados llevan "_varov_" en su nombre para eliminarse
#    instantáneamente en restaurar_ropa_base().
# ---------------------------------------------------------------------------
def _get_pivots(root_obj):
    nm = root_obj.name
    is_homeless = (bpy.data.objects.get(f"{nm}_belt") is not None)
    return {
        "nm": nm,
        "is_homeless": is_homeless,
        "pTorso": bpy.data.objects.get(f"{nm}_pTorso"),
        "pAL": bpy.data.objects.get(f"{nm}_pAL"),
        "pAR": bpy.data.objects.get(f"{nm}_pAR"),
        "pEL": bpy.data.objects.get(f"{nm}_pEL"),
        "pER": bpy.data.objects.get(f"{nm}_pER"),
        "pLL": bpy.data.objects.get(f"{nm}_pLL"),
        "pLR": bpy.data.objects.get(f"{nm}_pLR"),
        "pKL": bpy.data.objects.get(f"{nm}_pKL"),
        "pKR": bpy.data.objects.get(f"{nm}_pKR"),
    }


def _place_on_pivot(name, size, root_loc, mat, piv, root_obj, rot=(0.0, 0.0, 0.0), bw=0.02):
    """Crea una caja en coordenadas locales del pivote (o de root si no está riggeado)."""
    if piv is not None:
        # Calcular posición de pivote en espacio de root (considerando jerarquía pTorso -> pAL -> pEL)
        p_root = _pivot_in_root(piv, root_obj)
        loc = (root_loc[0] - p_root[0], root_loc[1] - p_root[1], root_loc[2] - p_root[2])
        return _bm_box(name, size, loc, mat, rot=rot, bw=bw, parent=piv)
    return _bm_box(name, size, root_loc, mat, rot=rot, bw=bw, parent=root_obj)


def _pivot_in_root(piv, root_obj):
    x = y = z = 0.0
    cur = piv
    while cur is not None and cur != root_obj:
        x += cur.location.x
        y += cur.location.y
        z += cur.location.z
        cur = cur.parent
    return (x, y, z)


def clear_variant_overlays(root_obj):
    """Elimina toda geometría temporal de variantes (_varov_) perteneciente a root_obj."""
    nm = root_obj.name
    prefix = f"{nm}_varov_"
    to_del = [o for o in list(root_obj.children_recursive) if o.name.startswith(prefix)]
    for o in to_del:
        bpy.data.objects.remove(o, do_unlink=True)


def add_variant_sleeves(root_obj, style, mat_sleeve, mat_cuff=None):
    """Agrega mangas dinámicas temporales (_varov_) sobre un personaje ya riggeado o estático."""
    p = _get_pivots(root_obj)
    nm = p["nm"]
    if p["is_homeless"]:
        # Los del callejón ya tienen manga larga geométrica en uarm/farm; solo recolorar
        return []
    mc = mat_cuff if mat_cuff is not None else mat_sleeve
    out = []
    for side, sx, pA, pE in (("L", -0.43, p["pAL"], p["pEL"]), ("R", 0.43, p["pAR"], p["pER"])):
        if style == "short":
            out.append(_place_on_pivot(f"{nm}_varov_slvU_{side}", (0.245, 0.255, 0.23), (sx, 0.0, 1.64), mat_sleeve, pA, root_obj, bw=0.035))
            if mat_cuff is not None:
                out.append(_place_on_pivot(f"{nm}_varov_slvU2_{side}", (0.255, 0.265, 0.048), (sx, 0.0, 1.545), mc, pA, root_obj, bw=0.01))
        elif style == "long":
            out.append(_place_on_pivot(f"{nm}_varov_slvU_{side}", (0.242, 0.252, 0.30), (sx, 0.0, 1.60), mat_sleeve, pA, root_obj, bw=0.035))
            out.append(_place_on_pivot(f"{nm}_varov_slvF_{side}", (0.232, 0.242, 0.28), (sx, 0.0, 1.345), mat_sleeve, pE, root_obj, bw=0.03))
            out.append(_place_on_pivot(f"{nm}_varov_cuff_{side}", (0.248, 0.258, 0.055), (sx, 0.0, 1.215), mc, pE, root_obj, bw=0.012))
    return out


def add_variant_long_pants(root_obj, mat_pants):
    """Agrega perneras largas temporales (_varov_) cubriendo las pantorrillas (para uniforme, pijama, invierno)."""
    p = _get_pivots(root_obj)
    nm = p["nm"]
    if p["is_homeless"]:
        return []
    out = []
    for side, sx, pK in (("L", -0.19, p["pKL"]), ("R", 0.19, p["pKR"])):
        out.append(_place_on_pivot(f"{nm}_varov_pleg_{side}", (0.28, 0.30, 0.41), (sx, 0.0, 0.395), mat_pants, pK, root_obj, bw=0.04))
    return out


def add_variant_school_skirt(root_obj, mat_skirt):
    """Agrega falda escolar gris tableada + calcetas escolares blancas para alumnas."""
    p = _get_pivots(root_obj)
    nm = p["nm"]
    if p["is_homeless"]:
        return []
    m_sock = _mat("VAR_Esc_Calceta", (0.95, 0.95, 0.94, 1.0), 0.84)
    sk = _bm_skirt(f"{nm}_varov_skirt", 0.76, 0.52, 0.90, 0.60, 0.58, (0.0, 0.0, 0.84), mat_skirt, parent=root_obj)
    out = [sk]
    # Calcetas escolares blancas hasta media pantorrilla
    for side, sx, pK in (("L", -0.19, p["pKL"]), ("R", 0.19, p["pKR"])):
        out.append(_place_on_pivot(f"{nm}_varov_sock_{side}", (0.225, 0.235, 0.24), (sx, 0.0, 0.31), m_sock, pK, root_obj, bw=0.03))
    return out


def build_cdmx_uniform_overlay(root_obj, tipo="secundaria_diurna"):
    """
    Construye el uniforme escolar auténtico de la CDMX sobre cualquier personaje:
      - 'secundaria_diurna': Suéter verde botella cuello en V + camisa blanca con cuello +
        escudo SEP en el pecho + pantalón largo gris (o falda gris + calcetas blancas) + zapatos negros.
      - 'conalep': Suéter/polo verde petróleo CONALEP con franja y cuello blanco +
        parche CONALEP + pantalón largo gris oscuro + zapatos negros.
    """
    p = _get_pivots(root_obj)
    nm = p["nm"]
    pT = p["pTorso"]
    is_fem = nm in PERSONAJES_FEMENINOS
    z_off = -0.36 if p["is_homeless"] else 0.0

    m_white = _mat("VAR_Unif_W", (0.95, 0.95, 0.93, 1.0), 0.82)
    m_gold  = _mat("VAR_Unif_G", (0.92, 0.76, 0.20, 1.0), 0.48, 0.35)

    if tipo == "conalep":
        m_main = _mat("VAR_CONALEP_G", (0.03, 0.40, 0.35, 1.0), 0.84)  # verde petróleo CONALEP
        m_trim = _mat("VAR_CONALEP_T", (0.94, 0.94, 0.92, 1.0), 0.82)
        m_pant = _mat("VAR_CONALEP_P", (0.22, 0.24, 0.27, 1.0), 0.88)  # gris oscuro
        # Cuello polo blanco + tapeta + banda blanca diagonal/pecho + parche CONALEP
        _place_on_pivot(f"{nm}_varov_ucol", (0.36, 0.29, 0.095), (0.0, -0.04, 1.825 + z_off), m_white, pT, root_obj, bw=0.015)
        _place_on_pivot(f"{nm}_varov_uplk", (0.09, 0.04, 0.24), (0.0, -0.21, 1.69 + z_off), m_white, pT, root_obj, bw=0.01)
        _place_on_pivot(f"{nm}_varov_ubnd", (0.67, 0.43, 0.075), (0.0, 0.0, 1.54 + z_off), m_trim, pT, root_obj, bw=0.01)
        _place_on_pivot(f"{nm}_varov_ulogo", (0.12, 0.035, 0.12), (0.18, -0.222, 1.64 + z_off), m_white, pT, root_obj, bw=0.01)
        _place_on_pivot(f"{nm}_varov_ulogo2", (0.07, 0.04, 0.07), (0.18, -0.228, 1.64 + z_off), m_main, pT, root_obj, bw=0.008)
        add_variant_sleeves(root_obj, "long", m_main, mat_cuff=m_trim)
        add_variant_long_pants(root_obj, m_pant)
        return m_main, m_pant

    # Secundaria Diurna CDMX (suéter verde botella cuello en V + camisa blanca + pantalón/falda gris)
    m_sw   = _mat("VAR_SecCDMX_Sw",  (0.06, 0.30, 0.14, 1.0), 0.88)  # verde botella escolar
    m_sw_d = _mat("VAR_SecCDMX_SwD", (0.04, 0.22, 0.10, 1.0), 0.88)  # ribete/puño
    m_pant = _mat("VAR_SecCDMX_Pa",  (0.32, 0.34, 0.37, 1.0), 0.88)  # gris escolar clásico

    # Camisa blanca visible en cuello V (forma real \ / apuntando hacia abajo) + solapas camiseras blancas
    _place_on_pivot(f"{nm}_varov_ucol",  (0.36, 0.28, 0.095), (0.0, -0.04, 1.83 + z_off), m_white, pT, root_obj, bw=0.015)
    _place_on_pivot(f"{nm}_varov_uvsh",  (0.14, 0.042, 0.17), (0.0, -0.205, 1.74 + z_off), m_white, pT, root_obj, bw=0.01)
    _place_on_pivot(f"{nm}_varov_uvL",   (0.042, 0.046, 0.22), (-0.075, -0.214, 1.71 + z_off), m_white, pT, root_obj, rot=(0.0, -0.44, 0.0), bw=0.008)
    _place_on_pivot(f"{nm}_varov_uvR",   (0.042, 0.046, 0.22), ( 0.075, -0.214, 1.71 + z_off), m_white, pT, root_obj, rot=(0.0,  0.44, 0.0), bw=0.008)
    # Pretina inferior acanalada del suéter + escudo SEP dorado/blanco en pecho izquierdo
    _place_on_pivot(f"{nm}_varov_uhem",  (0.67, 0.43, 0.085), (0.0, 0.0, 1.15 + z_off), m_sw_d, pT, root_obj, bw=0.015)
    _place_on_pivot(f"{nm}_varov_ucrst", (0.11, 0.035, 0.13), (0.18, -0.22, 1.60 + z_off), m_white, pT, root_obj, bw=0.01)
    _place_on_pivot(f"{nm}_varov_ucrst2",(0.07, 0.04, 0.085), (0.18, -0.226, 1.60 + z_off), m_gold, pT, root_obj, bw=0.008)

    add_variant_sleeves(root_obj, "long", m_sw, mat_cuff=m_white)
    if is_fem:
        add_variant_school_skirt(root_obj, m_pant)
    else:
        add_variant_long_pants(root_obj, m_pant)
    return m_sw, m_pant


def build_team_jersey_overlay(root_obj, equipo=None):
    """
    Construye el jersey de fútbol auténtico correspondiente al equipo del personaje
    (América, Pumas, Cruz Azul, Santos, Chivas, Toluca o Selección MX) con mangas cortas a juego.
    """
    p = _get_pivots(root_obj)
    nm = p["nm"]
    pT = p["pTorso"]
    z_off = -0.36 if p["is_homeless"] else 0.0

    eq = equipo or EQUIPOS_PERSONAJES.get(nm, "SeleccionMX")
    pal = EQUIPOS_PALETA.get(eq, EQUIPOS_PALETA["SeleccionMX"])
    m_base = _mat(f"JER_{eq}_base", pal["base"], 0.82)
    m_acc  = _mat(f"JER_{eq}_acc",  pal["accent"], 0.82)
    m_acc2 = _mat(f"JER_{eq}_acc2", pal["accent2"], 0.80)
    m_shrt = _mat(f"JER_{eq}_shrt", pal["shorts"], 0.86)
    st = pal["style"]

    if st == "america_v":
        # América: amarillo crema + icónica V azul marino y roja en el pecho + cuello/puños azul marino
        _place_on_pivot(f"{nm}_varov_jcol", (0.35, 0.43, 0.075), (0.0, 0.0, 1.825 + z_off), m_acc, pT, root_obj, bw=0.015)
        _place_on_pivot(f"{nm}_varov_jtop", (0.66, 0.425, 0.19), (0.0, 0.0, 1.72 + z_off), m_acc, pT, root_obj, bw=0.015)
        _place_on_pivot(f"{nm}_varov_jvL",  (0.36, 0.435, 0.095), (-0.15, 0.0, 1.56 + z_off), m_acc2, pT, root_obj, rot=(0.0, 0.42, 0.0), bw=0.01)
        _place_on_pivot(f"{nm}_varov_jvR",  (0.36, 0.435, 0.095), ( 0.15, 0.0, 1.56 + z_off), m_acc2, pT, root_obj, rot=(0.0, -0.42, 0.0), bw=0.01)
        _place_on_pivot(f"{nm}_varov_jcr",  (0.11, 0.04, 0.12), (0.17, -0.222, 1.66 + z_off), m_base, pT, root_obj, bw=0.01)
        add_variant_sleeves(root_obj, "short", m_base, mat_cuff=m_acc)

    elif st == "pumas_emblem":
        # Pumas UNAM: jersey blanco con emblema triangular grande del Puma en dorado/azul + cuello azul
        _place_on_pivot(f"{nm}_varov_jcol", (0.35, 0.43, 0.075), (0.0, 0.0, 1.825 + z_off), m_acc, pT, root_obj, bw=0.015)
        # Escudo Puma estilizado grande en el pecho (orejas + rostro dorado/azul)
        _place_on_pivot(f"{nm}_varov_jp1",  (0.36, 0.045, 0.28), (0.0, -0.215, 1.52 + z_off), m_acc2, pT, root_obj, bw=0.02)
        _place_on_pivot(f"{nm}_varov_jp2",  (0.24, 0.05, 0.18), (0.0, -0.222, 1.50 + z_off), m_acc, pT, root_obj, bw=0.015)
        _place_on_pivot(f"{nm}_varov_jpL",  (0.09, 0.045, 0.09), (-0.15, -0.216, 1.67 + z_off), m_acc2, pT, root_obj, bw=0.01)
        _place_on_pivot(f"{nm}_varov_jpR",  (0.09, 0.045, 0.09), ( 0.15, -0.216, 1.67 + z_off), m_acc2, pT, root_obj, bw=0.01)
        add_variant_sleeves(root_obj, "short", m_base, mat_cuff=m_acc2)

    elif st == "cruz_azul":
        # Cruz Azul: azul rey + vivos rojos y blancos + escudo circular blanco con cruz azul
        _place_on_pivot(f"{nm}_varov_jcol", (0.35, 0.43, 0.075), (0.0, 0.0, 1.825 + z_off), m_acc, pT, root_obj, bw=0.015)
        _place_on_pivot(f"{nm}_varov_jstr", (0.66, 0.425, 0.075), (0.0, 0.0, 1.50 + z_off), m_acc2, pT, root_obj, bw=0.01)
        _place_on_pivot(f"{nm}_varov_jcr",  (0.13, 0.04, 0.13), (0.17, -0.22, 1.64 + z_off), m_acc, pT, root_obj, bw=0.015)
        _place_on_pivot(f"{nm}_varov_jcrH", (0.08, 0.045, 0.025), (0.17, -0.226, 1.64 + z_off), m_base, pT, root_obj, bw=0.004)
        _place_on_pivot(f"{nm}_varov_jcrV", (0.025, 0.045, 0.08), (0.17, -0.226, 1.64 + z_off), m_base, pT, root_obj, bw=0.004)
        add_variant_sleeves(root_obj, "short", m_base, mat_cuff=m_acc2)

    elif st == "santos_hstripes":
        # Santos Laguna: franjas horizontales verdes y blancas + escudo dorado
        for i, sz in enumerate((1.20, 1.38, 1.56, 1.74)):
            _place_on_pivot(f"{nm}_varov_jhs{i}", (0.66, 0.422, 0.085), (0.0, 0.0, sz + z_off), m_acc, pT, root_obj, bw=0.01)
        _place_on_pivot(f"{nm}_varov_jcol", (0.35, 0.43, 0.075), (0.0, 0.0, 1.825 + z_off), m_base, pT, root_obj, bw=0.015)
        _place_on_pivot(f"{nm}_varov_jcr",  (0.12, 0.04, 0.14), (0.18, -0.222, 1.60 + z_off), m_acc2, pT, root_obj, bw=0.01)
        add_variant_sleeves(root_obj, "short", m_base, mat_cuff=m_acc)

    elif st == "chivas_vstripes":
        # Chivas: franjas verticales rojas y blancas + cuello y puños azul marino
        for i, cx in enumerate((-0.21, -0.07, 0.07, 0.21)):
            mat_s = m_acc if i in (1, 3) else m_base
            _place_on_pivot(f"{nm}_varov_jvs{i}", (0.08, 0.425, 0.72), (cx, 0.0, 1.48 + z_off), mat_s, pT, root_obj, bw=0.01)
        _place_on_pivot(f"{nm}_varov_jcol", (0.35, 0.43, 0.075), (0.0, 0.0, 1.825 + z_off), m_acc2, pT, root_obj, bw=0.015)
        _place_on_pivot(f"{nm}_varov_jcr",  (0.11, 0.04, 0.13), (0.18, -0.222, 1.62 + z_off), m_acc2, pT, root_obj, bw=0.01)
        add_variant_sleeves(root_obj, "short", m_base, mat_cuff=m_acc2)

    elif st == "toluca_red":
        # Toluca: rojo escarlata con cuello, puños y franjas laterales blancas + escudo dorado
        _place_on_pivot(f"{nm}_varov_jcol", (0.35, 0.43, 0.075), (0.0, 0.0, 1.825 + z_off), m_acc, pT, root_obj, bw=0.015)
        _place_on_pivot(f"{nm}_varov_jsL",  (0.055, 0.425, 0.68), (-0.315, 0.0, 1.48 + z_off), m_acc, pT, root_obj, bw=0.01)
        _place_on_pivot(f"{nm}_varov_jsR",  (0.055, 0.425, 0.68), ( 0.315, 0.0, 1.48 + z_off), m_acc, pT, root_obj, bw=0.01)
        _place_on_pivot(f"{nm}_varov_jcr",  (0.12, 0.04, 0.13), (0.17, -0.222, 1.62 + z_off), m_acc2, pT, root_obj, bw=0.01)
        add_variant_sleeves(root_obj, "short", m_base, mat_cuff=m_acc)

    else:
        # Selección Mexicana: verde bandera + cuello y vivos rojo/blanco
        _place_on_pivot(f"{nm}_varov_jcol", (0.35, 0.43, 0.075), (0.0, 0.0, 1.825 + z_off), m_acc, pT, root_obj, bw=0.015)
        _place_on_pivot(f"{nm}_varov_jstr", (0.66, 0.425, 0.075), (0.0, 0.0, 1.54 + z_off), m_acc2, pT, root_obj, bw=0.01)
        _place_on_pivot(f"{nm}_varov_jcr",  (0.11, 0.04, 0.13), (0.17, -0.222, 1.64 + z_off), m_acc, pT, root_obj, bw=0.01)
        add_variant_sleeves(root_obj, "short", m_base, mat_cuff=m_acc2)

    return m_base, m_shrt


def build_pijama_overlay(root_obj, m_shirt, m_pants):
    """Pijama cómoda manga larga + pantalón largo + cuello/botones de pijama."""
    p = _get_pivots(root_obj)
    nm = p["nm"]
    pT = p["pTorso"]
    z_off = -0.36 if p["is_homeless"] else 0.0
    m_trim = _mat("VAR_Pij_Trim", (0.94, 0.94, 0.96, 1.0), 0.84)
    _place_on_pivot(f"{nm}_varov_pcol", (0.34, 0.28, 0.075), (0.0, -0.04, 1.82 + z_off), m_trim, pT, root_obj, bw=0.012)
    _place_on_pivot(f"{nm}_varov_pplk", (0.055, 0.035, 0.56), (0.0, -0.208, 1.49 + z_off), m_trim, pT, root_obj, bw=0.008)
    add_variant_sleeves(root_obj, "long", m_shirt, mat_cuff=m_trim)
    add_variant_long_pants(root_obj, m_pants)


def build_invierno_overlay(root_obj, m_shirt, m_pants):
    """Chamarra/sudadera abrigadora de invierno manga larga + cuello alto + cierre + pantalón largo."""
    p = _get_pivots(root_obj)
    nm = p["nm"]
    pT = p["pTorso"]
    z_off = -0.36 if p["is_homeless"] else 0.0
    m_zip = _mat("VAR_Inv_Zip", (0.78, 0.78, 0.80, 1.0), 0.35, 0.65)
    m_cuf = _mat("VAR_Inv_Cuf", (0.36, 0.10, 0.12, 1.0), 0.88)
    _place_on_pivot(f"{nm}_varov_icol", (0.38, 0.32, 0.11), (0.0, 0.0, 1.83 + z_off), m_cuf, pT, root_obj, bw=0.02)
    _place_on_pivot(f"{nm}_varov_izip", (0.04, 0.035, 0.64), (0.0, -0.212, 1.48 + z_off), m_zip, pT, root_obj, bw=0.006)
    add_variant_sleeves(root_obj, "long", m_shirt, mat_cuff=m_cuf)
    add_variant_long_pants(root_obj, m_pants)

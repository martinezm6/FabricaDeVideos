"""
Constructores geométricos compartidos (low-poly/mid-poly facetado con bevel suave) para:
  - Cabello completo 360° (frente, sienes, laterales, coronilla, nuca y volúmenes secundarios)
    con capa superior `{name}_hair_top` ocultable automáticamente al portar gorra/sombrero/gorro.
  - Gorras de béisbol completas (copa de 6 paneles con grosor, botón superior, abertura trasera,
    correa de ajuste snapback y visera curvada integrada — siempre prefijadas `{name}_cap_*`).
  - Gorros tejidos con volumen y doblez inferior (`{name}_hat_*`).
  - Sombreros con copa moldeada, toquilla y ala curvada con grosor (`{name}_hat_*`).
  - Lentes completos con puente nasal y patillas apoyadas sobre las orejas (`{name}_g*`).
  - Control reversible con/sin gorra (`set_headwear_visible`) compatible con `variantes_ropa.py`.

100% basado en `bmesh` (rápido, sin `bpy.ops`, normales recalculadas hacia afuera, cero `Sphere` sin prefijo).
"""

import math
import bpy
import bmesh
import mathutils


def _make_mat(name, color, roughness=0.84, metallic=0.0):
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


def _link_bm(bm, name, mat, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = rot
    if mat:
        ob.data.materials.append(mat)
    if parent:
        ob.parent = parent
    return ob


def _bm_box(name, size, loc, mat, rot=(0, 0, 0), bw=0.02, parent=None):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if bw > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(bw, min(size) * 0.35), segments=2, affect="EDGES")
    return _link_bm(bm, name, mat, parent=parent, loc=loc, rot=rot)


def _bm_ico(name, radius, loc, mat, subdiv=2, scale=(1, 1, 1), parent=None):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=radius)
    if scale != (1, 1, 1):
        bmesh.ops.scale(bm, vec=scale, verts=bm.verts)
    return _link_bm(bm, name, mat, parent=parent, loc=loc)


# -------------------- 1. SISTEMA CAPILAR COMPLETO 360° --------------------

def _hair_shell_mesh(name, mat, head_center, head_r, receding=False, lower_nape=0.52, parent=None):
    """
    Construye un casquete capilar facetado envolvente con grosor real que cubre:
      - Coronilla completa (z hasta cz + R * 1.12)
      - Laterales y sienes (librando orejas en z ≈ cz ± 0.10)
      - Parte posterior y nuca completa (bajando hasta cz - R * lower_nape)
    Deja completamente despejado el rostro frontal (ojos, cejas, nariz, mejillas y boca).
    """
    cx, cy, cz = head_center
    r_out = head_r * 1.105
    r_in  = head_r * 0.94

    n_lon = 16
    n_lat = 7  # desde la coronilla (phi=pi/2) hasta la línea inferior de cada azimuth

    def _bottom_phi(theta):
        # theta=0 -> frente (-Y), theta=±pi/2 -> orejas (±X), theta=pi -> nuca (+Y)
        c = math.cos(theta)  # +1 frente, 0 lados, -1 nuca
        if c > 0.35:
            # Frente: línea de nacimiento sobre las cejas (en `receding`, sube un poco en sienes)
            front_cut = 0.56 if receding else 0.43
            # Sienes suaves entre c=0.35 y c=0.80
            if receding and 0.40 <= c <= 0.85:
                front_cut += 0.12 * math.sin((c - 0.40) / 0.45 * math.pi)
            return front_cut
        elif c > -0.18:
            # Zona de orejas: rodea por encima de la oreja y baja hacia patillas/atrás
            u = (0.35 - c) / 0.53  # 0 (sien) -> 1 (detrás de oreja)
            return 0.43 * (1.0 - u) + (-0.28) * u
        else:
            # Parte trasera / nuca completa!
            u = min(1.0, (-0.18 - c) / 0.82)
            return -0.28 * (1.0 - u) + (-lower_nape) * u

    bm = bmesh.new()
    # Vértices polo norte (coronilla exterior e interior)
    v_top_out = bm.verts.new((0.0, 0.0, r_out * 1.03))
    v_top_in  = bm.verts.new((0.0, 0.0, r_in * 1.01))

    rings_out = []
    rings_in = []
    for il in range(1, n_lat + 1):
        frac = il / n_lat
        ro, ri = [], []
        for it in range(n_lon):
            theta = (2.0 * math.pi * it) / n_lon  # 0 = frente (-Y)
            phi_bot = _bottom_phi(theta)
            phi = (math.pi * 0.5) * (1.0 - frac) + phi_bot * frac
            # Ligeramente más lleno en coronilla/atrás para silueta caricaturesca limpia
            sx = math.sin(theta) * math.cos(phi)
            sy = -math.cos(theta) * math.cos(phi)
            sz = math.sin(phi)
            # Evitar que los lados se peguen a las orejas
            lat_bulge = 1.02 if sy > 0.0 else 1.00
            ro.append(bm.verts.new((sx * r_out * lat_bulge, sy * r_out * lat_bulge, sz * r_out * 1.02)))
            ri.append(bm.verts.new((sx * r_in, sy * r_in, sz * r_in)))
        rings_out.append(ro)
        rings_in.append(ri)

    # Tapa superior (exterior e interior)
    for it in range(n_lon):
        jt = (it + 1) % n_lon
        bm.faces.new([v_top_out, rings_out[0][it], rings_out[0][jt]])
        bm.faces.new([v_top_in, rings_in[0][jt], rings_in[0][it]])

    # Franjas intermedias
    for il in range(n_lat - 1):
        for it in range(n_lon):
            jt = (it + 1) % n_lon
            bm.faces.new([rings_out[il][it], rings_out[il + 1][it], rings_out[il + 1][jt], rings_out[il][jt]])
            bm.faces.new([rings_in[il][jt], rings_in[il + 1][jt], rings_in[il + 1][it], rings_in[il][it]])

    # Borde inferior cerrado (da grosor real estilizado al cabello!)
    bot_o, bot_i = rings_out[-1], rings_in[-1]
    for it in range(n_lon):
        jt = (it + 1) % n_lon
        bm.faces.new([bot_o[it], bot_i[it], bot_i[jt], bot_o[jt]])

    return _link_bm(bm, name, mat, parent=parent, loc=(cx, cy, cz))


def build_hair_system(
    root, name, hair_mat,
    head_center=(0.0, 0.0, 2.22), head_r=0.40,
    bangs=False, bun=False, ponytail=False, long_hair=False,
    glam=False, streak_mat=None, receding=False,
    short_lady=False, messy=False, has_headwear=False,
):
    """
    Construye un peinado completo 360° adaptado a la cabeza exacta del personaje:
      - `{name}_hair_base`: casquete envolvente sin huecos en coronilla, sienes, laterales ni nuca.
      - `{name}_hair_top`: volumen superior estilizado (se oculta automáticamente al llevar gorra/sombrero/gorro).
      - Volúmenes secundarios según peinado (fleco, laterales, manto trasero largo, chongo, cola, mechón).
    """
    cx, cy, cz = head_center
    s = head_r / 0.40
    created = []

    # 1. Base envolvente 360° (nunca deja cuero cabelludo expuesto por detrás o en los lados!)
    lower_nape = 0.62 if (long_hair or bun or ponytail or short_lady) else 0.52
    h_base = _hair_shell_mesh(f"{name}_hair_base", hair_mat, head_center, head_r, receding=receding, lower_nape=lower_nape, parent=root)
    created.append(h_base)

    # Patillas sutiles a los lados frente a las orejas (cierran la transición de sienes)
    if not receding:
        for side, sx in (("L", -1.0), ("R", 1.0)):
            created.append(_bm_box(
                f"{name}_hair_sb{side}",
                (0.08 * s, 0.14 * s, 0.18 * s),
                (cx + sx * 0.37 * s, cy - 0.11 * s, cz + 0.08 * s),
                hair_mat, bw=0.02 * s, parent=root,
            ))

    # 2. Volumen superior estilizado (`{name}_hair_top` -> domo/bloque suavizado, ocultable con gorra)
    if messy:
        top_ob = _bm_box(
            f"{name}_hair_top",
            (0.60 * s, 0.56 * s, 0.18 * s),
            (cx, cy + 0.02 * s, cz + 0.34 * s),
            hair_mat, rot=(0.04, 0.04, 0.0), bw=0.07 * s, parent=root,
        )
    elif short_lady:
        top_ob = _bm_ico(
            f"{name}_hair_top", 0.36 * s,
            (cx, cy + 0.04 * s, cz + 0.24 * s), hair_mat,
            subdiv=2, scale=(1.18, 1.12, 0.72), parent=root,
        )
    else:
        top_w = 0.58 * s if receding else 0.63 * s
        top_d = 0.52 * s if receding else 0.60 * s
        top_y = cy + (0.06 if receding else 0.02) * s
        top_ob = _bm_box(
            f"{name}_hair_top",
            (top_w, top_d, 0.18 * s),
            (cx, top_y, cz + 0.33 * s),
            hair_mat, bw=0.075 * s, parent=root,
        )
    created.append(top_ob)

    # 3. Fleco estilizado frontal (por encima de las cejas, calibrado para no atravesar viseras!)
    if bangs:
        bh = (0.115 if has_headwear else 0.140) * s
        bz = cz + (0.160 if has_headwear else 0.180) * s
        by = cy - (0.340 if has_headwear else 0.355) * s
        for i, fx in enumerate((-0.24, -0.12, 0.0, 0.12, 0.24)):
            created.append(_bm_box(
                f"{name}_bg_{i}",
                (0.112 * s, 0.082 * s, bh),
                (cx + fx * s, by, bz),
                hair_mat, rot=(0.14, 0, 0), bw=0.02 * s, parent=root,
            ))

    # 4. Corte corto femenino con volumen lateral/nuca (Doña Meche)
    if short_lady:
        for side, sx in (("L", -1.0), ("R", 1.0)):
            created.append(_bm_box(
                f"{name}_hSide{side}",
                (0.20 * s, 0.44 * s, 0.42 * s),
                (cx + sx * 0.37 * s, cy + 0.08 * s, cz - 0.02 * s),
                hair_mat, bw=0.06 * s, parent=root,
            ))
        created.append(_bm_box(
            f"{name}_hair_nape",
            (0.70 * s, 0.24 * s, 0.40 * s),
            (cx, cy + 0.32 * s, cz - 0.06 * s),
            hair_mat, bw=0.06 * s, parent=root,
        ))

    # 5. Cabello largo / chongo / cola de caballo (con manto trasero completo para vista 180°!)
    if bun:
        created.append(_bm_ico(f"{name}_bun", 0.21 * s, (cx, cy + 0.36 * s, cz + 0.34 * s), hair_mat, subdiv=2, parent=root))
        if not long_hair:
            # Recogido elegante: laterales estilizados + cubierta trasera continua
            created.append(_bm_box(f"{name}_hSideL", (0.18 * s, 0.42 * s, 0.56 * s), (cx - 0.37 * s, cy + 0.08 * s, cz - 0.06 * s), hair_mat, rot=(0, 0, -0.05), bw=0.06 * s, parent=root))
            created.append(_bm_box(f"{name}_hSideR", (0.18 * s, 0.42 * s, 0.56 * s), (cx + 0.37 * s, cy + 0.08 * s, cz - 0.06 * s), hair_mat, rot=(0, 0,  0.05), bw=0.06 * s, parent=root))
            created.append(_bm_box(f"{name}_hair_back", (0.72 * s, 0.22 * s, 0.52 * s), (cx, cy + 0.33 * s, cz - 0.06 * s), hair_mat, bw=0.06 * s, parent=root))

    if long_hair or ponytail:
        h_len = (0.94 if glam else 0.86) * s
        z_mid = cz - (0.24 if glam else 0.20) * s
        created.append(_bm_box(f"{name}_hSideL", (0.20 * s, 0.44 * s, h_len), (cx - 0.38 * s, cy + 0.07 * s, z_mid), hair_mat, rot=(0, 0, -0.06 if glam else 0.0), bw=0.06 * s, parent=root))
        created.append(_bm_box(f"{name}_hSideR", (0.20 * s, 0.44 * s, h_len), (cx + 0.38 * s, cy + 0.07 * s, z_mid), hair_mat, rot=(0, 0,  0.06 if glam else 0.0), bw=0.06 * s, parent=root))
        # Manto trasero continuo que une ambos lados por la espalda (cero calvas al rotar 180°!)
        created.append(_bm_box(f"{name}_hair_back", (0.76 * s, 0.22 * s, h_len * 0.92), (cx, cy + 0.33 * s, z_mid + 0.04 * s), hair_mat, bw=0.06 * s, parent=root))
        if ponytail:
            created.append(_bm_box(f"{name}_pony", (0.22 * s, 0.22 * s, 0.74 * s), (cx + 0.24 * s, cy + 0.34 * s, cz - 0.16 * s), hair_mat, rot=(-0.18, 0, 0.22), bw=0.06 * s, parent=root))
        if streak_mat is not None:
            created.append(_bm_box(f"{name}_stk", (0.095 * s, 0.105 * s, 0.72 * s), (cx - 0.35 * s, cy - 0.15 * s, cz - 0.16 * s), streak_mat, bw=0.02 * s, parent=root))

    if has_headwear:
        top_ob.hide_viewport = True
        top_ob.hide_render = True

    return created


# -------------------- 2. GORRA DE BÉISBOL COMPLETA (COPA + PANELES + BOTÓN + AJUSTE + VISERA) --------------------

def build_baseball_cap(
    root, name, cap_col,
    head_center=(0.0, 0.0, 2.22), head_r=0.40,
    cap_rot_z=0.0, tilt_x=-0.06, tilt_y=0.08,
    worn=False,
):
    """
    Construye una gorra de béisbol estilizada low-poly/mid-poly 100% completa y prefijada `{name}_cap*`:
      - Copa completa hemisférica de 6 paneles con grosor real (cubre completamente la cabeza sin huecos)
      - Abertura trasera en arco + correa de ajuste snapback
      - Botón superior en la coronilla
      - Visera curvada integrada con grosor y bisel suave
    """
    cx, cy, cz = head_center
    s = head_r / 0.40
    m_cap = _make_mat(f"{name}_cap", cap_col, 0.84 if worn else 0.78)
    # Tono sutilmente más oscuro para botón, costuras y correa trasera
    seam_col = (cap_col[0] * 0.72, cap_col[1] * 0.72, cap_col[2] * 0.72, 1.0)
    m_seam = _make_mat(f"{name}_cap_seam", seam_col, 0.85)
    m_strap = _make_mat(f"{name}_cap_strap", (0.12, 0.12, 0.14, 1.0), 0.68)

    cg = bpy.data.objects.new(f"{name}_capgrp", None)
    bpy.context.collection.objects.link(cg)
    cg.parent = root
    cg.location = (cx, cy, cz + 0.16 * s)
    cg.rotation_euler = (tilt_x, tilt_y, cap_rot_z)

    # 1. Copa completa con grosor real + arco trasero snapback
    r_out = head_r * 1.19
    r_in  = head_r * 1.06
    h_crown = head_r * 0.90
    n_lon = 18  # múltiplo de 6 para 6 paneles limpios
    n_lat = 5

    bm = bmesh.new()
    v_top_o = bm.verts.new((0.0, 0.0, h_crown))
    v_top_i = bm.verts.new((0.0, 0.0, h_crown - 0.045 * s))

    ro_rings, ri_rings = [], []
    for il in range(1, n_lat + 1):
        frac = il / n_lat
        phi = (math.pi * 0.5) * (1.0 - frac)  # pi/2 (arriba) -> 0 (borde inferior)
        ro, ri = [], []
        for it in range(n_lon):
            theta = (2.0 * math.pi * it) / n_lon  # 0 = frente (-Y), pi = atrás (+Y)
            sx = math.sin(theta) * math.cos(phi)
            sy = -math.cos(theta) * math.cos(phi)
            # Pequeño arco trasero en los 2 últimos anillos (abertura snapback!)
            back_factor = max(0.0, -math.cos(theta) - 0.72) / 0.28
            arch_lift = back_factor * 0.14 * s * (frac ** 2)
            # Ligeramente más plana en el frente (panel frontal estructurado)
            front_flat = 1.04 if math.cos(theta) > 0.35 else 1.0
            sz_o = math.sin(phi) * h_crown + arch_lift
            sz_i = math.sin(phi) * (h_crown - 0.045 * s) + arch_lift
            ro.append(bm.verts.new((sx * r_out, sy * r_out * front_flat, sz_o)))
            ri.append(bm.verts.new((sx * r_in, sy * r_in * front_flat, sz_i)))
        ro_rings.append(ro)
        ri_rings.append(ri)

    for it in range(n_lon):
        jt = (it + 1) % n_lon
        bm.faces.new([v_top_o, ro_rings[0][it], ro_rings[0][jt]])
        bm.faces.new([v_top_i, ri_rings[0][jt], ri_rings[0][it]])
    for il in range(n_lat - 1):
        for it in range(n_lon):
            jt = (it + 1) % n_lon
            bm.faces.new([ro_rings[il][it], ro_rings[il + 1][it], ro_rings[il + 1][jt], ro_rings[il][jt]])
            bm.faces.new([ri_rings[il][jt], ri_rings[il + 1][jt], ri_rings[il + 1][it], ri_rings[il][it]])
    for it in range(n_lon):
        jt = (it + 1) % n_lon
        bm.faces.new([ro_rings[-1][it], ri_rings[-1][it], ri_rings[-1][jt], ro_rings[-1][jt]])

    _link_bm(bm, f"{name}_cap_crown", m_cap, parent=cg)

    # 2. Botón superior en la coronilla
    _bm_ico(f"{name}_cap_btn", 0.045 * s, (0.0, 0.0, h_crown + 0.015 * s), m_seam, subdiv=1, scale=(1.0, 1.0, 0.55), parent=cg)

    # 3. Correa de ajuste trasera (snapback) cruzando el arco posterior
    _bm_box(
        f"{name}_cap_strap",
        (0.30 * s, 0.055 * s, 0.055 * s),
        (0.0, r_out * 0.94, 0.055 * s),
        m_strap, bw=0.012 * s, parent=cg,
    )

    # 4. Visera curvada integrada con grosor real y borde redondeado
    bm_v = bmesh.new()
    n_seg = 10
    thick = 0.044 * s
    top_in, top_out, bot_in, bot_out = [], [], [], []
    for i in range(n_seg + 1):
        u = (i / n_seg) * 2.0 - 1.0  # -1 (izq) .. +1 (der)
        ang = u * 0.92  # abarca ~105° del frente de la copa
        # Borde interior fundido dentro del frente de la copa (cero hueco!)
        ix = math.sin(ang) * (r_out * 0.96)
        iy = -math.cos(ang) * (r_out * 1.00)
        # Borde exterior proyectado hacia adelante con curvatura suave hacia abajo en los extremos
        reach = 0.38 * s * (1.0 - 0.32 * (u * u))
        ox = math.sin(ang) * (r_out * 0.96 + reach * 0.55)
        oy = iy - reach
        arch_z = -0.055 * s * (u * u)  # curva clásica de visera de gorra
        z_tip = -0.025 * s + arch_z
        z_root = 0.015 * s + arch_z * 0.35

        top_in.append(bm_v.verts.new((ix, iy, z_root + thick * 0.5)))
        bot_in.append(bm_v.verts.new((ix, iy, z_root - thick * 0.5)))
        top_out.append(bm_v.verts.new((ox, oy, z_tip + thick * 0.45)))
        bot_out.append(bm_v.verts.new((ox, oy, z_tip - thick * 0.45)))

    for i in range(n_seg):
        bm_v.faces.new([top_in[i], top_out[i], top_out[i + 1], top_in[i + 1]])
        bm_v.faces.new([bot_in[i + 1], bot_out[i + 1], bot_out[i], bot_in[i]])
        bm_v.faces.new([top_out[i], bot_out[i], bot_out[i + 1], top_out[i + 1]])
        bm_v.faces.new([bot_in[i], top_in[i], top_in[i + 1], bot_in[i + 1]])
    # Tapas laterales izquierda y derecha
    bm_v.faces.new([top_in[0], bot_in[0], bot_out[0], top_out[0]])
    bm_v.faces.new([top_out[-1], bot_out[-1], bot_in[-1], top_in[-1]])

    _link_bm(bm_v, f"{name}_cap_vis", m_cap, parent=cg)
    return cg


# -------------------- 3. GORRO TEJIDO COMPLETO (BEANIE) --------------------

def build_beanie(root, name, hat_mat, head_center=(0.0, 0.0, 1.75), head_r=0.31):
    """Construye un gorro tejido completo con volumen, caída trasera y doblez inferior acanalado."""
    cx, cy, cz = head_center
    s = head_r / 0.40
    hg = bpy.data.objects.new(f"{name}_hatgrp", None)
    bpy.context.collection.objects.link(hg)
    hg.parent = root
    hg.location = (cx, cy, cz + 0.14 * s)

    # Copa tejida con ligera caída atrás
    r_out = head_r * 1.20
    r_in  = head_r * 1.04
    h_b   = head_r * 1.05
    n_lon, n_lat = 14, 5
    bm = bmesh.new()
    v_top_o = bm.verts.new((0.0, 0.07 * s, h_b))
    v_top_i = bm.verts.new((0.0, 0.05 * s, h_b - 0.05 * s))
    ro_rings, ri_rings = [], []
    for il in range(1, n_lat + 1):
        frac = il / n_lat
        phi = (math.pi * 0.5) * (1.0 - frac)
        ro, ri = [], []
        for it in range(n_lon):
            th = (2.0 * math.pi * it) / n_lon
            rib = 1.0 + 0.025 * math.cos(th * 7.0)  # textura tejida low-poly
            slouch_y = (1.0 - frac) * 0.07 * s
            sx = math.sin(th) * math.cos(phi)
            sy = -math.cos(th) * math.cos(phi)
            sz = math.sin(phi)
            ro.append(bm.verts.new((sx * r_out * rib, sy * r_out * rib + slouch_y, sz * h_b)))
            ri.append(bm.verts.new((sx * r_in, sy * r_in + slouch_y, sz * (h_b - 0.05 * s))))
        ro_rings.append(ro)
        ri_rings.append(ri)
    for it in range(n_lon):
        jt = (it + 1) % n_lon
        bm.faces.new([v_top_o, ro_rings[0][it], ro_rings[0][jt]])
        bm.faces.new([v_top_i, ri_rings[0][jt], ri_rings[0][it]])
    for il in range(n_lat - 1):
        for it in range(n_lon):
            jt = (it + 1) % n_lon
            bm.faces.new([ro_rings[il][it], ro_rings[il + 1][it], ro_rings[il + 1][jt], ro_rings[il][jt]])
            bm.faces.new([ri_rings[il][jt], ri_rings[il + 1][jt], ri_rings[il + 1][it], ri_rings[il][it]])
    for it in range(n_lon):
        jt = (it + 1) % n_lon
        bm.faces.new([ro_rings[-1][it], ri_rings[-1][it], ri_rings[-1][jt], ro_rings[-1][jt]])
    _link_bm(bm, f"{name}_hat_crown", hat_mat, parent=hg)

    # Doblez inferior grueso abrazando frente y sienes
    bm_c = bmesh.new()
    r_c_out = head_r * 1.26
    r_c_in  = head_r * 1.06
    c_h = 0.14 * s
    b_o, t_o, b_i, t_i = [], [], [], []
    for it in range(n_lon):
        th = (2.0 * math.pi * it) / n_lon
        rib = 1.0 + 0.025 * math.cos(th * 7.0)
        sx, sy = math.sin(th), -math.cos(th)
        b_o.append(bm_c.verts.new((sx * r_c_out * rib, sy * r_c_out * rib, -0.02 * s)))
        t_o.append(bm_c.verts.new((sx * r_c_out * rib, sy * r_c_out * rib, c_h)))
        b_i.append(bm_c.verts.new((sx * r_c_in, sy * r_c_in, -0.02 * s)))
        t_i.append(bm_c.verts.new((sx * r_c_in, sy * r_c_in, c_h)))
    for it in range(n_lon):
        jt = (it + 1) % n_lon
        bm_c.faces.new([b_o[it], b_o[jt], t_o[jt], t_o[it]])
        bm_c.faces.new([b_i[jt], b_i[it], t_i[it], t_i[jt]])
        bm_c.faces.new([t_o[it], t_o[jt], t_i[jt], t_i[it]])
        bm_c.faces.new([b_i[it], b_i[jt], b_o[jt], b_o[it]])
    _link_bm(bm_c, f"{name}_hat_cuff", hat_mat, parent=hg)
    return hg


# -------------------- 4. SOMBRERO MEXICANO COMPLETO (COPA + TOQUILLA + ALA CURVADA) --------------------

def build_sombrero(root, name, hat_col, head_center=(0.0, 0.0, 2.22), head_r=0.40, band_col=(0.18, 0.12, 0.08, 1.0)):
    """Construye un sombrero mexicano estilizado completo (copa moldeada, toquilla y ala curvada con grosor)."""
    cx, cy, cz = head_center
    s = head_r / 0.40
    m_ht = _make_mat(f"{name}_ht", hat_col, 0.88)
    m_bd = _make_mat(f"{name}_ht_band", band_col, 0.78)

    hg = bpy.data.objects.new(f"{name}_hatgrp", None)
    bpy.context.collection.objects.link(hg)
    hg.parent = root
    hg.location = (cx, cy, cz + 0.24 * s)
    hg.rotation_euler = (-0.04, 0.0, 0.0)

    n_lon = 16
    # 1. Ala curvada con grosor real (suave elevación en los bordes laterales!)
    bm_b = bmesh.new()
    r_in  = head_r * 1.08
    r_mid = head_r * 1.68
    r_out = head_r * 2.18
    thk = 0.048 * s
    rings_t = [[], [], []]
    rings_b = [[], [], []]
    for it in range(n_lon):
        th = (2.0 * math.pi * it) / n_lon
        sx, sy = math.sin(th), -math.cos(th)
        side_curl = (sx * sx) * 0.11 * s  # ala ligeramente levantada a los lados
        for ri_idx, (rad, dz) in enumerate(((r_in, 0.0), (r_mid, 0.015 * s + side_curl * 0.45), (r_out, 0.045 * s + side_curl))):
            rings_t[ri_idx].append(bm_b.verts.new((sx * rad, sy * rad, dz + thk * 0.5)))
            rings_b[ri_idx].append(bm_b.verts.new((sx * rad, sy * rad, dz - thk * 0.5)))
    for ri_idx in range(2):
        for it in range(n_lon):
            jt = (it + 1) % n_lon
            bm_b.faces.new([rings_t[ri_idx][it], rings_t[ri_idx + 1][it], rings_t[ri_idx + 1][jt], rings_t[ri_idx][jt]])
            bm_b.faces.new([rings_b[ri_idx][jt], rings_b[ri_idx + 1][jt], rings_b[ri_idx + 1][it], rings_b[ri_idx][it]])
    for it in range(n_lon):
        jt = (it + 1) % n_lon
        bm_b.faces.new([rings_t[2][it], rings_b[2][it], rings_b[2][jt], rings_t[2][jt]])
        bm_b.faces.new([rings_b[0][it], rings_t[0][it], rings_t[0][jt], rings_b[0][jt]])
    _link_bm(bm_b, f"{name}_hat_brim", m_ht, parent=hg)

    # 2. Copa moldeada con ligera hendidura clásica en el centro superior
    bm_c = bmesh.new()
    c_h = 0.42 * s
    r_base = head_r * 1.18
    r_top  = head_r * 0.94
    v_center = bm_c.verts.new((0.0, 0.0, c_h - 0.055 * s))  # hendidura superior
    b_ring, m_ring, t_ring = [], [], []
    for it in range(n_lon):
        th = (2.0 * math.pi * it) / n_lon
        sx, sy = math.sin(th), -math.cos(th)
        b_ring.append(bm_c.verts.new((sx * r_base, sy * r_base, 0.0)))
        m_ring.append(bm_c.verts.new((sx * (r_base * 0.95), sy * (r_base * 0.95), c_h * 0.58)))
        t_ring.append(bm_c.verts.new((sx * r_top, sy * r_top, c_h)))
    for it in range(n_lon):
        jt = (it + 1) % n_lon
        bm_c.faces.new([b_ring[it], b_ring[jt], m_ring[jt], m_ring[it]])
        bm_c.faces.new([m_ring[it], m_ring[jt], t_ring[jt], t_ring[it]])
        bm_c.faces.new([t_ring[it], t_ring[jt], v_center])
    bm_c.faces.new(list(reversed(b_ring)))
    _link_bm(bm_c, f"{name}_hat_crown", m_ht, parent=hg)

    # 3. Toquilla / cinta oscura alrededor de la base de la copa
    bm_bd = bmesh.new()
    b_b, b_t = [], []
    r_bd = r_base * 1.025
    for it in range(n_lon):
        th = (2.0 * math.pi * it) / n_lon
        sx, sy = math.sin(th), -math.cos(th)
        b_b.append(bm_bd.verts.new((sx * r_bd, sy * r_bd, 0.02 * s)))
        b_t.append(bm_bd.verts.new((sx * r_bd, sy * r_bd, 0.11 * s)))
    for it in range(n_lon):
        jt = (it + 1) % n_lon
        bm_bd.faces.new([b_b[it], b_b[jt], b_t[jt], b_t[it]])
    _link_bm(bm_bd, f"{name}_hat_band", m_bd, parent=hg)
    return hg


# -------------------- 5. LENTES COMPLETOS CON PUENTE Y PATILLAS --------------------

def build_glasses(root, name, head_center=(0.0, 0.0, 2.22), head_r=0.40, z_off=0.04):
    """Construye lentes estilizados con marcos, puente nasal y patillas apoyadas sobre las orejas."""
    cx, cy, cz = head_center
    s = head_r / 0.40
    m_gl = _make_mat(f"{name}_gl", (0.12, 0.12, 0.14, 1.0), 0.35)
    gz = cz + z_off * s
    gy = cy - 0.44 * s
    _bm_box(f"{name}_gL", (0.22 * s, 0.032 * s, 0.155 * s), (cx - 0.15 * s, gy, gz), m_gl, bw=0.01 * s, parent=root)
    _bm_box(f"{name}_gR", (0.22 * s, 0.032 * s, 0.155 * s), (cx + 0.15 * s, gy, gz), m_gl, bw=0.01 * s, parent=root)
    _bm_box(f"{name}_gB", (0.10 * s, 0.030 * s, 0.032 * s), (cx, gy, gz + 0.01 * s), m_gl, bw=0.005 * s, parent=root)
    # Patillas laterales rectas desde las esquinas exteriores de los lentes hasta arriba de las orejas!
    _bm_box(f"{name}_gArmL", (0.028 * s, 0.44 * s, 0.030 * s), (cx - 0.32 * s, cy - 0.22 * s, gz + 0.02 * s), m_gl, rot=(0, 0,  0.26), bw=0.005 * s, parent=root)
    _bm_box(f"{name}_gArmR", (0.028 * s, 0.44 * s, 0.030 * s), (cx + 0.32 * s, cy - 0.22 * s, gz + 0.02 * s), m_gl, rot=(0, 0, -0.26), bw=0.005 * s, parent=root)


# -------------------- 6. CONTROL CON / SIN GORRA (REVERSIBLE) --------------------

def _descendants(root):
    res = []
    stack = [root]
    while stack:
        cur = stack.pop()
        for o in bpy.data.objects:
            if o.parent == cur:
                res.append(o)
                stack.append(o)
    return res


def has_headwear(root_obj) -> bool:
    """Indica si el personaje tiene gorra, gorro o sombrero."""
    nm = root_obj.name
    for o in _descendants(root_obj):
        if o.name.startswith((f"{nm}_capgrp", f"{nm}_hatgrp", f"{nm}_cap_", f"{nm}_hat_")):
            return True
    return False


def set_headwear_visible(root_obj, visible: bool = True, frame: int | None = None):
    """
    Muestra u oculta temporalmente la gorra/sombrero/gorro del personaje.
      - visible=True  -> muestra gorra/sombrero y oculta `{name}_hair_top` para evitar intersecciones.
      - visible=False -> oculta gorra/sombrero y muestra `{name}_hair_top` (peinado completo 360°!).
    Si se indica `frame`, inserta keyframes de `hide_render` y `hide_viewport` para animar la transición.
    """
    nm = root_obj.name
    for o in _descendants(root_obj):
        is_hw = o.name.startswith((f"{nm}_capgrp", f"{nm}_hatgrp", f"{nm}_cap_", f"{nm}_hat_"))
        is_top = (o.name == f"{nm}_hair_top")
        if is_hw:
            o.hide_viewport = not visible
            o.hide_render = not visible
            if frame is not None:
                o.keyframe_insert(data_path="hide_viewport", frame=frame)
                o.keyframe_insert(data_path="hide_render", frame=frame)
        elif is_top:
            o.hide_viewport = visible
            o.hide_render = visible
            if frame is not None:
                o.keyframe_insert(data_path="hide_viewport", frame=frame)
                o.keyframe_insert(data_path="hide_render", frame=frame)

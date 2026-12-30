"""
COLONIA SAN JUDAS DEL SUR v3 — Stage 360° EXPANDIDO (240m x 190m)
Corrige TODOS los puntos del feedback:
  1. CERO encime de banquetas en intersecciones (banquetas segmentadas con cruces peatonales limpios).
  2. Colores de fachada mexicanos RICOS y auténticos (terracota, ocre, cobalto, olivo, coral, guinda, crema cálida).
  3. Casas MUCHO más detalladas: rodapié, molduras, pretil, ventanas con marco + repisa + herrería,
     balcones, marquesinas, bajantes de agua, puertas/portones, tinacos con base, antenas, tendederos.
  4. Calles NO solo cuadradas: agrega 2 calles diagonales ('DIAGONAL SAN JUDAS' y 'CALLE DEL CERRO')
     con edificios en esquina/chaflán y lotes en ángulo.
  5. MÁS DEL DOBLE de casas (>55 casas detalladas en total!) con pocas pudientes (6) revueltas entre
     mayoría de medias y varias humildes.
  6. Callejón del Aguacate real y encerrado con graffitis, fogata, vidrios y 'El Punto' (tenis colgados).
"""

import json
import math
import random
import sys
from pathlib import Path
import bpy
import bmesh
import mathutils

HERE = Path(__file__).parent
ROT_DIR = HERE / "rotulos"
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import build_trafico_cdmx as traf
import build_ambiente_cdmx as amb
import build_mexicanidad_extra as mxe


def _mat(name, color, roughness=0.88, metallic=0.0, emission=0.0):
    ex = bpy.data.materials.get(name)
    if ex:
        return ex
    m = bpy.data.materials.new(name=name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if emission > 0.0 and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = color
        bsdf.inputs["Emission Strength"].default_value = emission
    return m


def _img_mat(name, img_path, use_alpha=False):
    if not img_path.exists():
        return None
    ex = bpy.data.materials.get(name)
    if ex:
        return ex
    m = bpy.data.materials.new(name=name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(img_path), check_existing=True)
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    if use_alpha:
        nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
        try:
            m.surface_render_method = "BLENDED"
        except Exception:
            pass
    bsdf.inputs["Roughness"].default_value = 0.88
    return m


def _irregular_poly(name, rx, ry, n_verts, seed, z_base, height, mat, loc, jag=0.42):
    """Genera una losa/poligono plano IRREGULAR y dentado (baches reales, manchas, charcos)."""
    rng = random.Random(seed)
    bm = bmesh.new()
    bot, top = [], []
    # Deformacion de eje para formas alargadas / en L / irregulares (NUNCA circulos!)
    skew_x = rng.uniform(-0.35, 0.35)
    for i in range(n_verts):
        ang = (2.0 * math.pi * i) / n_verts
        rad_mod = 1.0 + rng.uniform(-jag, jag)
        px = math.cos(ang) * rx * rad_mod + math.sin(ang * 2.0) * rx * skew_x
        py = math.sin(ang) * ry * rad_mod + rng.uniform(-ry * 0.14, ry * 0.14)
        bot.append(bm.verts.new((px, py, z_base)))
        top.append(bm.verts.new((px, py, z_base + height)))
    bm.faces.new(top)
    for i in range(n_verts):
        j = (i + 1) % n_verts
        bm.faces.new([bot[i], bot[j], top[j], top[i]])
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(ob)
    ob.location = (loc[0], loc[1], 0.0)
    ob.data.materials.append(mat)
    return ob


def _add_bache(name, loc, size, mats, puddle=False, z_base=0.0):
    """Bache real IRREGULAR de forma aleatoria: borde roto, interior oscuro y charco opcional."""
    sx, sy = size
    seed = abs(hash(name)) % 10000
    m_rim = _mat("V3_BacheRim", (0.34, 0.32, 0.30, 1.0), 0.96)
    m_in = _mat("V3_BacheIn", (0.05, 0.05, 0.06, 1.0), 0.95)
    m_pud = _mat("V3_Puddle", (0.14, 0.17, 0.16, 1.0), 0.08, 0.18)
    _irregular_poly(f"{name}_rim", sx * 0.62, sy * 0.56, 11, seed, z_base, 0.016, m_rim, loc, jag=0.40)
    _irregular_poly(f"{name}_in",  sx * 0.46, sy * 0.40, 11, seed, z_base, 0.024, m_in,  loc, jag=0.38)
    if puddle:
        _irregular_poly(f"{name}_pud", sx * 0.35, sy * 0.30, 10, seed, z_base, 0.028, m_pud, loc, jag=0.34)


def _add_grieta(name, loc, rot_z, length, mats, z_base=0.0):
    """Grieta delgada, continua y quebrada en el asfalto (cinta conectada sin palos separados)."""
    seed = abs(hash(name)) % 10000
    rng = random.Random(seed)
    m_cr = _mat("V3_Crack", (0.04, 0.04, 0.05, 1.0), 0.96)
    ca, sa = math.cos(rot_z), math.sin(rot_z)
    n_pts = 8
    hw = 0.018
    bm = bmesh.new()
    left_v, right_v = [], []
    y_off = 0.0
    for i in range(n_pts):
        u = (i / (n_pts - 1)) - 0.5
        s = u * length
        if 0 < i < n_pts - 1:
            y_off += rng.uniform(-0.22, 0.22)
        px = loc[0] + s * ca - y_off * sa
        py = loc[1] + s * sa + y_off * ca
        left_v.append(bm.verts.new((px - hw * sa, py + hw * ca, z_base + 0.015)))
        right_v.append(bm.verts.new((px + hw * sa, py - hw * ca, z_base + 0.015)))
    for i in range(n_pts - 1):
        bm.faces.new([left_v[i], right_v[i], right_v[i + 1], left_v[i + 1]])
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(m_cr)


def _box(name, size, loc, mat, rot=(0, 0, 0), bevel_w=0.0, parent=None):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if bevel_w > 0.0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(bevel_w, min(size) * 0.3), segments=1, affect="EDGES")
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


def _ico(name, r, loc, mat, subdiv=1, scale=(1, 1, 1)):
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
    return ob


def _trapezoid_house_mesh(name, w_front, w_back, d, h, mat, parent):
    """Genera un cuerpo trapezoidal real (lote irregular en ángulo / esquina de calle diagonal)."""
    bm = bmesh.new()
    hwf, hwb, hd = w_front * 0.5, w_back * 0.5, d * 0.5
    v = [
        bm.verts.new((-hwf, -hd, 0)), bm.verts.new((hwf, -hd, 0)),
        bm.verts.new((hwb, hd, 0)),   bm.verts.new((-hwb, hd, 0)),
        bm.verts.new((-hwf, -hd, h)), bm.verts.new((hwf, -hd, h)),
        bm.verts.new((hwb, hd, h)),   bm.verts.new((-hwb, hd, h)),
    ]
    faces = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
    for f in faces:
        bm.faces.new([v[i] for i in f])
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(mat)
    ob.parent = parent
    return ob


def _plane_tex(name, w, h, loc, rot, mat, parent=None):
    if mat is None:
        return None
    bm = bmesh.new()
    hw, hh = w * 0.5, h * 0.5
    v = [bm.verts.new((-hw, -hh, 0)), bm.verts.new((hw, -hh, 0)), bm.verts.new((hw, hh, 0)), bm.verts.new((-hw, hh, 0))]
    f = bm.faces.new(v)
    uv = bm.loops.layers.uv.new("UVMap")
    for lp, coord in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        lp[uv].uv = coord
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


def build_mats():
    return {
        "asph":    _mat("V3_Asph", (0.17, 0.17, 0.19, 1.0), 0.94),
        "asph_d":  _mat("V3_AsphD", (0.12, 0.12, 0.14, 1.0), 0.94),
        "line_w":  _mat("V3_LineW", (0.90, 0.87, 0.80, 1.0), 0.86),
        "side":    _mat("V3_Side", (0.58, 0.56, 0.52, 1.0), 0.92),
        "curb_y":  _mat("V3_CurbY", (0.86, 0.66, 0.10, 1.0), 0.88),
        "grass":   _mat("V3_Grass", (0.20, 0.42, 0.18, 1.0), 0.94),
        "court":   _mat("V3_Court", (0.14, 0.44, 0.28, 1.0), 0.88),
        "dirt":    _mat("V3_Dirt", (0.38, 0.34, 0.28, 1.0), 0.96),
        "block":   _mat("V3_Block", (0.48, 0.47, 0.44, 1.0), 0.94),
        "brick":   _mat("V3_Brick", (0.54, 0.22, 0.14, 1.0), 0.92),
        "tin":     _mat("V3_Tin", (0.52, 0.54, 0.56, 1.0), 0.50, 0.68),
        "iron":    _mat("V3_Iron", (0.10, 0.11, 0.13, 1.0), 0.52, 0.72),
        "frame_w": _mat("V3_FrmW", (0.88, 0.85, 0.80, 1.0), 0.78),
        "glass":   _mat("V3_Glass", (0.12, 0.20, 0.28, 1.0), 0.14, 0.22),
        "shutter": _mat("V3_Shut", (0.54, 0.56, 0.58, 1.0), 0.48, 0.58),
        "wood":    _mat("V3_Wood", (0.42, 0.25, 0.13, 1.0), 0.84),
        "stone":   _mat("V3_Stone", (0.38, 0.36, 0.34, 1.0), 0.90),
        "tinaco":  _mat("V3_Tinaco", (0.08, 0.08, 0.10, 1.0), 0.62),
        "pole":    _mat("V3_Pole", (0.52, 0.51, 0.48, 1.0), 0.90),
        "cable":   _mat("V3_Cable", (0.04, 0.04, 0.05, 1.0), 0.65),
        "hill":    _mat("V3_Hill", (0.34, 0.42, 0.32, 1.0), 0.96),
        "led_w":   _mat("MX_LedW", (1.0, 0.92, 0.74, 1.0), 0.2, emission=3.6),
        "fire_o":  _mat("V3_FireO", (1.0, 0.38, 0.05, 1.0), 0.3, emission=4.8),
        "fire_y":  _mat("V3_FireY", (1.0, 0.84, 0.14, 1.0), 0.3, emission=6.5),
        "rust":    _mat("V3_Rust", (0.38, 0.18, 0.10, 1.0), 0.84),
        "shoe":    _mat("V3_Shoe", (0.88, 0.88, 0.85, 1.0), 0.72),
        "lux_w":   _mat("V3_LuxW", (0.86, 0.82, 0.76, 1.0), 0.62),
        # Paleta CDMX ULTRA VIVA (compensada para AgX -> colores alegres y ricos!)
        "walls": [
            _mat("V3_W_Terr",   (0.95, 0.20, 0.05, 1.0), 0.84),  # Terracota intensa
            _mat("V3_W_Ochre",  (0.98, 0.60, 0.04, 1.0), 0.84),  # Amarillo cempasúchil / ocre vivo
            _mat("V3_W_Cobalto",(0.06, 0.26, 0.88, 1.0), 0.84),  # Azul cobalto intenso
            _mat("V3_W_Olivo",  (0.24, 0.64, 0.10, 1.0), 0.84),  # Verde vivo mexicano
            _mat("V3_W_Guinda", (0.76, 0.06, 0.12, 1.0), 0.84),  # Rojo vino / carmesí
            _mat("V3_W_Crema",  (0.95, 0.78, 0.44, 1.0), 0.84),  # Crema solar / mostaza suave
            _mat("V3_W_Coral",  (0.98, 0.26, 0.14, 1.0), 0.84),  # Coral vibrante
            _mat("V3_W_VerdeB", (0.04, 0.58, 0.28, 1.0), 0.84),  # Verde bandera vivo
            _mat("V3_W_RosaM",  (0.96, 0.08, 0.44, 1.0), 0.84),  # Rosa mexicano puro
        ],
        "rodapies": [
            _mat("V3_Rod1", (0.30, 0.24, 0.20, 1.0), 0.92),
            _mat("V3_Rod2", (0.24, 0.26, 0.28, 1.0), 0.92),
            _mat("V3_Rod3", (0.42, 0.18, 0.14, 1.0), 0.92),
        ],
        "toldos": [
            _mat("V3_TolR", (0.72, 0.14, 0.14, 1.0), 0.78),
            _mat("V3_TolG", (0.12, 0.42, 0.22, 1.0), 0.78),
            _mat("V3_TolB", (0.14, 0.30, 0.62, 1.0), 0.78),
        ],
        "rot_esquina": _img_mat("V3_GrafEsq", ROT_DIR / "graffiti_esquina.png"),
        "rot_tags":    _img_mat("V3_GrafTag", ROT_DIR / "graffiti_tags.png"),
    }


def _add_window_with_bars(parent, prefix, x, y_face, z, mats, w=1.28, h=1.18):
    """Ventana detallada: marco blanco, vidrio oscuro, repisa inferior y rejas de herrería (cero coplanaridad)."""
    _box(f"{prefix}_fr", (w + 0.16, 0.10, h + 0.16), (x, y_face - 0.05, z), mats["frame_w"], parent=parent)
    _box(f"{prefix}_gl", (w, 0.06, h), (x, y_face - 0.09, z), mats["glass"], parent=parent)
    _box(f"{prefix}_sil", (w + 0.28, 0.24, 0.10), (x, y_face - 0.12, z - h * 0.5 - 0.14), mats["stone"], parent=parent)
    # Rejas de herrería verticales + barra media desplazada 2 cm al frente (cero z-fighting en cruces)
    for bx in (-w * 0.30, 0.0, w * 0.30):
        _box(f"{prefix}_bv{bx:.1f}", (0.04, 0.03, h), (x + bx, y_face - 0.15, z), mats["iron"], parent=parent)
    _box(f"{prefix}_bh", (w, 0.03, 0.04), (x, y_face - 0.185, z), mats["iron"], parent=parent)


def add_detailed_house(name, x, y, w, d, tier, rot_z, mats, rng, shop_mat=None, trapezoid=False):
    """
    Construye una casa altamente detallada alineada a cualquier ángulo rot_z (la fachada mira a -Y local).
    Soporta forma trapezoidal real (lotes irregulares en calles diagonales!).
    """
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    root.location = (x, y, 0.0)
    root.rotation_euler = (0.0, 0.0, rot_z)
    yf = -d * 0.5

    if tier == "pudiente":
        h = 9.0
        _box(f"{name}_b", (w, d, h), (0, 0, h * 0.5), mats["lux_w"], bevel_w=0.05, parent=root)
        # Volumen de piedra a la izquierda (sin tocar ni coplanarizarse con vigas/madera de la derecha)
        _box(f"{name}_st", (w * 0.42, d + 0.24, h * 0.94), (-w * 0.28, -0.10, h * 0.47), mats["stone"], parent=root)
        # Marquesinas / losas horizontales de fierro SOLO en la mitad derecha (sobresalen 6 cm mas que piedra; cero coplanaridad!)
        _box(f"{name}_mar",  (w * 0.54, d + 0.30, 0.28), (w * 0.22, -0.13, 3.15), mats["iron"], parent=root)
        _box(f"{name}_mar2", (w * 0.54, d + 0.30, 0.28), (w * 0.22, -0.13, 6.25), mats["iron"], parent=root)
        # Panel de madera piso 2 + 5 vigas verticales limpiamente POR DELANTE del panel (cero z-fighting!)
        _box(f"{name}_wd", (w * 0.48, 0.10, 2.65), (w * 0.21, yf - 0.08, 4.70), mats["wood"], parent=root)
        for lx in range(5):
            _box(f"{name}_lv{lx}", (0.08, 0.08, 2.55), (w * (0.01 + lx * 0.095), yf - 0.19, 4.70), mats["wood"], parent=root)
        _box(f"{name}_pre", (w - 0.04, d + 0.14, 0.55), (0, 0, h + 0.28), mats["lux_w"], parent=root)
        # Portón negro moderno + LEDs + balcón de vidrio (todos en mitad derecha sin invadir piedra ni casas vecinas)
        _box(f"{name}_gar", (w * 0.48, 0.10, 2.55), (w * 0.21, yf - 0.07, 1.28), mats["iron"], parent=root)
        _box(f"{name}_led", (w * 0.46, 0.10, 0.08), (w * 0.21, yf - 0.18, 2.90), mats["led_w"], parent=root)
        _box(f"{name}_bal", (w * 0.50, 0.76, 0.16), (w * 0.21, yf - 0.68, 6.26), mats["lux_w"], parent=root)
        _box(f"{name}_bgl", (w * 0.50, 0.06, 0.94), (w * 0.21, yf - 1.01, 6.82), mats["glass"], parent=root)
        _box(f"{name}_win", (w * 0.46, 0.10, 2.05), (w * 0.21, yf - 0.07, 7.62), mats["glass"], parent=root)

    elif tier == "pobre":
        h1 = 3.1
        m1 = mats["block"] if rng.random() < 0.6 else mats["brick"]
        if trapezoid:
            _trapezoid_house_mesh(f"{name}_b1", w * 0.86, w * 1.02, d, h1, m1, root)
        else:
            _box(f"{name}_b1", (w, d, h1), (0, 0, h1 * 0.5), m1, parent=root)
        two_fl = rng.random() < 0.55
        top_z = h1
        if two_fl:
            h2 = 2.6
            _box(f"{name}_b2", (w * 0.94, d * 0.94, h2), (0, 0, h1 + h2 * 0.5), mats["brick"], parent=root)
            top_z = h1 + h2
        # Techo de lámina inclinado (sin invadir casas vecinas en X) + varillas "vivas"
        _box(f"{name}_rf", (w - 0.02, d + 0.45, 0.14), (0, 0, top_z + 0.12), mats["tin"], rot=(0.07, 0, 0), parent=root)
        for rx in (-w * 0.36, -w * 0.12, w * 0.36):
            _cyl(f"{name}_vr{rx:.1f}", 0.03, 0.03, rng.uniform(0.65, 1.05), (rx, yf + 0.5, top_z + 0.48), mats["rust"], segs=6, parent=root)
        # Puerta sencilla + ventana chica con herrería
        _box(f"{name}_dr", (1.12, 0.14, 2.15), (-w * 0.22, yf - 0.04, 1.08), mats["wood"], parent=root)
        _add_window_with_bars(root, f"{name}_w1", w * 0.22, yf, 1.72, mats, w=1.0, h=0.95)
        if two_fl:
            _add_window_with_bars(root, f"{name}_w2", 0.0, yf, 4.35, mats, w=1.1, h=0.95)
        # Bote de basura o maceta de bote en la puerta
        if rng.random() < 0.6:
            _cyl(f"{name}_tin", 0.48, 0.48, 1.05, (w * 0.2, 0.4, top_z + 0.65), mats["tinaco"], segs=10, parent=root)

    else:
        # Rango medio DETALLADO clásico CDMX
        pisos = rng.choice([2, 2, 3])
        h = pisos * 3.0
        wm = rng.choice(mats["walls"])
        rm = rng.choice(mats["rodapies"])
        if trapezoid:
            _trapezoid_house_mesh(f"{name}_b", w * 0.88, w * 1.02, d, h, wm, root)
        else:
            _box(f"{name}_b", (w, d, h), (0, 0, h * 0.5), wm, bevel_w=0.02, parent=root)
        # Rodapié + molduras entre pisos + pretil (sobresalen en Y pero no en X para cero choque muro-a-muro!)
        _box(f"{name}_rod", (w - 0.02, d + 0.08, 0.95), (0, 0, 0.475), rm, parent=root)
        for pz in range(1, pisos):
            _box(f"{name}_mld{pz}", (w - 0.02, d + 0.22, 0.20), (0, 0, pz * 3.0), mats["frame_w"], parent=root)
        _box(f"{name}_pre", (w - 0.02, d + 0.18, 0.52), (0, 0, h + 0.26), wm, parent=root)
        _box(f"{name}_cop", (w - 0.02, d + 0.28, 0.12), (0, 0, h + 0.56), mats["stone"], parent=root)
        # Bajante de agua vertical
        _cyl(f"{name}_pipe", 0.055, 0.055, h, (w * 0.46, yf - 0.10, h * 0.5), mats["iron"], segs=8, parent=root)
        # Ventanas con marco, repisa y herrería + balcón en el piso 2
        for pz in range(1, pisos):
            for wx in (-w * 0.26, w * 0.26):
                _add_window_with_bars(root, f"{name}_w{pz}_{wx:.1f}", wx, yf, pz * 3.0 + 1.55, mats)
            if pz == 1 and rng.random() < 0.65:
                _box(f"{name}_bal", (w * 0.55, 0.72, 0.14), (0, yf - 0.36, 3.08), mats["stone"], parent=root)
                _box(f"{name}_bfr", (w * 0.55, 0.05, 0.88), (0, yf - 0.68, 3.58), mats["iron"], parent=root)
        # Planta baja: negocio con cortina metálica + toldito + rótulo, o casa con zaguán/marquesina
        if shop_mat is not None or rng.random() < 0.36:
            _box(f"{name}_sh", (w * 0.58, 0.14, 2.45), (0, yf - 0.04, 1.22), mats["shutter"], parent=root)
            _box(f"{name}_tol", (w * 0.68, 0.92, 0.10), (0, yf - 0.48, 2.66), rng.choice(mats["toldos"]), rot=(0.24, 0, 0), parent=root)
            if shop_mat is not None:
                _plane_tex(f"{name}_sgn", w * 0.68, 0.88, (0, yf - 0.16, 3.22), (math.pi * 0.5, 0, 0), shop_mat, parent=root)
        else:
            _box(f"{name}_dr", (1.35, 0.14, 2.35), (-w * 0.22, yf - 0.04, 1.18), mats["iron"], parent=root)
            _box(f"{name}_mq", (1.75, 0.72, 0.12), (-w * 0.22, yf - 0.38, 2.52), mats["stone"], parent=root)
            _add_window_with_bars(root, f"{name}_w0", w * 0.22, yf, 1.62, mats, w=1.22, h=1.08)
        # Detalles en azotea: tinaco sobre base, Dish/gas
        tx = rng.uniform(-w * 0.22, w * 0.22)
        _box(f"{name}_tbase", (1.15, 1.15, 0.45), (tx, 0.2, h + 0.22), mats["block"], parent=root)
        _cyl(f"{name}_tin", 0.50, 0.50, 1.15, (tx, 0.2, h + 1.02), mats["tinaco"], segs=10, parent=root)
        if rng.random() < 0.35:
            mxe.make_antena_dish(f"{name}_dsh", (x - w * 0.22, y + 0.4, h + 0.4), rot_z=rng.uniform(-0.6, 0.6))
        elif rng.random() < 0.28:
            mxe.make_tanque_estacionario(f"{name}_gas", (x + w * 0.2, y - 0.4, h + 0.4))


def _subtract_intervals(base_min, base_max, holes):
    """Resta una lista de intervalos (h0, h1) a [base_min, base_max] devolviendo tramos limpios > 1.0 m."""
    merged = []
    for h0, h1 in sorted(holes):
        if merged and h0 <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], h1))
        else:
            merged.append((h0, h1))
    spans = []
    cur = base_min
    for h0, h1 in merged:
        if h0 - cur > 1.0:
            spans.append((cur, min(h0, base_max)))
        cur = max(cur, h1)
    if base_max - cur > 1.0:
        spans.append((cur, base_max))
    return spans


def _diag_overlap_interval(diag_specs, is_ew, strip_min, strip_max, pad=0.15):
    """
    Calcula los intervalos exactos donde calles diagonales intersectan una franja de banqueta
    (is_ew=True -> franja horizontal en Y=[strip_min, strip_max], devuelve huecos en X;
     is_ew=False -> franja vertical en X=[strip_min, strip_max], devuelve huecos en Y).
    """
    holes = []
    for cx, cy, length, width, ang_rad in diag_specs:
        ca, sa = math.cos(ang_rad), math.sin(ang_rad)
        hl, hw = length * 0.5, width * 0.5 + pad
        # Muestreo denso a lo largo del eje de la diagonal para recortar con exactitud milimétrica
        xs_hit = []
        steps = 220
        for k in range(steps + 1):
            s = -hl + (2.0 * hl * k) / steps
            for t in (-hw, 0.0, hw):
                px = cx + s * ca - t * sa
                py = cy + s * sa + t * ca
                if is_ew:
                    if strip_min - pad <= py <= strip_max + pad:
                        xs_hit.append(px)
                else:
                    if strip_min - pad <= px <= strip_max + pad:
                        xs_hit.append(py)
        if xs_hit:
            holes.append((min(xs_hit) - pad, max(xs_hit) + pad))
    return holes


def _segmented_ew_sidewalks(name, y_center, road_w, x_min, x_max, cross_specs, diag_specs, mats):
    """
    Banquetas E–W SEGMENTADAS entre calles N–S y diagonales.
    Guarnición amarilla (`gr_*`) y banqueta gris (`bq_*`) son 100% DISJUNTAS (cero coplanaridad/flickering!).
    """
    base_holes = [(cx - cw * 0.5 - 0.005, cx + cw * 0.5 + 0.005) for cx, cw in cross_specs]
    for side in (-1, 1):
        y_edge = y_center + side * (road_w * 0.5)
        y_lo = min(y_edge, y_edge + side * 1.65)
        y_hi = max(y_edge, y_edge + side * 1.65)
        holes = base_holes + _diag_overlap_interval(diag_specs, True, y_lo, y_hi)
        spans = _subtract_intervals(x_min, x_max, holes)
        # Guarnición: [0.005 .. 0.165] desde el filo de la calle; Banqueta: [0.169 .. 1.650] (4 mm de separación real!)
        gr_y = y_center + side * (road_w * 0.5 + 0.085)
        bq_y = y_center + side * (road_w * 0.5 + 0.9095)
        for si, (a, b) in enumerate(spans):
            ln = b - a
            xm = (a + b) * 0.5
            _box(f"gr_{name}_{si}_{side}", (ln, 0.160, 0.188), (xm, gr_y, 0.074), mats["curb_y"])
            _box(f"bq_{name}_{si}_{side}", (ln, 1.481, 0.180), (xm, bq_y, 0.070), mats["side"])


def _segmented_ns_sidewalks(name, x_center, road_w, y_min, y_max, cross_ew_specs, diag_specs, mats):
    """
    Banquetas N–S SEGMENTADAS respetando el ancho completo de cada calle E–W + sus 2 banquetas (1.65 m c/u)
    y las calles diagonales -> ¡CERO traslapes BQ-BQ, CERO BQ-GR y CERO BQ-ROAD!
    """
    base_holes = [(cy - (cw * 0.5 + 1.655), cy + (cw * 0.5 + 1.655)) for cy, cw in cross_ew_specs]
    for side in (-1, 1):
        x_edge = x_center + side * (road_w * 0.5)
        x_lo = min(x_edge, x_edge + side * 1.65)
        x_hi = max(x_edge, x_edge + side * 1.65)
        holes = base_holes + _diag_overlap_interval(diag_specs, False, x_lo, x_hi)
        spans = _subtract_intervals(y_min, y_max, holes)
        gr_x = x_center + side * (road_w * 0.5 + 0.085)
        bq_x = x_center + side * (road_w * 0.5 + 0.9095)
        for si, (a, b) in enumerate(spans):
            ln = b - a
            ym = (a + b) * 0.5
            _box(f"gr_{name}_{si}_{side}", (0.160, ln, 0.188), (gr_x, ym, 0.074), mats["curb_y"])
            _box(f"bq_{name}_{si}_{side}", (1.481, ln, 0.180), (bq_x, ym, 0.070), mats["side"])


def _add_crosswalk(name, x, y, horizontal, mats):
    for i in range(-3, 4):
        if horizontal:
            _box(f"{name}_{i}", (1.6, 0.42, 0.02), (x, y + i * 0.85, 0.015), mats["line_w"])
        else:
            _box(f"{name}_{i}", (0.42, 1.6, 0.02), (x + i * 0.85, y, 0.015), mats["line_w"])


def build_colonia_v3():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    eng = bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items
    scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in eng else "BLENDER_EEVEE"
    try:
        scene.view_settings.view_transform = "AgX"
    except Exception:
        pass

    mats = build_mats()
    rng = random.Random(2027)

    # Suelo base expandido (260 x 210 m)
    _box("suelo_base", (260.0, 210.0, 0.40), (0.0, 0.0, -0.22), mats["dirt"])

    # ---- 1. RED VIAL: CALLES PRINCIPALES + 2 DIAGONALES (CERO ENCIME DE BANQUETAS, BORDES NI CALLES!) ----
    ew_roads = [("av_insurgentes", 0.0, 7.8), ("calle_zapata", 32.0, 6.8), ("calle_16sept", -32.0, 6.8)]
    ns_roads = [("calle_madero", -56.0, 6.8), ("calle_juarez", 0.0, 6.8), ("calle_hidalgo", 56.0, 6.8)]
    diag_specs = [
        (32.0, 48.0, 66.0, 6.2, math.radians(26)),
        (-36.0, -48.0, 68.0, 6.2, math.radians(-19)),
    ]
    ns_cross_specs = [(rx, rw) for _, rx, rw in ns_roads]
    ew_cross_specs = [(ry, rw) for _, ry, rw in ew_roads]

    for nm, ry, rw in ew_roads:
        _box(f"road_{nm}", (210.0, rw, 0.16), (0.0, ry, -0.08), mats["asph"])
        _segmented_ew_sidewalks(nm, ry, rw, -105.0, 105.0, ns_cross_specs, diag_specs, mats)
        for dx in range(-96, 100, 6):
            if any(abs(dx - rx) < 5.5 for _, rx, _ in ns_roads):
                continue
            _box(f"ln_{nm}_{dx}", (2.6, 0.14, 0.02), (dx, ry, 0.01), mats["line_w"])

    ew_road_holes = [(ry - rw * 0.5 - 0.004, ry + rw * 0.5 + 0.004) for _, ry, rw in ew_roads]
    for nm, rx, rw in ns_roads:
        # Segmentar el asfalto N–S entre calles E–W para cero z-fighting calle-calle a cualquier distancia!
        for rseg, (ya, yb) in enumerate(_subtract_intervals(-64.0, 64.0, ew_road_holes)):
            _box(f"road_{nm}_{rseg}", (rw, yb - ya, 0.16), (rx, (ya + yb) * 0.5, -0.08), mats["asph"])
        _segmented_ns_sidewalks(nm, rx, rw, -64.0, 64.0, ew_cross_specs, diag_specs, mats)
        for dy in range(-58, 62, 6):
            if any(abs(dy - ry) < 5.5 for _, ry, _ in ew_roads):
                continue
            _box(f"ln_{nm}_{dy}", (0.14, 2.6, 0.02), (rx, dy, 0.012), mats["line_w"])

    # Pasos peatonales limpios en intersecciones clave
    for rx in (-56.0, 0.0, 56.0):
        for ry in (-32.0, 0.0, 32.0):
            _add_crosswalk(f"cw_{rx:.0f}_{ry:.0f}", rx + 4.4, ry, True, mats)
            _add_crosswalk(f"cw2_{rx:.0f}_{ry:.0f}", rx, ry + 4.6, False, mats)

    # ---- 2 CALLES DIAGONALES REALES (rompen la cuadrícula rígida; +8 mm limpio sobre uniones!) ----
    # Diagonal San Judas (ángulo +26°) en el cuadrante noreste
    _box("road_diag_ne", (66.0, 6.2, 0.16), (32.0, 48.0, -0.072), mats["asph"], rot=(0, 0, math.radians(26)))
    _box("ln_diag_ne", (60.0, 0.14, 0.02), (32.0, 48.0, 0.018), mats["line_w"], rot=(0, 0, math.radians(26)))
    # Calle del Cerro (ángulo -19°) en el cuadrante suroeste
    _box("road_diag_sw", (68.0, 6.2, 0.16), (-36.0, -48.0, -0.072), mats["asph"], rot=(0, 0, math.radians(-19)))
    _box("ln_diag_sw", (62.0, 0.14, 0.02), (-36.0, -48.0, 0.018), mats["line_w"], rot=(0, 0, math.radians(-19)))

    # Topes amarillos, coladeras, parches, BACHES Y GRIETAS reales en las calles (cero encime tope-bache!)
    for tx, ty in ((-27.5, 0.0), (20.0, 0.0), (-26.0, -32.0), (28.0, 32.0)):
        mxe.make_tope_amarillo(f"Tope_{tx:.0f}_{ty:.0f}", (tx, ty, 0.0), length=7.2, rot_z=math.pi * 0.5)
    for cx, cy in ((-14.0, 3.3), (14.0, -3.3), (-38.0, 3.3), (36.0, -3.3)):
        mxe.make_coladera_cdmx(f"Col_{cx:.0f}", (cx, cy, 0.0))
    for px, py in ((-30.0, 1.4), (-8.0, -1.6), (26.0, 1.2), (12.0, 31.0)):
        mxe.make_parche_asfalto(f"Par_{px:.0f}", (px, py, 0.0))

    # Baches bien visibles (con bordes rotos y charcos en algunos)
    baches_calle = [
        ("Bache_Av1", (-21.5, -1.2), (1.45, 1.05), True),
        ("Bache_Av2", (-15.0,  1.6), (1.25, 0.95), False),
        ("Bache_Av3", (-3.2,  -2.2), (1.35, 1.00), True),
        ("Bache_Av4", (9.5,    1.4), (1.50, 1.10), False),
        ("Bache_Av5", (24.5,  -1.8), (1.30, 0.95), True),
        ("Bache_Av6", (-39.0,  1.8), (1.60, 1.15), False),
        ("Bache_Zp1", (-18.0, 31.2), (1.40, 1.00), True),
        ("Bache_S16", (16.0, -31.0), (1.45, 1.05), False),
    ]
    for bn, bl, bs, bp in baches_calle:
        _add_bache(bn, bl, bs, mats, puddle=bp, z_base=0.0)

    grietas_calle = [
        ("Grieta_Av1", (-23.0, 0.5), 0.35, 4.2),
        ("Grieta_Av2", (-11.0, -0.4), -0.28, 3.8),
        ("Grieta_Av3", (4.5, 2.0), 0.18, 4.5),
        ("Grieta_Av4", (18.0, -0.8), -0.42, 3.6),
        ("Grieta_Av5", (-33.0, -1.2), 0.25, 4.0),
        ("Grieta_C1", (-55.2, 12.0), 1.45, 3.8),
        ("Grieta_C2", (0.8, -14.0), 1.72, 4.2),
    ]
    for gn, gl, gr, gln in grietas_calle:
        _add_grieta(gn, gl, gr, gln, mats, z_base=0.0)

    # ---- 2. >58 CASAS DETALLADAS (MUCHAS MEDIAS, ALGUNAS POBRES, SOLO 6 PUDIENTES REVUELTAS!) ----
    shop_files = [
        "la_guadalupana.png", "farmacia.png", "tortilleria.png", "tacos_don_beto.png",
        "estetica_karen.png", "ciber_papeleria.png", "vulcanizadora.png", "ferreteria.png",
        "panaderia.png", "polleria.png", "lavanderia.png", "purificadora.png",
    ]
    shop_mats = [_img_mat(f"V3_Sh_{sf}", ROT_DIR / sf) for sf in shop_files]
    shop_idx = 0

    counts = {"pudiente": 0, "medio": 0, "pobre": 0}
    houses_meta = []

    def place_house(tag, hx, hy, w, d, tier, rz, shop=False, trap=False):
        nonlocal shop_idx
        sm = None
        if shop and tier == "medio" and shop_idx < len(shop_mats):
            sm = shop_mats[shop_idx]
            shop_idx += 1
        add_detailed_house(tag, hx, hy, w, d, tier, rz, mats, rng, shop_mat=sm, trapezoid=trap)
        counts[tier] += 1
        houses_meta.append({"name": tag, "pos": [round(hx, 1), round(hy, 1)], "tier": tier, "rot_deg": round(math.degrees(rz), 1)})

    # Av. Insurgentes Norte (y=+10.2) y Sur (y=-10.2) — omitimos x=-26 N para el Callejón del Aguacate!
    av_xs = [-47, -37, -14, -9.5, 10, 19.5, 29, 39, 47, -70, -80, 70, 80]
    pud_set = {(-37, 10.2), (19.5, 10.2), (-14, -10.2), (39, -10.2), (-70, 10.2), (70, -10.2)}
    pob_set = {(-9.5, 10.2), (-47, -10.2), (29, 10.2), (-80, -10.2), (80, 10.2)}
    av_widths = {10: 9.40, 19.5: 9.40, 29: 9.40, 39: 7.90, 47: 7.90}

    for xh in av_xs:
        if xh == -9.5:
            continue
        wh = av_widths.get(xh, 9.8)
        # Norte (mira al sur -> rot_z=0) — muro a muro SIN traslape con casas vecinas!
        tier_n = "pudiente" if (xh, 10.2) in pud_set else ("pobre" if (xh, 10.2) in pob_set else "medio")
        place_house(f"AVN_{xh}", xh, 10.2, wh, 8.2, tier_n, 0.0, shop=(abs(xh) < 42))
        # Sur (mira al norte -> rot_z=pi)
        tier_s = "pudiente" if (xh, -10.2) in pud_set else ("pobre" if (xh, -10.2) in pob_set else "medio")
        place_house(f"AVS_{xh}", xh, -10.2, wh, 8.2, tier_s, math.pi, shop=(abs(xh) < 42))

    # Calle Emiliano Zapata (y=+22.0 mirando al norte y y=+42.0 mirando al sur) — muro a muro!
    for idx, xh in enumerate([-46, -36, -12, 34, 44, -70, -80, 70, 80]):
        t1 = "pobre" if idx % 5 == 0 else "medio"
        place_house(f"ZPS_{xh}", xh, 22.0, 9.8, 8.0, t1, math.pi)
    for idx, xh in enumerate([-46, -36, -24, -12, 66, 76, -68, -78]):
        t2 = "pobre" if idx % 4 == 1 else "medio"
        place_house(f"ZPN_{xh}", xh, 42.0, 9.8, 8.0, t2, 0.0)

    # Calle 16 de Septiembre (y=-22.0 mirando al sur y y=-42.0 mirando al norte) — muro a muro!
    for idx, xh in enumerate([-46, -36, -16, 12, 38, 46, -70, 70]):
        t1 = "pobre" if idx % 4 == 0 else "medio"
        wh = 7.90 if xh in (38, 46) else 9.8
        place_house(f"S16N_{xh}", xh, -22.0, wh, 8.0, t1, 0.0)
    for idx, xh in enumerate([12, 22, 32, 42, 68, 78]):
        t2 = "pobre" if idx % 4 == 2 else "medio"
        place_house(f"S16S_{xh}", xh, -42.0, 9.8, 8.0, t2, math.pi)

    # Casas de relleno interior (preservando nombres canonicos sin encimar lotes existentes!)
    fill_specs = [
        ("FILL_-70_20",  -90.0,  22.0, math.pi),
        ("FILL_-80_-22", -80.0, -22.0, 0.0),
        ("FILL_70_-22",   90.0, -22.0, 0.0),
        ("FILL_80_-22",   80.0, -22.0, 0.0),
        ("FILL_-4_-10.2", -4.0, -10.2, math.pi),
    ]
    for ftag, fx, fy, frz in fill_specs:
        place_house(ftag, fx, fy, 9.6, 8.0, "medio", frz)

    # ---- PLACITA TRIANGULAR EXACTA aprovechando TODO el triángulo entre Zapata y Diagonal San Judas ----
    # Vértices exactos (cero invasión a carriles):
    #   Izq: (17.5, 37.1) | Der-Sur: (50.2, 37.1) | Der-Norte: (50.2, 52.8)
    mx, my = 35.8, 41.4
    m_can = _mat("V3_Cantera", (0.82, 0.72, 0.56, 1.0), 0.84)
    m_brz = _mat("V3_Bronze", (0.86, 0.62, 0.14, 1.0), 0.28, 0.84)
    m_plz = _mat("V3_PlzPad", (0.72, 0.66, 0.58, 1.0), 0.88)
    m_lamp = _mat("V3_LampG", (1.0, 0.90, 0.52, 1.0), 0.15, emission=4.4)
    # Losa triangular exacta (bmesh) con borde/guarnición limpia
    def _tri_slab(nm, pts, z0, z1, mat):
        bm = bmesh.new()
        b = [bm.verts.new((px, py, z0)) for px, py in pts]
        t = [bm.verts.new((px, py, z1)) for px, py in pts]
        bm.faces.new(t)
        bm.faces.new(list(reversed(b)))
        for i in range(len(pts)):
            j = (i + 1) % len(pts)
            bm.faces.new([b[i], b[j], t[j], t[i]])
        mesh = bpy.data.meshes.new(nm)
        bm.to_mesh(mesh)
        bm.free()
        ob = bpy.data.objects.new(nm, mesh)
        bpy.context.collection.objects.link(ob)
        ob.data.materials.append(mat)
        return ob

    _tri_slab("mon_plaza_curb", [(17.5, 37.1), (50.2, 37.1), (50.2, 52.8)], 0.0, 0.14, m_can)
    _tri_slab("mon_plaza_pad",  [(18.6, 37.4), (49.8, 37.4), (49.8, 52.1)], 0.0, 0.16, m_plz)
    _cyl("mon_pasto", 2.4, 2.4, 0.18, (mx, my, 0.10), mats["grass"], segs=16)
    _cyl("mon_borde", 2.6, 2.6, 0.24, (mx, my, 0.13), m_can, segs=16)
    _cyl("mon_step1", 1.55, 1.4, 0.46, (mx, my, 0.40), m_can, segs=8)
    _cyl("mon_step2", 1.05, 0.9, 0.80, (mx, my, 1.00), m_can, segs=8)
    _cyl("mon_col",   0.54, 0.34, 4.4, (mx, my, 3.60), m_can, segs=8)
    _ico("mon_top",   0.64, (mx, my, 6.20), m_brz, subdiv=1)
    # 4 bancas, 3 faroles, puesto de elotes, bici de tacos de canasta, tambo azul, macetas y bicicleta!
    amb.make_banca_parque("MonBanca1", (31.6, 39.2, 0.16), rot_z=-0.35)
    amb.make_banca_parque("MonBanca2", (40.2, 39.2, 0.16), rot_z=0.35)
    amb.make_banca_parque("MonBanca3", (43.5, 44.2, 0.16), rot_z=2.15)
    amb.make_banca_parque("MonBanca4", (47.2, 41.2, 0.16), rot_z=1.55)
    for lx, ly in ((28.6, 38.6), (39.6, 44.2), (46.8, 48.0)):
        _cyl(f"mon_lp_{lx:.0f}", 0.07, 0.06, 3.3, (lx, ly, 1.65), mats["iron"], segs=8)
        _ico(f"mon_lb_{lx:.0f}", 0.21, (lx, ly, 3.45), m_lamp, subdiv=1)
    mxe.make_tambo_azul_basura("MonTambo", (41.4, 38.2, 0.16))
    mxe.make_maceta_bote("MonMac1", (32.4, 41.8, 0.16))
    mxe.make_maceta_bote("MonMac2", (39.2, 42.2, 0.16))
    amb.make_maceta_llanta("MonLlanta", (25.6, 38.8, 0.16), seed=14)
    amb.make_bicicleta("MonBici", (27.4, 38.9, 0.16), rot_z=0.55, color=(0.90, 0.18, 0.14, 1.0))
    mxe.make_bici_tacos_canasta("MonCanasta", (44.8, 39.2, 0.16), rot_z=-0.5)
    # 4 árboles / jacarandas en la parte ancha del triángulo (100% dentro de la losa)
    m_tr_p = _mat("V3_TrunkP", (0.34, 0.22, 0.13, 1.0), 0.92)
    m_lf_p = _mat("V3_LeafP",  (0.14, 0.56, 0.14, 1.0), 0.86)
    m_jc_p = _mat("V3_JacP",   (0.62, 0.24, 0.88, 1.0), 0.84)
    for ti, (tx, ty, fol) in enumerate([
        (24.0, 38.6, m_jc_p),
        (46.5, 45.6, m_lf_p),
        (48.0, 49.4, m_jc_p),
        (48.2, 39.2, m_lf_p),
    ]):
        _cyl(f"mon_tr_{ti}", 0.19, 0.14, 2.2, (tx, ty, 1.1), m_tr_p, segs=7)
        _ico(f"mon_fl_{ti}", 1.45, (tx, ty, 2.7), fol, subdiv=1, scale=(1.1, 1.0, 0.85))

    # ---- RELLENO DE VIDA en todos los espacios libres entre casas de la colonia ----
    # Tendederos de ropa en patios/azoteas/huecos
    for tx, ty, tz in [(-41.5, 16.0, 0.0), (24.5, 10.2, 0.0), (-5.0, 22.0, 0.0), (50.0, -22.0, 0.0), (-64.0, -10.2, 0.0), (62.0, 10.2, 0.0)]:
        amb.make_tendedero(f"TendGap_{tx:.0f}_{ty:.0f}", (tx, ty, tz), span=3.6, seed=int(abs(tx + ty)))
    # Puestos de comida en esquinas y huecos (elotes movido dentro de la plaza limpia!)
    mxe.make_puesto_elotes("ElotesGap1", (mx + 5.2, my - 0.3, 0.12), rot_z=0.4)
    mxe.make_puesto_tacos("TacosGap2", (-24.0, -22.0, 0.0), rot_z=math.pi)
    mxe.make_triciclo_tamales("TamalesGap3", (29.0, -16.2, 0.0), rot_z=0.8)
    mxe.make_bici_tacos_canasta("CanastaGap4", (2.5, 22.0, 0.0), rot_z=0.3)
    # Coches y motos estacionadas en los huecos laterales
    traf.make_vehiculo("bocho", "ParkGap_Bocho", loc=(24.2, 10.4, 0.0), rot_z=0.0, seed=101)
    traf.make_vehiculo("chevy_pop", "ParkGap_Chevy", loc=(-26.0, -22.0, 0.0), rot_z=0.0, seed=102)
    traf.make_vehiculo("tsuru", "ParkGap_Tsuru", loc=(-5.0, 10.2, 0.0), rot_z=0.0, seed=103)
    traf.make_vehiculo("moto_italika", "ParkGap_Moto1", loc=(-19.2, 10.2, 0.0), rot_z=0.4, seed=104)
    traf.make_vehiculo("moto_motoneta", "ParkGap_Moto2", loc=(14.6, 10.2, 0.0), rot_z=-0.3, seed=105)
    traf.make_vehiculo("moto_cargo", "ParkGap_Moto3", loc=(34.0, -22.0, 0.0), rot_z=0.2, seed=106)
    # Montañas de basura con tambo azul en huecos traseros
    for bi, (bx, by) in enumerate([(-63.5, 10.2), (63.5, -10.2), (-29.5, 22.0), (50.5, 22.0), (-41.5, -42.0)]):
        amb.make_bolsas_basura(f"MtnBasA_{bi}", (bx, by, 0.0))
        amb.make_bolsas_basura(f"MtnBasB_{bi}", (bx + 0.85, by + 0.35, 0.0))
        mxe.make_tambo_azul_basura(f"MtnDrum_{bi}", (bx - 0.65, by - 0.25, 0.0))

    # Casas ALINEADAS A LAS 2 CALLES DIAGONALES (con lotes TRAPEZOIDALES en esquina sin traslape!)
    ang_ne = math.radians(26)
    for i, s in enumerate([-16.0, -7.2, 1.6, 10.4, 19.2]):
        bx = 32.0 + s * math.cos(ang_ne) - 8.5 * math.sin(ang_ne)
        by = 48.0 + s * math.sin(ang_ne) + 8.5 * math.cos(ang_ne)
        place_house(f"DIAGNE_{i}", bx, by, 8.4, 7.6, "pobre" if i == 4 else "medio", ang_ne, trap=(i in (0, 4)))

    ang_sw = math.radians(-19)
    for i, s in enumerate([-16.0, -7.2, 1.6, 10.4, 19.2]):
        bx = -36.0 + s * math.cos(ang_sw) + 8.5 * math.sin(ang_sw)
        by = -48.0 + s * math.sin(ang_sw) - 8.5 * math.cos(ang_sw)
        place_house(f"DIAGSW_{i}", bx, by, 8.4, 7.6, "pobre" if i == 0 else "medio", ang_sw + math.pi, trap=(i in (0, 4)))

    # ---- 3. CALLEJÓN DEL AGUACATE REAL: SUCIO, GRAFITEADO, BASURA, MANCHAS, GRIETAS Y BACHES! ----
    ax = -26.0
    _box("callejon_piso", (4.2, 22.0, 0.16), (ax, 16.5, 0.02), mats["asph_d"])
    _box("callejon_muro_L", (0.55, 21.5, 4.8), (ax - 2.25, 16.5, 2.4), mats["block"])
    _box("callejon_muro_R", (0.55, 21.5, 4.8), (ax + 2.25, 16.5, 2.4), mats["brick"])
    mxe.make_barda_vidrios("CallejonVidrios", (ax, 26.8, 0.0), length=4.4)

    # Manchas de humedad / escurrimientos / hollín / mugre pesada en ambos muros y piso
    m_grime = _mat("V3_Grime", (0.11, 0.10, 0.09, 1.0), 0.96)
    m_moss = _mat("V3_Moss", (0.13, 0.19, 0.10, 1.0), 0.96)
    m_soot = _mat("V3_Soot", (0.05, 0.05, 0.05, 1.0), 0.97)
    m_leak = _mat("V3_Leak", (0.16, 0.15, 0.14, 1.0), 0.95)
    _box("mugre_muro_L1", (0.08, 20.5, 0.88), (ax - 1.94, 16.0, 0.44), m_grime)
    _box("mugre_muro_R1", (0.08, 20.5, 0.78), (ax + 1.94, 16.5, 0.39), m_moss)
    for si, sy in enumerate((10.5, 13.4, 17.8, 21.5)):
        _box(f"escurr_L_{si}", (0.06, 0.65, 2.2), (ax - 1.93, sy, 3.6), m_leak)
        _box(f"escurr_R_{si}", (0.06, 0.55, 1.8), (ax + 1.93, sy + 0.9, 3.8), m_leak)
    _irregular_poly("hollin_fogata", 1.55, 1.35, 12, 91, 0.10, 0.015, m_soot, (ax, 16.8), jag=0.35)
    _irregular_poly("mancha_aceite", 0.95, 0.70, 10, 44, 0.10, 0.014, m_soot, (ax + 0.4, 13.2), jag=0.40)

    # Baches IRREGULARES, charco y grietas finas DENTRO del callejón
    _add_bache("Bache_Cal1", (ax - 0.52, 11.8), (1.35, 0.78), mats, puddle=True, z_base=0.10)
    _add_bache("Bache_Cal2", (ax + 0.62, 19.6), (1.15, 0.92), mats, puddle=False, z_base=0.10)
    _add_bache("Bache_Cal3", (ax + 0.15, 14.8), (0.85, 1.25), mats, puddle=True, z_base=0.10)
    _add_grieta("Grieta_Cal1", (ax + 0.2, 9.8), 0.92, 3.8, mats, z_base=0.10)
    _add_grieta("Grieta_Cal2", (ax - 0.4, 14.5), 1.35, 4.2, mats, z_base=0.10)
    _add_grieta("Grieta_Cal3", (ax + 0.3, 18.2), 0.65, 3.2, mats, z_base=0.10)

    # Mucha basura tirada: bolsas negras amontonadas, papeles sucios, cajas, llanta vieja, latas y botellas
    for bi, (bx, by) in enumerate([(-1.35, 11.0), (1.38, 13.4), (-1.28, 15.8), (1.30, 20.6), (-0.85, 22.8)]):
        amb.make_bolsas_basura(f"BasCal_{bi}", (ax + bx, by, 0.10))
    _cyl("llanta_tirada", 0.36, 0.36, 0.22, (ax + 1.38, 11.4, 0.21), mats["tinaco"], rot=(0.15, 0.08, 0.0), segs=12)
    m_pap = _mat("V3_Paper", (0.82, 0.80, 0.72, 1.0), 0.94)
    for pi, (px, py, pz_r) in enumerate([(-0.4, 9.4, 0.4), (0.7, 10.2, 1.1), (-0.8, 12.6, 2.2), (0.2, 13.9, 0.8), (-0.2, 15.5, 1.7), (0.9, 17.1, 0.5)]):
        _box(f"papel_cal_{pi}", (0.28, 0.22, 0.015), (ax + px, py, 0.112), m_pap, rot=(0, 0, pz_r))
    _box("carton_cal1", (1.25, 0.88, 0.03), (ax + 1.0, 16.2, 0.115), _mat("V3_Cart", (0.52, 0.38, 0.24, 1.0), 0.95), rot=(0, 0, 0.35))
    _box("carton_cal2", (0.95, 0.72, 0.03), (ax - 0.95, 13.5, 0.115), _mat("V3_Cart2", (0.46, 0.34, 0.22, 1.0), 0.95), rot=(0, 0, -0.45))
    _box("huacal_cal", (0.62, 0.46, 0.38), (ax + 1.25, 17.6, 0.29), mats["wood"], rot=(0, 0, 0.28))
    m_can = _mat("V3_Can", (0.72, 0.16, 0.16, 1.0), 0.45, 0.7)
    m_btl = _mat("V3_BtlG", (0.14, 0.42, 0.16, 1.0), 0.20)
    for li, (lx, ly) in enumerate([(-0.9, 10.6), (0.8, 11.9), (-1.1, 14.9), (0.5, 15.2), (-0.4, 18.8), (1.0, 19.2)]):
        if li % 2 == 0:
            _cyl(f"lata_{li}", 0.045, 0.045, 0.14, (ax + lx, ly, 0.15), m_can, rot=(1.4, 0.2, li), segs=8)
        else:
            _cyl(f"bot_{li}", 0.048, 0.022, 0.28, (ax + lx, ly, 0.16), m_btl, rot=(1.3, 0.1, li * 0.8), segs=8)

    # GRAFFITIS INDIVIDUALES (fondo transparente, sueltos uno por uno — ¡NO hoja completa!)
    # Separación controlada (5.5–6 cm por fuera del muro + visible_shadow=False): integrados a la pared, cero z-fighting
    GDIR = ROT_DIR / "graffitis_indiv"
    indiv_alley = [
        ("graf_el_punto.png",   (ax - 1.92, 11.8, 2.05), (math.pi * 0.5, 0,  math.pi * 0.5), 2.15, 1.38),
        ("graf_nino_spray.png", (ax - 1.92, 15.4, 1.75), (math.pi * 0.5, 0,  math.pi * 0.5), 1.65, 1.62),
        ("graf_tags.png",       (ax - 1.92, 19.6, 2.20), (math.pi * 0.5, 0,  math.pi * 0.5), 1.95, 1.55),
        ("graf_perro_spray.png",(ax + 1.92, 12.6, 1.80), (math.pi * 0.5, 0, -math.pi * 0.5), 1.80, 1.48),
        ("graf_throwup.png",    (ax + 1.92, 16.5, 2.35), (math.pi * 0.5, 0, -math.pi * 0.5), 2.65, 1.15),
        ("graf_cara.png",       (ax + 1.92, 20.4, 1.90), (math.pi * 0.5, 0, -math.pi * 0.5), 1.90, 1.48),
    ]
    for i, (gf, gl, gr, gw, gh) in enumerate(indiv_alley):
        gm = _img_mat(f"V3_GI_A{i}_{gf}", GDIR / gf, use_alpha=True)
        if gm:
            ob_g = _plane_tex(f"GrafAlley_{i}", gw, gh, gl, gr, gm)
            if ob_g and hasattr(ob_g, "visible_shadow"):
                ob_g.visible_shadow = False

    # Otros graffitis individuales ESPARCIDOS con moderación POR FUERA de muros (6 cm del paramento)
    indiv_street = [
        ("graf_cdmx.png",     (-47.0,  6.04, 1.85), (math.pi * 0.5, 0, 0),            2.40, 1.42),
        ("graf_barrio.png",   ( 29.0,  6.04, 1.75), (math.pi * 0.5, 0, 0),            2.50, 1.45),
        ("graf_zona_sur.png", (-47.0, -6.04, 1.90), (math.pi * 0.5, 0, math.pi),      2.20, 1.50),
        ("graf_tepito.png",   (-36.0, 17.94, 1.80), (math.pi * 0.5, 0, 0),            2.35, 1.28),
        ("graf_calle.png",    ( 12.0,-17.94, 1.85), (math.pi * 0.5, 0, math.pi),      2.15, 1.38),
        ("graf_spidey.png",   (-46.0, 17.94, 1.95), (math.pi * 0.5, 0, 0),            2.40, 2.36),
    ]
    for i, (gf, gl, gr, gw, gh) in enumerate(indiv_street):
        gm = _img_mat(f"V3_GI_S{i}_{gf}", GDIR / gf, use_alpha=(gf != "graf_spidey.png"))
        if gm:
            ob_g = _plane_tex(f"GrafStreet_{i}", gw, gh, gl, gr, gm)
            if ob_g and hasattr(ob_g, "visible_shadow"):
                ob_g.visible_shadow = False

    _cyl("tambo_fogata", 0.34, 0.34, 0.88, (ax, 16.8, 0.44), mats["rust"], segs=14)
    _cyl("fog_f1", 0.24, 0.02, 0.58, (ax, 16.8, 1.10), mats["fire_o"], segs=7)
    _cyl("fog_f2", 0.15, 0.02, 0.42, (ax + 0.06, 16.75, 1.04), mats["fire_y"], segs=7)
    _box("sillon_callejon", (1.65, 0.72, 0.65), (ax - 0.95, 18.0, 0.34), mats["dirt"], rot=(0, 0, -0.35), bevel_w=0.06)
    _box("cable_punto", (4.5, 0.035, 0.035), (ax, 22.4, 4.45), mats["cable"])
    _box("aguj_1", (0.025, 0.025, 0.36), (ax - 0.12, 22.4, 4.28), mats["cable"])
    _box("aguj_2", (0.025, 0.025, 0.44), (ax + 0.12, 22.4, 4.24), mats["cable"])
    _box("tenis_1", (0.20, 0.32, 0.15), (ax - 0.12, 22.4, 4.08), mats["shoe"], rot=(0.2, 0.3, 0))
    _box("tenis_2", (0.20, 0.32, 0.15), (ax + 0.12, 22.4, 3.98), mats["shoe"], rot=(-0.2, -0.25, 0))
    amb.make_papel_picado("PapelCallejon", loc=(ax, 10.6, 4.2), span=4.4, seed=31)
    bpy.ops.object.light_add(type="POINT", location=(ax, 16.8, 1.6))
    fl = bpy.context.object
    fl.data.color = (1.0, 0.48, 0.14)
    fl.data.energy = 260.0

    # ---- 4. PLAZA CON KIOSCO + CANCHA RÁPIDA ----
    _box("plaza_piso", (16.0, 14.0, 0.16), (25.0, -22.0, 0.06), mats["side"])
    _cyl("kiosco_base", 2.8, 2.8, 0.55, (25.0, -22.0, 0.34), mats["curb_y"], segs=8)
    _cyl("kiosco_techo", 3.2, 0.20, 1.8, (25.0, -22.0, 3.8), _mat("V3_KioG", (0.12, 0.42, 0.24, 1.0), 0.65), segs=8)
    _box("cancha_piso", (18.0, 11.0, 0.16), (19.0, 21.5, 0.06), mats["court"])

    # ---- 5. TRÁFICO (20 MODELOS ALEATORIOS + CARROS SUBIDOS A LA BANQUETA) ----
    for tp, lc, tilt, rz, sd in [
        ("chevy_pop", (-19.0, 3.65, 0.075),  0.095, math.pi * 0.5, 11),
        ("bocho",     (12.0, -3.65, 0.075), -0.095, -math.pi * 0.5, 22),
        ("pointer",   (33.0, 3.65, 0.075),   0.095, math.pi * 0.5, 33),
        ("tsuru",     (-34.0, -3.65, 0.075),-0.095, -math.pi * 0.5, 44),
    ]:
        ob = traf.make_vehiculo(tp, f"Curb_{tp}", loc=lc, rot_z=rz, seed=sd)
        ob.rotation_euler = (tilt, 0.0, rz)

    for tp, lc, rz, sd in [
        ("versa",        (-12.0, -1.9, 0.0),  math.pi * 0.5, 51),
        ("urvan",        (16.0, 1.9, 0.0),   -math.pi * 0.5, 52),
        ("pickup_np300", (-32.0, 1.9, 0.0),  -math.pi * 0.5, 53),
        ("spark",        (34.0, -1.9, 0.0),   math.pi * 0.5, 54),
        ("moto_italika", (-6.0, 0.3, 0.0),   -math.pi * 0.5, 55),
        ("moto_cargo",   (22.0, -0.4, 0.0),   math.pi * 0.5, 56),
        ("camion_caja",  (-44.0, -1.9, 0.0),  math.pi * 0.5, 57),
    ]:
        traf.make_vehiculo(tp, f"Traf_{tp}", loc=lc, rot_z=rz, seed=sd)

    # ---- 6. PROPS DE MEXICANIDAD + PÁJAROS EN CABLES + CABLEBÚS ----
    mxe.make_puesto_tacos("PuestoTacosAv", (-9.0, 4.75, 0.16), rot_z=math.pi)
    mxe.make_triciclo_tamales("TamalesAv", (14.5, 4.65, 0.16), rot_z=-math.pi * 0.5)
    mxe.make_altar_callejero("AltarEsq", (-21.8, 4.95, 0.16), rot_z=0.0)
    mxe.make_caseta_telefonica("CasetaAv", (-4.5, -4.75, 0.16))
    mxe.make_medidor_cfe("MedidorAv", (-16.0, 5.15, 0.16))
    mxe.make_apartador_cubeta("CubetaAv1", (-13.0, 3.2, 0.0))
    mxe.make_apartador_garrafon("GarrafonAv1", (19.0, -3.2, 0.0))
    mxe.make_rejas_refresco("RejasAv", (-12.0, 5.05, 0.16))
    mxe.make_silla_plastico_blanca("SillaAv", (-10.6, 4.95, 0.16), rot_z=0.4)
    amb.make_puesto_periodicos("PuestoPer", (7.5, 4.75, 0.16))
    amb.make_papel_picado("PapelAv1", loc=(-14.0, 0.0, 5.6), span=11.0, rot_z=math.pi * 0.5, seed=14)
    amb.make_papel_picado("PapelAv2", loc=(22.0, 0.0, 5.6), span=11.0, rot_z=math.pi * 0.5, seed=28)

    for px in (-48.0, -20.0, 8.0, 36.0, 64.0):
        _box(f"poste_{px:.0f}", (0.24, 0.24, 6.4), (px, 4.05, 3.2), mats["pole"])
    _box("cable_av_n", (118.0, 0.04, 0.04), (8.0, 4.05, 5.65), mats["cable"])
    amb.poblar_pajaros_cables(y=4.05, z=5.65, x_min=-44.0, x_max=44.0, count=20, seed=77)

    # ---- 7. ORILLAS LLENAS DE ÁRBOLES (JACARANDAS Y FRESNOS) + LADERA DE CERRO CON CASITAS DE COLORES ----
    m_trunk = _mat("V3_Trunk", (0.34, 0.22, 0.13, 1.0), 0.92)
    m_leaf1 = _mat("V3_Leaf1", (0.18, 0.50, 0.18, 1.0), 0.88)
    m_leaf2 = _mat("V3_Leaf2", (0.28, 0.58, 0.20, 1.0), 0.88)
    m_jaca  = _mat("V3_Jacar", (0.56, 0.34, 0.78, 1.0), 0.86)  # Jacaranda morada CDMX!

    rng_t = random.Random(303)
    tree_spots = []
    # Cinturón arbolado norte, sur, este y oeste (sin tocar casas diagonales!)
    for tx in range(-108, 112, 11):
        tree_spots.append((tx + rng_t.uniform(-2, 2), -54.0 + rng_t.uniform(-6, 4)))
        if 4 <= tx <= 48:
            continue  # evita perforar casas de Diagonal San Judas!
        tree_spots.append((tx + rng_t.uniform(-2, 2),  60.0 + rng_t.uniform(-2, 4)))
    for ty in range(-48, 52, 11):
        tree_spots.append((-94.0 + rng_t.uniform(-6, 4), ty + rng_t.uniform(-2, 2)))
        tree_spots.append(( 94.0 + rng_t.uniform(-4, 6), ty + rng_t.uniform(-2, 2)))
    # Árboles en la plaza del kiosco, lotes baldíos Y ALREDEDOR DE ALGUNAS CASAS!
    tree_spots.extend([
        (20.0, -25.0), (31.0, -25.0), (20.0, -17.0), (31.0, -17.0), (-34.0, -22.0), (36.0, 22.0),
        # Alrededor de casas (patios, costados y esquinas residenciales)
        (-42.0, 15.8), (-18.5, 16.2), (-6.0, 16.4), (24.5, 15.8), (44.5, 16.0),
        (-63.0, 16.2), (63.0, 16.2), (-52.0, -16.0), (-22.0, -16.0), (4.8, -16.0),
        (44.5, -16.0), (-63.0, -16.0), (63.0, -16.0), (-30.0, 42.0),
        (-52.0, 42.0), (52.0, 42.0), (28.0, -42.0), (-12.0, -42.0),
    ])
    for ti, (tx, ty) in enumerate(tree_spots):
        th = rng_t.uniform(3.8, 6.2)
        cr = rng_t.uniform(2.1, 3.2)
        fol = m_jaca if ti % 5 == 0 else (m_leaf1 if ti % 2 == 0 else m_leaf2)
        _cyl(f"tr_{ti}", 0.28, 0.20, th * 0.58, (tx, ty, th * 0.29), m_trunk, segs=7)
        _ico(f"fl_{ti}", cr, (tx, ty, th * 0.72), fol, subdiv=1, scale=(1.1, 1.0, 0.85))

    # Cerros verdes cálidos 360° + CASITAS DE COLORES TREPANDO LA LADERA NORTE (100% CDMX!)
    m_hill_w = _mat("V3_HillW", (0.30, 0.48, 0.24, 1.0), 0.94)
    for hn, hl, hs in [
        ("h1", (-75.0, 118.0, -4.0), (66, 36, 32)),
        ("h2", (12.0, 122.0, -4.0), (74, 40, 36)),
        ("h3", (92.0, 114.0, -4.0), (64, 34, 30)),
        ("h4", (-128.0, 8.0, -4.0), (42, 74, 28)),
        ("h5", (128.0, -8.0, -4.0), (42, 74, 28)),
        ("h6", (0.0, -124.0, -4.0), (92, 38, 28)),
    ]:
        _ico(hn, 1.0, hl, m_hill_w, subdiv=2, scale=hs)

    # Ladera escalonada norte: 2 CALLES EN TERRAZA con muro de contención sólido (CERO casas flotando!)
    for row_i, (ry, rz, n_c) in enumerate([(70.0, 2.8, 12), (83.0, 8.4, 12)]):
        # Plataforma sólida que baja hasta z=-1.0 + calle de asfalto de la ladera
        _box(f"lad_base_{row_i}", (168.0, 14.0, rz + 1.0), (0.0, ry + 1.5, (rz - 1.0) * 0.5), mats["stone"])
        _box(f"lad_road_{row_i}", (166.0, 5.4, 0.22), (0.0, ry - 2.6, rz + 0.08), mats["asph"])
        _box(f"lad_curb_{row_i}", (166.0, 0.24, 0.26), (0.0, ry + 0.1, rz + 0.13), mats["curb_y"])
        for ci in range(n_c):
            hx = -74.0 + ci * (148.0 / max(1, n_c - 1))
            hw = 12.2  # muro a muro en la ladera!
            hd = 6.2
            hh = rng_t.uniform(4.2, 6.4)
            # La casa nace 1.2m por debajo del nivel de la terraza -> ¡jamás flota!
            _box(f"lad_{row_i}_{ci}", (hw, hd, hh + 1.2), (hx, ry + 3.4, rz + (hh - 1.2) * 0.5), rng_t.choice(mats["walls"]), bevel_w=0.0)
            _box(f"lad_r_{row_i}_{ci}", (hw + 0.25, hd + 0.25, 0.22), (hx, ry + 3.4, rz + hh + 0.1), mats["tin"])
            _box(f"lad_w_{row_i}_{ci}", (1.4, 0.18, 1.2), (hx - 2.2, ry + 0.25, rz + 2.4), mats["glass"])
            _box(f"lad_w2_{row_i}_{ci}", (1.4, 0.18, 1.2), (hx + 2.2, ry + 0.25, rz + 2.4), mats["glass"])
            _cyl(f"lad_t_{row_i}_{ci}", 0.45, 0.45, 1.0, (hx, ry + 3.8, rz + hh + 0.65), mats["tinaco"], segs=8)

    _box("cable_cb", (160.0, 0.05, 0.05), (0.0, 72.0, 19.0), mats["cable"])
    mxe.make_cablebus_cabina("CB_1", (-24.0, 72.0, 16.45), rot_z=math.pi * 0.5)
    mxe.make_cablebus_cabina("CB_2", (18.0, 72.0, 16.45), rot_z=math.pi * 0.5)

    # Iluminación SOLAR CÁLIDA y VIVA de CDMX + Compositor con calidez y saturación natural!
    world = bpy.data.worlds.new("W_V3")
    scene.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.76, 0.80, 0.88, 1.0)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.72
    bpy.ops.object.light_add(type="SUN", location=(24, -26, 30))
    sun = bpy.context.object
    sun.data.energy = 3.6
    sun.data.color = (1.0, 0.84, 0.58)
    sun.rotation_euler = (0.94, 0.14, -0.48)
    try:
        scene.view_settings.look = "AgX - Punchy"
    except Exception:
        try:
            scene.view_settings.look = "AgX - Medium High Contrast"
        except Exception:
            pass
    try:
        import compositor_mx
        compositor_mx.setup_compositor_mx(scene, mood="atardecer_cdmx", bloom_strength=0.22, vignette=0.14)
    except Exception:
        pass

    total_casas = sum(counts.values())
    mapa_v3 = {
        "nombre": "Colonia San Judas del Sur v3",
        "dimensiones_m": [260, 210],
        "total_casas": total_casas,
        "desglose_casas": counts,
        "calles_ew": {"av_insurgentes": 0.0, "calle_zapata": 32.0, "calle_16sept": -32.0},
        "calles_ns": {"calle_madero": -56.0, "calle_juarez": 0.0, "calle_hidalgo": 56.0},
        "calles_diagonales": {"diagonal_san_judas_ne": {"angulo_deg": 26}, "calle_del_cerro_sw": {"angulo_deg": -19}},
        "callejon_del_aguacate": {"x": -26.0, "y_inicio": 5.65, "y_fin": 26.8, "ancho_m": 4.0, "fogata": [-26.0, 16.8], "el_punto_tenis": [-26.0, 22.4]},
        "casas": houses_meta,
    }
    (HERE / "mapa_colonia_cdmx_v3.json").write_text(json.dumps(mapa_v3, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"COLONIA v3 OK! TOTAL CASAS: {total_casas} -> {counts}")
    return scene


if __name__ == "__main__":
    scene = build_colonia_v3()
    scene.eevee.taa_render_samples = 20
    shots = [
        ("preview_v13_aerea.png",     (1920, 1080), (-78.0, -68.0, 56.0), (4.0, 18.0, 2.0), 25),
        ("preview_v13_monumento.png", (1080, 1920), (22.0, 22.0, 20.0),   (37.5, 42.5, 1.5), 24),
    ]
    bpy.ops.object.camera_add(location=(0, 0, 5))
    cam = bpy.context.object
    scene.camera = cam
    cam.data.clip_start = 0.25
    cam.data.clip_end = 480.0
    for fname, (rx, ry), loc, tgt, lens in shots:
        scene.render.resolution_x = rx
        scene.render.resolution_y = ry
        cam.location = mathutils.Vector(loc)
        cam.rotation_euler = (mathutils.Vector(tgt) - cam.location).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = lens
        out = HERE / fname
        scene.render.filepath = str(out)
        bpy.ops.render.render(write_still=True)
        print(f"OK! Guardado: {out}")

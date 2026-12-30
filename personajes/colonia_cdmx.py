"""
STAGE MAESTRO: "COLONIA SAN JUDAS DEL SUR" (CDMX — 6 Cuadras, 360°, 5 Niveles Socioeconomicos).
Vialidades con nombre oficial:
  - AV. INSURGENTES DEL SUR (Avenida principal de 4 carriles + camellon con jacarandas + Poste C5 + Pesero)
  - CALLE EMILIANO ZAPATA (Norte-Sur Oeste)
  - CALLE 16 DE SEPTIEMBRE (Norte-Sur Este)
  - CALLE FRANCISCO I. MADERO (Este-Oeste Norte, acceso al Tianguis)
  - CALLEJON DEL AGUACATE (Extremo Oeste: Esquina de los adictos + EL PUNTO con tenis colgados del cable)

Mapa de datos y direcciones por personaje: personajes/mapa_colonia_cdmx.json
Renderiza 5 vistas previas PNG en formato Reel 9:16 (1080x1920):
  - preview_01_panoramica.png
  - preview_02_avenida_comercial.png
  - preview_03_el_punto_y_adictos.png
  - preview_04_zona_pudiente.png
  - preview_05_cuadra_brian_kevin.png
"""

import math
import random
import sys
from pathlib import Path
import bpy
import bmesh
import mathutils

HERE = Path(__file__).parent
ROTULOS_DIR = HERE / "rotulos"
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import build_lineup
import build_homeless_barrio
import build_fauna_barrio
import build_vehiculos_barrio
import lookdev_mx
import rig_vivo


def hide_recursive(obj):
    obj.hide_render = True
    obj.hide_viewport = True
    for c in list(obj.children):
        hide_recursive(c)


def make_image_mat(name, img_path, roughness=0.68):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(img_path), check_existing=True)
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = roughness
    return mat


def _link_bm(name, bm, loc, rot, mat, parent=None):
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = rot
    if mat is not None:
        ob.data.materials.append(mat)
    if parent is not None:
        ob.parent = parent
    return ob


def fast_box(name, size, loc, mat, rot=(0.0, 0.0, 0.0), bevel_w=0.0, parent=None):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if bevel_w > 0.0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel_w, segments=1, affect="EDGES")
    return _link_bm(name, bm, loc, rot, mat, parent=parent)


def fast_ico(name, radius, loc, mat, subdiv=2, parent=None):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=radius)
    return _link_bm(name, bm, loc, (0.0, 0.0, 0.0), mat, parent=parent)


def add_textured_plane(name, width, height, loc, rot, mat):
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    hw, hh = width * 0.5, height * 0.5
    v0 = bm.verts.new((-hw, -hh, 0.0))
    v1 = bm.verts.new((hw, -hh, 0.0))
    v2 = bm.verts.new((hw, hh, 0.0))
    v3 = bm.verts.new((-hw, hh, 0.0))
    f = bm.faces.new((v0, v1, v2, v3))
    uvs = ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))
    for loop, uv in zip(f.loops, uvs):
        loop[uv_layer].uv = uv
    return _link_bm(name, bm, loc, rot, mat)


def add_cyl(name, r, depth, loc, mat, verts=12, rot=(0.0, 0.0, 0.0), parent=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=verts, radius1=r, radius2=r, depth=depth)
    return _link_bm(name, bm, loc, rot, mat, parent=parent)


def add_cone(name, r1, r2, depth, loc, mat, verts=10, rot=(0.0, 0.0, 0.0), parent=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=verts, radius1=r1, radius2=r2, depth=depth)
    return _link_bm(name, bm, loc, rot, mat, parent=parent)


def add_tire(name, loc, mat, major_r=0.30, minor_r=0.11, rot=(0.0, 0.0, 0.0)):
    """Llanta low-poly rapida con cilindro achatado (sin ops)."""
    return add_cyl(name, major_r, minor_r * 2.0, loc, mat, verts=12, rot=rot)


def add_jacaranda(prefix, loc, mats, leaf_key="jac", scale=1.0):
    x, y, z = loc
    fast_box(f"{prefix}_mac", (1.20 * scale, 1.20 * scale, 0.32), (x, y, z + 0.16), mats["gray"], bevel_w=0.03)
    add_cyl(f"{prefix}_tr", 0.15 * scale, 2.7 * scale, (x, y, z + 1.45 * scale), mats["trunk"], verts=10)
    for idx, (dx, dy, dz, r) in enumerate(((0.0, 0.0, 3.4, 1.15), (-0.65, -0.15, 3.1, 0.85), (0.65, 0.12, 3.2, 0.90), (0.0, 0.4, 3.6, 0.78))):
        fast_ico(f"{prefix}_c{idx}", r * scale, (x + dx * scale, y + dy * scale, z + dz * scale), mats[leaf_key], subdiv=2)


def add_bote_apartalugar(prefix, loc, mats):
    """Clasica cubeta con cemento y palo para apartar estacionamiento en CDMX."""
    x, y, z = loc
    add_cyl(f"{prefix}_cub", 0.18, 0.34, (x, y, z + 0.17), mats["orange"], verts=10)
    add_cyl(f"{prefix}_cem", 0.16, 0.04, (x, y, z + 0.33), mats["gray"], verts=10)
    add_cyl(f"{prefix}_pal", 0.025, 0.78, (x, y, z + 0.62), mats["trunk"], verts=8)


def add_poste_cfe(prefix, loc, mats, m_rot, placa_key=None, placa_rot_z=0.0, has_trafo=False, has_bote=False, has_poster=False):
    x, y, z = loc
    add_cyl(f"{prefix}_p", 0.11, 6.6, (x, y, z + 3.3), mats["gray"], verts=10)
    fast_box(f"{prefix}_br", (1.6, 0.12, 0.12), (x + 0.5, y, z + 5.9), mats["gray"], bevel_w=0.02)
    fast_box(f"{prefix}_lm", (0.58, 0.24, 0.14), (x + 1.15, y, z + 5.85), mats["dish"], bevel_w=0.03)
    if has_trafo:
        add_cyl(f"{prefix}_tr", 0.26, 0.68, (x, y + 0.30, z + 4.85), mats["gray"], verts=12)
    if has_bote:
        fast_box(f"{prefix}_bt", (0.34, 0.30, 0.52), (x + 0.22, y - 0.02, z + 1.25), mats["orange"], bevel_w=0.03)
    if has_poster and "poster_sonidero" in m_rot:
        add_textured_plane(f"{prefix}_ps", 0.28, 0.38, (x, y - 0.13, z + 2.05), (math.pi / 2, 0.0, 0.0), m_rot["poster_sonidero"])
    if placa_key and placa_key in m_rot:
        ox = 0.72 * math.cos(placa_rot_z)
        oy = 0.72 * math.sin(placa_rot_z) - 0.14
        # Placa doble cara (legible desde ambos lados en 360°, separacion amplia anti Z-fighting)
        fast_box(f"{prefix}_plb", (1.36, 0.04, 0.50), (x + ox, y + oy, z + 3.45), mats["dish"], rot=(0.0, 0.0, placa_rot_z), bevel_w=0.005)
        add_textured_plane(f"{prefix}_plF", 1.32, 0.46, (x + ox, y + oy - 0.035, z + 3.45), (math.pi / 2, 0.0, placa_rot_z), m_rot[placa_key])
        add_textured_plane(f"{prefix}_plB", 1.32, 0.46, (x + ox, y + oy + 0.035, z + 3.45), (math.pi / 2, 0.0, placa_rot_z + math.pi), m_rot[placa_key])


def add_poste_c5(prefix, loc, mats, m_rot):
    """Poste oficial C5 de la CDMX: boton de auxilio, torreta naranja, altavoces alerta sismica y camara."""
    x, y, z = loc
    add_cyl(f"{prefix}_mast", 0.13, 8.2, (x, y, z + 4.1), mats["iron"], verts=12)
    # Caja de boton de auxilio + letrero C5
    fast_box(f"{prefix}_box", (0.42, 0.34, 0.72), (x, y - 0.18, z + 1.55), mats["curb"], bevel_w=0.03)
    add_cyl(f"{prefix}_btn", 0.06, 0.06, (x, y - 0.37, z + 1.48), mats["awn_r"], verts=10, rot=(math.pi / 2, 0, 0))
    if "c5_alerta" in m_rot:
        add_textured_plane(f"{prefix}_sgn", 0.56, 0.74, (x, y - 0.18, z + 2.55), (math.pi / 2, 0.0, 0.0), m_rot["c5_alerta"])
    # Torreta naranja estroboscopica
    add_cyl(f"{prefix}_tor", 0.12, 0.22, (x, y - 0.18, z + 2.02), mats["orange"], verts=10)
    # Altavoces de alerta sismica (2 trompetas arriba)
    for sx in (-0.34, 0.34):
        add_cone(f"{prefix}_sp_{sx}", 0.22, 0.06, 0.38, (x + sx, y - 0.18, z + 6.7), mats["dish"], verts=10, rot=(math.pi / 2, 0, sx * 0.6))
    # Camara domo C5 en la cima
    fast_box(f"{prefix}_arm", (0.12, 0.65, 0.12), (x, y - 0.32, z + 7.95), mats["dish"], bevel_w=0.02)
    fast_ico(f"{prefix}_cam", 0.20, (x, y - 0.62, z + 7.75), mats["blk"], subdiv=2)


def add_pesero_cdmx(name, loc, rot_z, mats):
    """Microbus / Pesero clasico verde con blanco y franja gris de la CDMX."""
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    root.location = loc
    root.rotation_euler = (0.0, 0.0, rot_z)

    # Carroceria inferior verde bandera + superior blanca + techo
    fast_box(f"{name}_low", (5.4, 2.15, 1.08), (0.0, 0.0, 0.88), mats["pes_g"], bevel_w=0.06, parent=root)
    fast_box(f"{name}_up", (5.2, 2.08, 1.05), (0.0, 0.0, 1.92), mats["frame"], bevel_w=0.06, parent=root)
    fast_box(f"{name}_st", (5.45, 2.18, 0.18), (0.0, 0.0, 1.42), mats["gray"], bevel_w=0.01, parent=root)
    # Ventanas laterales + parabrisas + defensa cromada + letrero ruta naranja
    fast_box(f"{name}_ws", (0.14, 1.88, 0.78), (2.56, 0.0, 1.92), mats["win"], bevel_w=0.02, parent=root)
    fast_box(f"{name}_wside", (4.3, 2.12, 0.72), (-0.15, 0.0, 1.92), mats["win"], bevel_w=0.01, parent=root)
    fast_box(f"{name}_ruta", (0.08, 0.95, 0.28), (2.63, 0.22, 1.72), mats["orange"], bevel_w=0.01, parent=root)
    fast_box(f"{name}_def", (0.24, 2.16, 0.26), (2.72, 0.0, 0.46), mats["dish"], bevel_w=0.03, parent=root)
    # Faros + 4 llantas
    for fy in (-0.72, 0.72):
        fast_box(f"{name}_f_{fy}", (0.10, 0.28, 0.20), (2.71, fy, 0.84), mats["curb"], bevel_w=0.02, parent=root)
    for wx in (-1.65, 1.65):
        for wy in (-1.02, 1.02):
            c = add_cyl(f"{name}_wh_{wx}_{wy}", 0.42, 0.26, (wx, wy, 0.42), mats["blk"], verts=14, rot=(math.pi / 2, 0, 0))
            c.parent = root
            r = add_cyl(f"{name}_rm_{wx}_{wy}", 0.22, 0.28, (wx, wy, 0.42), mats["dish"], verts=10, rot=(math.pi / 2, 0, 0))
            r.parent = root
    return root


# =============================================================================
# ARQUITECTURA POR NIVEL DE PODER ADQUISITIVO (TIERS 2, 3, 4 Y 5)
# =============================================================================

def add_casa_humilde(hn, hx, hy, mats, facing_south=True, has_cuarto_lamina=True, has_bicis=False):
    """NIVEL 2 (Muy Humilde — Kevin, Don Chepe): block/tabique crudo, 1 piso, techo de lamina con llantas encima."""
    hw, hd, hh = 4.6, 3.2, 2.8
    sgn = -1.0 if facing_south else 1.0
    fy = hy + sgn * (hd * 0.5)

    # Muro de block gris o tabique sin aplanar + castillos de concreto
    wall_mat = mats["block"] if has_cuarto_lamina else mats["brick"]
    fast_box(hn, (hw, hd, hh), (hx, hy, hh * 0.5), wall_mat, bevel_w=0.03)
    for cx in (-hw * 0.48, hw * 0.48):
        fast_box(f"{hn}_cas_{cx}", (0.24, hd + 0.06, hh + 0.04), (hx + cx, hy, hh * 0.5), mats["gray"], bevel_w=0.01)
    # Techo inclinado de lamina galvanizada
    fast_box(f"{hn}_lam", (hw + 0.35, hd + 0.45, 0.10), (hx, hy, hh + 0.12), mats["lamina"], rot=(0.08 * sgn, 0, 0), bevel_w=0.01)
    # 2 llantas viejas sosteniendo la lamina (detalle 100% real de barrio)
    for tx in (-1.2, 1.1):
        add_tire(f"{hn}_tr_{tx}", (hx + tx, hy - sgn * 0.2, hh + 0.24), mats["blk"])
    # Cuarto improvisado de lamina/tabique arriba (ej. casa de Kevin)
    if has_cuarto_lamina:
        fast_box(f"{hn}_c2", (2.5, 2.2, 2.1), (hx - 0.6, hy - sgn * 0.2, hh + 1.15), mats["brick"], bevel_w=0.02)
        fast_box(f"{hn}_c2lam", (2.8, 2.5, 0.08), (hx - 0.6, hy - sgn * 0.2, hh + 2.25), mats["lamina"], rot=(0.10 * sgn, 0, 0), bevel_w=0.01)
        fast_box(f"{hn}_c2w", (0.72, 0.10, 0.68), (hx - 0.6, hy - sgn * 0.2 + sgn * 1.12, hh + 1.25), mats["win"], bevel_w=0.01)
    # Puerta metalica sencilla oxidada + ventana chiquita
    fast_box(f"{hn}_dr", (0.95, 0.10, 2.02), (hx + 1.0, fy + sgn * 0.04, 1.02), mats["rust"], bevel_w=0.02)
    fast_box(f"{hn}_win", (1.05, 0.10, 0.92), (hx - 0.9, fy + sgn * 0.04, 1.55), mats["win"], bevel_w=0.01)
    for bx in (-0.30, 0.0, 0.30):
        fast_box(f"{hn}_wb_{bx}", (0.03, 0.04, 0.92), (hx - 0.9 + bx, fy + sgn * 0.09, 1.55), mats["iron"], bevel_w=0.0)
    # Varillas oxidadas sobresaliendo + tinaco viejo
    for rx in (-2.0, 2.0):
        fast_box(f"{hn}_rb_{rx}", (0.04, 0.04, 0.90), (hx + rx, fy - sgn * 0.15, hh + 0.55), mats["rust"], bevel_w=0.0)
    add_cyl(f"{hn}_tin", 0.44, 0.88, (hx + 1.35, hy - sgn * 0.3, hh + 0.65), mats["blk"], verts=12)
    # Bicicletas recargadas (taller del tio de Kevin)
    if has_bicis:
        for bi, bx in enumerate((-1.4, -0.7)):
            for wx in (-0.34, 0.34):
                add_tire(f"{hn}_bw_{bi}_{wx}", (hx + bx + wx, fy + sgn * 0.38, 0.30), mats["blk"], major_r=0.28, minor_r=0.04, rot=(math.pi / 2, 0, 0))
            fast_box(f"{hn}_bfr_{bi}", (0.72, 0.05, 0.38), (hx + bx, fy + sgn * 0.38, 0.48), mats["awn_r"] if bi == 0 else mats["awn_b"], bevel_w=0.01)


def add_casa_popular(hn, hx, hy, hsize, hmat, awn_mat, mats, rotulo_mat=None, facing_south=True, has_shutter=True, has_rebar=True, has_tendedero=False):
    """NIVEL 3 (Popular / Barrio Trabajador — Brian, Mike, Chayo, Yuli, Tio Beto): 2 pisos coloridos, herreria, varillas."""
    hw, hd, hh = hsize
    sgn = -1.0 if facing_south else 1.0
    fy = hy + sgn * (hd * 0.5)

    fast_box(hn, hsize, (hx, hy, hh * 0.5), hmat, bevel_w=0.05)
    fast_box(f"{hn}_zoc", (hw + 0.06, hd + 0.06, 0.86), (hx, hy, 0.43), mats["anil"], bevel_w=0.02)
    fast_box(f"{hn}_cor", (hw + 0.22, hd + 0.24, 0.16), (hx, hy, 2.86), mats["frame"], bevel_w=0.02)
    fast_box(f"{hn}_pre", (hw + 0.18, hd + 0.18, 0.34), (hx, hy, hh + 0.15), mats["frame"], bevel_w=0.02)

    if has_shutter:
        fast_box(f"{hn}_sh", (2.15, 0.10, 2.25), (hx - 0.75, fy + sgn * 0.03, 1.15), mats["shutter"], bevel_w=0.02)
        for sz in (0.45, 0.85, 1.25, 1.65, 2.05):
            fast_box(f"{hn}_sl_{sz}", (2.10, 0.12, 0.03), (hx - 0.75, fy + sgn * 0.05, sz), mats["gray"], bevel_w=0.0)
        for ai in range(5):
            ax = (hx - 1.55) + ai * 0.40
            fast_box(f"{hn}_aw_{ai}", (0.40, 0.85, 0.08), (ax, fy + sgn * 0.42, 2.48),
                                  awn_mat if ai % 2 == 0 else mats["frame"], rot=(-0.35 * sgn, 0.0, 0.0), bevel_w=0.01)
    else:
        fast_box(f"{hn}_port", (2.4, 0.12, 2.35), (hx - 0.7, fy + sgn * 0.03, 1.18), mats["anil"], bevel_w=0.02)
        fast_box(f"{hn}_pdiv", (0.05, 0.14, 2.35), (hx - 0.7, fy + sgn * 0.05, 1.18), mats["iron"], bevel_w=0.0)

    px = hx + 1.25
    fast_box(f"{hn}_dfr", (1.08, 0.12, 2.20), (px, fy + sgn * 0.02, 1.10), mats["frame"], bevel_w=0.02)
    fast_box(f"{hn}_dr", (0.92, 0.10, 2.08), (px, fy + sgn * 0.04, 1.06), mats["door"], bevel_w=0.02)
    fast_box(f"{hn}_stp", (1.20, 0.36, 0.14), (px, fy + sgn * 0.18, 0.07), mats["gray"], bevel_w=0.02)

    for wx in (-1.15, 1.15):
        fast_box(f"{hn}_wf_{wx}", (1.24, 0.12, 1.32), (hx + wx, fy + sgn * 0.02, 4.02), mats["frame"], bevel_w=0.02)
        fast_box(f"{hn}_wg_{wx}", (1.04, 0.10, 1.12), (hx + wx, fy + sgn * 0.04, 4.02), mats["win"], bevel_w=0.01)
        fast_box(f"{hn}_ws_{wx}", (1.36, 0.24, 0.09), (hx + wx, fy + sgn * 0.08, 3.36), mats["frame"], bevel_w=0.015)
        for bx in (-0.34, 0.0, 0.34):
            fast_box(f"{hn}_wb_{wx}_{bx}", (0.035, 0.04, 1.12), (hx + wx + bx, fy + sgn * 0.10, 4.02), mats["iron"], bevel_w=0.0)

    fast_box(f"{hn}_bf", (2.2, 0.62, 0.12), (hx, fy + sgn * 0.31, 3.00), mats["frame"], bevel_w=0.02)
    fast_box(f"{hn}_bt", (2.2, 0.05, 0.05), (hx, fy + sgn * 0.58, 3.72), mats["iron"], bevel_w=0.01)
    for rx in (-1.0, -0.5, 0.0, 0.5, 1.0):
        fast_box(f"{hn}_br_{rx}", (0.04, 0.04, 0.72), (hx + rx, fy + sgn * 0.58, 3.36), mats["iron"], bevel_w=0.0)
    add_cyl(f"{hn}_pot", 0.14, 0.22, (hx + 0.65, fy + sgn * 0.34, 3.17), mats["pot"], verts=10)
    fast_ico(f"{hn}_pl", 0.20, (hx + 0.65, fy + sgn * 0.34, 3.38), mats["plant"], subdiv=1)

    if rotulo_mat is not None:
        rot_z = 0.0 if facing_south else math.pi
        add_textured_plane(f"{hn}_rot", 3.65, 0.86, (hx, fy + sgn * 0.64, 3.36), (math.pi / 2, 0.0, rot_z), rotulo_mat)

    fast_box(f"{hn}_tb", (1.15, 1.15, 0.45), (hx + 1.0, hy - sgn * 0.25, hh + 0.45), mats["gray"], bevel_w=0.02)
    add_cyl(f"{hn}_tin", 0.52, 1.02, (hx + 1.0, hy - sgn * 0.25, hh + 1.18), mats["blk"], verts=14)
    if has_rebar:
        for rx in (-1.9, -1.75, 1.75, 1.9):
            fast_box(f"{hn}_rb_{rx}", (0.04, 0.04, 0.78), (hx + rx, fy - sgn * 0.15, hh + 0.65), mats["iron"], bevel_w=0.0)
    if has_tendedero:
        add_cyl(f"{hn}_sky", 0.42, 0.08, (hx - 1.1, hy - sgn * 0.8, hh + 0.55), mats["dish"], verts=14, rot=(1.0, 0.3, 0.0))
        fast_box(f"{hn}_td", (2.4, 0.02, 0.02), (hx - 0.5, hy - sgn * 0.9, hh + 0.75), mats["blk"], bevel_w=0.0)
        for ci, (cx, cm) in enumerate(((-1.2, mats["curb"]), (-0.6, mats["cielo"]), (0.0, mats["rosa"]))):
            fast_box(f"{hn}_rp_{ci}", (0.36, 0.05, 0.46), (hx + cx, hy - sgn * 0.9, hh + 0.48), cm, bevel_w=0.015)


def add_casa_media(hn, hx, hy, hmat, mats, rotulo_mat=None, facing_south=True, has_teja=False, has_shutter=False, awn_mat=None):
    """NIVEL 4 (Clase Media / Prospera — Dona Lety, El Guero, Abue Lupita): 2 pisos limpios, sin varillas, buenos acabados."""
    hw, hd, hh = 5.0, 3.2, 5.8
    sgn = -1.0 if facing_south else 1.0
    fy = hy + sgn * (hd * 0.5)

    fast_box(hn, (hw, hd, hh), (hx, hy, hh * 0.5), hmat, bevel_w=0.05)
    fast_box(f"{hn}_zoc", (hw + 0.08, hd + 0.08, 0.92), (hx, hy, 0.46), mats["cantera"], bevel_w=0.02)
    fast_box(f"{hn}_cor", (hw + 0.28, hd + 0.28, 0.18), (hx, hy, 2.95), mats["frame"], bevel_w=0.02)
    fast_box(f"{hn}_pre", (hw + 0.24, hd + 0.24, 0.38), (hx, hy, hh + 0.18), mats["frame"], bevel_w=0.02)

    if has_teja:
        # Tejadito de barro inclinado arriba de la cornisa (Abue Lupita)
        fast_box(f"{hn}_tj", (hw + 0.45, 0.95, 0.18), (hx, fy + sgn * 0.42, 3.05), mats["pot"], rot=(-0.38 * sgn, 0, 0), bevel_w=0.02)
        fast_box(f"{hn}_tj2", (hw + 0.45, 0.95, 0.18), (hx, fy + sgn * 0.42, hh + 0.22), mats["pot"], rot=(-0.38 * sgn, 0, 0), bevel_w=0.02)

    if has_shutter:
        fast_box(f"{hn}_sh", (2.3, 0.10, 2.35), (hx - 0.75, fy + sgn * 0.03, 1.20), mats["shutter"], bevel_w=0.02)
        if awn_mat:
            for ai in range(5):
                ax = (hx - 1.55) + ai * 0.40
                fast_box(f"{hn}_aw_{ai}", (0.40, 0.85, 0.08), (ax, fy + sgn * 0.42, 2.52),
                                      awn_mat if ai % 2 == 0 else mats["frame"], rot=(-0.35 * sgn, 0, 0), bevel_w=0.01)
    else:
        fast_box(f"{hn}_gar", (2.45, 0.12, 2.38), (hx - 0.75, fy + sgn * 0.04, 1.20), mats["wood"], bevel_w=0.02)

    fast_box(f"{hn}_dr", (1.02, 0.12, 2.22), (hx + 1.35, fy + sgn * 0.04, 1.12), mats["door"], bevel_w=0.02)
    for wx in (-1.2, 1.2):
        fast_box(f"{hn}_wf_{wx}", (1.36, 0.12, 1.40), (hx + wx, fy + sgn * 0.02, 4.18), mats["frame"], bevel_w=0.02)
        fast_box(f"{hn}_wg_{wx}", (1.16, 0.10, 1.20), (hx + wx, fy + sgn * 0.04, 4.18), mats["win"], bevel_w=0.01)

    fast_box(f"{hn}_bf", (2.4, 0.65, 0.12), (hx, fy + sgn * 0.32, 3.04), mats["frame"], bevel_w=0.02)
    fast_box(f"{hn}_bt", (2.4, 0.05, 0.05), (hx, fy + sgn * 0.60, 3.76), mats["iron"], bevel_w=0.01)
    for rx in (-1.1, -0.55, 0.0, 0.55, 1.1):
        fast_box(f"{hn}_br_{rx}", (0.04, 0.04, 0.72), (hx + rx, fy + sgn * 0.60, 3.40), mats["iron"], bevel_w=0.0)
    for mx in (-0.8, 0.8):
        add_cyl(f"{hn}_p_{mx}", 0.15, 0.24, (hx + mx, fy + sgn * 0.35, 3.20), mats["pot"], verts=10)
        fast_ico(f"{hn}_pl_{mx}", 0.22, (hx + mx, fy + sgn * 0.35, 3.44), mats["plant"], subdiv=1)

    if rotulo_mat is not None:
        rot_z = 0.0 if facing_south else math.pi
        add_textured_plane(f"{hn}_rot", 3.80, 0.88, (hx, fy + sgn * 0.66, 3.40), (math.pi / 2, 0.0, rot_z), rotulo_mat)

    add_cyl(f"{hn}_sky", 0.45, 0.08, (hx - 1.2, hy - sgn * 0.5, hh + 0.55), mats["dish"], verts=14, rot=(1.0, 0.3, 0.0))
    add_cyl(f"{hn}_tin", 0.50, 0.96, (hx + 1.2, hy - sgn * 0.4, hh + 0.82), mats["blk"], verts=14)


def add_escalade_negra(name, loc, rot_z, mats):
    """Cadillac Escalade negra brillante de lujo (SUV grande con parrilla cromada, LEDs verticales y rines 22")."""
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    root.location = loc
    root.rotation_euler = (0.0, 0.0, rot_z)

    # Carroceria larga y alta negra brillante + cabina trasera cuadrada de SUV de lujo
    fast_box(f"{name}_body", (5.15, 2.08, 0.92), (0.0, 0.0, 0.86), mats["gloss_blk"], bevel_w=0.07, parent=root)
    fast_box(f"{name}_cab", (3.35, 1.94, 0.80), (-0.52, 0.0, 1.66), mats["gloss_blk"], bevel_w=0.06, parent=root)
    fast_box(f"{name}_hood", (1.68, 1.98, 0.22), (1.70, 0.0, 1.32), mats["gloss_blk"], bevel_w=0.05, parent=root)
    # Vidrios polarizados oscuros (parabrisas, laterales, trasero) + barras cromadas en el techo
    fast_box(f"{name}_ws", (0.14, 1.76, 0.66), (1.12, 0.0, 1.64), mats["win_mod"], rot=(0.0, -0.35, 0.0), bevel_w=0.01, parent=root)
    fast_box(f"{name}_wside", (3.05, 1.98, 0.56), (-0.55, 0.0, 1.64), mats["win_mod"], bevel_w=0.01, parent=root)
    for ry in (-0.72, 0.72):
        fast_box(f"{name}_rail_{ry}", (2.65, 0.06, 0.06), (-0.55, ry, 2.10), mats["chrome"], bevel_w=0.01, parent=root)
    # Estribos laterales cromados
    for sy in (-1.06, 1.06):
        fast_box(f"{name}_step_{sy}", (2.60, 0.16, 0.08), (-0.10, sy, 0.36), mats["chrome"], bevel_w=0.01, parent=root)
    # Parrilla cromada gigante Cadillac + escudo + LEDs verticales caracteristicos
    fast_box(f"{name}_grill", (0.10, 1.24, 0.62), (2.56, 0.0, 0.90), mats["chrome"], bevel_w=0.02, parent=root)
    for gy in (-0.36, -0.12, 0.12, 0.36):
        fast_box(f"{name}_grb_{gy}", (0.12, 0.04, 0.56), (2.58, gy, 0.90), mats["graphite"], bevel_w=0.0, parent=root)
    for fy in (-0.84, 0.84):
        # Faros LED delanteros verticales blancos + calaveras traseras LED rojas altas
        fast_box(f"{name}_ledF_{fy}", (0.12, 0.14, 0.64), (2.56, fy, 0.94), mats["led_w"], bevel_w=0.02, parent=root)
        fast_box(f"{name}_ledR_{fy}", (0.12, 0.14, 1.15), (-2.56, fy, 1.32), mats["awn_r"], bevel_w=0.02, parent=root)
    # 4 llantas anchas con rines cromados grandes
    for wx in (-1.58, 1.58):
        for wy in (-0.98, 0.98):
            add_cyl(f"{name}_wh_{wx}_{wy}", 0.44, 0.28, (wx, wy, 0.44), mats["blk"], verts=16, rot=(math.pi / 2, 0, 0), parent=root)
            add_cyl(f"{name}_rm_{wx}_{wy}", 0.28, 0.30, (wx, wy, 0.44), mats["chrome"], verts=12, rot=(math.pi / 2, 0, 0), parent=root)
    return root


def add_palmera_lujo(prefix, loc, mats, scale=1.0):
    """Palmera ornamental para la zona residencial pudiente."""
    x, y, z = loc
    fast_box(f"{prefix}_mac", (1.25 * scale, 1.25 * scale, 0.42), (x, y, z + 0.21), mats["cantera"], bevel_w=0.02)
    add_cyl(f"{prefix}_tr", 0.16 * scale, 3.8 * scale, (x, y, z + 2.1 * scale), mats["trunk"], verts=10)
    for i in range(7):
        ang = i * (2.0 * math.pi / 7.0)
        fx = x + math.cos(ang) * 0.95 * scale
        fy = y + math.sin(ang) * 0.95 * scale
        fast_box(f"{prefix}_h_{i}", (1.55 * scale, 0.32 * scale, 0.08 * scale), (fx, fy, z + 3.95 * scale),
                 mats["plant"], rot=(0.0, 0.32, ang), bevel_w=0.01)


def add_deterioro_zona_pobre(mats, m_rot):
    """Agrega baches en el asfalto, banquetas agrietadas con maleza y graffitis en las zonas mas humildes."""
    # 1. BACHES REALISTAS EN ASFALTO (Callejon del Aguacate, esquina adictos y frente a casa humilde de Kevin)
    baches = [
        ("bache_1", (-38.8, 16.5), (1.35, 0.95), True, True),   # con llanta-aviso + charco en Callejon del Aguacate
        ("bache_2", (-34.2, 11.4), (1.15, 0.80), True, False),  # frente a esquina de adictos
        ("bache_3", (-30.5, 9.6), (0.95, 0.72), False, False),
        ("bache_4", (-39.5, 24.5), (1.25, 0.88), True, False),  # profundo en El Punto
        ("bache_5", (-11.8, 3.2), (1.10, 0.78), True, False),   # frente a casa humilde de Kevin
        ("bache_6", (-9.0, 3.8), (0.85, 0.65), False, False),
    ]
    for bname, (bx, by), (bw, bd), has_puddle, has_tire_warn in baches:
        # Borde de asfalto roto mas oscuro + fondo de tierra/grava cafe
        fast_box(f"{bname}_rim", (bw + 0.24, bd + 0.22, 0.02), (bx, by, -0.145), mats["blk"], rot=(0, 0, 0.25), bevel_w=0.01)
        fast_box(f"{bname}_dirt", (bw, bd, 0.025), (bx, by, -0.140), mats["dirt"], rot=(0, 0, 0.25), bevel_w=0.01)
        if has_puddle:
            fast_box(f"{bname}_pud", (bw * 0.68, bd * 0.64, 0.028), (bx + 0.05, by, -0.138), mats["win_mod"], rot=(0, 0, 0.25), bevel_w=0.01)
        if has_tire_warn:
            # Clasico aviso mexicano: llanta vieja + palo con trapo rojo metido en el bache
            add_tire(f"{bname}_warn_t", (bx, by, 0.02), mats["blk"], major_r=0.34, minor_r=0.11)
            add_cyl(f"{bname}_warn_p", 0.025, 1.15, (bx, by, 0.55), mats["trunk"], verts=8)
            fast_box(f"{bname}_warn_f", (0.34, 0.04, 0.22), (bx + 0.16, by, 1.02), mats["awn_r"], bevel_w=0.01)

    # 2. BANQUETAS CON GRIETAS, LOSAS ROTAS Y MALEZA (Esquina adictos + Cuadra 1 + frente a casa de Kevin)
    grietas = [
        (-35.2, 14.0, 0.35), (-33.5, 13.6, -0.42), (-31.2, 14.4, 0.18), (-36.0, 18.8, 0.80),
        (-11.4, -1.6, 0.28), (-9.8, -0.8, -0.52), (-8.4, -2.0, 0.15), (-12.5, -2.8, 0.65),
    ]
    for gi, (gx, gy, grot) in enumerate(grietas):
        fast_box(f"grieta_{gi}_a", (1.35, 0.05, 0.014), (gx, gy, 0.004), mats["blk"], rot=(0, 0, grot), bevel_w=0.0)
        fast_box(f"grieta_{gi}_b", (0.72, 0.04, 0.014), (gx + 0.35, gy + 0.22, 0.004), mats["blk"], rot=(0, 0, grot + 0.72), bevel_w=0.0)
        # Parche roto de concreto gris/tierra + maleza saliendo por la grieta
        fast_box(f"losa_rota_{gi}", (0.65, 0.48, 0.022), (gx - 0.18, gy + 0.12, 0.006), mats["block"], rot=(0.04, -0.03, grot), bevel_w=0.01)
        if gi % 2 == 0:
            fast_ico(f"maleza_{gi}", 0.14, (gx + 0.22, gy + 0.08, 0.08), mats["weed"], subdiv=1)

    # Pedazos de guarnicion descarapelada/gris tapando el amarillo en zona pobre
    for px_g, py_g in ((-34.5, 12.6), (-32.0, 12.6), (-10.8, 2.0), (-8.9, 2.0)):
        fast_box(f"guar_rota_{px_g}_{py_g}", (1.15, 0.32, 0.16), (px_g, py_g, -0.08), mats["block"], bevel_w=0.02)

    # 3. GRAFFITIS ADICIONALES EN ZONAS HUMILDES (separacion limpia >= 8cm de paredes/cortinas -> CERO Z-fighting!)
    if "graffiti_tags" in m_rot:
        # Lateral sur-oeste de El Punto (libre de la zona del porton negro para cero solapamiento)
        add_textured_plane("graf_punto_lat", 2.8, 1.45, (-35.2, 20.12, 1.45), (math.pi / 2, 0.0, 0.0), m_rot["graffiti_tags"])
        # Fachada lateral de Don Chepe
        add_textured_plane("graf_chepe", 3.2, 1.4, (-26.4, 26.50, 1.25), (math.pi / 2, 0.0, math.pi), m_rot["graffiti_tags"])
    if "graffiti_mural_barrio" in m_rot:
        # Barda humilde junto a la casa de Kevin (Cuadra 4 Oeste) con el clasico mural de barrio
        fast_box("barda_kevin_graf", (4.2, 0.32, 2.55), (-14.2, -5.2, 1.28), mats["block"], bevel_w=0.02)
        add_textured_plane("graf_kevin_muro", 3.9, 2.05, (-14.2, -4.95, 1.32), (math.pi / 2, 0.0, math.pi), m_rot["graffiti_mural_barrio"])
    elif "graffiti_tags" in m_rot:
        fast_box("barda_kevin_graf", (3.8, 0.32, 2.45), (-14.1, -5.2, 1.22), mats["block"], bevel_w=0.02)
        add_textured_plane("graf_kevin_muro", 3.4, 1.55, (-14.1, -4.95, 1.25), (math.pi / 2, 0.0, math.pi), m_rot["graffiti_tags"])
    if "graffiti_cortina" in m_rot:
        # Cortina rayada en Deposito El Barril (8cm por delante de las barras de la cortina en 16.89 -> 16.81!)
        add_textured_plane("graf_cort_barril", 2.08, 2.15, (-29.35, 16.81, 1.15), (math.pi / 2, 0.0, 0.0), m_rot["graffiti_cortina"])


def add_entorno_ciudad_360(mats):
    """
    Solucion definitiva al borde vacio del mapa:
      - Anillo 360° de manzanas urbanas CDMX (casas coloridas + Unidades Habitacionales tipo Infonavit de 4-5 pisos)
      - Cordillera continua 360° del Valle de Mexico con casitas en las faldas
      - Silueta lejana del skyline de CDMX al horizonte
    """
    # Terreno base extendido en tono urbano calido/oliva (elimina el gris vacio infinito)
    fast_box("terreno_valle", (420.0, 420.0, 0.30), (0.0, 30.0, -0.45), mats["valley"], bevel_w=0.0)

    rng = random.Random(108)
    bg_mats = [mats["crema"], mats["terra"], mats["mango"], mats["cielo"], mats["menta"], mats["rosa"], mats["cantera"], mats["block"]]
    uh_mats = [mats["crema"], mats["terra"], mats["cielo"], mats["mango"]]

    # Zonas perimetrales rodeando las 6 cuadras heroicas (Este, Oeste, Norte, Sur)
    zonas = [
        # (x_min, x_max, y_min, y_max, step_x, step_y)
        (50.0, 118.0, -24.0, 56.0, 8.2, 10.5),     # Este (detras de la zona pudiente y capilla)
        (-105.0, -52.0, -24.0, 56.0, 8.2, 10.5),   # Oeste (detras del Callejon del Aguacate)
        (-52.0, 52.0, 48.0, 68.0, 7.6, 9.0),       # Norte (entre el tianguis y el pie del cerro)
        (-65.0, 65.0, -52.0, -18.0, 8.5, 10.5),    # Sur (detras de la cuadra de Brian y capilla)
    ]
    idx = 0
    for xmin, xmax, ymin, ymax, sx, sy in zonas:
        x = xmin
        while x <= xmax:
            y = ymin
            while y <= ymax:
                jx = x + rng.uniform(-1.3, 1.3)
                jy = y + rng.uniform(-1.4, 1.4)
                # 1 de cada 5 edificios es Unidad Habitacional tipo Infonavit (4-5 pisos)
                is_uh = (idx % 5 == 0)
                if is_uh:
                    bw, bd, bh = rng.uniform(5.8, 7.8), rng.uniform(4.2, 5.4), rng.uniform(9.5, 13.5)
                    bm = uh_mats[idx % len(uh_mats)]
                else:
                    bw, bd, bh = rng.uniform(4.0, 5.8), rng.uniform(3.4, 4.8), rng.uniform(3.2, 6.2)
                    bm = bg_mats[idx % len(bg_mats)]
                fast_box(f"bg_ed_{idx}", (bw, bd, bh), (jx, jy, bh * 0.5 - 0.15), bm, bevel_w=0.0)
                # Techo/pretil + tinaco ocasional para dar lectura de colonia real desde el aire
                fast_box(f"bg_rf_{idx}", (bw + 0.12, bd + 0.12, 0.25), (jx, jy, bh - 0.05), mats["frame"], bevel_w=0.0)
                if idx % 3 == 0:
                    add_cyl(f"bg_tn_{idx}", 0.42, 0.78, (jx + bw * 0.25, jy, bh + 0.42), mats["blk"], verts=8)
                elif idx % 4 == 1:
                    fast_ico(f"bg_tr_{idx}", rng.uniform(1.1, 1.7), (jx + bw * 0.62, jy, 2.2),
                             mats["jac"] if idx % 8 == 1 else mats["plant"], subdiv=1)
                idx += 1
                y += sy
            x += sx

    # Cordillera continua 360° rodeando el Valle de Mexico (Norte, Noreste, Noroeste, Este y Oeste)
    cerros = [
        ("cerro_no", (-95.0, 88.0, -2.0), (54.0, 32.0, 26.0)),
        ("cerro_izq", (-44.0, 96.0, -2.0), (48.0, 30.0, 24.0)),
        ("cerro_cen", (6.0, 106.0, -2.0), (56.0, 34.0, 30.0)),
        ("cerro_der", (58.0, 98.0, -2.0), (52.0, 32.0, 26.0)),
        ("cerro_ne", (112.0, 84.0, -2.0), (58.0, 34.0, 28.0)),
        ("cerro_e", (145.0, 24.0, -2.0), (36.0, 62.0, 24.0)),
        ("cerro_o", (-142.0, 26.0, -2.0), (36.0, 62.0, 24.0)),
    ]
    for cname, cloc, cscale in cerros:
        cobj = fast_ico(cname, 1.0, cloc, mats["hill"], subdiv=2)
        cobj.scale = cscale

    # Cinturon de casitas de colores escalonadas en las faldas de los cerros (sello inconfundible CDMX)
    for hi in range(64):
        hx = rng.uniform(-78.0, 95.0)
        hy = rng.uniform(68.0, 82.0)
        hz = 1.4 + max(0.0, (hy - 68.0) * 0.58)
        fast_box(f"cerro_casa_{hi}", (rng.uniform(2.2, 3.6), 2.4, rng.uniform(1.8, 3.0)), (hx, hy, hz), bg_mats[hi % len(bg_mats)], bevel_w=0.0)

    # Silueta lejana del skyline de CDMX (torres distantes al Noreste tipo Reforma/WTC)
    skyline = [
        (78.0, 74.0, 4.8, 4.8, 22.0),
        (85.0, 76.0, 5.4, 5.2, 29.0),
        (92.0, 72.0, 4.6, 4.6, 19.0),
        (99.0, 75.0, 5.8, 5.0, 26.0),
    ]
    for si, (sx, sy, sw, sd, sh) in enumerate(skyline):
        fast_box(f"skyline_{si}", (sw, sd, sh), (sx, sy, sh * 0.5), mats["skyline"], bevel_w=0.0)


def add_casa_alta(hn, hx, hy, mats, facing_south=True, pisos=3, alt_style=False):
    """NIVEL 5 (De Billete / Fresa — Valeria, El Santi): arquitectura residencial premium con cantera, pergola, celosia, porton electrico, cristal y camara."""
    hw, hd = 5.8, 3.8
    hh = 8.8 if pisos == 3 else 7.4
    sgn = -1.0 if facing_south else 1.0
    fy = hy + sgn * (hd * 0.5)

    body_mat = mats["crema"] if alt_style else mats["white_mod"]
    accent_mat = mats["wood"] if alt_style else mats["graphite"]
    trim_mat = mats["graphite"] if alt_style else mats["wood"]

    # Volumen principal + bloque volado + zoclo completo de piedra cantera
    fast_box(hn, (hw, hd, hh), (hx, hy, hh * 0.5), body_mat, bevel_w=0.05)
    fast_box(f"{hn}_cant", (hw + 0.12, hd + 0.12, 2.95), (hx, hy, 1.48), mats["cantera"], bevel_w=0.03)
    vx = 1.20 if alt_style else -1.20
    mx = -1.60 if alt_style else 1.60
    fast_box(f"{hn}_vol", (3.3, hd + 0.62, 2.85), (hx + vx, hy + sgn * 0.28, 4.45), accent_mat, bevel_w=0.04)
    fast_box(f"{hn}_mad", (2.25, 0.16, hh - 3.1), (hx + mx, fy + sgn * 0.06, 3.0 + (hh - 3.1) * 0.5), trim_mat, bevel_w=0.02)
    # Celosia arquitectonica vertical de listones de madera en fachada
    for li in range(5):
        lx = hx + mx - 0.80 + li * 0.40
        fast_box(f"{hn}_cel_{li}", (0.07, 0.14, 2.2), (lx, fy + sgn * 0.22, 4.45), mats["wood"], bevel_w=0.01)

    # Techo plano moderno + PERGOLA DE MADERA en la azotea/terraza
    fast_box(f"{hn}_roof", (hw + 0.55, hd + 0.65, 0.26), (hx, hy + sgn * 0.18, hh + 0.13), mats["graphite"], bevel_w=0.02)
    for pi in range(6):
        px_p = hx - 2.2 + pi * 0.88
        fast_box(f"{hn}_prg_{pi}", (0.12, 2.2, 0.14), (px_p, hy + sgn * 0.25, hh + 0.95), mats["wood"], bevel_w=0.01)
    for sx_p in (-2.2, 2.2):
        fast_box(f"{hn}_prgp_{sx_p}", (0.14, 0.14, 0.85), (hx + sx_p, fy + sgn * 0.08, hh + 0.55), mats["graphite"], bevel_w=0.01)

    # Porton electrico automatico con marco + interfon + puerta moderna + faroles calidos + numero iluminado
    fast_box(f"{hn}_gar", (3.3, 0.14, 2.50), (hx - 0.98, fy + sgn * 0.08, 1.26), accent_mat, bevel_w=0.02)
    for gz in (0.55, 1.05, 1.55, 2.05):
        fast_box(f"{hn}_gl_{gz}", (3.22, 0.16, 0.04), (hx - 0.98, fy + sgn * 0.10, gz), mats["chrome"], bevel_w=0.0)
    fast_box(f"{hn}_dr", (1.14, 0.14, 2.42), (hx + 1.70, fy + sgn * 0.08, 1.22), trim_mat, bevel_w=0.02)
    fast_box(f"{hn}_drh", (0.05, 0.08, 0.65), (hx + 1.32, fy + sgn * 0.16, 1.22), mats["chrome"], bevel_w=0.01)
    fast_box(f"{hn}_int", (0.16, 0.08, 0.24), (hx + 0.96, fy + sgn * 0.10, 1.44), mats["chrome"], bevel_w=0.01)
    fast_box(f"{hn}_num", (0.42, 0.06, 0.20), (hx + 1.70, fy + sgn * 0.12, 2.66), mats["led_w"], bevel_w=0.01)
    for fx in (-2.65, 0.90, 2.55):
        fast_box(f"{hn}_far_{fx}", (0.16, 0.14, 0.36), (hx + fx, fy + sgn * 0.14, 2.28), mats["led_w"], bevel_w=0.02)

    # Ventanales panoramicos con marco negro + balcon de cristal templado
    fast_box(f"{hn}_v2", (2.75, 0.12, 1.92), (hx + vx, fy + sgn * 0.58, 4.45), mats["win_mod"], bevel_w=0.02)
    fast_box(f"{hn}_v2b", (1.60, 0.12, 1.82), (hx + mx, fy + sgn * 0.16, 4.45), mats["win_mod"], bevel_w=0.02)
    if pisos == 3:
        fast_box(f"{hn}_v3", (4.4, 0.12, 1.78), (hx - 0.1, fy + sgn * 0.08, 7.25), mats["win_mod"], bevel_w=0.02)
        fast_box(f"{hn}_b3f", (4.8, 0.92, 0.16), (hx - 0.1, fy + sgn * 0.46, 6.20), mats["graphite"], bevel_w=0.02)
        fast_box(f"{hn}_b3g", (4.7, 0.06, 0.88), (hx - 0.1, fy + sgn * 0.88, 6.66), mats["agua"], bevel_w=0.01)
        fast_box(f"{hn}_b3r", (4.75, 0.08, 0.06), (hx - 0.1, fy + sgn * 0.88, 7.12), mats["chrome"], bevel_w=0.01)

    # Camara CCTV + cerca electrificada + jardinera de lujo con arbustos dobles y luces
    fast_box(f"{hn}_cctv", (0.18, 0.34, 0.16), (hx + 2.75, fy + sgn * 0.25, 3.12), mats["white_mod"], rot=(0.25 * sgn, 0, -0.35), bevel_w=0.02)
    for ex in (-2.6, -1.3, 0.0, 1.3, 2.6):
        fast_box(f"{hn}_el_{ex}", (0.04, 0.04, 0.58), (hx + ex, fy + sgn * 0.10, hh + 0.50), mats["iron"], bevel_w=0.0)
    fast_box(f"{hn}_elw", (5.4, 0.02, 0.02), (hx, fy + sgn * 0.10, hh + 0.68), mats["chrome"], bevel_w=0.0)
    fast_box(f"{hn}_jrd", (1.85, 0.62, 0.42), (hx + 1.70, fy + sgn * 0.58, 0.21), mats["graphite"], bevel_w=0.02)
    for ax in (1.20, 2.20):
        fast_ico(f"{hn}_arb_{ax}", 0.28, (hx + ax, fy + sgn * 0.58, 0.58), mats["plant"], subdiv=2)
        fast_ico(f"{hn}_arb2_{ax}", 0.18, (hx + ax, fy + sgn * 0.58, 0.90), mats["plant"], subdiv=2)


def add_esquina_adictos_y_punto(mats, m_rot):
    """
    CUADRA 1 (Oeste, Callejón del Aguacate y Av. Insurgentes del Sur):
      - Esquina de los drogadictos/homeless: barda grafiteada, sillon viejo roto, cartones, tambo, botellas.
      - EL PUNTO de venta: porton negro con mirilla y foco rojo en el callejon + TENIS COLGADOS DEL CABLE justo arriba.
    """
    # Barda baldia grafiteada en esquina (x = -34.2, y = 17.8)
    fast_box("barda_adictos", (5.4, 0.38, 2.95), (-34.0, 17.8, 1.48), mats["block"], bevel_w=0.03)
    if "graffiti_esquina" in m_rot:
        add_textured_plane("graffiti_muro", 4.8, 2.1, (-34.0, 17.52, 1.55), (math.pi / 2, 0.0, 0.0), m_rot["graffiti_esquina"])

    # Sillon viejo roto y descolorido en la banqueta donde se sientan los adictos
    sx, sy = -34.6, 16.3
    fast_box("sillon_base", (1.65, 0.78, 0.42), (sx, sy, 0.21), mats["couch"], bevel_w=0.05)
    fast_box("sillon_resp", (1.65, 0.24, 0.68), (sx, sy + 0.32, 0.68), mats["couch"], rot=(-0.15, 0.0, 0.04), bevel_w=0.05)
    fast_box("sillon_brL", (0.24, 0.78, 0.55), (sx - 0.76, sy, 0.36), mats["couch"], rot=(0, -0.14, 0), bevel_w=0.04)
    fast_box("sillon_brR", (0.24, 0.78, 0.52), (sx + 0.78, sy, 0.34), mats["couch"], rot=(0, 0.22, 0), bevel_w=0.04)

    # Cartones en el suelo + tambo oxidado + botellas (caguamas)
    fast_box("carton_1", (1.35, 0.92, 0.03), (-32.4, 15.8, 0.015), mats["cardboard"], rot=(0, 0, 0.18), bevel_w=0.01)
    fast_box("carton_2", (1.05, 0.78, 0.03), (-35.9, 15.2, 0.015), mats["cardboard"], rot=(0, 0, -0.25), bevel_w=0.01)
    add_cyl("tambo_esquina", 0.34, 0.88, (-32.1, 16.9, 0.44), mats["rust"], verts=14)
    for bi, (bx, by) in enumerate(((-33.4, 15.6), (-33.1, 15.75), (-35.3, 15.9), (-32.6, 16.3))):
        add_cyl(f"caguama_{bi}", 0.045, 0.26, (bx, by, 0.13), mats["bottle"], verts=8)

    # EL PUNTO: fachada oscura/desgastada en el Callejon del Aguacate (x=-36.4, y=22.0, mirando hacia el callejon -X)
    px, py = -35.2, 22.5
    fast_box("el_punto_casa", (3.2, 4.6, 3.6), (px, py, 1.8), mats["block"], bevel_w=0.03)
    fast_box("el_punto_techo", (3.5, 4.9, 0.14), (px, py, 3.66), mats["lamina"], bevel_w=0.01)
    # Porton negro cerrado con mirilla de reja + foco rojo tenue arriba
    fast_box("punto_porton", (0.14, 2.2, 2.55), (px - 1.62, py, 1.28), mats["blk"], bevel_w=0.02)
    fast_box("punto_mirilla", (0.18, 0.42, 0.28), (px - 1.64, py, 1.82), mats["iron"], bevel_w=0.01)
    fast_ico("punto_foco", 0.12, (px - 1.72, py, 2.85), mats["awn_r"], subdiv=1)

    # Postes cruzando el Callejon del Aguacate + CABLE DE LUZ + TENIS COLGADOS JUSTO EN EL PUNTO!
    add_cyl("poste_punto_1", 0.10, 6.2, (-36.9, 20.5, 3.1), mats["gray"], verts=10)
    add_cyl("poste_punto_2", 0.10, 6.2, (-41.8, 20.5, 3.1), mats["gray"], verts=10)
    fast_box("cable_punto_1", (6.5, 0.035, 0.035), (-39.2, 20.5, 4.75), mats["blk"], bevel_w=0.0)
    fast_box("cable_punto_2", (6.5, 0.035, 0.035), (-39.2, 20.7, 5.05), mats["blk"], bevel_w=0.0)
    # Par de tenis amarrados de las agujetas colgando justo sobre el Callejon del Aguacate / El Punto
    tx_t, ty_t = -38.8, 20.5
    fast_box("punto_agujeta_1", (0.025, 0.025, 0.34), (tx_t - 0.12, ty_t, 4.58), mats["blk"], bevel_w=0.0)
    fast_box("punto_agujeta_2", (0.025, 0.025, 0.44), (tx_t + 0.12, ty_t, 4.53), mats["blk"], bevel_w=0.0)
    fast_box("punto_tenis_1", (0.20, 0.34, 0.15), (tx_t - 0.12, ty_t, 4.38), mats["shoe"], rot=(0.25, 0.30, 0.0), bevel_w=0.02)
    fast_box("punto_tenis_2", (0.20, 0.34, 0.15), (tx_t + 0.12, ty_t, 4.28), mats["shoe"], rot=(-0.22, -0.28, 0.0), bevel_w=0.02)
    # Segundo par de tenis viejos colgando cerca de la esquina del punto (visibles desde la avenida!)
    fast_box("cable_esq_punto", (12.0, 0.035, 0.035), (-35.0, 15.2, 4.85), mats["blk"], bevel_w=0.0)
    fast_box("esq_agujeta_1", (0.025, 0.025, 0.34), (-35.2, 15.2, 4.68), mats["blk"], bevel_w=0.0)
    fast_box("esq_agujeta_2", (0.025, 0.025, 0.44), (-34.95, 15.2, 4.63), mats["blk"], bevel_w=0.0)
    fast_box("esq_tenis_1", (0.20, 0.34, 0.15), (-35.2, 15.2, 4.48), mats["shoe"], rot=(0.22, 0.28, 0.0), bevel_w=0.02)
    fast_box("esq_tenis_2", (0.20, 0.34, 0.15), (-34.95, 15.2, 4.38), mats["shoe"], rot=(-0.20, -0.25, 0.0), bevel_w=0.02)


def build_colonia_cdmx():
    """Construye la Colonia San Judas del Sur completa (6 cuadras, Avenida + 4 calles, 18 negocios y todas las viviendas)."""
    for obj in list(bpy.data.objects):
        if obj.type == "MESH" and obj.name.lower().startswith("plane"):
            bpy.data.objects.remove(obj, do_unlink=True)

    mats = {
        "sw": build_lineup.make_mat("MX_SW_Conc", (0.68, 0.64, 0.58, 1.0), 0.90),
        "sw_line": build_lineup.make_mat("MX_SW_Line", (0.48, 0.45, 0.41, 1.0), 0.95),
        "asph": build_lineup.make_mat("MX_SW_Asph", (0.18, 0.19, 0.21, 1.0), 0.92),
        "line": build_lineup.make_mat("MX_LineW", (0.94, 0.93, 0.88, 1.0), 0.80),
        "curb": build_lineup.make_mat("MX_CB", (0.94, 0.76, 0.12, 1.0), 0.86),
        "mango": build_lineup.make_mat("MX_WL_Mango", (0.95, 0.66, 0.18, 1.0), 0.88),
        "rosa": build_lineup.make_mat("MX_WL_Rosa", (0.90, 0.20, 0.46, 1.0), 0.88),
        "menta": build_lineup.make_mat("MX_WL_Menta", (0.24, 0.72, 0.58, 1.0), 0.88),
        "cielo": build_lineup.make_mat("MX_WL_Cielo", (0.28, 0.60, 0.88, 1.0), 0.88),
        "terra": build_lineup.make_mat("MX_WL_Terra", (0.86, 0.40, 0.22, 1.0), 0.88),
        "crema": build_lineup.make_mat("MX_WL_Crema", (0.92, 0.86, 0.72, 1.0), 0.88),
        "lila": build_lineup.make_mat("MX_WL_Lila", (0.66, 0.52, 0.84, 1.0), 0.88),
        "white_mod": build_lineup.make_mat("MX_WL_WhiteMod", (0.94, 0.94, 0.92, 1.0), 0.62),
        "graphite": build_lineup.make_mat("MX_WL_Graphite", (0.16, 0.17, 0.19, 1.0), 0.58),
        "cantera": build_lineup.make_mat("MX_SW_Cantera", (0.72, 0.66, 0.58, 1.0), 0.86),
        "wood": build_lineup.make_mat("MX_Wood", (0.46, 0.26, 0.12, 1.0), 0.68),
        "block": build_lineup.make_mat("MX_SW_Block", (0.46, 0.46, 0.45, 1.0), 0.95),
        "lamina": build_lineup.make_mat("MX_Lamina", (0.62, 0.65, 0.68, 1.0), 0.42, metallic=0.65),
        "rust": build_lineup.make_mat("MX_Rust", (0.44, 0.22, 0.12, 1.0), 0.88),
        "anil": build_lineup.make_mat("MX_TR_Anil", (0.12, 0.36, 0.74, 1.0), 0.84),
        "frame": build_lineup.make_mat("MX_Frame", (0.94, 0.93, 0.90, 1.0), 0.72),
        "win": build_lineup.make_mat("MX_Win", (0.12, 0.20, 0.30, 1.0), 0.18),
        "win_mod": build_lineup.make_mat("MX_WinMod", (0.08, 0.14, 0.20, 1.0), 0.08),
        "iron": build_lineup.make_mat("MX_Iron", (0.10, 0.11, 0.12, 1.0), 0.45, metallic=0.75),
        "shutter": build_lineup.make_mat("MX_Shut", (0.68, 0.72, 0.76, 1.0), 0.55, metallic=0.45),
        "door": build_lineup.make_mat("MX_Door", (0.36, 0.20, 0.12, 1.0), 0.75),
        "awn_r": build_lineup.make_mat("MX_AwnR", (0.86, 0.14, 0.16, 1.0), 0.75),
        "awn_g": build_lineup.make_mat("MX_AwnG", (0.10, 0.54, 0.28, 1.0), 0.75),
        "awn_b": build_lineup.make_mat("MX_AwnB", (0.10, 0.42, 0.82, 1.0), 0.72),
        "pes_g": build_lineup.make_mat("MX_PesG", (0.06, 0.52, 0.26, 1.0), 0.48),
        "pot": build_lineup.make_mat("MX_Pot", (0.72, 0.32, 0.18, 1.0), 0.85),
        "plant": build_lineup.make_mat("MX_Plant", (0.16, 0.54, 0.22, 1.0), 0.82),
        "jac": build_lineup.make_mat("MX_Jacaranda", (0.58, 0.28, 0.86, 1.0), 0.82),
        "trunk": build_lineup.make_mat("MX_Trunk", (0.32, 0.22, 0.14, 1.0), 0.90),
        "brick": build_lineup.make_mat("MX_Brick", (0.68, 0.26, 0.18, 1.0), 0.90),
        "blk": build_lineup.make_mat("MX_Blk", (0.09, 0.09, 0.10, 1.0), 0.75),
        "gray": build_lineup.make_mat("MX_Gray", (0.50, 0.52, 0.54, 1.0), 0.82),
        "dish": build_lineup.make_mat("MX_Dish", (0.86, 0.88, 0.90, 1.0), 0.45, metallic=0.4),
        "crate": build_lineup.make_mat("MX_Crate", (0.84, 0.14, 0.16, 1.0), 0.65),
        "drum": build_lineup.make_mat("MX_Drum", (0.12, 0.44, 0.54, 1.0), 0.68),
        "hill": build_lineup.make_mat("MX_Hill", (0.34, 0.48, 0.40, 1.0), 0.95),
        "cloud": build_lineup.make_mat("MX_Cloud", (0.98, 0.98, 0.99, 1.0), 0.95),
        "shoe": build_lineup.make_mat("MX_HangShoe", (0.94, 0.94, 0.92, 1.0), 0.75),
        "agua": build_lineup.make_mat("MX_Agua", (0.24, 0.68, 0.96, 1.0), 0.22),
        "orange": build_lineup.make_mat("MX_Org", (0.95, 0.40, 0.08, 1.0), 0.55),
        "court": build_lineup.make_mat("MX_CourtG", (0.18, 0.50, 0.34, 1.0), 0.88),
        "pastor": build_lineup.make_mat("MX_Pastor", (0.78, 0.26, 0.12, 1.0), 0.72),
        "couch": build_lineup.make_mat("MX_Couch", (0.48, 0.34, 0.20, 1.0), 0.94),
        "cardboard": build_lineup.make_mat("MX_Cardb", (0.58, 0.44, 0.28, 1.0), 0.94),
        "bottle": build_lineup.make_mat("MX_Bottle", (0.28, 0.18, 0.06, 1.0), 0.25),
        "gloss_blk": build_lineup.make_mat("MX_GlossBlk", (0.04, 0.04, 0.05, 1.0), 0.12, metallic=0.35),
        "chrome": build_lineup.make_mat("MX_Chrome", (0.90, 0.92, 0.95, 1.0), 0.14, metallic=0.92),
        "led_w": build_lineup.make_mat("MX_LedW", (1.0, 0.98, 0.92, 1.0), 0.20),
        "dirt": build_lineup.make_mat("MX_Dirt", (0.28, 0.22, 0.15, 1.0), 0.96),
        "weed": build_lineup.make_mat("MX_Weed", (0.18, 0.34, 0.14, 1.0), 0.92),
        "adoquin": build_lineup.make_mat("MX_Adoq", (0.76, 0.72, 0.66, 1.0), 0.78),
        "valley": build_lineup.make_mat("MX_Valley", (0.36, 0.38, 0.36, 1.0), 0.96),
        "skyline": build_lineup.make_mat("MX_Skyline", (0.42, 0.50, 0.56, 1.0), 0.75),
    }

    m_rot = {}
    for p in ROTULOS_DIR.glob("*.png"):
        m_rot[p.stem] = make_image_mat(f"MX_ROT_{p.stem}", p)

    # =========================================================================
    # 1. TRAZA VIAL: AV. INSURGENTES DEL SUR + 4 CALLES CON NOMBRE + CAMELLON
    # =========================================================================
    # Suelo base asfaltico gigante para 360° sin huecos
    fast_box("suelo_colonia", (220.0, 200.0, 0.20), (4.0, 22.0, -0.26), mats["asph"], bevel_w=0.0)

    # Camellon central de Av. Insurgentes del Sur (y = 7.3, dividido en los cruces)
    for cname, cx, cw in (("cam_o", -29.5, 11.5), ("cam_c", -2.0, 26.5), ("cam_e", 34.0, 26.0)):
        fast_box(cname, (cw, 1.25, 0.24), (cx, 7.3, -0.04), mats["sw"], bevel_w=0.03)
        fast_box(f"{cname}_g", (cw + 0.08, 1.32, 0.14), (cx, 7.3, -0.09), mats["curb"], bevel_w=0.02)

    # Lineas viales en ambos cuerpos de la Avenida (y=4.5 y y=10.1) — margen limpio contra z-fighting
    for ly in (4.5, 10.1):
        for lx in range(-42, 50, 4):
            if not (-23 <= lx <= -16 or 12 <= lx <= 19):
                fast_box(f"ln_av_{ly}_{lx}", (1.6, 0.14, 0.03), (float(lx), ly, -0.140), mats["line"], bevel_w=0.0)
    # Lineas en C. Emiliano Zapata (x=-19.8), C. 16 de Septiembre (x=15.8) y C. Francisco I. Madero (y=31.6)
    for ly in range(-14, 48, 4):
        if not (1 <= ly <= 13 or 28 <= ly <= 35):
            fast_box(f"ln_zap_{ly}", (0.14, 1.5, 0.03), (-19.8, float(ly), -0.140), mats["line"], bevel_w=0.0)
            fast_box(f"ln_16s_{ly}", (0.14, 1.5, 0.03), (15.8, float(ly), -0.140), mats["line"], bevel_w=0.0)
    for lx in range(-36, 46, 4):
        fast_box(f"ln_mad_{lx}", (1.5, 0.14, 0.03), (float(lx), 31.6, -0.140), mats["line"], bevel_w=0.0)

    # Topes amarillos/negros + Pasos peatonales (cebras) en cruces principales
    for tx in (-13.5, 10.5):
        for ti in range(11):
            ty = 2.4 + ti * 0.96
            if 6.5 < ty < 8.1:
                continue
            fast_box(f"tope_{tx}_{ti}", (0.55, 0.92, 0.10), (tx, ty, -0.10), mats["curb"] if ti % 2 == 0 else mats["blk"], bevel_w=0.02)
    for cx in (-16.0, 12.2):
        for ci in range(9):
            cy = 2.6 + ci * 1.15
            if 6.5 < cy < 8.1:
                continue
            fast_box(f"ceb_{cx}_{ci}", (1.35, 0.45, 0.02), (cx, cy, -0.142), mats["curb"], bevel_w=0.0)

    # Plataformas de banquetas de las 6 cuadras (con guarnicion amarilla)
    manzanas_banq = [
        # (nombre, cx, cy, w, d)
        ("banq_c1", -29.8, 20.6, 13.4, 16.0),  # Cuadra 1 (Oeste-Norte: Esquina adictos, Punto, Vulca, Deposito)
        ("banq_c2", -2.0, 20.6, 29.2, 16.0),   # Cuadra 2 (Centro-Norte: Comercios principales)
        ("banq_c3", 33.0, 20.6, 28.0, 16.0),   # Cuadra 3 (Este-Norte: Canchita + Casas de Billete)
        ("banq_c4", -2.0, -5.8, 29.2, 15.6),   # Cuadra 4 (Centro-Sur: Brian, Kevin, Tio Beto, Papeleria, Polleria)
        ("banq_c5", -2.0, 41.0, 29.2, 13.0),   # Cuadra 5 (Norte profundo: Tianguis + Chayo, Lupita, Guero)
        ("banq_c6o", -29.8, -5.8, 13.4, 15.6), # Cuadra 6 Oeste (Taller + Fonda)
        ("banq_c6e", 33.0, -5.8, 28.0, 15.6),  # Cuadra 6 Este (Capilla + Parque con kiosco)
        ("banq_o_cal", -45.5, 20.6, 6.8, 16.0),# Acera oeste del Callejon del Aguacate
    ]
    for bname, bx, by, bw, bd in manzanas_banq:
        fast_box(bname, (bw, bd, 0.18), (bx, by, -0.09), mats["sw"], bevel_w=0.02)
        fast_box(f"{bname}_g", (bw + 0.24, bd + 0.24, 0.14), (bx, by, -0.11), mats["curb"], bevel_w=0.02)

    # Juntas de concreto en banqueta frontal sur y norte de Cuadra 2 y 4 (altura limpia anti z-fighting)
    for jx in range(-15, 12, 2):
        fast_box(f"jnt_s_{jx}", (0.04, 4.2, 0.016), (float(jx), -0.1, 0.004), mats["sw_line"], bevel_w=0.0)
        fast_box(f"jnt_n_{jx}", (0.04, 3.8, 0.016), (float(jx), 14.5, 0.004), mats["sw_line"], bevel_w=0.0)
    fast_box("jnt_h1", (28.0, 0.04, 0.016), (-2.0, 0.5, 0.004), mats["sw_line"], bevel_w=0.0)
    fast_box("jnt_h2", (28.0, 0.04, 0.016), (-2.0, 14.5, 0.004), mats["sw_line"], bevel_w=0.0)

    # =========================================================================
    # 2. CUADRA 1 (OESTE): ESQUINA DE ADICTOS, EL PUNTO, DEPOSITO, VULCA, DON CHEPE
    # =========================================================================
    add_esquina_adictos_y_punto(mats, m_rot)
    # Deposito de Cerveza "El Barril" + Vulcanizadora "El Rapido" + Cerrajeria
    add_casa_popular("deposito_barril", -28.6, 18.6, (4.8, 3.2, 5.0), mats["crema"], mats["awn_r"], mats,
                     rotulo_mat=m_rot.get("deposito"), facing_south=True, has_shutter=True, has_rebar=True)
    add_casa_popular("vulca_rapido", -24.5, 18.6, (3.4, 3.2, 4.6), mats["cielo"], mats["awn_b"], mats,
                     rotulo_mat=m_rot.get("vulca"), facing_south=True, has_shutter=True, has_rebar=False)
    for ti in range(4):
        add_tire(f"vulca_tr_{ti}", (-24.2, 15.5, 0.12 + ti * 0.22), mats["blk"])
    # Casa humilde de Don Chepe (Nivel 2: tabique crudo + techo lamina con llantas, atras de la vulca)
    add_casa_humilde("casa_don_chepe", -26.4, 24.8, mats, facing_south=False, has_cuarto_lamina=False)
    # Cerrajeria El Llavin (al lado oeste del callejon para cerrar encuadre de El Punto)
    add_casa_popular("cerrajeria_llavin", -45.0, 18.6, (4.8, 3.2, 4.8), mats["mango"], mats["awn_b"], mats,
                     rotulo_mat=m_rot.get("cerrajeria"), facing_south=True, has_shutter=True, has_rebar=True)

    # =========================================================================
    # 3. CUADRA 2 (CENTRO-NORTE): CORAZON COMERCIAL (LETY, MIKE, YULI + 6 NEGOCIOS)
    # =========================================================================
    # Puesto de Tacos El Guero en la esquina de Zapata con Av. Insurgentes
    tx, ty = -14.8, 14.5
    fast_box("tacos_barra", (2.2, 0.90, 0.92), (tx, ty, 0.46), mats["dish"], bevel_w=0.02)
    for pxx in (-1.05, 1.05):
        for pyy in (-0.42, 0.42):
            fast_box(f"tp_{pxx}_{pyy}", (0.06, 0.06, 2.55), (tx + pxx, ty + pyy, 1.28), mats["iron"], bevel_w=0.0)
    fast_box("tacos_lona", (2.6, 1.55, 0.10), (tx, ty, 2.58), mats["awn_b"], rot=(0.12, 0, 0), bevel_w=0.02)
    if "tacos" in m_rot:
        add_textured_plane("tacos_rot", 2.25, 0.56, (tx, ty - 0.78, 2.38), (math.pi / 2, 0, 0), m_rot["tacos"])
    add_cone("tacos_trompo", 0.14, 0.22, 0.52, (tx - 0.55, ty, 1.24), mats["pastor"], verts=10)
    for bi, bx in enumerate((-0.7, 0.0, 0.7)):
        add_cyl(f"banco_t_{bi}", 0.18, 0.46, (tx + bx, ty - 0.85, 0.23), mats["crate"], verts=10)

    # 5 Negocios + viviendas de la Cuadra 2 (y=18.6, frente a Av. Insurgentes del Sur)
    add_casa_popular("tortilleria", -9.8, 18.6, (4.8, 3.2, 5.2), mats["mango"], mats["awn_g"], mats,
                     rotulo_mat=m_rot.get("tortilleria"), facing_south=True, has_shutter=True, has_rebar=True)
    # Doña Lety (Nivel 4 — Clase Media prospera: Abarrotes La Guadalupana)
    add_casa_media("la_guadalupana", -4.5, 18.6, mats["rosa"], mats, rotulo_mat=m_rot.get("abarrotes"),
                   facing_south=True, has_shutter=True, awn_mat=mats["awn_r"])
    # El Mike (Nivel 3 — Depto arriba de Estetica Karen)
    add_casa_popular("estetica_karen", 0.8, 18.6, (4.8, 3.2, 5.0), mats["menta"], mats["awn_r"], mats,
                     rotulo_mat=m_rot.get("estetica"), facing_south=True, has_shutter=True, has_rebar=True, has_tendedero=True)
    # Farmacia Generica La Salud (Consultorio $50)
    add_casa_popular("farmacia_salud", 5.8, 18.6, (4.6, 3.2, 5.2), mats["white_mod"], mats["awn_b"], mats,
                     rotulo_mat=m_rot.get("farmacia"), facing_south=True, has_shutter=True, has_rebar=False)
    # La Yuli (Nivel 3 — Depto arriba de Tlapaleria El Tornillo)
    add_casa_popular("tlapaleria", 10.4, 18.6, (4.2, 3.2, 4.9), mats["curb"], mats["awn_r"], mats,
                     rotulo_mat=m_rot.get("tlapaleria"), facing_south=True, has_shutter=True, has_rebar=True)

    # Puesto de tamales con sombrilla roja frente a Estetica + garrafon/gas junto a La Guadalupana
    fast_box("mesa_tam", (1.25, 0.72, 0.78), (2.2, 14.6, 0.39), mats["anil"], bevel_w=0.02)
    add_cyl("olla_tam", 0.24, 0.44, (2.2, 14.6, 1.00), mats["dish"], verts=14)
    add_cyl("palo_somb", 0.04, 2.6, (2.2, 14.6, 1.3), mats["iron"], verts=8)
    add_cone("somb_tam", 1.25, 0.10, 0.55, (2.2, 14.6, 2.65), mats["awn_r"], verts=10)
    add_cyl("garrafon_gl", 0.18, 0.50, (-2.8, 15.6, 0.25), mats["agua"], verts=12)
    add_cyl("gas_gl", 0.20, 0.76, (-2.3, 15.6, 0.38), mats["gray"], verts=12)
    if "no_estacionarse" in m_rot:
        # 8cm por delante de las barras de la cortina (16.89 -> 16.81) -> CERO Z-fighting!
        add_textured_plane("no_estac_1", 0.48, 0.48, (0.0, 16.81, 1.85), (math.pi / 2, 0, 0), m_rot["no_estacionarse"])

    # Fila trasera de Cuadra 2 mirando hacia Calle Madero (cierre de manzana real)
    add_casa_popular("cuadra2_atras_1", -9.5, 25.0, (5.0, 3.2, 5.0), mats["cielo"], mats["awn_g"], mats, facing_south=False, has_shutter=False)
    add_casa_popular("cuadra2_atras_2", -3.8, 25.0, (5.0, 3.2, 5.2), mats["crema"], mats["awn_r"], mats, facing_south=False, has_shutter=False)
    add_casa_popular("cuadra2_atras_3", 2.0, 25.0, (5.0, 3.2, 4.9), mats["terra"], mats["awn_b"], mats, facing_south=False, has_shutter=False)
    add_casa_popular("cuadra2_atras_4", 8.0, 25.0, (5.0, 3.2, 5.1), mats["lila"], mats["awn_g"], mats, facing_south=False, has_shutter=False)

    # =========================================================================
    # 4. CUADRA 3 (ESTE-NORTE): CANCHITA, PANADERIA, PURIFICADORA Y ZONA PUDIENTE (VALERIA Y SANTI)
    # =========================================================================
    # Canchita de Futbol Barrio San Judas (x = 20.0 .. 31.0, y = 16.5 .. 26.8)
    fast_box("cancha_piso", (11.2, 10.2, 0.12), (25.6, 21.6, -0.05), mats["court"], bevel_w=0.02)
    fast_box("cancha_ln_f", (10.4, 0.10, 0.02), (25.6, 17.0, 0.015), mats["line"], bevel_w=0.0)
    fast_box("cancha_ln_b", (10.4, 0.10, 0.02), (25.6, 26.0, 0.015), mats["line"], bevel_w=0.0)
    fast_box("cancha_ln_m", (0.10, 9.0, 0.02), (25.6, 21.5, 0.015), mats["line"], bevel_w=0.0)
    fast_box("cancha_barda", (11.4, 0.35, 3.2), (25.6, 27.0, 1.6), mats["crema"], bevel_w=0.03)
    if "mural_cancha" in m_rot:
        add_textured_plane("mural_barrio", 8.4, 2.8, (25.6, 26.73, 1.65), (math.pi / 2, 0, 0), m_rot["mural_cancha"])
    # Porteria + banca
    fast_box("port_l", (0.08, 0.08, 2.1), (23.7, 25.2, 1.05), mats["frame"], bevel_w=0.01)
    fast_box("port_r", (0.08, 0.08, 2.1), (27.5, 25.2, 1.05), mats["frame"], bevel_w=0.01)
    fast_box("port_t", (3.88, 0.08, 0.08), (25.6, 25.2, 2.10), mats["frame"], bevel_w=0.01)
    fast_box("banca_cancha", (2.2, 0.52, 0.45), (21.5, 17.5, 0.225), mats["gray"], bevel_w=0.03)

    # CASAS DE BILLETE (Nivel 5 — La Valeria y El Santi!) justo al este de la cancha
    # Banqueta premium de adoquin + palmeras ornamentales + muro separador elegante
    fast_box("adoquin_lujo", (15.5, 4.4, 0.03), (38.5, 14.8, 0.008), mats["adoquin"], bevel_w=0.01)
    for ax_a in range(32, 46, 2):
        fast_box(f"adoq_ln_{ax_a}", (0.04, 4.3, 0.01), (float(ax_a), 14.8, 0.022), mats["cantera"], bevel_w=0.0)
    fast_box("muro_div_lujo", (0.28, 5.2, 2.2), (31.2, 18.8, 1.1), mats["cantera"], bevel_w=0.02)
    add_casa_alta("casa_valeria", 34.8, 19.3, mats, facing_south=True, pisos=3, alt_style=False)
    add_casa_alta("casa_santi", 41.6, 19.3, mats, facing_south=True, pisos=2, alt_style=True)
    add_palmera_lujo("palmera_val", (31.6, 14.2, 0.0), mats, scale=0.95)
    add_palmera_lujo("palmera_san", (45.2, 14.2, 0.0), mats, scale=1.05)
    # CADILLAC ESCALADE NEGRA DE LUJO estacionada frente a la zona pudiente!
    add_escalade_negra("EscaladeValeria", (38.0, 11.2, -0.14), math.pi, mats)
    # Purificadora Cristalina y Panaderia La Espiga (atras / costado este de Cuadra 3)
    add_casa_media("purificadora", 34.5, 25.4, mats["cielo"], mats, rotulo_mat=m_rot.get("purificadora"),
                   facing_south=False, has_shutter=True, awn_mat=mats["awn_b"])
    add_casa_media("panaderia", 41.0, 25.4, mats["crema"], mats, rotulo_mat=m_rot.get("panaderia"),
                   facing_south=False, has_shutter=True, awn_mat=mats["awn_r"])
    # Garrafones en fila afuera de la purificadora
    for gi in range(4):
        add_cyl(f"gar_p_{gi}", 0.17, 0.48, (32.8 + gi * 0.42, 27.4, 0.24), mats["agua"], verts=10)

    # Parada oficial de Pesero / Microbus frente a la cancha (x=21.5, y=13.5)
    fast_box("parada_techo", (3.2, 1.25, 0.12), (21.5, 13.8, 2.45), mats["pes_g"], bevel_w=0.02)
    for px_p in (20.1, 22.9):
        fast_box(f"parada_p_{px_p}", (0.08, 0.08, 2.45), (px_p, 14.3, 1.22), mats["iron"], bevel_w=0.01)
    fast_box("parada_banca", (2.6, 0.42, 0.42), (21.5, 14.2, 0.21), mats["dish"], bevel_w=0.02)

    # =========================================================================
    # 5. CUADRA 4 (CENTRO-SUR): CASA DEL BRIAN, CASA HUMILDE DE KEVIN, TIO BETO + NEGOCIOS
    # =========================================================================
    # El Kevin (Nivel 2 — Muy Humilde: block desgastado + cuarto de lamina arriba + bicis del tio)
    add_casa_humilde("casa_kevin", -10.0, -5.8, mats, facing_south=False, has_cuarto_lamina=True, has_bicis=True)
    # El Brian y Mama (Nivel 3 — Popular: terracota 2 pisos, porton azul, varillas + su motoneta afuera)
    add_casa_popular("casa_brian", -4.2, -5.8, (5.0, 3.2, 5.2), mats["terra"], mats["awn_b"], mats,
                     facing_south=False, has_shutter=False, has_rebar=True, has_tendedero=True)
    # Papeleria y Ciber El Lapiz + Polleria El Pollo Feliz + Casa Tio Beto + Lavanderia Burbujas
    add_casa_popular("papeleria_lapiz", 1.2, -5.8, (4.8, 3.2, 5.0), mats["lila"], mats["awn_b"], mats,
                     rotulo_mat=m_rot.get("papeleria"), facing_south=False, has_shutter=True, has_rebar=False)
    add_casa_popular("casa_tio_beto_polleria", 6.4, -5.8, (4.8, 3.2, 5.1), mats["cielo"], mats["awn_r"], mats,
                     rotulo_mat=m_rot.get("polleria"), facing_south=False, has_shutter=True, has_rebar=True)
    add_casa_popular("lavanderia_burbujas", 10.6, -5.8, (3.2, 3.2, 4.6), mats["menta"], mats["awn_b"], mats,
                     rotulo_mat=m_rot.get("lavanderia"), facing_south=False, has_shutter=True, has_rebar=False)
    # Botes con cemento apartando lugar frente a Polleria y Papeleria
    add_bote_apartalugar("aparta_1", (1.2, 1.5, 0.0), mats)
    add_bote_apartalugar("aparta_2", (6.2, 1.5, 0.0), mats)

    # Altar esquinero de la Virgen de Guadalupe (esquina Zapata y Av. Insurgentes Sur)
    fast_box("altar_base", (1.2, 0.9, 1.25), (-14.8, -1.6, 0.62), mats["crema"], bevel_w=0.03)
    fast_box("altar_nicho", (0.95, 0.65, 1.15), (-14.8, -1.6, 1.80), mats["agua"], bevel_w=0.02)
    fast_box("altar_techo", (1.45, 1.15, 0.16), (-14.8, -1.6, 2.48), mats["pot"], rot=(0.15, 0, 0), bevel_w=0.02)
    fast_ico("altar_flores", 0.22, (-14.8, -1.25, 1.38), mats["awn_r"], subdiv=1)

    # =========================================================================
    # 6. CUADRA 5 (NORTE PROFUNDO, CALLE MADERO): TIANGUIS + CHAYO, ABUE LUPITA, EL GUERO
    # =========================================================================
    # Tianguis callejero en la banqueta de Calle Francisco I. Madero (4 lonas de colores vivos)
    tiang_mats = [mats["rosa"], mats["orange"], mats["awn_b"], mats["curb"]]
    for ti, tx_t in enumerate((-13.0, -9.8, -6.6, -3.4)):
        fast_box(f"tg_lona_{ti}", (2.9, 2.1, 0.08), (tx_t, 35.6, 2.38), tiang_mats[ti], rot=(0.10, 0, 0), bevel_w=0.01)
        for px_t in (-1.35, 1.35):
            fast_box(f"tg_p_{ti}_{px_t}", (0.05, 0.05, 2.35), (tx_t + px_t, 36.4, 1.18), mats["iron"], bevel_w=0.0)
        fast_box(f"tg_mesa_{ti}", (2.4, 0.95, 0.78), (tx_t, 35.8, 0.39), mats["wood"], bevel_w=0.02)
        fast_box(f"tg_huac_{ti}", (0.55, 0.40, 0.30), (tx_t - 0.5, 35.7, 0.92), mats["crate"], bevel_w=0.02)

    # Viviendas en Calle Francisco I. Madero: La Chayo (Nivel 3), Abue Lupita (Nivel 4), El Guero (Nivel 4), Carniceria
    add_casa_popular("casa_chayo", -7.0, 40.5, (4.8, 3.2, 5.1), mats["mango"], mats["awn_r"], mats,
                     facing_south=True, has_shutter=False, has_rebar=True, has_tendedero=True)
    add_casa_media("casa_abue_lupita", -1.2, 40.5, mats["crema"], mats, facing_south=True, has_teja=True, has_shutter=False)
    add_casa_media("casa_guero", 4.8, 40.5, mats["white_mod"], mats, facing_south=True, has_teja=False, has_shutter=False)
    add_casa_popular("carniceria_selecta", 10.2, 40.5, (4.6, 3.2, 5.0), mats["rosa"], mats["awn_r"], mats,
                     rotulo_mat=m_rot.get("carniceria"), facing_south=True, has_shutter=True, has_rebar=False)

    # =========================================================================
    # 7. CUADRA 6 (CIERRE SUR 360°): TALLER, FONDA Y CAPILLA DE SAN JUDAS + PARQUECITO
    # =========================================================================
    add_casa_popular("taller_maestro", -31.0, -5.8, (5.2, 3.4, 5.0), mats["gray"], mats["awn_b"], mats,
                     rotulo_mat=m_rot.get("taller"), facing_south=False, has_shutter=True, has_rebar=False)
    add_casa_popular("fonda_mary", -25.6, -5.8, (4.6, 3.2, 4.9), mats["mango"], mats["awn_r"], mats,
                     rotulo_mat=m_rot.get("fonda"), facing_south=False, has_shutter=True, has_rebar=True)

    # Capilla de San Judas Tadeo + Parquecito con kiosco (Cuadra 6 Este, x=24..42, y=-10..-1)
    fast_box("capilla_nave", (6.4, 7.2, 5.2), (26.0, -7.2, 2.6), mats["crema"], bevel_w=0.04)
    fast_box("capilla_torre", (2.2, 2.2, 8.8), (26.0, -4.4, 4.4), mats["crema"], bevel_w=0.04)
    add_cone("capilla_cup", 1.45, 0.10, 2.0, (26.0, -4.4, 9.8), mats["pot"], verts=8)
    fast_box("capilla_cruz_v", (0.14, 0.14, 1.3), (26.0, -4.4, 11.2), mats["curb"], bevel_w=0.01)
    fast_box("capilla_cruz_h", (0.82, 0.14, 0.14), (26.0, -4.4, 11.45), mats["curb"], bevel_w=0.01)
    fast_box("capilla_puerta", (1.8, 0.16, 2.8), (26.0, -3.55, 1.4), mats["door"], bevel_w=0.03)
    # Kiosco de parque al lado de la capilla
    add_cyl("kiosco_base", 2.2, 0.55, (35.5, -5.5, 0.28), mats["cantera"], verts=8)
    add_cone("kiosco_techo", 2.6, 0.15, 1.5, (35.5, -5.5, 3.6), mats["pes_g"], verts=8)
    for ki in range(6):
        ang = ki * math.pi / 3.0
        add_cyl(f"kio_p_{ki}", 0.08, 2.6, (35.5 + 1.85 * math.cos(ang), -5.5 + 1.85 * math.sin(ang), 1.75), mats["iron"], verts=8)

    # =========================================================================
    # 8. POSTES CFE CON PLACAS DE TODAS LAS CALLES, POSTE C5, CABLES, PAPEL PICADO Y JACARANDAS
    # =========================================================================
    # Placa AV. INSURGENTES DEL SUR (esquina centro)
    add_poste_cfe("p_av_c", (-7.6, 2.3, 0.0), mats, m_rot, placa_key="av_insurgentes", has_trafo=True, has_bote=True, has_poster=True)
    # Placa CALLE EMILIANO ZAPATA (esquina Zapata)
    add_poste_cfe("p_zap", (-16.2, 2.3, 0.0), mats, m_rot, placa_key="calle_zapata", has_bote=True)
    # Placa CALLE 16 DE SEPTIEMBRE (esquina Canchita)
    add_poste_cfe("p_16s", (12.2, 2.3, 0.0), mats, m_rot, placa_key="calle_16sep", has_trafo=True)
    # Placa CALLEJON DEL AGUACATE (esquina de los adictos / El Punto, movido a la orilla para no tapar a El Guicho)
    add_poste_cfe("p_agu", (-36.55, 12.9, 0.0), mats, m_rot, placa_key="callejon_aguacate", has_poster=True)
    # Placa CALLE FRANCISCO I. MADERO (esquina norte Tianguis)
    add_poste_cfe("p_mad", (-15.8, 28.4, 0.0), mats, m_rot, placa_key="calle_madero")
    # Postes de refuerzo en zona pudiente
    add_poste_cfe("p_este", (28.5, 2.3, 0.0), mats, m_rot)
    add_poste_cfe("p_oeste", (-25.0, 2.3, 0.0), mats, m_rot)

    # POSTE C5 OFICIAL CDMX en la esquina de Zapata y Av. Insurgentes
    add_poste_c5("poste_c5_cdmx", (-15.4, 13.2, 0.0), mats, m_rot)

    # Cables electricos a lo largo de Av. Insurgentes del Sur (sin tenis aqui; los tenis estan en El Punto!)
    fast_box("cable_av_1", (88.0, 0.035, 0.035), (0.0, 2.5, 5.15), mats["blk"], bevel_w=0.0)
    fast_box("cable_av_2", (88.0, 0.035, 0.035), (0.0, 2.7, 5.45), mats["blk"], bevel_w=0.0)

    # Papel picado de colores en la zona comercial (Cuadra 2)
    pp_cols = [
        build_lineup.make_mat("PP_1", (0.95, 0.16, 0.44, 1.0), 0.75),
        build_lineup.make_mat("PP_2", (0.10, 0.76, 0.68, 1.0), 0.75),
        build_lineup.make_mat("PP_3", (0.96, 0.78, 0.10, 1.0), 0.75),
        build_lineup.make_mat("PP_4", (0.58, 0.22, 0.86, 1.0), 0.75),
    ]
    fast_box("cuerda_pp", (22.0, 0.025, 0.025), (-2.0, 11.2, 4.45), mats["blk"], bevel_w=0.0)
    for i in range(18):
        fast_box(f"pp_{i}", (0.52, 0.02, 0.42), (-10.5 + i * 1.0, 11.2, 4.22), pp_cols[i % 4], bevel_w=0.01)

    # Jacarandas moradas y arboles en el camellon y esquinas de la colonia
    for ji, jloc in enumerate(((-29.5, 7.3, 0.1), (-8.5, 7.3, 0.1), (4.5, 7.3, 0.1), (28.0, 7.3, 0.1), (39.5, 7.3, 0.1))):
        add_jacaranda(f"jac_cam_{ji}", jloc, mats, leaf_key="jac" if ji % 2 == 0 else "plant", scale=0.95)
    add_jacaranda("jac_cancha", (19.6, 14.5, 0.0), mats, leaf_key="jac", scale=1.10)
    add_jacaranda("arb_parque", (40.5, -4.5, 0.0), mats, leaf_key="plant", scale=1.20)

    # =========================================================================
    # 9. DETERIORO ZONAS HUMILDES + ENTORNO URBANO 360° SIN BORDES VACIOS + NUBES
    # =========================================================================
    add_deterioro_zona_pobre(mats, m_rot)
    add_entorno_ciudad_360(mats)

    for ci, (cx, cy, cz, cr) in enumerate(((-22.0, 45.0, 18.5, 2.4), (0.0, 48.0, 20.5, 2.8), (24.0, 45.0, 18.0, 2.3))):
        fast_ico(f"nube_{ci}a", cr, (cx, cy, cz), mats["cloud"], subdiv=1)
        fast_ico(f"nube_{ci}b", cr * 0.78, (cx + cr * 0.9, cy, cz - 0.15), mats["cloud"], subdiv=1)

    # =========================================================================
    # 10. VEHICULOS, PROPS Y FAUNA DE LA COLONIA
    # =========================================================================
    add_cyl("tambo_frente", 0.34, 0.86, (-6.2, 1.45, 0.43), mats["drum"], verts=14)
    fast_box("huacal_f", (0.48, 0.34, 0.28), (-2.1, 1.45, 0.14), mats["crate"], bevel_w=0.02)

    # Microbus / Pesero verde CDMX circulando por el carril norte + Taxi CDMX en el carril sur
    add_pesero_cdmx("PeseroCDMX", (1.5, 10.1, -0.14), math.pi, mats)
    build_vehiculos_barrio.make_taxi_cdmx((-1.8, 4.5, -0.12))
    bpy.data.objects["TaxiCDMX"].rotation_euler = (0.0, 0.0, math.pi * 0.5)
    # Motoneta del Brian estacionada frente a su casa (Cuadra 4)
    build_vehiculos_barrio.make_motoneta_brian((-5.8, -2.5, 0.0))
    bpy.data.objects["MotonetaBrian"].rotation_euler = (0.0, 0.0, math.pi * 0.28)

    build_fauna_barrio.make_paloma((-2.8, 1.45, 0.0))
    build_fauna_barrio.make_perro_dormido((-6.2, 14.6, 0.0))


def setup_colonia_lookdev(scene):
    for mat in bpy.data.materials:
        n = mat.name.lower()
        if "_sk" in n:
            lookdev_mx.upgrade_material_pbr(mat, "skin")
        elif any(k in n for k in ("mx_wl", "mx_tr", "mx_brick")):
            lookdev_mx.upgrade_material_pbr(mat, "wall")
        elif any(k in n for k in ("mx_sw", "mx_cb", "mx_court")):
            lookdev_mx.upgrade_material_pbr(mat, "concrete")
        elif not any(k in n for k in ("bulb", "puddle", "eye", "pu", "wh", "gd", "pp_", "cloud", "win", "tx_", "hill", "mx_rot_", "lamina", "agua", "bottle", "gloss", "chrome", "led", "skyline", "valley")):
            lookdev_mx.upgrade_material_pbr(mat, "fabric")

    lookdev_mx.setup_mexican_lookdev(scene)
    nt = scene.world.node_tree
    out = next(n for n in nt.nodes if n.type == "OUTPUT_WORLD")
    bg_lit = next(n for n in nt.nodes if n.type == "BACKGROUND")
    bg_sky = nt.nodes.new("ShaderNodeBackground")
    bg_sky.inputs["Color"].default_value = (0.32, 0.68, 0.98, 1.0)
    bg_sky.inputs["Strength"].default_value = 1.15
    lp = nt.nodes.new("ShaderNodeLightPath")
    mix_s = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Camera Ray"], mix_s.inputs["Fac"])
    nt.links.new(bg_lit.outputs["Background"], mix_s.inputs[1])
    nt.links.new(bg_sky.outputs["Background"], mix_s.inputs[2])
    nt.links.new(mix_s.outputs["Shader"], out.inputs["Surface"])

    for nm_hide in ("MX_StreetBulb", "MX_Puddle"):
        if nm_hide in bpy.data.objects:
            hide_recursive(bpy.data.objects[nm_hide])


def place_demo_cast():
    """Ubica personajes clave en sus respectivas zonas para dar escala y vida a las vistas previas."""
    # 1. Brian y Mike en la banqueta de la Av. Insurgentes frente a La Guadalupana
    for o in list(bpy.data.objects):
        if o.type == "EMPTY" and o.parent is None and o.name not in {"ElBrian", "ElMike", "LaValeria", "ElKevin"}:
            hide_recursive(o)

    brian = rig_vivo.rig_vivo(bpy.data.objects["ElBrian"])
    mike = rig_vivo.rig_vivo(bpy.data.objects["ElMike"])
    valeria = rig_vivo.rig_vivo(bpy.data.objects["LaValeria"])
    kevin = rig_vivo.rig_vivo(bpy.data.objects["ElKevin"])

    rig_vivo.apply_living_frame(brian, 1, (-3.6, 0.2, 0.0), -0.25, breath_t=0.5, head_rot=(0.04, 0.04, -0.2), arm_l=(-1.1, -0.1, 0), arm_r=(-0.8, 0.1, 0))
    rig_vivo.apply_living_frame(mike, 1, (-4.9, 0.3, 0.0), 0.35, breath_t=1.2, head_rot=(0.02, 0.0, 0.2), arm_l=(-0.9, 0.1, 0), arm_r=(-0.2, 0, 0))
    # Valeria afuera de su casa de billete (Cuadra 3)
    rig_vivo.apply_living_frame(valeria, 1, (34.5, 14.8, 0.0), 0.15, breath_t=0.8)
    # Kevin afuera de su casa humilde con bicis (Cuadra 4)
    rig_vivo.apply_living_frame(kevin, 1, (-9.4, -2.5, 0.0), math.pi + 0.2, breath_t=0.4)

    # 2. Los 4 adictos/homeless en SU ESQUINA junto a El Punto (Cuadra 1)
    mk = build_homeless_barrio.make_mat
    s_m = mk("H_SM", (0.52, 0.34, 0.22, 1))
    s_t = mk("H_ST", (0.66, 0.46, 0.32, 1))
    s_o = mk("H_SO", (0.42, 0.27, 0.18, 1))
    h_g = mk("H_HG", (0.36, 0.34, 0.32, 1))
    h_n = mk("H_HN", (0.10, 0.09, 0.09, 1))
    h_c = mk("H_HC", (0.24, 0.16, 0.10, 1))
    sh_d = mk("H_ShD", (0.18, 0.17, 0.16, 1))
    build_homeless_barrio.make_homeless("DonBeto", (-35.0, 15.2, 0.0), s_m, h_g,
                                        mk("DB_sh", (0.42, 0.38, 0.28, 1)), mk("DB_pa", (0.24, 0.24, 0.26, 1)), sh_d,
                                        beard_mat=h_g, hat_mat=mk("DB_ht", (0.30, 0.26, 0.22, 1)), bottle=True, height=0.96)
    build_homeless_barrio.make_homeless("ElFlaco", (-33.7, 15.3, 0.0), s_o, h_n,
                                        mk("EF_sh", (0.28, 0.34, 0.30, 1)), mk("EF_pa", (0.20, 0.22, 0.28, 1)), sh_d,
                                        hat_mat=mk("EF_ht", (0.36, 0.18, 0.18, 1)), torso_w=0.48, height=1.00)
    build_homeless_barrio.make_homeless("ElChuy", (-32.6, 15.1, 0.0), s_t, h_c,
                                        mk("EC_sh", (0.46, 0.30, 0.22, 1)), mk("EC_pa", (0.26, 0.24, 0.20, 1)), sh_d,
                                        beard_mat=h_c, cardboard=True, height=0.92)
    build_homeless_barrio.make_homeless("ElGuicho", (-36.0, 15.8, 0.0), s_m, h_n,
                                        mk("EG_sh", (0.32, 0.28, 0.40, 1)), mk("EG_pa", (0.22, 0.24, 0.22, 1)), sh_d,
                                        jacket_mat=mk("EG_jk", (0.34, 0.26, 0.18, 1)), hat_mat=mk("EG_ht", (0.48, 0.18, 0.16, 1)),
                                        bottle=True, height=0.94)


def render_cam(scene, cam, loc, target, lens, out_path, use_dof=False, fdist=6.0):
    cam.location = mathutils.Vector(loc)
    cam.rotation_euler = (mathutils.Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    cam.data.clip_end = 400.0
    cam.data.dof.use_dof = use_dof
    if use_dof:
        cam.data.dof.focus_distance = fdist
        cam.data.dof.aperture_fstop = 4.5
    scene.render.filepath = str(out_path)
    bpy.ops.render.render(write_still=True)


def main():
    orig_render = bpy.ops.render.render
    bpy.ops.render.render = lambda *a, **kw: None
    try:
        build_lineup.main()
    finally:
        bpy.ops.render.render = orig_render

    place_demo_cast()
    build_colonia_cdmx()

    scene = bpy.context.scene
    setup_colonia_lookdev(scene)

    cam = scene.camera or bpy.data.objects.get("Camera")
    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920
    scene.eevee.taa_render_samples = 16
    scene.render.image_settings.file_format = "PNG"

    shots = [
        ("preview_01_panoramica.png", (-42.0, -34.0, 32.0), (4.0, 16.0, 1.5), 24, False, 10.0),
        ("preview_02_avenida_comercial.png", (-4.3, -3.5, 1.65), (-4.3, 14.0, 2.2), 24, True, 4.0),
        ("preview_03_el_punto_y_adictos.png", (-40.2, 4.2, 2.15), (-35.2, 18.5, 2.0), 23, False, 10.0),
        ("preview_04_zona_pudiente.png", (30.5, 1.2, 2.2), (38.0, 17.5, 3.2), 23, False, 10.0),
        ("preview_05_cuadra_brian_kevin.png", (-9.8, 6.2, 2.1), (-8.5, -5.8, 2.0), 21, False, 10.0),
    ]
    for fname, loc, tgt, lens, dof, fd in shots:
        render_cam(scene, cam, loc, tgt, lens, HERE / fname, use_dof=dof, fdist=fd)

    print("OK! 5 vistas de la Colonia San Judas del Sur renderizadas.")


if __name__ == "__main__":
    main()

"""
COLONIA SAN JUDAS DEL SUR v2 — Stage 360° EXPANDIDO (180m x 140m)
Rediseño realista CDMX:
  - 2 CARRILES COMPLETOS en todas las calles (Av. Insurgentes 7.8m, secundarias 6.8m)
  - BANQUETAS ANGOSTAS (1.65-1.75m) con carros estacionados SUBIDOS A LA BANQUETA
  - Casas PUDIENTES (pocas: 4) REVUELTAS entre casas MEDIAS (mayoría) y POBRES (algunas)
  - CALLEJÓN DEL AGUACATE real: callejón estrecho (3.8m) encerrado entre bardas altas
    con los 4 adictos sentados alrededor de su fogata, graffitis y "El Punto" (tenis colgados)
  - Integra los 20 vehículos aleatorios, pájaros en cables, Cablebús y los 24 assets de mexicanidad!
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


def _mat(name, color, roughness=0.86, metallic=0.0, emission=0.0):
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


def _img_mat(name, img_path):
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
    bsdf.inputs["Roughness"].default_value = 0.84
    return m


def _box(name, size, loc, mat, rot=(0, 0, 0), bevel_w=0.0):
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
    return ob


def _cyl(name, r1, r2, depth, loc, mat, rot=(0, 0, 0), segs=10):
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


def _plane_tex(name, w, h, loc, rot, mat):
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
    return ob


def build_mats():
    return {
        "asph":    _mat("V2_Asph", (0.20, 0.20, 0.22, 1.0), 0.94),
        "asph_d":  _mat("V2_AsphD", (0.14, 0.14, 0.16, 1.0), 0.94),
        "line_w":  _mat("V2_LineW", (0.90, 0.88, 0.82, 1.0), 0.86),
        "side":    _mat("V2_Side", (0.64, 0.62, 0.58, 1.0), 0.90),
        "curb_y":  _mat("V2_CurbY", (0.90, 0.74, 0.14, 1.0), 0.86),
        "grass":   _mat("V2_Grass", (0.24, 0.48, 0.22, 1.0), 0.92),
        "court":   _mat("V2_Court", (0.18, 0.52, 0.34, 1.0), 0.88),
        "dirt":    _mat("V2_Dirt", (0.42, 0.38, 0.32, 1.0), 0.96),
        "block":   _mat("V2_Block", (0.54, 0.53, 0.50, 1.0), 0.93),
        "brick":   _mat("V2_Brick", (0.62, 0.30, 0.20, 1.0), 0.92),
        "tin":     _mat("V2_Tin", (0.58, 0.60, 0.62, 1.0), 0.52, 0.65),
        "dark":    _mat("V2_Dark", (0.14, 0.16, 0.19, 1.0), 0.78),
        "glass":   _mat("V2_Glass", (0.18, 0.28, 0.38, 1.0), 0.14, 0.2),
        "shutter": _mat("V2_Shut", (0.62, 0.64, 0.66, 1.0), 0.48, 0.55),
        "wood":    _mat("V2_Wood", (0.48, 0.32, 0.18, 1.0), 0.82),
        "tinaco":  _mat("V2_Tinaco", (0.10, 0.10, 0.12, 1.0), 0.62),
        "pole":    _mat("V2_Pole", (0.58, 0.57, 0.54, 1.0), 0.90),
        "cable":   _mat("V2_Cable", (0.05, 0.05, 0.06, 1.0), 0.65),
        "hill":    _mat("V2_Hill", (0.44, 0.50, 0.42, 1.0), 0.96),
        "skyline": _mat("V2_Sky", (0.52, 0.54, 0.58, 1.0), 0.92),
        "led_w":   _mat("MX_LedW", (1.0, 0.94, 0.78, 1.0), 0.2, emission=3.4),
        "fire_o":  _mat("V2_FireO", (1.0, 0.38, 0.05, 1.0), 0.3, emission=4.5),
        "fire_y":  _mat("V2_FireY", (1.0, 0.84, 0.14, 1.0), 0.3, emission=6.0),
        "rust":    _mat("V2_Rust", (0.42, 0.22, 0.12, 1.0), 0.82),
        "shoe":    _mat("V2_Shoe", (0.90, 0.90, 0.88, 1.0), 0.70),
        "walls": [
            _mat("V2_W_Terr",  (0.84, 0.48, 0.36, 1.0), 0.88),
            _mat("V2_W_Ochre", (0.90, 0.74, 0.38, 1.0), 0.88),
            _mat("V2_W_Rosa",  (0.86, 0.32, 0.54, 1.0), 0.88),
            _mat("V2_W_Cielo", (0.46, 0.70, 0.82, 1.0), 0.88),
            _mat("V2_W_Mint",  (0.46, 0.74, 0.62, 1.0), 0.88),
            _mat("V2_W_Cream", (0.90, 0.86, 0.76, 1.0), 0.88),
            _mat("V2_W_Azul",  (0.28, 0.48, 0.74, 1.0), 0.88),
        ],
        "rot_esquina": _img_mat("V2_GrafEsq", ROT_DIR / "graffiti_esquina.png"),
        "rot_tags":    _img_mat("V2_GrafTag", ROT_DIR / "graffiti_tags.png"),
        "rot_mural":   _img_mat("V2_GrafMur", ROT_DIR / "graffiti_mural.png"),
    }


def add_house(name, x, y, w, d, tier, facing_dir, mats, rng, shop_mat=None):
    """
    tier: 'pobre' | 'medio' | 'pudiente'
    facing_dir: (dx, dy) hacia la calle (ej. (0, -1) mira al sur)
    """
    fx, fy = facing_dir
    if tier == "pudiente":
        # Casa pudiente moderna revuelta entre casas humildes!
        h = 9.2
        _box(f"{name}_b", (w, d, h), (x, y, h * 0.5), _mat("V2_LuxW", (0.92, 0.90, 0.86, 1.0), 0.65), bevel_w=0.05)
        _box(f"{name}_ac", (w * 0.42, d + 0.14, h * 0.68), (x - w * 0.24, y, h * 0.62), mats["wood"], bevel_w=0.03)
        _box(f"{name}_band", (w + 0.25, d + 0.25, 0.26), (x, y, 3.2), mats["dark"])
        _box(f"{name}_band2", (w + 0.25, d + 0.25, 0.26), (x, y, 6.3), mats["dark"])
        # Ventanal moderno y farol LED
        _box(f"{name}_gl", (w * 0.55, 0.14, 2.2), (x + w * 0.14, y + fy * (d * 0.5 + 0.04), 4.7), mats["glass"])
        _box(f"{name}_gar", (w * 0.62, 0.16, 2.45), (x, y + fy * (d * 0.5 + 0.04), 1.25), mats["dark"])
        _box(f"{name}_led", (w * 0.85, 0.12, 0.08), (x, y + fy * (d * 0.5 + 0.16), 2.75), mats["led_w"])
    elif tier == "pobre":
        # Autoconstrucción humilde: block gris / tabique, techo de lámina, varillas expuestas
        h = rng.choice([3.2, 5.4])
        m1 = mats["block"] if rng.random() < 0.6 else mats["brick"]
        _box(f"{name}_b", (w, d, h), (x, y, h * 0.5), m1)
        if h > 4.0:
            _box(f"{name}_p2", (w * 0.96, d * 0.96, 2.3), (x, y, 4.35), mats["brick"])
        _box(f"{name}_rf", (w + 0.35, d + 0.35, 0.14), (x, y, h + 0.07), mats["tin"], rot=(0.06, 0, 0))
        _box(f"{name}_dr", (1.1, 0.14, 2.15), (x, y + fy * (d * 0.5 + 0.04), 1.08), mats["wood"])
        # Varillas expuestas
        for rx in (-w * 0.36, w * 0.36):
            _cyl(f"{name}_vr_{rx:.1f}", 0.03, 0.03, 0.75, (x + rx, y + fy * (d * 0.35), h + 0.42), mats["rust"], segs=6)
    else:
        # Rango medio clásico CDMX
        pisos = rng.choice([2, 2, 3])
        h = pisos * 2.95
        wm = rng.choice(mats["walls"])
        _box(f"{name}_b", (w, d, h), (x, y, h * 0.5), wm, bevel_w=0.03)
        _box(f"{name}_cr", (w + 0.20, d + 0.20, 0.20), (x, y, h + 0.10), mats["side"])
        # Ventanas
        for pz in range(1, pisos):
            for wx in (-w * 0.26, w * 0.26):
                _box(f"{name}_w{pz}_{wx:.1f}", (1.35, 0.14, 1.25), (x + wx, y + fy * (d * 0.5 + 0.04), pz * 2.95 + 1.4), mats["glass"])
        # Planta baja: negocio con cortina metálica o puerta normal
        if shop_mat is not None or rng.random() < 0.32:
            _box(f"{name}_sh", (w * 0.62, 0.14, 2.45), (x, y + fy * (d * 0.5 + 0.04), 1.22), mats["shutter"])
            if shop_mat is not None:
                rot_p = (math.pi * 0.5, 0, 0) if fy < 0 else (math.pi * 0.5, 0, math.pi)
                _plane_tex(f"{name}_sgn", w * 0.72, 0.95, (x, y + fy * (d * 0.5 + 0.18), 3.10), rot_p, shop_mat)
        else:
            _box(f"{name}_dr", (1.25, 0.14, 2.25), (x - w * 0.2, y + fy * (d * 0.5 + 0.04), 1.12), mats["dark"])
        # Tinaco / antena en azotea
        _cyl(f"{name}_tin", 0.52, 0.52, 1.15, (x + rng.uniform(-w * 0.2, w * 0.2), y, h + 0.65), mats["tinaco"], segs=10)
        if rng.random() < 0.35:
            mxe.make_antena_dish(f"{name}_dsh", (x - w * 0.25, y + d * 0.2, h + 0.18), rot_z=rng.uniform(-0.8, 0.8))
        elif rng.random() < 0.28:
            mxe.make_tanque_estacionario(f"{name}_gas", (x + w * 0.2, y - d * 0.15, h + 0.18))


def build_colonia_v2():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    eng = bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items
    scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in eng else "BLENDER_EEVEE"
    try:
        scene.view_settings.view_transform = "AgX"
    except Exception:
        pass

    mats = build_mats()
    rng = random.Random(2026)

    # Suelo base gigante (190 x 150 m)
    _box("suelo_base", (190.0, 150.0, 0.40), (0.0, 0.0, -0.22), mats["dirt"])

    # ---- 1. RED VIAL: 2 CARRILES REALISTAS + BANQUETAS ANGOSTAS ----
    # Calles E-W: Av. Insurgentes (y=0, 7.8m), Zapata (y=+30, 6.8m), 16 Sept (y=-30, 6.8m)
    for nm, ry, rw in (("av_insurgentes", 0.0, 7.8), ("calle_zapata", 30.0, 6.8), ("calle_16sept", -30.0, 6.8)):
        _box(f"road_{nm}", (156.0, rw, 0.16), (0.0, ry, -0.08), mats["asph"])
        for dx in range(-68, 72, 5):
            _box(f"ln_{nm}_{dx}", (2.4, 0.14, 0.02), (dx, ry, 0.01), mats["line_w"])
        # Banquetas angostas (1.65 m) con guarnición amarilla
        for side in (-1, 1):
            by = ry + side * (rw * 0.5 + 0.825)
            _box(f"bq_{nm}_{side}", (156.0, 1.65, 0.16), (0.0, by, 0.08), mats["side"])
            _box(f"gr_{nm}_{side}", (156.0, 0.16, 0.17), (0.0, ry + side * (rw * 0.5 + 0.08), 0.085), mats["curb_y"])

    # Calles N-S: Madero (x=-46), Juárez (x=0), Hidalgo (x=+46)
    for nm, rx, rw in (("calle_madero", -46.0, 6.8), ("calle_juarez", 0.0, 6.8), ("calle_hidalgo", 46.0, 6.8)):
        _box(f"road_{nm}", (rw, 96.0, 0.16), (rx, 0.0, -0.075), mats["asph"])
        for dy in range(-42, 46, 5):
            if abs(dy) < 5 or abs(dy - 30) < 5 or abs(dy + 30) < 5:
                continue
            _box(f"ln_{nm}_{dy}", (0.14, 2.4, 0.02), (rx, dy, 0.012), mats["line_w"])

    # Topes amarillos, coladeras y parches de asfalto reales
    for tx, ty, rz in ((-16.0, 0.0, math.pi * 0.5), (18.0, 0.0, math.pi * 0.5), (-22.0, -30.0, math.pi * 0.5)):
        mxe.make_tope_amarillo(f"Tope_{tx:.0f}_{ty:.0f}", (tx, ty, 0.0), length=7.2, rot_z=rz)
    for cx, cy in ((-12.0, 3.3), (12.0, -3.3), (-34.0, 3.3), (32.0, -3.3)):
        mxe.make_coladera_cdmx(f"Col_{cx:.0f}", (cx, cy, 0.0))
    for px, py in ((-28.0, 1.4), (-6.0, -1.6), (26.0, 1.2), (10.0, 29.0)):
        mxe.make_parche_asfalto(f"Par_{px:.0f}", (px, py, 0.0))

    # ---- 2. CASAS REVUELTAS (4 PUDIENTES, MAYORÍA MEDIAS, ALGUNAS MUY POBRES) ----
    # Exactamente 4 lotes pudientes mezclados al azar en distintas cuadras
    pudientes_slots = {(-36, 10), (14, 10), (-14, -10), (34, -10)}
    pobres_slots = {(-10, 10), (-36, -10), (24, 10), (-36, 20), (34, 20), (14, -20), (-26, -20)}

    # Cargar rótulos disponibles
    shop_files = [
        "la_guadalupana.png", "farmacia.png", "tortilleria.png", "tacos_don_beto.png",
        "estetica_karen.png", "ciber_papeleria.png", "vulcanizadora.png", "ferreteria.png",
        "panaderia.png", "polleria.png", "lavanderia.png", "purificadora.png",
    ]
    shop_mats = [_img_mat(f"V2_Sh_{sf}", ROT_DIR / sf) for sf in shop_files]
    shop_idx = 0

    # Bloques alrededor de Av. Insurgentes (fachadas norte y sur)
    xs_blocks = [-36, -26, -14, -10, 10, 14, 24, 34]
    for y_row, fy in ((10, -1), (-10, 1), (20, 1), (-20, -1)):
        for bx in xs_blocks:
            # Dejar abierto el CALLEJÓN DEL AGUACATE en x = -23, norte (y > 5.5)
            if y_row in (10, 20) and bx in (-26,):
                continue
            # Dejar libre Plaza/Kiosco en bloque (10..34, -10..-20) -> esquina sureste
            if y_row in (-10, -20) and bx in (24,):
                continue
            # Dejar libre Cancha rápida en (10..24, 20)
            if y_row == 20 and bx in (14, 24):
                continue
            tier = "pudiente" if (bx, y_row) in pudientes_slots else ("pobre" if (bx, y_row) in pobres_slots else "medio")
            smat = None
            if y_row in (10, -10) and tier == "medio" and shop_idx < len(shop_mats):
                smat = shop_mats[shop_idx]
                shop_idx += 1
            add_house(f"H_{bx}_{y_row}", float(bx), float(y_row), 8.2, 7.6, tier, (0, fy), mats, rng, shop_mat=smat)

    # ---- 3. CALLEJÓN DEL AGUACATE REAL (ESTRECHO, ENCERRADO ENTRE BARDAS ALTAS!) ----
    # Ubicado en x = -23.0, y de +5.65 hasta +26.6 (ancho interno 3.8 m, lejos de la avenida!)
    ax = -23.0
    _box("callejon_piso", (4.0, 21.0, 0.16), (ax, 16.2, 0.02), mats["asph_d"])
    _box("callejon_muro_L", (0.55, 20.5, 4.6), (ax - 2.15, 16.2, 2.3), mats["block"])
    _box("callejon_muro_R", (0.55, 20.5, 4.6), (ax + 2.15, 16.2, 2.3), mats["brick"])
    # Bardas con vidrios rotos al fondo del callejón
    mxe.make_barda_vidrios("CallejonVidrios", (ax, 25.8, 0.0), length=4.2)
    # Graffitis del usuario DENTRO del callejón
    if mats["rot_esquina"]:
        _plane_tex("GrafCal_1", 5.2, 2.6, (ax - 1.80, 15.8, 1.8), (math.pi * 0.5, 0, math.pi * 0.5), mats["rot_esquina"])
    if mats["rot_tags"]:
        _plane_tex("GrafCal_2", 5.0, 2.4, (ax + 1.80, 17.5, 1.7), (math.pi * 0.5, 0, -math.pi * 0.5), mats["rot_tags"])
    # Fogata en tambo metálico + sillón viejo + cartones DENTRO del callejón (y = 16.5)
    _cyl("tambo_fogata", 0.34, 0.34, 0.88, (ax, 16.5, 0.44), mats["rust"], segs=14)
    _cyl("fog_f1", 0.24, 0.02, 0.56, (ax, 16.5, 1.08), mats["fire_o"], segs=7)
    _cyl("fog_f2", 0.15, 0.02, 0.40, (ax + 0.06, 16.45, 1.02), mats["fire_y"], segs=7)
    _box("sillon_callejon", (1.65, 0.72, 0.65), (ax - 0.9, 17.8, 0.34), mats["dirt"], rot=(0, 0, -0.35), bevel_w=0.06)
    _box("carton_callejon", (1.15, 0.85, 0.03), (ax + 0.95, 16.8, 0.11), _mat("V2_Cart", (0.64, 0.50, 0.32, 1.0), 0.92))
    # "EL PUNTO" al fondo del callejón: tenis colgados del cable
    _box("cable_punto", (4.3, 0.035, 0.035), (ax, 21.8, 4.35), mats["cable"])
    _box("aguj_1", (0.025, 0.025, 0.36), (ax - 0.12, 21.8, 4.18), mats["cable"])
    _box("aguj_2", (0.025, 0.025, 0.44), (ax + 0.12, 21.8, 4.14), mats["cable"])
    _box("tenis_1", (0.20, 0.32, 0.15), (ax - 0.12, 21.8, 3.98), mats["shoe"], rot=(0.2, 0.3, 0))
    _box("tenis_2", (0.20, 0.32, 0.15), (ax + 0.12, 21.8, 3.88), mats["shoe"], rot=(-0.2, -0.25, 0))
    amb.make_papel_picado("PapelCallejon", loc=(ax, 10.5, 4.1), span=4.2, seed=31)
    # Luz cálida de la fogata dentro del callejón
    bpy.ops.object.light_add(type="POINT", location=(ax, 16.5, 1.55))
    fl = bpy.context.object
    fl.data.color = (1.0, 0.48, 0.14)
    fl.data.energy = 240.0

    # ---- 4. PLAZA CON KIOSCO + CANCHA RÁPIDA ----
    _box("plaza_piso", (16.0, 16.0, 0.16), (24.0, -15.0, 0.06), mats["side"])
    _cyl("kiosco_base", 2.8, 2.8, 0.55, (24.0, -15.0, 0.34), mats["curb_y"], segs=8)
    _cyl("kiosco_techo", 3.2, 0.20, 1.8, (24.0, -15.0, 3.8), _mat("V2_KioG", (0.14, 0.46, 0.28, 1.0), 0.65), segs=8)
    amb.make_banca_parque("BancaPl1", (20.2, -12.5, 0.14), rot_z=0.5)
    amb.make_banca_parque("BancaPl2", (27.8, -12.5, 0.14), rot_z=-0.5)

    _box("cancha_piso", (18.0, 11.0, 0.16), (19.0, 20.5, 0.06), mats["court"])
    _box("cancha_ln", (0.14, 10.6, 0.02), (19.0, 20.5, 0.15), mats["line_w"])

    # ---- 5. TRÁFICO REALISTA (20 MODELOS ALEATORIOS + CARROS SUBIDOS A BANQUETA!) ----
    # Carros estacionados SUBIDOS A LA BANQUETA (inclinados, estorbando!)
    parked_curb = [
        ("chevy_pop", (-17.5, 3.65, 0.075), 0.095, math.pi * 0.5, 11),
        ("bocho",     (7.5, -3.65, 0.075), -0.095, -math.pi * 0.5, 22),
        ("pointer",   (29.0, 3.65, 0.075),  0.095, math.pi * 0.5, 33),
        ("tsuru",     (-31.0, -3.65, 0.075), -0.095, -math.pi * 0.5, 44),
    ]
    for tp, lc, tilt, rz, sd in parked_curb:
        ob = traf.make_vehiculo(tp, f"Curb_{tp}", loc=lc, rot_z=rz, seed=sd)
        ob.rotation_euler = (tilt, 0.0, rz)

    # Tráfico circulando por los 2 carriles de Av. Insurgentes
    moving = [
        ("versa",          (-10.0, -1.9, 0.0), math.pi * 0.5, 51),
        ("urvan",          (14.0, 1.9, 0.0),  -math.pi * 0.5, 52),
        ("pickup_np300",   (-28.0, 1.9, 0.0), -math.pi * 0.5, 53),
        ("spark",          (28.0, -1.9, 0.0),  math.pi * 0.5, 54),
        ("moto_italika",   (-4.5, 0.3, 0.0),  -math.pi * 0.5, 55),
        ("moto_cargo",     (19.5, -0.4, 0.0),  math.pi * 0.5, 56),
        ("camion_caja",    (-38.0, -1.9, 0.0), math.pi * 0.5, 57),
    ]
    for tp, lc, rz, sd in moving:
        traf.make_vehiculo(tp, f"Traf_{tp}", loc=lc, rot_z=rz, seed=sd)

    # ---- 6. PROPS DE MEXICANIDAD + PÁJAROS EN CABLES + CABLEBÚS ----
    mxe.make_puesto_tacos("PuestoTacosAv", (-7.0, 4.75, 0.16), rot_z=math.pi)
    mxe.make_triciclo_tamales("TamalesAv", (11.5, 4.65, 0.16), rot_z=-math.pi * 0.5)
    mxe.make_puesto_elotes("ElotesPlaza", (19.5, -10.5, 0.14), rot_z=0.3)
    mxe.make_bici_tacos_canasta("TacosCanasta", (5.5, -4.65, 0.16), rot_z=math.pi * 0.5)
    mxe.make_altar_callejero("AltarEsq", (-19.2, 4.95, 0.16), rot_z=0.0)
    mxe.make_caseta_telefonica("CasetaAv", (-3.5, -4.75, 0.16), rot_z=0.0)
    mxe.make_medidor_cfe("MedidorAv", (-13.5, 5.2, 0.16), rot_z=0.0)
    mxe.make_apartador_cubeta("CubetaAv1", (-11.0, 3.2, 0.0))
    mxe.make_apartador_garrafon("GarrafonAv1", (16.5, -3.2, 0.0))
    mxe.make_rejas_refresco("RejasAv", (-10.2, 5.1, 0.16))
    mxe.make_silla_plastico_blanca("SillaAv", (-8.8, 5.0, 0.16), rot_z=0.4)
    mxe.make_tambo_azul_basura("TamboAv", (-18.2, 4.7, 0.16))
    amb.make_puesto_periodicos("PuestoPer", (6.5, 4.75, 0.16), rot_z=0.0)
    amb.make_diablito("DiablitoAv", (-12.4, 4.9, 0.16))
    amb.make_maceta_llanta("MacetaAv1", (-27.8, 4.7, 0.16), seed=5)
    amb.make_papel_picado("PapelAv1", loc=(-12.0, 0.0, 5.6), span=11.0, rot_z=math.pi * 0.5, seed=14)
    amb.make_papel_picado("PapelAv2", loc=(18.0, 0.0, 5.6), span=11.0, rot_z=math.pi * 0.5, seed=28)

    # Postes, cables sobre Av. Insurgentes + PÁJAROS posados!
    for px in (-38.0, -18.0, 2.0, 22.0, 42.0):
        _box(f"poste_{px:.0f}", (0.24, 0.24, 6.4), (px, 4.05, 3.2), mats["pole"])
    _box("cable_av_n", (86.0, 0.04, 0.04), (2.0, 4.05, 5.65), mats["cable"])
    amb.poblar_pajaros_cables(y=4.05, z=5.65, x_min=-34.0, x_max=34.0, count=18, seed=77)

    # ---- 7. HORIZONTE 360°: CERROS + SKYLINE + CABLEBÚS ----
    hills = [
        ("hill_1", (-60.0, 92.0, -4.0), (54, 30, 26)),
        ("hill_2", (8.0, 96.0, -4.0), (62, 34, 30)),
        ("hill_3", (74.0, 88.0, -4.0), (52, 28, 24)),
        ("hill_4", (-98.0, 8.0, -4.0), (36, 62, 24)),
        ("hill_5", (98.0, -8.0, -4.0), (36, 62, 24)),
        ("hill_6", (0.0, -96.0, -4.0), (74, 32, 24)),
    ]
    for hn, hl, hs in hills:
        _ico(hn, 1.0, hl, mats["hill"], subdiv=2, scale=hs)

    # Cablebús cruzando el fondo sobre los cerros
    _box("cable_cb", (130.0, 0.05, 0.05), (0.0, 56.0, 18.0), mats["cable"])
    mxe.make_cablebus_cabina("CB_1", (-18.0, 56.0, 15.45), rot_z=math.pi * 0.5)
    mxe.make_cablebus_cabina("CB_2", (14.0, 56.0, 15.45), rot_z=math.pi * 0.5)

    # Iluminación de atardecer cálido mexicano
    world = bpy.data.worlds.new("W_V2")
    scene.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.56, 0.72, 0.90, 1.0)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.80
    bpy.ops.object.light_add(type="SUN", location=(18, -22, 26))
    sun = bpy.context.object
    sun.data.energy = 3.0
    sun.data.color = (1.0, 0.89, 0.72)
    sun.rotation_euler = (0.94, 0.14, -0.48)

    # Guardar mapa JSON v2 de la colonia expandida
    mapa_v2 = {
        "nombre": "Colonia San Judas del Sur v2",
        "dimensiones_m": [190, 150],
        "calles_ew": {"av_insurgentes": 0.0, "calle_zapata": 30.0, "calle_16sept": -30.0},
        "calles_ns": {"calle_madero": -46.0, "calle_juarez": 0.0, "calle_hidalgo": 46.0},
        "callejon_del_aguacate": {"x": -23.0, "y_inicio": 5.65, "y_fin": 25.8, "ancho_m": 3.8, "fogata": [-23.0, 16.5], "el_punto_tenis": [-23.0, 21.8]},
        "casas_pudientes_revueltas": [[-36, 10], [14, 10], [-14, -10], [34, -10]],
        "casas_pobres": [[-10, 10], [-36, -10], [24, 10], [-36, 20], [34, 20], [14, -20], [-26, -20]],
        "plaza_kiosco": [24.0, -15.0],
        "cancha_rapida": [19.0, 20.5],
    }
    (HERE / "mapa_colonia_cdmx_v2.json").write_text(json.dumps(mapa_v2, indent=2, ensure_ascii=False), encoding="utf-8")
    return scene


if __name__ == "__main__":
    scene = build_colonia_v2()
    scene.eevee.taa_render_samples = 20

    shots = [
        ("preview_v2_aerea.png",   (1920, 1080), (-64.0, -56.0, 44.0), (0.0, 6.0, 1.0), 26),
        ("preview_v2_avenida.png", (1080, 1920), (-26.0, -2.0, 2.2),   (6.0, 1.0, 1.8), 24),
        ("preview_v2_callejon.png",(1080, 1920), (-23.0, 6.2, 1.85),   (-23.0, 17.5, 1.6), 24),
    ]
    bpy.ops.object.camera_add(location=(0, 0, 5))
    cam = bpy.context.object
    scene.camera = cam
    cam.data.clip_start = 0.25
    cam.data.clip_end = 420.0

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

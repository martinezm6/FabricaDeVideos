"""
Catálogo de 24 assets detallados de mexicanidad auténtica para la CDMX:
  Grupo A (Banqueta y esquina):
    1. apartador_cubeta      - Cubeta con cemento, varilla y listón rojo ("no estacione")
    2. apartador_garrafon    - Garrafón viejo con palo/bandera
    3. altar_callejero       - Altar de esquina (Virgen/San Juditas) con toldo, flores y veladoras
    4. medidor_cfe           - Murete de block con caja de medidor CFE y tubo mufa
    5. caseta_telefonica     - Caseta telefónica vieja con capucha azul/gris y aparato
    6. rejas_refresco        - Pila de rejas de plástico con envases retornables
    7. silla_plastico_blanca - Silla de plástico blanca clásica de refresquera
  Grupo B (Infraestructura vial CDMX):
    8. tope_amarillo         - Tope / reductor amarillo con franjas negras
    9. parche_asfalto        - Parche irregular de asfalto nuevo
   10. coladera_cdmx         - Registro / coladera metálica hundida
   11. rampa_cochera         - Rampa de cemento sobre guarnición
   12. tambo_azul_basura     - Tambo azul cortado como bote de basura público
  Grupo C (Azoteas y bardas):
   13. barda_vidrios         - Barda de block con vidrios rotos incrustados arriba
   14. antena_dish           - Plato parabólico Sky/Dish con brazo LNB
   15. antena_tv             - Antena aérea de TV tipo "espina de pescado"
   16. tanque_estacionario   - Tanque estacionario de gas blanco con válvula roja
   17. maceta_bote           - Maceta en bote de pintura 19L con geranio floreado
   18. escalera_caracol      - Escalera de caracol metálica exterior de azotea
  Grupo D (Comercio ambulante y cultura urbana):
   19. triciclo_tamales      - Triciclo con 2 vaporeras de aluminio humeantes
   20. bici_tacos_canasta    - Bicicleta con canasta grande forrada en hule azul
   21. puesto_tacos          - Puesto con lona a rayas, plancha, trompo al pastor, foco y bancos
   22. puesto_elotes         - Carrito de elotes/esquites con sombrilla de colores y ollas
   23. cartulina_fosfo       - Cartulina fluorescente de negocio (textura generada)
   24. cablebus_cabina       - Cabina del Cablebús CDMX azul cielo/blanco

Renderiza:
  - personajes/catalogo_mexicanidad_1.png (Grupo A + B + C)
  - personajes/catalogo_mexicanidad_2.png (Grupo D: puestos, vehículos de comida, cartulinas y Cablebús)
"""

import math
import random
from pathlib import Path
import bpy
import bmesh
import mathutils

OUT_DIR = Path(__file__).parent
ROT_DIR = OUT_DIR / "rotulos"


def _mat(name, color, roughness=0.72, metallic=0.0, emission=0.0):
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


def _box(name, size, loc, mat, rot=(0, 0, 0), bevel_w=0.015, parent=None):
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


def _cyl(name, r1, r2, depth, loc, mat, rot=(0, 0, 0), segs=12, parent=None):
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


def _ico(name, r, loc, mat, subdiv=1, parent=None, scale=(1, 1, 1)):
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
    if parent:
        ob.parent = parent
    return ob


def _root(name, loc=(0, 0, 0), rot_z=0.0):
    r = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(r)
    r.location = loc
    r.rotation_euler = (0.0, 0.0, rot_z)
    return r


# ================= GRUPO A: BANQUETA Y ESQUINA =================
def _hollow_bucket(name, r_bot, r_top, height, wall_t, mat, segs=14, parent=None):
    """Cubeta hueca real con pared exterior, labio superior, pared interior y fondo interior (cero z-fighting)."""
    bm = bmesh.new()
    z_bot = 0.0
    z_top = height
    z_in_bot = 0.03
    r_in_bot = max(0.04, r_bot - wall_t)
    r_in_top = max(0.05, r_top - wall_t)

    ring_ob, ring_ot, ring_it, ring_ib = [], [], [], []
    for i in range(segs):
        a = (2.0 * math.pi * i) / segs
        ca, sa = math.cos(a), math.sin(a)
        ring_ob.append(bm.verts.new((ca * r_bot, sa * r_bot, z_bot)))
        ring_ot.append(bm.verts.new((ca * r_top, sa * r_top, z_top)))
        ring_it.append(bm.verts.new((ca * r_in_top, sa * r_in_top, z_top)))
        ring_ib.append(bm.verts.new((ca * r_in_bot, sa * r_in_bot, z_in_bot)))

    for i in range(segs):
        j = (i + 1) % segs
        bm.faces.new([ring_ob[i], ring_ob[j], ring_ot[j], ring_ot[i]])  # pared exterior
        bm.faces.new([ring_ot[i], ring_ot[j], ring_it[j], ring_it[i]])  # labio superior
        bm.faces.new([ring_it[i], ring_it[j], ring_ib[j], ring_ib[i]])  # pared interior
    bm.faces.new(list(reversed(ring_ob)))  # base inferior
    bm.faces.new(ring_ib)                  # fondo interior
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(mat)
    if parent:
        ob.parent = parent
    return ob


def make_apartador_cubeta(name="ApartadorCubeta", loc=(0, 0, 0)):
    r = _root(name, loc)
    m_b = _mat("MXE_Bucket", (0.86, 0.18, 0.16, 1.0), 0.55)
    m_c = _mat("MXE_Cem", (0.58, 0.57, 0.54, 1.0), 0.92)
    m_w = _mat("MXE_Stick", (0.64, 0.46, 0.24, 1.0), 0.85)
    # Cubeta hueca (z=0.00..0.34, r_in=0.136..0.180) + cemento claramente debajo del borde (z=0.05..0.295)
    _hollow_bucket(f"{name}_b", 0.15, 0.195, 0.34, 0.015, m_b, segs=14, parent=r)
    _cyl(f"{name}_cem", 0.132, 0.164, 0.24, (0, 0, 0.175), m_c, segs=12, parent=r)
    _cyl(f"{name}_st", 0.024, 0.022, 0.95, (0, 0, 0.68), m_w, rot=(0.05, 0.03, 0), segs=8, parent=r)
    _box(f"{name}_flag", (0.28, 0.015, 0.16), (0.14, 0, 1.06), m_b, rot=(0, 0.1, 0), bevel_w=0.0, parent=r)
    return r


def make_apartador_garrafon(name="ApartadorGarrafon", loc=(0, 0, 0)):
    r = _root(name, loc)
    m_g = _mat("MXE_Garrafon", (0.18, 0.58, 0.88, 1.0), 0.28)
    m_c = _mat("MXE_CapB", (0.12, 0.26, 0.68, 1.0), 0.45)
    _cyl(f"{name}_body", 0.16, 0.16, 0.42, (0, 0, 0.21), m_g, segs=12, parent=r)
    _cyl(f"{name}_top", 0.16, 0.07, 0.12, (0, 0, 0.48), m_g, segs=12, parent=r)
    _cyl(f"{name}_neck", 0.06, 0.06, 0.08, (0, 0, 0.57), m_c, segs=10, parent=r)
    return r


def make_altar_callejero(name="AltarCallejero", loc=(0, 0, 0), rot_z=0.0):
    r = _root(name, loc, rot_z)
    m_st = _mat("MXE_AltarW", (0.90, 0.86, 0.78, 1.0), 0.85)
    m_rf = _mat("MXE_AltarR", (0.72, 0.24, 0.18, 1.0), 0.68)
    m_gd = _mat("MXE_Gold", (0.94, 0.76, 0.18, 1.0), 0.28, 0.85)
    m_vn = _mat("MXE_Manto", (0.12, 0.56, 0.30, 1.0), 0.68)
    m_sk = _mat("MXE_Skin", (0.76, 0.56, 0.38, 1.0), 0.78)
    m_fl = _mat("MXE_Cemp", (0.98, 0.52, 0.06, 1.0), 0.75)
    m_vl = _mat("MXE_Vela", (0.98, 0.94, 0.82, 1.0), 0.60)
    m_fm = _mat("MXE_Flame", (1.0, 0.82, 0.22, 1.0), 0.2, emission=4.0)
    # Pedestal + nicho
    _box(f"{name}_ped", (0.92, 0.56, 0.88), (0, 0, 0.44), m_st, parent=r)
    _box(f"{name}_back", (0.86, 0.14, 1.05), (0, 0.20, 1.40), m_st, parent=r)
    _box(f"{name}_sL", (0.10, 0.48, 0.98), (-0.38, 0.02, 1.38), m_st, parent=r)
    _box(f"{name}_sR", (0.10, 0.48, 0.98), (0.38, 0.02, 1.38), m_st, parent=r)
    _box(f"{name}_roofL", (0.58, 0.66, 0.08), (-0.24, 0.02, 1.98), m_rf, rot=(0, -0.45, 0), parent=r)
    _box(f"{name}_roofR", (0.58, 0.66, 0.08), (0.24, 0.02, 1.98), m_rf, rot=(0, 0.45, 0), parent=r)
    _box(f"{name}_crossV", (0.04, 0.04, 0.28), (0, 0.02, 2.22), m_gd, bevel_w=0.004, parent=r)
    _box(f"{name}_crossH", (0.18, 0.04, 0.04), (0, 0.02, 2.26), m_gd, bevel_w=0.004, parent=r)
    # Figura + aureola + flores + veladoras
    _cyl(f"{name}_fig", 0.15, 0.08, 0.58, (0, 0.04, 1.18), m_vn, segs=10, parent=r)
    _ico(f"{name}_head", 0.08, (0, 0.04, 1.52), m_sk, subdiv=1, parent=r)
    _cyl(f"{name}_halo", 0.16, 0.16, 0.02, (0, 0.09, 1.54), m_gd, rot=(math.pi * 0.5, 0, 0), segs=12, parent=r)
    for fx in (-0.28, -0.18, 0.18, 0.28):
        _ico(f"{name}_fl_{fx:.2f}", 0.075, (fx, -0.14, 0.94), m_fl, subdiv=1, parent=r)
    for vx in (-0.11, 0.11):
        _cyl(f"{name}_vl_{vx:.2f}", 0.045, 0.045, 0.16, (vx, -0.16, 0.96), m_vl, segs=8, parent=r)
        _ico(f"{name}_fm_{vx:.2f}", 0.028, (vx, -0.16, 1.07), m_fm, subdiv=1, parent=r)
    return r


def make_medidor_cfe(name="MedidorCFE", loc=(0, 0, 0), rot_z=0.0):
    r = _root(name, loc, rot_z)
    m_blk = _mat("MXE_Block", (0.56, 0.55, 0.52, 1.0), 0.92)
    m_met = _mat("MXE_Metal", (0.64, 0.66, 0.68, 1.0), 0.42, 0.72)
    m_gl = _mat("MXE_MeterGl", (0.28, 0.36, 0.40, 1.0), 0.15)
    _box(f"{name}_wall", (0.68, 0.26, 1.72), (0, 0, 0.86), m_blk, parent=r)
    _box(f"{name}_box", (0.34, 0.18, 0.34), (0, -0.18, 1.28), m_met, parent=r)
    _cyl(f"{name}_dial", 0.12, 0.12, 0.10, (0, -0.28, 1.28), m_gl, rot=(math.pi * 0.5, 0, 0), segs=12, parent=r)
    _cyl(f"{name}_mufa", 0.032, 0.032, 1.45, (0.06, -0.14, 2.02), m_met, segs=8, parent=r)
    _box(f"{name}_cap", (0.14, 0.12, 0.10), (0.06, -0.18, 2.74), m_met, parent=r)
    return r


def make_caseta_telefonica(name="CasetaTel", loc=(0, 0, 0), rot_z=0.0):
    r = _root(name, loc, rot_z)
    m_bl = _mat("MXE_TelBlue", (0.12, 0.38, 0.74, 1.0), 0.45)
    m_gr = _mat("MXE_TelGr", (0.58, 0.60, 0.62, 1.0), 0.50, 0.55)
    m_bk = _mat("MXE_TelBk", (0.08, 0.08, 0.10, 1.0), 0.60)
    _cyl(f"{name}_pole", 0.055, 0.055, 1.45, (0, 0, 0.72), m_gr, segs=10, parent=r)
    _box(f"{name}_hoodT", (0.64, 0.48, 0.10), (0, 0, 1.88), m_bl, parent=r)
    _box(f"{name}_hoodB", (0.64, 0.46, 0.56), (0, 0.10, 1.56), m_bl, parent=r)
    _box(f"{name}_sL", (0.05, 0.44, 0.58), (-0.30, 0.0, 1.56), m_bl, parent=r)
    _box(f"{name}_sR", (0.05, 0.44, 0.58), (0.30, 0.0, 1.56), m_bl, parent=r)
    _box(f"{name}_phone", (0.28, 0.16, 0.34), (0, -0.02, 1.50), m_gr, parent=r)
    _box(f"{name}_scr", (0.16, 0.03, 0.09), (0, -0.10, 1.58), m_bk, bevel_w=0.004, parent=r)
    return r


def make_rejas_refresco(name="RejasRefresco", loc=(0, 0, 0)):
    r = _root(name, loc)
    m_r = _mat("MXE_RejaR", (0.82, 0.14, 0.14, 1.0), 0.52)
    m_y = _mat("MXE_RejaY", (0.94, 0.76, 0.12, 1.0), 0.52)
    m_g = _mat("MXE_BotG", (0.18, 0.52, 0.24, 1.0), 0.22)
    _box(f"{name}_c1", (0.48, 0.34, 0.28), (0, 0, 0.14), m_r, parent=r)
    _box(f"{name}_c2", (0.48, 0.34, 0.28), (0, 0, 0.42), m_y, parent=r)
    _box(f"{name}_c3", (0.48, 0.34, 0.28), (0.52, 0.02, 0.14), m_r, parent=r)
    for bx in (-0.12, 0.0, 0.12):
        _cyl(f"{name}_bt_{bx:.2f}", 0.04, 0.025, 0.26, (bx, 0, 0.62), m_g, segs=8, parent=r)
    return r


def make_silla_plastico_blanca(name="SillaPlastico", loc=(0, 0, 0), rot_z=0.0):
    r = _root(name, loc, rot_z)
    m_w = _mat("MXE_ChairW", (0.93, 0.92, 0.89, 1.0), 0.42)
    _box(f"{name}_seat", (0.48, 0.46, 0.06), (0, 0, 0.45), m_w, parent=r)
    _box(f"{name}_back", (0.46, 0.06, 0.42), (0, 0.21, 0.70), m_w, rot=(-0.14, 0, 0), parent=r)
    for lx, ly in ((-0.20, -0.19), (0.20, -0.19), (-0.20, 0.19), (0.20, 0.19)):
        _box(f"{name}_lg_{lx:.2f}_{ly:.2f}", (0.05, 0.05, 0.45), (lx, ly, 0.225), m_w, bevel_w=0.008, parent=r)
    _box(f"{name}_aL", (0.05, 0.40, 0.04), (-0.24, 0.02, 0.63), m_w, bevel_w=0.008, parent=r)
    _box(f"{name}_aR", (0.05, 0.40, 0.04), (0.24, 0.02, 0.63), m_w, bevel_w=0.008, parent=r)
    return r


# ================= GRUPO B: INFRAESTRUCTURA VIAL CDMX =================
def make_tope_amarillo(name="TopeAmarillo", loc=(0, 0, 0), length=6.0, rot_z=0.0):
    r = _root(name, loc, rot_z)
    m_y = _mat("MXE_TopeY", (0.94, 0.74, 0.08, 1.0), 0.82)
    m_k = _mat("MXE_TopeK", (0.14, 0.14, 0.15, 1.0), 0.85)
    n = 8
    seg = length / n
    for i in range(n):
        _box(f"{name}_s{i}", (seg, 0.68, 0.11), ((i - n * 0.5 + 0.5) * seg, 0, 0.04), m_y if i % 2 == 0 else m_k, bevel_w=0.035, parent=r)
    return r


def make_parche_asfalto(name="ParcheAsfalto", loc=(0, 0, 0), size=(2.2, 1.5)):
    r = _root(name, loc)
    m_p = _mat("MXE_AsphNew", (0.14, 0.14, 0.16, 1.0), 0.92)
    _box(f"{name}_p", (size[0], size[1], 0.025), (0, 0, 0.012), m_p, bevel_w=0.01, parent=r)
    return r


def make_coladera_cdmx(name="ColaderaCDMX", loc=(0, 0, 0)):
    r = _root(name, loc)
    m_ir = _mat("MXE_CastIron", (0.20, 0.19, 0.18, 1.0), 0.72, 0.65)
    m_bk = _mat("MXE_HoleBk", (0.03, 0.03, 0.04, 1.0), 0.95)
    _box(f"{name}_rim", (0.76, 0.54, 0.04), (0, 0, 0.02), m_ir, bevel_w=0.008, parent=r)
    _box(f"{name}_hole", (0.64, 0.42, 0.044), (0, 0, 0.022), m_bk, bevel_w=0.0, parent=r)
    for i in range(-2, 3):
        _box(f"{name}_bar{i}", (0.04, 0.44, 0.048), (i * 0.11, 0, 0.024), m_ir, bevel_w=0.004, parent=r)
    return r


def make_rampa_cochera(name="RampaCochera", loc=(0, 0, 0), rot_z=0.0):
    r = _root(name, loc, rot_z)
    m_c = _mat("MXE_RampC", (0.58, 0.56, 0.53, 1.0), 0.90)
    _box(f"{name}_sl", (2.4, 0.65, 0.18), (0, 0, 0.04), m_c, rot=(0.24, 0, 0), bevel_w=0.01, parent=r)
    return r


def make_tambo_azul_basura(name="TamboAzul", loc=(0, 0, 0)):
    r = _root(name, loc)
    m_b = _mat("MXE_DrumB", (0.08, 0.34, 0.76, 1.0), 0.48)
    m_d = _mat("MXE_DrumD", (0.08, 0.08, 0.10, 1.0), 0.92)
    _cyl(f"{name}_b", 0.30, 0.32, 0.78, (0, 0, 0.39), m_b, segs=14, parent=r)
    _cyl(f"{name}_in", 0.27, 0.27, 0.80, (0, 0, 0.40), m_d, segs=12, parent=r)
    return r


# ================= GRUPO C: AZOTEAS Y BARDAS =================
def make_barda_vidrios(name="BardaVidrios", loc=(0, 0, 0), length=3.2):
    r = _root(name, loc)
    m_b = _mat("MXE_Barda", (0.54, 0.52, 0.49, 1.0), 0.92)
    m_g = _mat("MXE_ShardG", (0.36, 0.68, 0.38, 1.0), 0.16)
    m_a = _mat("MXE_ShardA", (0.64, 0.38, 0.14, 1.0), 0.16)
    _box(f"{name}_wall", (length, 0.24, 1.65), (0, 0, 0.825), m_b, bevel_w=0.015, parent=r)
    _box(f"{name}_cap", (length + 0.06, 0.28, 0.12), (0, 0, 1.68), m_b, bevel_w=0.015, parent=r)
    rng = random.Random(7)
    for i in range(14):
        sx = -length * 0.45 + i * (length * 0.90 / 13.0)
        _cyl(f"{name}_sh{i}", 0.045, 0.004, rng.uniform(0.11, 0.19), (sx, 0, 1.80),
             m_g if i % 2 == 0 else m_a, rot=(0, rng.uniform(-0.2, 0.2), 0), segs=5, parent=r)
    return r


def make_antena_dish(name="AntenaDish", loc=(0, 0, 0), rot_z=0.4):
    r = _root(name, loc, rot_z)
    m_w = _mat("MXE_DishW", (0.86, 0.88, 0.90, 1.0), 0.45)
    m_m = _mat("MXE_DishM", (0.30, 0.32, 0.35, 1.0), 0.55, 0.7)
    _cyl(f"{name}_base", 0.045, 0.045, 0.65, (0, 0, 0.32), m_m, segs=8, parent=r)
    _cyl(f"{name}_dish", 0.44, 0.10, 0.14, (0, -0.05, 0.78), m_w, rot=(1.05, 0, 0), segs=14, parent=r)
    _box(f"{name}_arm", (0.04, 0.42, 0.04), (0, -0.24, 0.64), m_m, rot=(0.25, 0, 0), bevel_w=0.005, parent=r)
    _box(f"{name}_lnb", (0.07, 0.09, 0.07), (0, -0.42, 0.70), m_m, bevel_w=0.008, parent=r)
    return r


def make_antena_tv(name="AntenaTV", loc=(0, 0, 0)):
    r = _root(name, loc)
    m_m = _mat("MXE_AntTV", (0.72, 0.74, 0.76, 1.0), 0.38, 0.82)
    _cyl(f"{name}_mast", 0.03, 0.03, 1.75, (0, 0, 0.88), m_m, segs=8, parent=r)
    _box(f"{name}_boom", (0.03, 1.25, 0.03), (0, 0, 1.68), m_m, bevel_w=0.0, parent=r)
    for i, y in enumerate((-0.48, -0.24, 0.0, 0.24, 0.48)):
        w = 0.42 + i * 0.14
        _box(f"{name}_el{i}", (w, 0.025, 0.025), (0, y, 1.68), m_m, bevel_w=0.0, parent=r)
    return r


def make_tanque_estacionario(name="TanqueGas", loc=(0, 0, 0), rot_z=0.0):
    r = _root(name, loc, rot_z)
    m_w = _mat("MXE_GasW", (0.90, 0.90, 0.88, 1.0), 0.48)
    m_r = _mat("MXE_GasR", (0.82, 0.14, 0.14, 1.0), 0.45)
    _cyl(f"{name}_body", 0.36, 0.36, 1.28, (0, 0, 0.56), m_w, rot=(0, math.pi * 0.5, 0), segs=14, parent=r)
    _ico(f"{name}_capL", 0.36, (-0.64, 0, 0.56), m_w, subdiv=1, parent=r, scale=(0.45, 1.0, 1.0))
    _ico(f"{name}_capR", 0.36, (0.64, 0, 0.56), m_w, subdiv=1, parent=r, scale=(0.45, 1.0, 1.0))
    for lx in (-0.42, 0.42):
        for ly in (-0.18, 0.18):
            _box(f"{name}_lg_{lx:.2f}_{ly:.2f}", (0.06, 0.06, 0.26), (lx, ly, 0.13), m_w, bevel_w=0.006, parent=r)
    _cyl(f"{name}_val", 0.06, 0.06, 0.18, (0, 0, 0.96), m_r, segs=8, parent=r)
    return r


def make_maceta_bote(name="MacetaBote", loc=(0, 0, 0)):
    r = _root(name, loc)
    m_b = _mat("MXE_CanW", (0.86, 0.84, 0.78, 1.0), 0.55)
    m_l = _mat("MXE_GerL", (0.18, 0.56, 0.22, 1.0), 0.78)
    m_f = _mat("MXE_GerF", (0.88, 0.16, 0.34, 1.0), 0.70)
    _cyl(f"{name}_can", 0.18, 0.20, 0.38, (0, 0, 0.19), m_b, segs=12, parent=r)
    _ico(f"{name}_leaf", 0.24, (0, 0, 0.50), m_l, subdiv=1, parent=r, scale=(1.1, 1.0, 0.85))
    for fx, fy, fz in ((-0.10, -0.10, 0.64), (0.12, -0.06, 0.66), (0.02, 0.10, 0.68)):
        _ico(f"{name}_fl_{fx:.2f}", 0.075, (fx, fy, fz), m_f, subdiv=1, parent=r)
    return r


def make_escalera_caracol(name="EscaleraCaracol", loc=(0, 0, 0)):
    r = _root(name, loc)
    m_m = _mat("MXE_SpiralM", (0.18, 0.20, 0.22, 1.0), 0.52, 0.72)
    _cyl(f"{name}_pole", 0.08, 0.08, 3.0, (0, 0, 1.5), m_m, segs=10, parent=r)
    for i in range(10):
        ang = i * 0.58
        z = 0.26 + i * 0.28
        sx, sy = math.cos(ang) * 0.42, math.sin(ang) * 0.42
        _box(f"{name}_st{i}", (0.76, 0.26, 0.05), (sx, sy, z), m_m, rot=(0, 0, ang), bevel_w=0.008, parent=r)
    return r


# ================= GRUPO D: COMERCIO AMBULANTE Y CULTURA =================
def make_triciclo_tamales(name="TricicloTamales", loc=(0, 0, 0), rot_z=0.0):
    r = _root(name, loc, rot_z)
    m_y = _mat("MXE_TriY", (0.94, 0.76, 0.10, 1.0), 0.42, 0.35)
    m_al = _mat("MXE_Alum", (0.78, 0.80, 0.82, 1.0), 0.26, 0.88)
    m_k = _mat("MXE_TriK", (0.08, 0.08, 0.09, 1.0), 0.85)
    m_sm = _mat("MXE_Steam", (0.92, 0.94, 0.96, 1.0), 0.95)
    # Plataforma frontal + 2 ruedas + rueda trasera
    _box(f"{name}_plat", (0.96, 0.96, 0.14), (0, -0.45, 0.42), m_y, parent=r)
    _cyl(f"{name}_wFL", 0.32, 0.32, 0.08, (-0.54, -0.45, 0.32), m_k, rot=(0, math.pi * 0.5, 0), segs=12, parent=r)
    _cyl(f"{name}_wFR", 0.32, 0.32, 0.08, (0.54, -0.45, 0.32), m_k, rot=(0, math.pi * 0.5, 0), segs=12, parent=r)
    _cyl(f"{name}_wB", 0.30, 0.30, 0.08, (0, 0.68, 0.30), m_k, rot=(0, math.pi * 0.5, 0), segs=12, parent=r)
    _box(f"{name}_bar", (0.56, 0.06, 0.06), (0, 0.16, 1.02), m_y, parent=r)
    _box(f"{name}_seat", (0.24, 0.28, 0.09), (0, 0.52, 0.86), m_k, parent=r)
    # 2 vaporeras grandes de aluminio con tapas y vapor
    for vx in (-0.23, 0.23):
        _cyl(f"{name}_pot_{vx:.2f}", 0.21, 0.21, 0.52, (vx, -0.45, 0.74), m_al, segs=14, parent=r)
        _cyl(f"{name}_lid_{vx:.2f}", 0.22, 0.22, 0.05, (vx, -0.45, 1.02), m_al, segs=14, parent=r)
    _ico(f"{name}_stm1", 0.16, (-0.23, -0.45, 1.24), m_sm, subdiv=1, parent=r)
    _ico(f"{name}_stm2", 0.12, (0.22, -0.45, 1.38), m_sm, subdiv=1, parent=r)
    return r


def make_bici_tacos_canasta(name="BiciTacosCanasta", loc=(0, 0, 0), rot_z=0.0):
    r = _root(name, loc, rot_z)
    m_f = _mat("MXE_BikeR", (0.78, 0.16, 0.16, 1.0), 0.42, 0.45)
    m_k = _mat("MXE_BikeK", (0.08, 0.08, 0.09, 1.0), 0.85)
    m_bl = _mat("MXE_HuleAzul", (0.10, 0.36, 0.82, 1.0), 0.38)
    _cyl(f"{name}_wF", 0.32, 0.32, 0.06, (0, -0.58, 0.32), m_k, rot=(0, math.pi * 0.5, 0), segs=12, parent=r)
    _cyl(f"{name}_wB", 0.32, 0.32, 0.06, (0, 0.56, 0.32), m_k, rot=(0, math.pi * 0.5, 0), segs=12, parent=r)
    _box(f"{name}_fr", (0.05, 0.78, 0.05), (0, -0.02, 0.74), m_f, bevel_w=0.01, parent=r)
    _box(f"{name}_seat", (0.20, 0.24, 0.07), (0, 0.28, 0.86), m_k, parent=r)
    _box(f"{name}_bar", (0.56, 0.05, 0.05), (0, -0.44, 0.94), m_k, parent=r)
    # Canasta ENORME forrada en hule azul atrás
    _box(f"{name}_basket", (0.64, 0.58, 0.52), (0, 0.62, 0.96), m_bl, bevel_w=0.09, parent=r)
    return r


def make_puesto_tacos(name="PuestoTacos", loc=(0, 0, 0), rot_z=0.0):
    r = _root(name, loc, rot_z)
    m_m = _mat("MXE_TacM", (0.56, 0.58, 0.60, 1.0), 0.35, 0.82)
    m_r = _mat("MXE_TacR", (0.86, 0.14, 0.14, 1.0), 0.65)
    m_w = _mat("MXE_TacW", (0.94, 0.92, 0.88, 1.0), 0.68)
    m_mt = _mat("MXE_Pastor", (0.62, 0.26, 0.10, 1.0), 0.65)
    m_pn = _mat("MXE_Pina", (0.96, 0.80, 0.14, 1.0), 0.70)
    m_bl = _mat("MXE_Bulb", (1.0, 0.88, 0.34, 1.0), 0.15, emission=5.0)
    # Estructura + toldo a rayas rojo/blanco
    for px, py in ((-1.15, -0.68), (1.15, -0.68), (-1.15, 0.68), (1.15, 0.68)):
        _cyl(f"{name}_p_{px:.2f}_{py:.2f}", 0.032, 0.032, 2.25, (px, py, 1.12), m_m, segs=8, parent=r)
    for i in range(6):
        _box(f"{name}_rf{i}", (0.44, 1.62, 0.06), (-1.10 + i * 0.44, 0, 2.28), m_r if i % 2 == 0 else m_w, bevel_w=0.01, parent=r)
    # Barra metálica + comal + TROMPO AL PASTOR con piña arriba
    _box(f"{name}_bar", (2.25, 0.92, 0.90), (0, 0.05, 0.45), m_m, parent=r)
    _box(f"{name}_comal", (1.15, 0.62, 0.06), (-0.36, 0.05, 0.93), m_m, parent=r)
    _cyl(f"{name}_spit", 0.025, 0.025, 0.88, (0.72, 0.05, 1.34), m_m, segs=8, parent=r)
    _cyl(f"{name}_trompo", 0.12, 0.24, 0.62, (0.72, 0.05, 1.30), m_mt, segs=12, parent=r)
    _cyl(f"{name}_pina", 0.11, 0.09, 0.12, (0.72, 0.05, 1.66), m_pn, segs=10, parent=r)
    # Foco amarillo colgando
    _ico(f"{name}_bulb", 0.08, (0.0, -0.35, 1.98), m_bl, subdiv=1, parent=r)
    # 3 bancos de plástico al frente
    for i, bx in enumerate((-0.78, 0.0, 0.78)):
        _cyl(f"{name}_st{i}", 0.16, 0.14, 0.46, (bx, -0.92, 0.23), m_r if i % 2 == 0 else m_w, segs=10, parent=r)
    return r


def make_puesto_elotes(name="PuestoElotes", loc=(0, 0, 0), rot_z=0.0):
    r = _root(name, loc, rot_z)
    m_w = _mat("MXE_ElW", (0.94, 0.92, 0.88, 1.0), 0.55)
    m_o = _mat("MXE_ElO", (0.96, 0.42, 0.08, 1.0), 0.62)
    m_b = _mat("MXE_ElB", (0.14, 0.52, 0.86, 1.0), 0.62)
    m_al = _mat("MXE_ElAl", (0.80, 0.82, 0.84, 1.0), 0.25, 0.88)
    m_k = _mat("MXE_ElK", (0.08, 0.08, 0.09, 1.0), 0.85)
    _box(f"{name}_cart", (1.28, 0.72, 0.86), (0, 0, 0.52), m_w, parent=r)
    _cyl(f"{name}_wL", 0.22, 0.22, 0.08, (-0.54, 0.0, 0.22), m_k, rot=(0, math.pi * 0.5, 0), segs=12, parent=r)
    _cyl(f"{name}_wR", 0.22, 0.22, 0.08, (0.54, 0.0, 0.22), m_k, rot=(0, math.pi * 0.5, 0), segs=12, parent=r)
    _cyl(f"{name}_pot1", 0.20, 0.20, 0.34, (-0.28, 0, 1.12), m_al, segs=12, parent=r)
    _cyl(f"{name}_pot2", 0.17, 0.17, 0.30, (0.28, 0, 1.10), m_al, segs=12, parent=r)
    # Sombrilla grande de colores
    _cyl(f"{name}_pole", 0.03, 0.03, 1.65, (0, 0, 1.62), m_al, segs=8, parent=r)
    _cyl(f"{name}_umb", 1.15, 0.08, 0.42, (0, 0, 2.38), m_o, segs=8, parent=r)
    _cyl(f"{name}_umb2", 0.62, 0.08, 0.24, (0, 0, 2.50), m_b, segs=8, parent=r)
    return r


def make_cartulina_fosfo(name="Cartulina", loc=(0, 0, 1.6), texto="HAY HIELO", color=(0.24, 0.96, 0.28, 1.0), rot_z=0.0):
    """Cartulina fluorescente de negocio de barrio."""
    r = _root(name, loc, rot_z)
    m_c = _mat(f"MXE_Cart_{name}", color, 0.65)
    _box(f"{name}_pl", (0.72, 0.03, 0.52), (0, 0, 0), m_c, bevel_w=0.004, parent=r)
    # Franjas simulando plumón negro grueso
    m_k = _mat("MXE_MarkerK", (0.06, 0.06, 0.07, 1.0), 0.78)
    _box(f"{name}_t1", (0.52, 0.035, 0.07), (0, 0, 0.10), m_k, bevel_w=0.0, parent=r)
    _box(f"{name}_t2", (0.44, 0.035, 0.07), (0, 0, -0.06), m_k, bevel_w=0.0, parent=r)
    return r


def make_cablebus_cabina(name="CablebusCDMX", loc=(0, 0, 3.2), rot_z=0.0):
    """Cabina icónica azul cielo/blanco del Cablebús CDMX."""
    r = _root(name, loc, rot_z)
    m_bl = _mat("MXE_CB_Blue", (0.14, 0.66, 0.90, 1.0), 0.30, 0.20)
    m_w = _mat("MXE_CB_W", (0.94, 0.94, 0.92, 1.0), 0.35)
    m_gl = _mat("MXE_CB_Gl", (0.16, 0.26, 0.36, 1.0), 0.12)
    m_m = _mat("MXE_CB_M", (0.28, 0.30, 0.32, 1.0), 0.45, 0.75)
    _box(f"{name}_low", (1.65, 1.50, 0.68), (0, 0, 0.34), m_bl, bevel_w=0.14, parent=r)
    _box(f"{name}_mid", (1.62, 1.46, 0.78), (0, 0, 1.05), m_gl, bevel_w=0.10, parent=r)
    _box(f"{name}_top", (1.68, 1.52, 0.28), (0, 0, 1.54), m_w, bevel_w=0.10, parent=r)
    _box(f"{name}_arm", (0.14, 0.14, 0.95), (0, 0, 2.08), m_m, bevel_w=0.02, parent=r)
    _box(f"{name}_grp", (0.58, 0.24, 0.20), (0, 0, 2.55), m_m, bevel_w=0.03, parent=r)
    return r


def _setup_preview():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    eng = bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items
    scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in eng else "BLENDER_EEVEE"
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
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
    bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, 0))
    bpy.context.object.data.materials.append(_mat("MXE_Floor", (0.58, 0.56, 0.53, 1.0), 0.92))
    bpy.ops.object.light_add(type="SUN", location=(8, -10, 14))
    bpy.context.object.data.energy = 2.6
    bpy.context.object.rotation_euler = (0.92, 0.14, -0.45)
    return scene


def main():
    # --- Catálogo 1: Banqueta, vialidad y azoteas (18 assets) ---
    scene = _setup_preview()
    make_apartador_cubeta("A1", (-4.8, -1.6, 0))
    make_apartador_garrafon("A2", (-3.9, -1.6, 0))
    make_altar_callejero("A3", (-2.6, -1.4, 0))
    make_medidor_cfe("A4", (-1.1, -1.5, 0))
    make_caseta_telefonica("A5", (0.3, -1.5, 0))
    make_rejas_refresco("A6", (1.6, -1.5, 0))
    make_silla_plastico_blanca("A7", (3.0, -1.5, 0))

    make_tope_amarillo("B1", (-2.8, 0.6, 0), length=4.2)
    make_parche_asfalto("B2", (0.8, 0.6, 0))
    make_coladera_cdmx("B3", (2.6, 0.6, 0))
    make_rampa_cochera("B4", (4.5, 0.6, 0))
    make_tambo_azul_basura("B5", (-5.6, 0.6, 0))

    make_barda_vidrios("C1", (-4.0, 2.8, 0))
    make_antena_dish("C2", (-1.3, 2.8, 0))
    make_antena_tv("C3", (-0.1, 2.8, 0))
    make_tanque_estacionario("C4", (1.5, 2.8, 0))
    make_maceta_bote("C5", (3.1, 2.8, 0))
    make_escalera_caracol("C6", (4.5, 2.8, 0))

    bpy.ops.object.camera_add(location=(0.0, -10.8, 4.6))
    cam = bpy.context.object
    scene.camera = cam
    cam.rotation_euler = (mathutils.Vector((0.0, 0.8, 1.0)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 26
    out1 = OUT_DIR / "catalogo_mexicanidad_1.png"
    scene.render.filepath = str(out1)
    bpy.ops.render.render(write_still=True)

    # --- Catálogo 2: Comercio ambulante, cartulinas y Cablebús (6 assets) ---
    scene = _setup_preview()
    make_triciclo_tamales("D1", (-4.0, -0.4, 0), rot_z=0.35)
    make_bici_tacos_canasta("D2", (-2.1, -0.4, 0), rot_z=0.45)
    make_puesto_tacos("D3", (0.4, 0.4, 0), rot_z=0.0)
    make_puesto_elotes("D4", (3.2, 0.0, 0), rot_z=-0.25)
    make_cartulina_fosfo("D5_a", (-3.2, 2.2, 1.6), color=(0.24, 0.96, 0.28, 1.0))
    make_cartulina_fosfo("D5_b", (-2.2, 2.2, 1.6), color=(0.98, 0.56, 0.08, 1.0))
    make_cartulina_fosfo("D5_c", (-1.2, 2.2, 1.6), color=(0.98, 0.92, 0.16, 1.0))
    make_cablebus_cabina("D6", (3.0, 2.2, 2.3), rot_z=0.35)

    bpy.ops.object.camera_add(location=(0.0, -8.8, 2.5))
    cam = bpy.context.object
    scene.camera = cam
    cam.rotation_euler = (mathutils.Vector((0.0, 0.4, 1.3)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 28
    out2 = OUT_DIR / "catalogo_mexicanidad_2.png"
    scene.render.filepath = str(out2)
    bpy.ops.render.render(write_still=True)
    print(f"OK! Catálogos guardados: {out1} y {out2}")


if __name__ == "__main__":
    main()

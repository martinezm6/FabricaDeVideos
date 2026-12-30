"""
Construye los 10 nuevos personajes secundarios para satira mexicana (v4.0)
conservando 100% la estetica low-poly/mid-poly facetada, bevel suave, proporciones,
cabello 360, gorras completas y compatibilidad total con rig_vivo.py v2.1:

  1. LicTrujillo     (48, Politico local ficticio MPT, escala 1.12)
  2. ElMaster        (31, Coach motivacional vendehumo, escala 1.10)
  3. DonaConchita    (58, Administradora grupo vecinal WhatsApp, escala 0.98)
  4. OficialRamirez  (44, Policia ficticio de colonia sin insignias reales, escala 1.12)
  5. BrandonFitness  (23, Influencer de gimnasio de barrio, escala 1.14)
  6. DonEustaquio    (74, Adulto mayor nostalgico de 1974, escala 0.97)
  7. DonaCubetas     (56, Vecina territorial que aparta la calle, escala 1.00)
  8. ElLicenciado    (39, Familiar que estudio 3 semestres de Derecho, escala 1.09)
  9. ElRegio         (30, Vecino recien llegado de Monterrey, escala 1.12)
 10. ElNomadaDigital (29, Extranjero remoto en busca de 'authentic vibe', escala 1.13)

Todos se registran inicialmente como PROPUESTO_V4 hasta pasar validacion visual Prueba P.
NO alteran las 94 viviendas ni universo_canon.json.
"""

import math
import sys
from pathlib import Path
import bpy
import bmesh

HERE = Path(__file__).parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import build_nuevos_5 as bn5


def _mat(name, col, rough=0.84, met=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    if b:
        b.inputs["Base Color"].default_value = col
        b.inputs["Roughness"].default_value = rough
        b.inputs["Metallic"].default_value = met
    return m


def _bm_box(name, size, loc, mat, rot=(0.0, 0.0, 0.0), bw=0.02, parent=None):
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
    ob.data.materials.append(mat)
    if parent:
        ob.parent = parent
    return ob


def _bm_ico(name, rad, loc, mat, scale=(1, 1, 1), subdiv=1, parent=None):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=rad)
    if scale != (1, 1, 1):
        bmesh.ops.scale(bm, vec=scale, verts=bm.verts)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    ob.location = loc
    ob.data.materials.append(mat)
    if parent:
        ob.parent = parent
    return ob


def make_lic_trujillo(loc=(0, 0, 0)):
    """1. Licenciado Trujillo: traje ajustado azul marino, camisa blanca, corbata morada MPT, pin ficticio, copete engominado."""
    r = bn5.make_person(
        "LicTrujillo", loc, 1.12, 1.08,
        skin_col=(0.64, 0.45, 0.32, 1.0),
        hair_col=(0.14, 0.12, 0.12, 1.0),
        shirt_col=(0.10, 0.16, 0.30, 1.0),
        pants_col=(0.09, 0.14, 0.26, 1.0),
        shoe_col=(0.06, 0.06, 0.07, 1.0),
        belly=False,
        sleeve_style="long", pants_style="long", torso_detail="jacket_open",
        cuff_col=(0.94, 0.94, 0.93, 1.0), inner_col=(0.95, 0.95, 0.94, 1.0),
    )
    # Corbata morada partido ficticio + pin dorado MPT + copete brillante + sonrisa ancha
    _bm_box("LicTrujillo_tie", (0.10, 0.04, 0.44), (0.0, -0.22, 1.49), _mat("LT_Tie", (0.48, 0.16, 0.62, 1.0), 0.55), bw=0.012, parent=r)
    _bm_ico("LicTrujillo_pin", 0.045, (-0.18, -0.23, 1.62), _mat("LT_Pin", (0.96, 0.78, 0.14, 1.0), 0.25, 0.85), subdiv=1, parent=r)
    _bm_box("LicTrujillo_hl_copete", (0.34, 0.20, 0.14), (0.04, -0.28, 2.58), _mat("LT_Cop", (0.16, 0.14, 0.14, 1.0), 0.35), rot=(0.15, 0.0, -0.18), bw=0.04, parent=r)
    return r


def make_el_master(loc=(0, 0, 0)):
    """2. El Master: traje llamativo vino/turquesa, playera blanca, tenis blancos, lentes oscuros, reloj dorado GIGANTE."""
    r = bn5.make_person(
        "ElMaster", loc, 1.10, 1.00,
        skin_col=(0.60, 0.40, 0.27, 1.0),
        hair_col=(0.10, 0.08, 0.07, 1.0),
        shirt_col=(0.56, 0.10, 0.28, 1.0),
        pants_col=(0.50, 0.09, 0.24, 1.0),
        shoe_col=(0.95, 0.95, 0.94, 1.0),
        glasses=True,
        sleeve_style="long", pants_style="long", torso_detail="jacket_open",
        cuff_col=(0.95, 0.95, 0.94, 1.0), inner_col=(0.95, 0.95, 0.94, 1.0),
    )
    # Reloj absurdamente grande dorado en muneca izquierda (se emparenta a pEL por rig_vivo si lo nombramos cuff_L o en brazo)
    _bm_box("ElMaster_cuff_bigwatch_L", (0.28, 0.28, 0.12), (-0.43, 0.0, 1.24), _mat("EM_Gld", (0.96, 0.78, 0.14, 1.0), 0.20, 0.92), bw=0.025, parent=r)
    _bm_box("ElMaster_beard", (0.34, 0.12, 0.12), (0.0, -0.37, 1.97), _mat("EM_Brd", (0.10, 0.08, 0.07, 1.0)), bw=0.03, parent=r)
    # Microfono de solapa en el saco
    _bm_ico("ElMaster_lavmic", 0.038, (0.16, -0.23, 1.62), _mat("EM_Mic", (0.07, 0.07, 0.08, 1.0), 0.4), subdiv=1, parent=r)
    return r


def make_dona_conchita(loc=(0, 0, 0)):
    """3. Dona Conchita: administradora del grupo vecinal, lentes, blusa mostaza, falda guinda, chongo, celular."""
    r = bn5.make_person(
        "DonaConchita", loc, 0.98, 1.06,
        skin_col=(0.62, 0.42, 0.28, 1.0),
        hair_col=(0.28, 0.22, 0.18, 1.0),
        shirt_col=(0.86, 0.62, 0.14, 1.0),
        pants_col=(0.44, 0.12, 0.20, 1.0),
        shoe_col=(0.16, 0.14, 0.14, 1.0),
        glasses=True, bun=True,
        sleeve_style="rolled", pants_style="skirt", torso_detail="collar_buttons",
        cuff_col=(0.74, 0.50, 0.10, 1.0),
    )
    # Collar de cuentas + aretes
    _bm_box("DonaConchita_neckl", (0.28, 0.05, 0.05), (0.0, -0.21, 1.74), _mat("DC_Nkl", (0.94, 0.88, 0.78, 1.0), 0.35), bw=0.015, parent=r)
    return r


def make_oficial_ramirez(loc=(0, 0, 0)):
    """4. Oficial Ramirez: uniforme azul pizarra 100% FICTICIO (sin insignias reales), gorra, radio en hombro, bigote cansado."""
    r = bn5.make_person(
        "OficialRamirez", loc, 1.12, 1.10,
        skin_col=(0.56, 0.37, 0.24, 1.0),
        hair_col=(0.12, 0.11, 0.10, 1.0),
        shirt_col=(0.16, 0.24, 0.36, 1.0),
        pants_col=(0.12, 0.16, 0.24, 1.0),
        shoe_col=(0.06, 0.06, 0.07, 1.0),
        mustache=True, belly=False,
        cap_col=(0.12, 0.18, 0.30, 1.0), cap_rot_z=0.0,
        sleeve_style="short", pants_style="long", torso_detail="collar_buttons",
        cuff_col=(0.10, 0.14, 0.22, 1.0),
    )
    # Radio de hombro ficticio + cinturon negro con hebilla plateada (cero escudos oficiales reales)
    _bm_box("OficialRamirez_radio", (0.10, 0.10, 0.18), (-0.28, -0.22, 1.66), _mat("OR_Rad", (0.08, 0.08, 0.09, 1.0), 0.45), bw=0.018, parent=r)
    _bm_box("OficialRamirez_ant",   (0.025, 0.025, 0.20), (-0.28, -0.22, 1.82), _mat("OR_Ant", (0.12, 0.12, 0.14, 1.0), 0.35), bw=0.005, parent=r)
    _bm_box("OficialRamirez_ubelt", (0.72, 0.46, 0.08), (0.0, 0.0, 1.08), _mat("OR_Blt", (0.07, 0.07, 0.08, 1.0), 0.45), bw=0.015, parent=r)
    _bm_box("OficialRamirez_star",  (0.09, 0.03, 0.09), (0.18, -0.22, 1.60), _mat("OR_Bdg", (0.86, 0.78, 0.26, 1.0), 0.30, 0.80), rot=(0.0, 0.78, 0.0), bw=0.01, parent=r)
    return r


def make_brandon_fitness(loc=(0, 0, 0)):
    """5. El Brandon Fitness: torso ancho de gym, camiseta deportiva verde neon/negra, shorts deportivos, audifonos en cabeza."""
    r = bn5.make_person(
        "BrandonFitness", loc, 1.14, 1.14,
        skin_col=(0.58, 0.38, 0.24, 1.0),
        hair_col=(0.09, 0.08, 0.08, 1.0),
        shirt_col=(0.12, 0.14, 0.16, 1.0),
        pants_col=(0.10, 0.11, 0.13, 1.0),
        shoe_col=(0.30, 0.90, 0.24, 1.0),
        sleeve_style="short", pants_style="shorts", torso_detail="crew_neck",
        cuff_col=(0.32, 0.92, 0.22, 1.0),
    )
    # Franja neon deportiva en el pecho + audifonos de diadema curvos bien ajustados a la cabeza
    m_neo = _mat("BF_Neo", (0.32, 0.92, 0.22, 1.0), 0.55)
    _bm_box("BrandonFitness_stripe", (0.66, 0.42, 0.14), (0.0, 0.0, 1.56), m_neo, bw=0.02, parent=r)
    _bm_box("BrandonFitness_hl_hband", (0.58, 0.09, 0.06), (0.0, 0.0, 2.61), m_neo, bw=0.02, parent=r)
    for s, sx in (("L", -0.42), ("R", 0.42)):
        _bm_box(f"BrandonFitness_hl_harm{s}", (0.06, 0.08, 0.34), (sx * 0.95, 0.0, 2.43), m_neo, rot=(0.0, 0.26 if s == "L" else -0.26, 0.0), bw=0.015, parent=r)
        _bm_ico(f"BrandonFitness_hl_hcup{s}", 0.115, (sx, 0.0, 2.22), _mat("BF_Cup", (0.08, 0.08, 0.10, 1.0), 0.35), scale=(0.65, 1.0, 1.15), parent=r)
    return r


def make_don_eustaquio(loc=(0, 0, 0)):
    """6. Don Eustaquio (74): adulto mayor nostalgico, cabello canoso con entradas, lentes, camisa cuadros tradicional, bigote."""
    r = bn5.make_person(
        "DonEustaquio", loc, 0.97, 1.04,
        skin_col=(0.66, 0.48, 0.36, 1.0),
        hair_col=(0.78, 0.78, 0.76, 1.0),
        shirt_col=(0.76, 0.66, 0.48, 1.0),
        pants_col=(0.30, 0.24, 0.18, 1.0),
        shoe_col=(0.18, 0.13, 0.10, 1.0),
        mustache=True, glasses=True, receding=True,
        sleeve_style="long", pants_style="long", torso_detail="collar_buttons",
        cuff_col=(0.56, 0.46, 0.32, 1.0),
    )
    # Tirantes clasicos vintage
    m_sus = _mat("DE_Sus", (0.48, 0.16, 0.14, 1.0), 0.80)
    for s, sx in (("L", -0.17), ("R", 0.17)):
        _bm_box(f"DonEustaquio_sus{s}", (0.06, 0.44, 0.74), (sx, 0.0, 1.48), m_sus, bw=0.01, parent=r)
    return r


def make_dona_cubetas(loc=(0, 0, 0)):
    """7. Dona Cubetas (56): vecina territorial, blusa azul turquesa viva, mandil naranja brillante, chongo alto."""
    r = bn5.make_person(
        "DonaCubetas", loc, 1.00, 1.10,
        skin_col=(0.58, 0.39, 0.26, 1.0),
        hair_col=(0.16, 0.12, 0.10, 1.0),
        shirt_col=(0.14, 0.54, 0.72, 1.0),
        pants_col=(0.20, 0.22, 0.28, 1.0),
        shoe_col=(0.82, 0.26, 0.44, 1.0),
        bun=True,
        sleeve_style="short", pants_style="long", torso_detail="crew_neck",
    )
    m_ap = _mat("DCu_Apr", (0.94, 0.44, 0.12, 1.0), 0.86)
    _bm_box("DonaCubetas_apr_f", (0.58, 0.08, 0.78), (0.0, -0.22, 1.24), m_ap, bw=0.02, parent=r)
    _bm_box("DonaCubetas_apr_s", (0.68, 0.44, 0.06), (0.0, 0.0, 1.12), m_ap, bw=0.015, parent=r)
    return r


def make_el_licenciado(loc=(0, 0, 0)):
    """8. El Licenciado (39): familiar leguleyo, camisa formal celeste, corbata roja algo floja, lentes, entradas."""
    r = bn5.make_person(
        "ElLicenciado", loc, 1.09, 1.02,
        skin_col=(0.60, 0.41, 0.28, 1.0),
        hair_col=(0.14, 0.11, 0.09, 1.0),
        shirt_col=(0.74, 0.84, 0.94, 1.0),
        pants_col=(0.22, 0.24, 0.28, 1.0),
        shoe_col=(0.12, 0.10, 0.09, 1.0),
        glasses=True, receding=True,
        sleeve_style="rolled", pants_style="long", torso_detail="collar_buttons",
        cuff_col=(0.60, 0.72, 0.86, 1.0),
    )
    _bm_box("ElLicenciado_tie", (0.09, 0.04, 0.40), (0.02, -0.22, 1.49), _mat("EL_Tie", (0.76, 0.14, 0.16, 1.0), 0.65), rot=(0.0, 0.06, 0.0), bw=0.01, parent=r)
    return r


def make_el_regio(loc=(0, 0, 0)):
    """9. El Regio (30): vecino de Monterrey, camisa polo vino/azul limpia, jeans rectos, botas cafes, barba cuidada."""
    r = bn5.make_person(
        "ElRegio", loc, 1.12, 1.05,
        skin_col=(0.66, 0.47, 0.34, 1.0),
        hair_col=(0.22, 0.15, 0.10, 1.0),
        shirt_col=(0.16, 0.34, 0.56, 1.0),
        pants_col=(0.20, 0.32, 0.52, 1.0),
        shoe_col=(0.42, 0.24, 0.12, 1.0),
        sleeve_style="short", pants_style="long", torso_detail="polo_collar",
        cuff_col=(0.92, 0.92, 0.90, 1.0),
    )
    _bm_box("ElRegio_beard", (0.36, 0.13, 0.14), (0.0, -0.37, 1.97), _mat("ER_Brd", (0.22, 0.15, 0.10, 1.0)), bw=0.03, parent=r)
    _bm_box("ElRegio_buckle", (0.16, 0.05, 0.10), (0.0, -0.22, 1.06), _mat("ER_Bkl", (0.86, 0.84, 0.78, 1.0), 0.25, 0.88), bw=0.015, parent=r)
    return r


def make_el_nomada_digital(loc=(0, 0, 0)):
    """10. El Nomada Digital (29): extranjero remoto, cabello rubio-castano, playera oliva minimalista, shorts beige, mochila."""
    r = bn5.make_person(
        "ElNomadaDigital", loc, 1.13, 0.96,
        skin_col=(0.82, 0.64, 0.52, 1.0),
        hair_col=(0.66, 0.52, 0.26, 1.0),
        shirt_col=(0.38, 0.46, 0.30, 1.0),
        pants_col=(0.74, 0.68, 0.56, 1.0),
        shoe_col=(0.92, 0.92, 0.90, 1.0),
        bangs=True,
        sleeve_style="short", pants_style="shorts", torso_detail="crew_neck",
    )
    # Mochila minimalista gris + lentes redondos ligeros
    _bm_box("ElNomadaDigital_pack", (0.48, 0.20, 0.56), (0.0, 0.29, 1.48), _mat("ND_Pk", (0.24, 0.26, 0.30, 1.0), 0.82), bw=0.05, parent=r)
    _bm_box("ElNomadaDigital_beard", (0.32, 0.11, 0.12), (0.0, -0.37, 1.98), _mat("ND_Brd", (0.60, 0.46, 0.24, 1.0)), bw=0.025, parent=r)
    return r


BUILDERS_SATIRICOS_10 = {
    "LicTrujillo":     make_lic_trujillo,
    "ElMaster":        make_el_master,
    "DonaConchita":    make_dona_conchita,
    "OficialRamirez":  make_oficial_ramirez,
    "BrandonFitness":  make_brandon_fitness,
    "DonEustaquio":    make_don_eustaquio,
    "DonaCubetas":     make_dona_cubetas,
    "ElLicenciado":    make_el_licenciado,
    "ElRegio":         make_el_regio,
    "ElNomadaDigital": make_el_nomada_digital,
}

CAST_SATIRICOS_10 = [
    {"idx": 1,  "id": "LicTrujillo",     "apodo": "Licenciado Trujillo", "ocupacion": "Político local ficticio (MPT)",           "prop": "carpeta",        "act": "discurso_politico",     "partner": "ElBrian"},
    {"idx": 2,  "id": "ElMaster",        "apodo": "El Máster",           "ocupacion": "Coach motivacional vendehumo",            "prop": "microfono",      "act": "presumir",              "partner": "Ximena"},
    {"idx": 3,  "id": "DonaConchita",    "apodo": "Doña Conchita",       "ocupacion": "Admin del grupo vecinal WhatsApp",        "prop": "celular",        "act": "espiar",                "partner": "DonaMeche"},
    {"idx": 4,  "id": "OficialRamirez",  "apodo": "Oficial Ramírez",     "ocupacion": "Policía ficticio de la colonia",          "prop": "libreta",        "act": "esperar_respuesta",     "partner": "ElKevin"},
    {"idx": 5,  "id": "BrandonFitness",  "apodo": "El Brandon Fitness",  "ocupacion": "Influencer de gimnasio de barrio",        "prop": "botella_agua",   "act": "posar_heroico",         "partner": "LaValeria"},
    {"idx": 6,  "id": "DonEustaquio",    "apodo": "Don Eustaquio",       "ocupacion": "Adulto mayor nostálgico (1974)",          "prop": "periodico",      "act": "reclamar_exagerado",    "partner": "DonChepe"},
    {"idx": 7,  "id": "DonaCubetas",     "apodo": "Doña Cubetas",        "ocupacion": "Dueña territorial de su banqueta",        "prop": "escoba",         "act": "senalar_acusatorio",    "partner": "DonRicardo"},
    {"idx": 8,  "id": "ElLicenciado",    "apodo": "El Licenciado",       "ocupacion": "3 semestres de Derecho (demanda todo)",   "prop": "portafolio",     "act": "explicacion_absurda",   "partner": "DonaLety"},
    {"idx": 9,  "id": "ElRegio",         "apodo": "El Regio",            "ocupacion": "Vecino de Monterrey (carne asada)",       "prop": "vaso",           "act": "discutir_manos",        "partner": "ElGuero"},
    {"idx": 10, "id": "ElNomadaDigital", "apodo": "El Nómada Digital",   "ocupacion": "Extranjero remoto (matcha + Wi-Fi)",      "prop": "laptop",         "act": "mirar_objeto_confundido","partner": "ElBrian"},
]

"""
Estudio virtual neutro y constructor unificado de los 24 personajes humanos + 6 animales
del universo oficial de "El Brian" (usando exclusivamente los generadores originales corregidos).
"""

import math
import sys
from pathlib import Path
import bpy
import bmesh
import mathutils

HERE = Path(__file__).parent
PROJ = HERE.parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import build_lineup as bl
import build_nuevos_5 as bn5
import build_nuevos_7_canon as bn7
import build_satiricos_10 as bs10
import build_homeless_barrio as bhb
import build_perros_y_gatos as bpg
import cabeza_accesorios as cab
import rig_vivo
import rig_animal


# Orden oficial de presentación (Sección 19) + metadatos canónicos exactos de universo_canon.json
CAST_24 = [
    # Grupo 1 — Niños y adolescentes
    {"idx": 1,  "id": "ElBrian",        "apodo": "El Brian",       "completo": "Brian Ramírez López",     "edad": "12 años", "grupo": "Niños y adolescentes", "perfil": "ElBrian",     "act": "presumir",             "prop": None},
    {"idx": 2,  "id": "ElKevin",        "apodo": "El Kevin",       "completo": "Kevin Hernández",         "edad": "11 años", "grupo": "Niños y adolescentes", "perfil": "ElKevin",     "act": "incredulidad",         "prop": None},
    {"idx": 3,  "id": "ElMike",         "apodo": "El Mike",        "completo": "Mike Cruz",               "edad": "13 años", "grupo": "Niños y adolescentes", "perfil": "ElMike",      "act": "saludar_vecino",       "prop": None},
    {"idx": 4,  "id": "ElGuero",        "apodo": "El Güero",       "completo": "El Güero Gómez",          "edad": "13 años", "grupo": "Niños y adolescentes", "perfil": "ElGuero",     "act": "celebrar",             "prop": None},
    {"idx": 5,  "id": "LaChayo",        "apodo": "La Chayo",       "completo": "Chayo Mendoza",           "edad": "12 años", "grupo": "Niños y adolescentes", "perfil": "LaChayo",     "act": "brazos_cruzados",      "prop": None},
    {"idx": 6,  "id": "Ximena",         "apodo": "Ximena",         "completo": "Ximena Ramírez López",    "edad": "7 años",  "grupo": "Niños y adolescentes", "perfil": None,          "act": "saludar_vecino",       "prop": None},
    {"idx": 7,  "id": "ElSanti",        "apodo": "El Santi",       "completo": "",                        "edad": "14 años", "grupo": "Niños y adolescentes", "perfil": None,          "act": "curiosidad",           "prop": "celular"},
    # Grupo 2 — Familiares y comerciantes
    {"idx": 8,  "id": "Mama",           "apodo": "Doña Rosaura",   "completo": "Rosaura López",           "edad": "38 años", "grupo": "Familiares y comerciantes", "perfil": "DonaRosaura", "act": "esperar_respuesta", "prop": None},
    {"idx": 9,  "id": "DonRicardo",     "apodo": "Don Ricardo",    "completo": "Ricardo Ramírez",         "edad": "40 años", "grupo": "Familiares y comerciantes", "perfil": None,          "act": "saludar_vecino",       "prop": None},
    {"idx": 10, "id": "DonaLety",       "apodo": "Doña Lety",      "completo": "",                        "edad": "50 años", "grupo": "Familiares y comerciantes", "perfil": "DonaLety",    "act": "descubrir_mentira",    "prop": None},
    {"idx": 11, "id": "DonTono",        "apodo": "Don Toño",       "completo": "",                        "edad": "46 años", "grupo": "Familiares y comerciantes", "perfil": None,          "act": "saludar_vecino",       "prop": None},
    {"idx": 12, "id": "TioRafa",        "apodo": "Tío Rafa",       "completo": "",                        "edad": "34 años", "grupo": "Familiares y comerciantes", "perfil": None,          "act": "explicar_idea",        "prop": "juguete"},
    {"idx": 13, "id": "SenoraPatricia", "apodo": "Señora Patricia","completo": "",                        "edad": "42 años", "grupo": "Familiares y comerciantes", "perfil": None,          "act": "escuchar_atento",      "prop": "cuaderno"},
    {"idx": 14, "id": "MaestraVero",    "apodo": "Maestra Vero",   "completo": "",                        "edad": "32 años", "grupo": "Familiares y comerciantes", "perfil": None,          "act": "explicar_idea",        "prop": "carpeta"},
    # Grupo 3 — Vecinos
    {"idx": 15, "id": "LaValeria",      "apodo": "La Valeria",     "completo": "Valeria Ortiz",           "edad": "19 años", "grupo": "Vecinos",              "perfil": None,          "act": "orgullo",              "prop": "celular"},
    {"idx": 16, "id": "LaYuli",         "apodo": "La Yuli",        "completo": "",                        "edad": "18 años", "grupo": "Vecinos",              "perfil": None,          "act": "saludar_vecino",       "prop": None},
    {"idx": 17, "id": "DonaMeche",      "apodo": "Doña Meche",     "completo": "",                        "edad": "64 años", "grupo": "Vecinos",              "perfil": None,          "act": "mirada_reojo",         "prop": "bolsa_mandado"},
    {"idx": 18, "id": "AbueLupita",     "apodo": "Abue Lupita",    "completo": "",                        "edad": "71 años", "grupo": "Vecinos",              "perfil": None,          "act": "saludar_vecino",       "prop": None},
    {"idx": 19, "id": "DonChepe",       "apodo": "Don Chepe",      "completo": "",                        "edad": "66 años", "grupo": "Vecinos",              "perfil": None,          "act": "saludar_vecino",       "prop": None},
    {"idx": 20, "id": "TioBeto",        "apodo": "Tío Beto (El Pollero)", "completo": "",                 "edad": "49 años", "grupo": "Vecinos",              "perfil": None,          "act": "esperar_respuesta",    "prop": None},
    # Grupo 4 — Callejón del Aguacate
    {"idx": 21, "id": "DonBeto",        "apodo": "Don Beto",       "completo": "",                        "edad": "62 años", "grupo": "Callejón del Aguacate","perfil": None,          "act": "explicar_idea",        "prop": None},
    {"idx": 22, "id": "ElFlaco",        "apodo": "El Flaco",       "completo": "",                        "edad": "36 años", "grupo": "Callejón del Aguacate","perfil": None,          "act": "confusion",            "prop": None},
    {"idx": 23, "id": "ElChuy",         "apodo": "El Chuy",        "completo": "",                        "edad": "48 años", "grupo": "Callejón del Aguacate","perfil": None,          "act": "curiosidad",           "prop": None},
    {"idx": 24, "id": "ElGuicho",       "apodo": "El Güicho",      "completo": "",                        "edad": "41 años", "grupo": "Callejón del Aguacate","perfil": None,          "act": "reaccion_exagerada",   "prop": None},
]

ANIMALS_6 = [
    {"idx": 1, "id": "Tyson_Pitbull",       "apodo": "El Tyson",     "especie": "Pitbull blue-nose (mascota de Brian)",      "act": "sentarse"},
    {"idx": 2, "id": "Princesa_Chihuahua",  "apodo": "La Princesa",  "especie": "Chihuahua (mascota de Valeria)",            "act": "inclinar_cabeza"},
    {"idx": 3, "id": "ElMicho",             "apodo": "El Micho",     "especie": "Gato atigrado (mascota de Doña Lety)",      "act": "sentarse"},
    {"idx": 4, "id": "LaManchitas",         "apodo": "La Manchitas", "especie": "Gata cálico (mascota de La Chayo)",         "act": "estirarse"},
    {"idx": 5, "id": "ElSolovino",          "apodo": "El Solovino",  "especie": "Perro comunitario de la colonia",           "act": "olfatear"},
    {"idx": 6, "id": "ElPrieto",            "apodo": "El Prieto",    "especie": "Perro comunitario 'cuatro ojos'",           "act": "mover_cola"},
]


def _mat(name, col, rough=0.88, met=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = col
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = met
    return m


def setup_neutral_studio(rx=1920, ry=1080, samples=20, with_turntable=True, backdrop_scale=1.0):
    """Configura un estudio neutro limpio (gris-beige cálido, luz 3 puntos suave, AgX - Punchy, cero distracciones)."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    eng = bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items
    scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in eng else "BLENDER_EEVEE"
    scene.render.resolution_x = rx
    scene.render.resolution_y = ry
    scene.render.fps = 30
    scene.eevee.taa_render_samples = samples
    scene.render.use_motion_blur = False  # desactivado en auditoría 360° para máxima nitidez
    scene.render.filter_size = 1.5
    try:
        scene.eevee.use_gtao = True
        scene.eevee.use_raytracing = False
    except Exception:
        pass
    scene.display_settings.display_device = "sRGB"
    try:
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - Punchy"
    except Exception:
        pass
    scene.view_settings.exposure = -0.15

    # Mundo neutro luminoso y suave
    world = bpy.data.worlds.new("StudioWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.76, 0.74, 0.70, 1.0)
        bg.inputs["Strength"].default_value = 0.65

    # Suelo limpio + pared curva de estudio neutro beige-gris claro
    m_floor = _mat("ST_Floor", (0.70, 0.68, 0.64, 1.0), 0.90)
    m_wall  = _mat("ST_Wall",  (0.78, 0.76, 0.72, 1.0), 0.94)
    sz = 46.0 * backdrop_scale
    bm_f = bmesh.new()
    bmesh.ops.create_cube(bm_f, size=1.0)
    bmesh.ops.scale(bm_f, vec=(sz, sz, 0.10), verts=bm_f.verts)
    me_f = bpy.data.meshes.new("StudioFloor")
    bm_f.to_mesh(me_f); bm_f.free()
    ob_f = bpy.data.objects.new("StudioFloor", me_f)
    bpy.context.collection.objects.link(ob_f)
    ob_f.location = (0.0, 0.0, -0.05)
    ob_f.data.materials.append(m_floor)

    bm_w = bmesh.new()
    bmesh.ops.create_cube(bm_w, size=1.0)
    bmesh.ops.scale(bm_w, vec=(sz, 0.20, 18.0 * backdrop_scale), verts=bm_w.verts)
    me_w = bpy.data.meshes.new("StudioBackdrop")
    bm_w.to_mesh(me_w); bm_w.free()
    ob_w = bpy.data.objects.new("StudioBackdrop", me_w)
    bpy.context.collection.objects.link(ob_w)
    ob_w.location = (0.0, 8.5 * backdrop_scale, 8.5 * backdrop_scale)
    ob_w.data.materials.append(m_wall)

    # Plataforma circular discreta para giros 360° (borde superior en z=0.0 exacto!)
    turntable = None
    if with_turntable:
        turntable = bpy.data.objects.new("Turntable", None)
        bpy.context.collection.objects.link(turntable)
        turntable.location = (0.0, 0.0, 0.0)
        m_plat = _mat("ST_Plat", (0.58, 0.56, 0.52, 1.0), 0.82)
        m_rim  = _mat("ST_PlatRim", (0.44, 0.42, 0.40, 1.0), 0.65)
        bm_p = bmesh.new()
        bmesh.ops.create_cone(bm_p, cap_ends=True, cap_tris=False, segments=32, radius1=1.32, radius2=1.28, depth=0.08)
        me_p = bpy.data.meshes.new("TurntableDisc")
        bm_p.to_mesh(me_p); bm_p.free()
        ob_p = bpy.data.objects.new("TurntableDisc", me_p)
        bpy.context.collection.objects.link(ob_p)
        ob_p.parent = turntable
        ob_p.location = (0.0, 0.0, -0.04)  # cara superior en z=0.0 exacto!
        ob_p.data.materials.append(m_plat)

        bm_r = bmesh.new()
        bmesh.ops.create_cone(bm_r, cap_ends=True, cap_tris=False, segments=32, radius1=1.36, radius2=1.35, depth=0.03)
        me_r = bpy.data.meshes.new("TurntableRim")
        bm_r.to_mesh(me_r); bm_r.free()
        ob_r = bpy.data.objects.new("TurntableRim", me_r)
        bpy.context.collection.objects.link(ob_r)
        ob_r.parent = turntable
        ob_r.location = (0.0, 0.0, -0.065)
        ob_r.data.materials.append(m_rim)

    # Iluminación de estudio 3 puntos equilibrada (frontal suave + lateral + contraluz discreto)
    def _area(nm, loc, tgt, energy, color, size, shadow=True):
        ld = bpy.data.lights.new(nm, type="AREA")
        ld.energy = energy
        ld.color = color
        ld.size = size
        if hasattr(ld, "use_shadow"):
            ld.use_shadow = shadow
        ob = bpy.data.objects.new(nm, ld)
        bpy.context.collection.objects.link(ob)
        ob.location = loc
        ob.rotation_euler = (mathutils.Vector(tgt) - mathutils.Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        return ob

    _area("ST_Key",  (3.8, -5.2, 4.6), (0.0, 0.0, 1.3), 260.0, (1.00, 0.96, 0.90), 3.6, shadow=True)
    _area("ST_Fill", (-4.4, -4.0, 3.2), (0.0, 0.0, 1.3), 130.0, (0.94, 0.96, 1.00), 4.2, shadow=False)
    _area("ST_Rim",  (-2.2,  4.4, 4.2), (0.0, 0.0, 1.5), 145.0, (1.00, 0.95, 0.86), 3.0, shadow=False)
    return scene, turntable


def build_single_human(char_id: str, loc=(0, 0, 0), do_rig=True):
    """Construye UNO de los 24 personajes humanos usando su generador oficial original."""
    # Grupo lineup (8)
    lineup_specs = {
        "ElBrian": lambda: bl.make_char("ElBrian", loc, 1.00, 1.00, (0.48, 0.30, 0.19, 1), (0.09, 0.08, 0.07, 1), (0.90, 0.89, 0.86, 1), (0.34, 0.50, 0.70, 1), (0.78, 0.14, 0.16, 1), cap_col=(0.78, 0.13, 0.16, 1), cap_rot_z=0.92, crossbag=True, gold_chain=True, brow_tilt=(0.22, -0.28), sleeve_style="short", pants_style="shorts", torso_detail="crew_neck"),
        "ElKevin": lambda: bl.make_char("ElKevin", loc, 0.86, 1.22, (0.64, 0.44, 0.29, 1), (0.14, 0.10, 0.08, 1), (0.90, 0.72, 0.20, 1), (0.12, 0.13, 0.16, 1), (0.12, 0.13, 0.16, 1), cap_col=(0.18, 0.42, 0.74, 1), cap_rot_z=2.45, backpack=True, brow_tilt=(-0.22, 0.22), sleeve_style="short", pants_style="shorts", torso_detail="crew_neck"),
        "DonaLety": lambda: bl.make_char("DonaLety", loc, 1.06, 1.12, (0.60, 0.40, 0.26, 1), (0.15, 0.11, 0.09, 1), (0.56, 0.16, 0.24, 1), (0.16, 0.18, 0.26, 1), (0.14, 0.12, 0.11, 1), apron_col=(0.88, 0.84, 0.74, 1), bun=True, glasses=True, dishcloth=True, bangs=False, brow_tilt=(0.12, -0.14), sleeve_style="rolled", pants_style="skirt", torso_detail="crew_neck"),
        "Mama": lambda: bl.make_char("Mama", loc, 1.03, 1.04, (0.54, 0.35, 0.22, 1), (0.12, 0.08, 0.07, 1), (0.82, 0.46, 0.42, 1), (0.24, 0.26, 0.34, 1), (0.48, 0.34, 0.24, 1), apron_col=(0.34, 0.46, 0.26, 1), ponytail=True, bangs=False, brow_tilt=(0.06, -0.06), sleeve_style="rolled", pants_style="long", torso_detail="crew_neck"),
        "ElGuero": lambda: bl.make_char("ElGuero", loc, 1.10, 0.90, (0.88, 0.69, 0.54, 1), (0.46, 0.32, 0.18, 1), (0.06, 0.44, 0.24, 1), (0.20, 0.24, 0.30, 1), (0.84, 0.82, 0.78, 1), cap_col=(0.18, 0.18, 0.20, 1), cap_rot_z=-0.65, santos_jersey=True, brow_tilt=(0.14, -0.14), sleeve_style="short", pants_style="shorts"),
        "ElMike": lambda: bl.make_char("ElMike", loc, 1.12, 0.98, (0.09, 0.055, 0.038, 1), (0.03, 0.025, 0.025, 1), (0.78, 0.14, 0.16, 1), (0.12, 0.20, 0.38, 1), (0.90, 0.89, 0.86, 1), gold_chain=True, chivas_jersey=True, bangs=False, brow_tilt=(0.10, -0.14), sleeve_style="short", pants_style="shorts"),
        "LaChayo": lambda: bl.make_char("LaChayo", loc, 0.86, 1.50, (0.62, 0.42, 0.28, 1), (0.10, 0.08, 0.07, 1), (0.62, 0.30, 0.62, 1), (0.24, 0.24, 0.30, 1), (0.76, 0.28, 0.42, 1), ponytail=True, chubby=True, crooked_teeth=True, bangs=False, brow_tilt=(-0.06, 0.06), sleeve_style="puff", pants_style="long", torso_detail="crew_neck"),
        "LaValeria": lambda: bl.make_char("LaValeria", loc, 1.06, 0.90, (0.74, 0.52, 0.36, 1), (0.74, 0.14, 0.08, 1), (0.86, 0.22, 0.34, 1), (0.74, 0.52, 0.36, 1), (0.92, 0.90, 0.88, 1), ponytail=True, dress=True, glam=True, bangs=False, brow_tilt=(0.12, -0.16), sleeve_style="straps", pants_style="dress"),
    }
    nuevos5_specs = {
        "DonChepe": lambda: bn5.make_person("DonChepe", loc, 0.98, 1.00, (0.56, 0.36, 0.23, 1), (0.68, 0.66, 0.64, 1), (0.36, 0.42, 0.28, 1), (0.28, 0.24, 0.20, 1), (0.26, 0.18, 0.12, 1), mustache=True, hat_col=(0.56, 0.42, 0.26, 1), receding=True, sleeve_style="long", pants_style="long", torso_detail="collar_buttons", cuff_col=(0.28, 0.34, 0.22, 1)),
        "TioBeto": lambda: bn5.make_person("TioBeto", loc, 1.06, 1.32, (0.52, 0.34, 0.21, 1), (0.14, 0.10, 0.08, 1), (0.14, 0.34, 0.72, 1), (0.20, 0.22, 0.26, 1), (0.16, 0.16, 0.18, 1), mustache=True, belly=True, cap_col=(0.14, 0.34, 0.72, 1), sleeve_style="short", pants_style="long", torso_detail="polo_collar", cuff_col=(0.10, 0.26, 0.58, 1)),
        "AbueLupita": lambda: bn5.make_person("AbueLupita", loc, 0.84, 1.08, (0.60, 0.40, 0.26, 1), (0.86, 0.85, 0.82, 1), (0.60, 0.44, 0.68, 1), (0.24, 0.22, 0.28, 1), (0.30, 0.22, 0.18, 1), bun=True, long_hair=True, sleeve_style="long", pants_style="skirt", torso_detail="cardigan", cuff_col=(0.48, 0.34, 0.56, 1)),
        "ElSanti": lambda: bn5.make_person("ElSanti", loc, 0.86, 0.92, (0.88, 0.70, 0.56, 1), (0.36, 0.24, 0.14, 1), (0.24, 0.52, 0.74, 1), (0.72, 0.64, 0.46, 1), (0.88, 0.86, 0.82, 1), glasses=True, sleeve_style="short", pants_style="shorts", torso_detail="polo_collar", cuff_col=(0.18, 0.42, 0.62, 1)),
        "LaYuli": lambda: bn5.make_person("LaYuli", loc, 1.02, 0.94, (0.46, 0.29, 0.18, 1), (0.09, 0.08, 0.08, 1), (0.12, 0.12, 0.14, 1), (0.48, 0.50, 0.54, 1), (0.92, 0.90, 0.88, 1), long_hair=True, streak_col=(0.90, 0.26, 0.56, 1), sleeve_style="long", pants_style="long", torso_detail="jacket_open", cuff_col=(0.20, 0.20, 0.24, 1), inner_col=(0.90, 0.26, 0.56, 1.0)),
    }
    homeless_specs = {
        "DonBeto": lambda: bhb.make_homeless("DonBeto", loc, bhb.make_mat("S_DB", (0.52, 0.34, 0.22, 1)), bhb.make_mat("H_DB", (0.36, 0.34, 0.32, 1)), bhb.make_mat("B_S", (0.28, 0.36, 0.26, 1)), bhb.make_mat("B_P", (0.48, 0.44, 0.36, 1)), bhb.make_mat("B_Sh", (0.22, 0.18, 0.15, 1)), beard_mat=bhb.make_mat("H_DB2", (0.36, 0.34, 0.32, 1)), bottle=True, torso_w=0.62, torso_d=0.38, height=1.0, receding=True),
        "ElFlaco": lambda: bhb.make_homeless("ElFlaco", loc, bhb.make_mat("S_EF", (0.66, 0.46, 0.32, 1)), bhb.make_mat("H_EF", (0.10, 0.09, 0.09, 1)), bhb.make_mat("F_S", (0.34, 0.35, 0.37, 1)), bhb.make_mat("F_P", (0.18, 0.22, 0.28, 1)), bhb.make_mat("F_Sh", (0.25, 0.24, 0.23, 1)), beard_mat=bhb.make_mat("H_EF2", (0.10, 0.09, 0.09, 1)), hat_mat=bhb.make_mat("F_H", (0.22, 0.24, 0.22, 1)), torso_w=0.52, torso_d=0.30, height=0.97),
        "ElChuy": lambda: bhb.make_homeless("ElChuy", loc, bhb.make_mat("S_EC", (0.42, 0.27, 0.18, 1)), bhb.make_mat("H_EC", (0.24, 0.16, 0.10, 1)), bhb.make_mat("C_S", (0.56, 0.22, 0.20, 1)), bhb.make_mat("C_P", (0.28, 0.26, 0.24, 1)), bhb.make_mat("C_Sh", (0.18, 0.15, 0.12, 1)), beard_mat=bhb.make_mat("H_EC2", (0.24, 0.16, 0.10, 1)), cap_col=(0.24, 0.30, 0.38, 1.0), jacket_mat=bhb.make_mat("C_J", (0.30, 0.24, 0.18, 1)), cardboard=True, torso_w=0.64, torso_d=0.40, height=0.96),
        "ElGuicho": lambda: bhb.make_homeless("ElGuicho", loc, bhb.make_mat("S_EG", (0.52, 0.34, 0.22, 1)), bhb.make_mat("H_EG", (0.10, 0.09, 0.09, 1)), bhb.make_mat("G_S", (0.72, 0.58, 0.24, 1)), bhb.make_mat("G_P", (0.22, 0.20, 0.20, 1)), bhb.make_mat("G_Sh", (0.52, 0.24, 0.20, 1)), beard_mat=bhb.make_mat("H_EG2", (0.10, 0.09, 0.09, 1)), jacket_mat=bhb.make_mat("G_J", (0.18, 0.20, 0.22, 1)), bottle=True, torso_w=0.56, torso_d=0.34, height=1.02),
    }

    if char_id in lineup_specs:
        root = lineup_specs[char_id]()
    elif char_id in nuevos5_specs:
        root = nuevos5_specs[char_id]()
    elif char_id in bn7.BUILDERS_7:
        root = bn7.BUILDERS_7[char_id](loc)
    elif char_id in bs10.BUILDERS_SATIRICOS_10:
        root = bs10.BUILDERS_SATIRICOS_10[char_id](loc)
    elif char_id in homeless_specs:
        root = homeless_specs[char_id]()
    else:
        raise ValueError(f"Personaje desconocido: {char_id}")

    if do_rig:
        return rig_vivo.rig_vivo(root)
    return root


build_character = build_single_human


def build_single_animal(animal_id: str, loc=(0, 0, 0), do_rig=True):
    """Construye uno de los 6 animales oficiales con su generador original."""
    if animal_id == "Tyson_Pitbull":
        root = bn5.make_pitbull("Tyson_Pitbull", loc)
    elif animal_id == "Princesa_Chihuahua":
        root = bn5.make_chihuahua("Princesa_Chihuahua", loc)
    elif animal_id == "ElMicho":
        root = bpg.make_gato("ElMicho", loc, bpg.make_mat("G_Gr", (0.48, 0.50, 0.52, 1)), bpg.make_mat("G_Wh", (0.93, 0.90, 0.86, 1)), bpg.make_mat("G_DG", (0.24, 0.25, 0.27, 1)), bpg.make_mat("G_Bk", (0.06, 0.06, 0.07, 1)), bpg.make_mat("G_Pk", (0.85, 0.52, 0.54, 1)), tail_rot=(-0.35, 0, 0))
    elif animal_id == "LaManchitas":
        root = bpg.make_gato("LaManchitas", loc, bpg.make_mat("M_Wh", (0.93, 0.90, 0.86, 1)), bpg.make_mat("M_Or", (0.86, 0.46, 0.16, 1)), bpg.make_mat("M_Ch", (0.14, 0.14, 0.16, 1)), bpg.make_mat("M_Bk", (0.06, 0.06, 0.07, 1)), bpg.make_mat("M_Pk", (0.85, 0.52, 0.54, 1)), tail_rot=(-0.55, 0, 0))
    elif animal_id == "ElSolovino":
        root = bpg.make_perro("ElSolovino", loc, (0.34, 0.76, 0.32), 0.38, bpg.make_mat("S_Br", (0.52, 0.34, 0.19, 1)), bpg.make_mat("S_DB", (0.28, 0.18, 0.10, 1)), bpg.make_mat("S_Bk", (0.06, 0.06, 0.07, 1)), bpg.make_mat("S_Ey", (0.06, 0.06, 0.07, 1)), ear_style="floppy", tail_rot=(-0.55, 0, 0))
    elif animal_id == "ElPrieto":
        root = bpg.make_perro("ElPrieto", loc, (0.38, 0.76, 0.34), 0.36, bpg.make_mat("P_Ch", (0.14, 0.14, 0.16, 1)), bpg.make_mat("P_Tn", (0.68, 0.44, 0.22, 1)), bpg.make_mat("P_Bk", (0.06, 0.06, 0.07, 1)), bpg.make_mat("P_Ey", (0.06, 0.06, 0.07, 1)), ear_style="cuatro_ojos", tail_rot=(-0.60, 0, 0))
    else:
        raise ValueError(f"Animal desconocido: {animal_id}")

    if do_rig:
        return rig_animal.rig_animal(root)
    return root


def char_height(root_obj) -> float:
    """Devuelve altura total real en metros (suelo hasta coronilla/gorra) para encuadre proporcional."""
    max_z = 0.0
    for o in [root_obj] + list(root_obj.children_recursive):
        if o.type == "MESH" and not o.hide_render and o.data and len(o.data.vertices) > 0:
            for c in o.bound_box:
                w = o.matrix_world @ mathutils.Vector(c)
                if w.z > max_z:
                    max_z = w.z
    return max(0.5, max_z - root_obj.location.z)


def head_center_world(root_obj) -> mathutils.Vector:
    """Devuelve el centro de la cabeza en coordenadas de mundo."""
    nm = root_obj.name
    h_ob = bpy.data.objects.get(f"{nm}_head")
    if h_ob:
        return h_ob.matrix_world.translation.copy()
    return root_obj.location + mathutils.Vector((0.0, 0.0, char_height(root_obj) * 0.80))


def verify_head_parenting(rig) -> list:
    """Verifica que TODA geometría de cabello, gorra, gorro, sombrero y lentes esté vinculada a pHead."""
    nm = rig["root"].name
    phead = rig["head"]
    issues = []
    # Verificar que no existan objetos sin prefijo (como el antiguo bug 'Sphere')
    for o in bpy.data.objects:
        if o.name.startswith("Sphere"):
            issues.append(f"Objeto huérfano sin prefijo detectado: {o.name}")
    # Verificar que toda pieza de cabeza cuelgue de pHead
    head_kw = ("_hair", "_bg_", "_bun", "_hSide", "_pony", "_stk", "_cap", "_hat", "_gL", "_gR", "_gB", "_gArm", "_vis", "_brim", "_crown")
    for o in rig["root"].children_recursive:
        if any(k in o.name for k in head_kw):
            # Subir cadena de padres hasta encontrar pHead
            cur = o.parent
            found = False
            while cur is not None:
                if cur == phead:
                    found = True
                    break
                cur = cur.parent
            if not found:
                issues.append(f"{o.name} NO está vinculado a {phead.name} (parent={o.parent.name if o.parent else None})")
    return issues

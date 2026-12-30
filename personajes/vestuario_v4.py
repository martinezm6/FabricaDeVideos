"""
Sistema modular profundo de vestuario v4.0 para "El Brian".
Implementa los 24 outfits completos de referencia (4 Brayan, 4 Kevin, 4 Valeria,
4 La Yuli, 2 El Mike, 2 El Güero, 2 Ximena, 2 La Chayo) + variantes cotidianas extra
(ropa_casa, lluvia, elegante, disfraz_superheroe), 100% compatibles con rig_vivo.py v2.1,
cabeza_accesorios.py y variantes_ropa.restaurar_ropa_base().

Todas las piezas temporales llevan el prefijo `{nm}_varov_` para restauracion instantanea.
Los estampados utilizan Shader Nodes procedurales (cero dependencia de UVs externos) +
capas geometricas low-poly/mid-poly facetadas con bevel suave.
"""

import json
import math
import sys
from pathlib import Path
import bpy
import bmesh

HERE = Path(__file__).parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import cabeza_accesorios as cab
import ropa_y_mangas as rm

ROOT = Path(__file__).resolve().parent.parent

# ---------------------------------------------------------------------------
# 1. CATALOGO MAESTRO DE LOS 24 OUTFITS DE REFERENCIA + COTIDIANOS EXTRA
# ---------------------------------------------------------------------------
OUTFITS_24 = {
    # === BRAYAN (ElBrian) — 4 OUTFITS ===
    "bryan_01": {
        "id": "bryan_01", "personaje": "ElBrian", "nombre": "Sudadera Doodle + Jeans Desgarrados",
        "categoria": "urbano_callejero",
        "colores": ["blanco", "multicolor", "rojo", "azul_claro"],
        "prendas": ["sudadera_capucha_blanca_doodle", "jeans_claros_desgarrados", "boxer_banda_roja"],
        "accesorios": ["gorra_roja_frente", "cinturon_brillante", "correa_cruzada_negra"],
        "calzado": "tenis_rojo_blanco",
        "peinado_compatible": "cabello_base_bajo_gorra",
        "visibilidad_gorra_base": False,
        "estado": "IMPLEMENTADO_V4",
        "imagen_referencia": "catalogo_vestuario/hoja_ElBrian.png",
    },
    "bryan_02": {
        "id": "bryan_02", "personaje": "ElBrian", "nombre": "Jersey Basquetbol Rojo + Gorra Atras",
        "categoria": "urbano_deportivo",
        "colores": ["rojo", "negro", "blanco"],
        "prendas": ["jersey_basquet_rojo", "playera_negra_interior", "pantalon_negro"],
        "accesorios": ["gorra_negra_atras_visera_roja", "lentes_oscuros", "reloj_negro"],
        "calzado": "tenis_rojo_negro_blanco",
        "peinado_compatible": "cabello_base_bajo_gorra",
        "visibilidad_gorra_base": False,
        "estado": "IMPLEMENTADO_V4",
        "imagen_referencia": "catalogo_vestuario/hoja_ElBrian.png",
    },
    "bryan_03": {
        "id": "bryan_03", "personaje": "ElBrian", "nombre": "Conjunto Geometrico Multicolor + Capucha",
        "categoria": "deportivo_urbano",
        "colores": ["amarillo", "azul", "rojo", "blanco", "naranja"],
        "prendas": ["sudadera_rayos_multicolor", "pants_rayos_multicolor", "capucha_puesta"],
        "accesorios": ["gorra_bajo_capucha", "lentes_oscuros_grandes", "bolsa_cruzada_negra"],
        "calzado": "tenis_naranja_blanco",
        "peinado_compatible": "cabello_oculto_capucha",
        "visibilidad_gorra_base": False,
        "estado": "IMPLEMENTADO_V4",
        "imagen_referencia": "catalogo_vestuario/hoja_ElBrian.png",
    },
    "bryan_04": {
        "id": "bryan_04", "personaje": "ElBrian", "nombre": "Chamarra Blanca + Jeans Rotos + Gorra Blanca",
        "categoria": "urbano_callejero",
        "colores": ["blanco", "azul_marino", "mezclilla_clara", "rojo"],
        "prendas": ["chamarra_blanca_abierta", "playera_deportiva_marino", "jeans_desgarrados_oscuros"],
        "accesorios": ["gorra_blanca", "cadena_plateada", "bolsa_cruzada_cuadros"],
        "calzado": "tenis_blanco_rojo",
        "peinado_compatible": "cabello_base_bajo_gorra",
        "visibilidad_gorra_base": False,
        "estado": "IMPLEMENTADO_V4",
        "imagen_referencia": "catalogo_vestuario/hoja_ElBrian.png",
    },

    # === KEVIN (ElKevin) — 4 OUTFITS ===
    "kevin_01": {
        "id": "kevin_01", "personaje": "ElKevin", "nombre": "Sudadera Camuflaje Azul/Rosa Tiburon",
        "categoria": "urbano_streetwear",
        "colores": ["azul", "rosa", "negro", "naranja"],
        "prendas": ["sudadera_camo_azul_rosa_tiburon", "pantalon_negro_roturas"],
        "accesorios": ["gorra_negra", "lentes_oscuros"],
        "calzado": "tenis_negro_azul_naranja",
        "peinado_compatible": "cabello_base_bajo_gorra",
        "visibilidad_gorra_base": False,
        "estado": "IMPLEMENTADO_V4",
        "imagen_referencia": "catalogo_vestuario/hoja_ElKevin.png",
    },
    "kevin_02": {
        "id": "kevin_02", "personaje": "ElKevin", "nombre": "Conjunto Monograma Blanco y Negro",
        "categoria": "urbano_streetwear",
        "colores": ["negro", "blanco", "rojo"],
        "prendas": ["sudadera_monograma_bn", "pants_monograma_bn"],
        "accesorios": ["gorra_blanca"],
        "calzado": "tenis_negro_blanco_rojo",
        "peinado_compatible": "cabello_base_bajo_gorra",
        "visibilidad_gorra_base": False,
        "estado": "IMPLEMENTADO_V4",
        "imagen_referencia": "catalogo_vestuario/hoja_ElKevin.png",
    },
    "kevin_03": {
        "id": "kevin_03", "personaje": "ElKevin", "nombre": "Conjunto Cafe Detalles Verde/Rojo",
        "categoria": "urbano_lujo_barrio",
        "colores": ["cafe", "verde", "rojo", "beige", "dorado"],
        "prendas": ["chamarra_cafe_franjas_vr", "pants_cafe_franjas_vr"],
        "accesorios": ["gorra_beige", "lentes_tintados", "collar_perlas", "reloj_dorado", "bolsa_cruzada_negra"],
        "calzado": "tenis_blanco_verde_rojo",
        "peinado_compatible": "cabello_base_bajo_gorra",
        "visibilidad_gorra_base": False,
        "estado": "IMPLEMENTADO_V4",
        "imagen_referencia": "catalogo_vestuario/hoja_ElKevin.png",
    },
    "kevin_04": {
        "id": "kevin_04", "personaje": "ElKevin", "nombre": "Conjunto Beige y Negro Monograma",
        "categoria": "urbano_streetwear",
        "colores": ["beige", "negro", "gris"],
        "prendas": ["sudadera_beige_panel_negro", "pants_beige_monograma"],
        "accesorios": ["gorra_negra"],
        "calzado": "tenis_negro_gris",
        "peinado_compatible": "cabello_base_bajo_gorra",
        "visibilidad_gorra_base": False,
        "estado": "IMPLEMENTADO_V4",
        "imagen_referencia": "catalogo_vestuario/hoja_ElKevin.png",
    },

    # === VALERIA (LaValeria) — 4 OUTFITS ===
    "valeria_01": {
        "id": "valeria_01", "personaje": "LaValeria", "nombre": "Conjunto Deportivo Rosa + Mono Grande",
        "categoria": "fresa_deportivo",
        "colores": ["rosa", "blanco"],
        "prendas": ["chamarra_deportiva_rosa", "pants_holgados_rosa"],
        "accesorios": ["mono_grande_rosa_blanco", "bolsa_blanca"],
        "calzado": "tenis_blanco_rosa",
        "peinado_compatible": "pelirrojo_suelto_con_mono",
        "visibilidad_gorra_base": False,
        "estado": "IMPLEMENTADO_V4",
        "imagen_referencia": "catalogo_vestuario/hoja_LaValeria.png",
    },
    "valeria_02": {
        "id": "valeria_02", "personaje": "LaValeria", "nombre": "Jersey Deportivo + Gorra Rosa + Pants Holgados",
        "categoria": "fresa_urbano",
        "colores": ["rosa", "blanco", "azul_marino", "gris"],
        "prendas": ["jersey_deportivo_rosa_blanco", "pantalon_holgado_claro"],
        "accesorios": ["gorra_rosa"],
        "calzado": "tenis_blanco_rosa",
        "peinado_compatible": "pelirrojo_bajo_gorra",
        "visibilidad_gorra_base": False,
        "estado": "IMPLEMENTADO_V4",
        "imagen_referencia": "catalogo_vestuario/hoja_LaValeria.png",
    },
    "valeria_03": {
        "id": "valeria_03", "personaje": "LaValeria", "nombre": "Sueter Lila + Falda Cuadros + Calcetas Largas",
        "categoria": "preppy_fresa",
        "colores": ["lila", "cuadros_rosa_morado", "blanco", "negro"],
        "prendas": ["sueter_lila_manga_larga", "falda_cuadros_lila", "calcetas_largas_blancas"],
        "accesorios": ["collar_perlas", "bolsa_blanca"],
        "calzado": "zapatos_negros_plataforma",
        "peinado_compatible": "pelirrojo_suelto",
        "visibilidad_gorra_base": False,
        "estado": "IMPLEMENTADO_V4",
        "imagen_referencia": "catalogo_vestuario/hoja_LaValeria.png",
    },
    "valeria_04": {
        "id": "valeria_04", "personaje": "LaValeria", "nombre": "Chamarra Deportiva Roja + Cargo + Cangurera",
        "categoria": "urbano_fresa",
        "colores": ["rojo", "oliva", "negro", "blanco"],
        "prendas": ["chamarra_deportiva_roja", "pantalon_cargo_oliva"],
        "accesorios": ["cangurera_negra", "lentes_oscuros_pequenos"],
        "calzado": "tenis_blanco_rojo",
        "peinado_compatible": "pelirrojo_suelto",
        "visibilidad_gorra_base": False,
        "estado": "IMPLEMENTADO_V4",
        "imagen_referencia": "catalogo_vestuario/hoja_LaValeria.png",
    },

    # === LA YULI (LaYuli) — 4 OUTFITS (Y2K) ===
    "yuli_01": {
        "id": "yuli_01", "personaje": "LaYuli", "nombre": "Y2K Gorro Afelpado + Sudadera Rosa + Cargo Turquesa",
        "categoria": "y2k_urbano",
        "colores": ["crema", "rosa", "amarillo_neon", "turquesa", "blanco"],
        "prendas": ["sudadera_rosa_mariposa_neon", "pantalon_cargo_turquesa", "calentadores_rosas"],
        "accesorios": ["gorro_afelpado_crema", "audifonos_blancos_cuello"],
        "calzado": "tenis_plataforma_blancos",
        "peinado_compatible": "negro_mechon_rosa_bajo_gorro",
        "visibilidad_gorra_base": False,
        "estado": "IMPLEMENTADO_V4",
        "imagen_referencia": "catalogo_vestuario/hoja_LaYuli.png",
    },
    "yuli_02": {
        "id": "yuli_02", "personaje": "LaYuli", "nombre": "Y2K Playera Grafica + Falda Cuadros + Trenzas",
        "categoria": "y2k_alternativo",
        "colores": ["negro", "rojo", "verde", "rosa", "blanco"],
        "prendas": ["playera_negra_corazon_alas", "falda_cuadros_escoces", "calcetas_largas_blancas"],
        "accesorios": ["trenzas_gemelas_mechon_rosa", "lentes_oscuros_delgados", "pulsera_estoperoles"],
        "calzado": "plataforma_negra_chunky",
        "peinado_compatible": "trenzas_y2k",
        "visibilidad_gorra_base": False,
        "estado": "IMPLEMENTADO_V4",
        "imagen_referencia": "catalogo_vestuario/hoja_LaYuli.png",
    },
    "yuli_03": {
        "id": "yuli_03", "personaje": "LaYuli", "nombre": "Y2K Conjunto Velour Rosa + Gorra + Bolsa Crema",
        "categoria": "y2k_deportivo",
        "colores": ["rosa", "blanco", "gris", "crema"],
        "prendas": ["chamarra_velour_rosa_cuello_leopardo", "pants_velour_rosa_estrella"],
        "accesorios": ["gorra_rosa_gris", "lentes_armazon_negro", "bolsa_hombro_crema"],
        "calzado": "tenis_rosa_blanco",
        "peinado_compatible": "negro_mechon_rosa_bajo_gorra",
        "visibilidad_gorra_base": False,
        "estado": "IMPLEMENTADO_V4",
        "imagen_referencia": "catalogo_vestuario/hoja_LaYuli.png",
    },
    "yuli_04": {
        "id": "yuli_04", "personaje": "LaYuli", "nombre": "Y2K Playera Negra + Baggy Jeans + Cadenas + Gorra Cuadros",
        "categoria": "y2k_alternativo",
        "colores": ["negro", "gris_acido", "rojo", "plateado"],
        "prendas": ["playera_negra_alas_cruz", "jeans_amplios_acido"],
        "accesorios": ["gorra_cuadros_roja", "cinturon_cadenas_plateadas", "munequera_cuadros"],
        "calzado": "tenis_rojo_negro_blanco",
        "peinado_compatible": "negro_mechon_rosa_bajo_gorra",
        "visibilidad_gorra_base": False,
        "estado": "IMPLEMENTADO_V4",
        "imagen_referencia": "catalogo_vestuario/hoja_LaYuli.png",
    },

    # === EL MIKE (ElMike) — 2 OUTFITS ===
    "mike_01": {
        "id": "mike_01", "personaje": "ElMike", "nombre": "Uniforme Futbol Verde #10 + Brazalete Capitan",
        "categoria": "deportivo_futbol",
        "colores": ["verde", "negro", "blanco", "amarillo"],
        "prendas": ["jersey_futbol_verde_10", "shorts_negros_10", "calcetas_futbol_verdes"],
        "accesorios": ["brazalete_capitan_amarillo"],
        "calzado": "tachones_negros",
        "peinado_compatible": "cabello_base",
        "visibilidad_gorra_base": False,
        "estado": "IMPLEMENTADO_V4",
        "imagen_referencia": "catalogo_vestuario/hoja_ElMike.png",
    },
    "mike_02": {
        "id": "mike_02", "personaje": "ElMike", "nombre": "Conjunto Deportivo Verde Lineas Doradas + Silbato",
        "categoria": "deportivo_entrenador",
        "colores": ["verde_oscuro", "dorado", "blanco", "amarillo"],
        "prendas": ["chamarra_deportiva_verde_dorado", "pants_verde_dorado"],
        "accesorios": ["silbato_amarillo_cordon"],
        "calzado": "tenis_blancos",
        "peinado_compatible": "cabello_base",
        "visibilidad_gorra_base": False,
        "estado": "IMPLEMENTADO_V4",
        "imagen_referencia": "catalogo_vestuario/hoja_ElMike.png",
    },

    # === EL GÜERO (ElGuero) — 2 OUTFITS ===
    "guero_01": {
        "id": "guero_01", "personaje": "ElGuero", "nombre": "Playera Naranja Robot + Gorra Atras + Mezclilla Parches",
        "categoria": "inventor_casual",
        "colores": ["naranja", "mezclilla", "rojo", "azul", "blanco"],
        "prendas": ["playera_naranja_robot", "jeans_parches_herramientas"],
        "accesorios": ["gorra_naranja_atras", "mini_llaves_bolsillo"],
        "calzado": "tenis_naranja_blanco",
        "peinado_compatible": "cabello_rubio_bajo_gorra",
        "visibilidad_gorra_base": False,
        "estado": "IMPLEMENTADO_V4",
        "imagen_referencia": "catalogo_vestuario/hoja_ElGuero.png",
    },
    "guero_02": {
        "id": "guero_02", "personaje": "ElGuero", "nombre": "Camisa Cuadros Abierta + Cargo Beige + Lapiz",
        "categoria": "inventor_taller",
        "colores": ["azul", "naranja", "crema", "beige_caqui"],
        "prendas": ["camisa_cuadros_abierta", "playera_crema_herramientas", "pantalon_cargo_beige"],
        "accesorios": ["lapiz_en_oreja"],
        "calzado": "tenis_azul_blanco",
        "peinado_compatible": "cabello_rubio_sin_gorra",
        "visibilidad_gorra_base": False,
        "estado": "IMPLEMENTADO_V4",
        "imagen_referencia": "catalogo_vestuario/hoja_ElGuero.png",
    },

    # === XIMENA (Ximena) — 2 OUTFITS ===
    "ximena_01": {
        "id": "ximena_01", "personaje": "Ximena", "nombre": "Overol Mezclilla Espacial + Playera Rayas",
        "categoria": "escolar_creativo",
        "colores": ["mezclilla_oscura", "turquesa", "blanco", "amarillo", "naranja"],
        "prendas": ["overol_mezclilla_parches_espacio", "playera_rayas_turquesa_blanco"],
        "accesorios": ["lentes_redondos_turquesa", "pasadores_rayo_amarillos"],
        "calzado": "tenis_amarillo_blanco",
        "peinado_compatible": "cabello_base_pasadores",
        "visibilidad_gorra_base": False,
        "estado": "IMPLEMENTADO_V4",
        "imagen_referencia": "catalogo_vestuario/hoja_Ximena.png",
    },
    "ximena_02": {
        "id": "ximena_02", "personaje": "Ximena", "nombre": "Impermeable Amarillo + Mochila + Botas de Lluvia",
        "categoria": "lluvia",
        "colores": ["amarillo", "turquesa", "mezclilla_oscura", "menta", "naranja"],
        "prendas": ["impermeable_amarillo_capucha", "jeans_cargo_doblados"],
        "accesorios": ["lentes_redondos_turquesa", "mochila_turquesa", "libreta_naranja_bolsillo"],
        "calzado": "botas_lluvia_menta_gotas",
        "peinado_compatible": "cabello_bajo_capucha_lluvia",
        "visibilidad_gorra_base": False,
        "estado": "IMPLEMENTADO_V4",
        "imagen_referencia": "catalogo_vestuario/hoja_Ximena.png",
    },

    # === LA CHAYO (LaChayo) — 2 OUTFITS ===
    "chayo_01": {
        "id": "chayo_01", "personaje": "LaChayo", "nombre": "Jersey Beisbol Rojo + Cargo Azul + Bolsa Organizadora",
        "categoria": "emprendedora_urbana",
        "colores": ["rojo", "crema", "azul", "amarillo", "negro"],
        "prendas": ["jersey_beisbol_rojo_estrellas", "pantalon_cargo_azul_holgado"],
        "accesorios": ["chongos_dobles_monos_rojos", "bolsa_cruzada_organizadora", "pulseras_colores"],
        "calzado": "tenis_rojo_blanco",
        "peinado_compatible": "chongos_gemelos_chayo",
        "visibilidad_gorra_base": False,
        "estado": "IMPLEMENTADO_V4",
        "imagen_referencia": "catalogo_vestuario/hoja_LaChayo.png",
    },
    "chayo_02": {
        "id": "chayo_02", "personaje": "LaChayo", "nombre": "Chamarra Deportiva Azul Estrellas + Pants Rojo",
        "categoria": "deportivo_lider",
        "colores": ["azul", "rojo", "blanco"],
        "prendas": ["chamarra_varsity_azul_estrellas", "playera_blanca", "pants_rojo_rayas_blancas"],
        "accesorios": ["chongos_dobles_monos_rojos"],
        "calzado": "tenis_azul_blanco",
        "peinado_compatible": "chongos_gemelos_chayo",
        "visibilidad_gorra_base": False,
        "estado": "IMPLEMENTADO_V4",
        "imagen_referencia": "catalogo_vestuario/hoja_LaChayo.png",
    },
}

# Variantes cotidianas adicionales universales (complementan las 8 de variantes_ropa.py)
VARIANTES_COTIDIANAS_EXTRA = {
    "ropa_casa":          {"nombre": "Ropa de Casa Comoda",       "shirt": (0.78, 0.76, 0.70, 1.0), "pants": (0.36, 0.40, 0.46, 1.0), "shoe": (0.28, 0.30, 0.34, 1.0), "sleeves": "short", "long_pants": False},
    "lluvia":             {"nombre": "Impermeable de Lluvia",     "shirt": (0.96, 0.78, 0.10, 1.0), "pants": (0.20, 0.28, 0.42, 1.0), "shoe": (0.22, 0.62, 0.56, 1.0), "sleeves": "long",  "long_pants": True,  "hood": True},
    "elegante":           {"nombre": "Traje / Vestido Elegante",  "shirt": (0.12, 0.14, 0.22, 1.0), "pants": (0.10, 0.11, 0.16, 1.0), "shoe": (0.06, 0.06, 0.07, 1.0), "sleeves": "long",  "long_pants": True,  "tie": True},
    "disfraz_superheroe": {"nombre": "Disfraz Superheroe Barrio", "shirt": (0.14, 0.30, 0.82, 1.0), "pants": (0.82, 0.14, 0.16, 1.0), "shoe": (0.86, 0.16, 0.16, 1.0), "sleeves": "short", "long_pants": True,  "cape": True},
}


# ---------------------------------------------------------------------------
# 2. MATERIALES PROCEDURALES CON ESTAMPADOS REALES (Blender 5.3.1 Shader Nodes)
# ---------------------------------------------------------------------------
def _mat_solid(name, col, rough=0.82, met=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = col
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = met
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def _mat_pattern(name, kind, colors, scale=14.0, rough=0.84):
    """Genera materiales procedurales con estampados nitidos (cuadros, camo, monograma, rayos, doodle, rayas)."""
    m = bpy.data.materials.get(name)
    if m is not None:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = rough
    tc = nt.nodes.new("ShaderNodeTexCoord")

    if kind == "doodle":
        # Fondo blanco con manchas/formas de colores vivos (sudadera bryan_01)
        vor = nt.nodes.new("ShaderNodeTexVoronoi")
        vor.inputs["Scale"].default_value = scale
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.interpolation = "CONSTANT"
        el = cr.color_ramp.elements
        el[0].position = 0.0;  el[0].color = colors[1]
        el[1].position = 0.18; el[1].color = colors[2]
        e2 = cr.color_ramp.elements.new(0.32); e2.color = colors[3]
        e3 = cr.color_ramp.elements.new(0.46); e3.color = colors[4]
        e4 = cr.color_ramp.elements.new(0.56); e4.color = colors[0]  # fondo blanco dominante
        nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
        nt.links.new(vor.outputs["Distance"], cr.inputs["Fac"])
        nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])

    elif kind == "lightning":
        # Bloques geometricos multicolor tipo rayo (bryan_03)
        wav = nt.nodes.new("ShaderNodeTexWave")
        wav.wave_type = "BANDS"
        wav.bands_direction = "DIAGONAL"
        wav.wave_profile = "SAW"
        wav.inputs["Scale"].default_value = scale
        wav.inputs["Distortion"].default_value = 4.2
        wav.inputs["Detail"].default_value = 1.0
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.interpolation = "CONSTANT"
        el = cr.color_ramp.elements
        el[0].position = 0.0;  el[0].color = colors[0]
        el[1].position = 0.25; el[1].color = colors[1]
        e2 = cr.color_ramp.elements.new(0.50); e2.color = colors[2]
        e3 = cr.color_ramp.elements.new(0.75); e3.color = colors[3]
        nt.links.new(tc.outputs["Object"], wav.inputs["Vector"])
        nt.links.new(wav.outputs["Fac"], cr.inputs["Fac"])
        nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])

    elif kind == "camo_split":
        # Camuflaje azul (izquierda X<0) y rosa (derecha X>=0) para kevin_01!
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = 0.0
        noi = nt.nodes.new("ShaderNodeTexNoise")
        noi.inputs["Scale"].default_value = scale
        noi.inputs["Detail"].default_value = 2.0
        crL = nt.nodes.new("ShaderNodeValToRGB"); crL.color_ramp.interpolation = "CONSTANT"
        crL.color_ramp.elements[0].position = 0.0; crL.color_ramp.elements[0].color = colors[0]
        crL.color_ramp.elements[1].position = 0.45; crL.color_ramp.elements[1].color = colors[1]
        crL.color_ramp.elements.new(0.68).color = colors[2]
        crR = nt.nodes.new("ShaderNodeValToRGB"); crR.color_ramp.interpolation = "CONSTANT"
        crR.color_ramp.elements[0].position = 0.0; crR.color_ramp.elements[0].color = colors[3]
        crR.color_ramp.elements[1].position = 0.45; crR.color_ramp.elements[1].color = colors[4]
        crR.color_ramp.elements.new(0.68).color = colors[5]
        mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
        nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
        nt.links.new(sep.outputs["X"], gt.inputs[0])
        nt.links.new(tc.outputs["Object"], noi.inputs["Vector"])
        nt.links.new(noi.outputs["Fac"], crL.inputs["Fac"])
        nt.links.new(noi.outputs["Fac"], crR.inputs["Fac"])
        nt.links.new(gt.outputs["Value"], mix.inputs["Factor"])
        nt.links.new(crL.outputs["Color"], mix.inputs["A"])
        nt.links.new(crR.outputs["Color"], mix.inputs["B"])
        nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])

    elif kind == "monogram":
        # Patron repetitivo tipo monograma (kevin_02, kevin_03, kevin_04)
        chk = nt.nodes.new("ShaderNodeTexChecker")
        chk.inputs["Scale"].default_value = scale
        chk.inputs["Color1"].default_value = colors[0]
        chk.inputs["Color2"].default_value = colors[1]
        nt.links.new(tc.outputs["Object"], chk.inputs["Vector"])
        nt.links.new(chk.outputs["Color"], bsdf.inputs["Base Color"])

    elif kind == "plaid":
        # Cuadros escoceses / camisa de franela (valeria_03, yuli_02, yuli_04 gorra, guero_02)
        brk = nt.nodes.new("ShaderNodeTexBrick")
        brk.offset = 0.0
        brk.inputs["Scale"].default_value = scale
        brk.inputs["Mortar Size"].default_value = 0.14
        brk.inputs["Color1"].default_value = colors[0]
        brk.inputs["Color2"].default_value = colors[1]
        brk.inputs["Mortar"].default_value = colors[2]
        nt.links.new(tc.outputs["Object"], brk.inputs["Vector"])
        nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])

    elif kind == "stripes_h":
        wav = nt.nodes.new("ShaderNodeTexWave")
        wav.wave_type = "BANDS"
        wav.bands_direction = "Z"
        wav.inputs["Scale"].default_value = scale
        cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation = "CONSTANT"
        cr.color_ramp.elements[0].position = 0.0; cr.color_ramp.elements[0].color = colors[0]
        cr.color_ramp.elements[1].position = 0.5; cr.color_ramp.elements[1].color = colors[1]
        nt.links.new(tc.outputs["Object"], wav.inputs["Vector"])
        nt.links.new(wav.outputs["Fac"], cr.inputs["Fac"])
        nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])

    elif kind == "soccer_geo":
        vor = nt.nodes.new("ShaderNodeTexVoronoi")
        vor.feature = "F1"
        vor.inputs["Scale"].default_value = scale
        cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation = "CONSTANT"
        cr.color_ramp.elements[0].position = 0.0; cr.color_ramp.elements[0].color = colors[0]
        cr.color_ramp.elements[1].position = 0.52; cr.color_ramp.elements[1].color = colors[1]
        nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
        nt.links.new(vor.outputs["Distance"], cr.inputs["Fac"])
        nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])

    elif kind == "acid_denim":
        noi = nt.nodes.new("ShaderNodeTexNoise")
        noi.inputs["Scale"].default_value = scale
        noi.inputs["Detail"].default_value = 5.0
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].position = 0.35; cr.color_ramp.elements[0].color = colors[0]
        cr.color_ramp.elements[1].position = 0.70; cr.color_ramp.elements[1].color = colors[1]
        nt.links.new(tc.outputs["Object"], noi.inputs["Vector"])
        nt.links.new(noi.outputs["Fac"], cr.inputs["Fac"])
        nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


# ---------------------------------------------------------------------------
# 3. HELPERS GEOMETRICOS ANCLADOS A PIVOTES DE rig_vivo
# ---------------------------------------------------------------------------
def _pivots(root_obj):
    p = rm._get_pivots(root_obj)
    p["pHead"] = bpy.data.objects.get(f"{root_obj.name}_pHead")
    return p


def _box(root_obj, piv, tag, size, root_loc, mat, rot=(0.0, 0.0, 0.0), bw=0.02):
    nm = root_obj.name
    return rm._place_on_pivot(f"{nm}_varov_{tag}", size, root_loc, mat, piv, root_obj, rot=rot, bw=bw)


def _ico(root_obj, piv, tag, radius, root_loc, mat, scale=(1.0, 1.0, 1.0), subdiv=2):
    nm = root_obj.name
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=radius)
    if scale != (1.0, 1.0, 1.0):
        bmesh.ops.scale(bm, vec=scale, verts=bm.verts)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(f"{nm}_varov_{tag}")
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(f"{nm}_varov_{tag}", me)
    bpy.context.collection.objects.link(ob)
    if piv is not None:
        pr = rm._pivot_in_root(piv, root_obj)
        ob.location = (root_loc[0] - pr[0], root_loc[1] - pr[1], root_loc[2] - pr[2])
        ob.parent = piv
    else:
        ob.location = root_loc
        ob.parent = root_obj
    ob.data.materials.append(mat)
    return ob


def _head_center_root(root_obj):
    """Devuelve el centro exacto de la cabeza en espacio local de root_obj (build_lineup / bn5 / bn7)."""
    is_h = (bpy.data.objects.get(f"{root_obj.name}_belt") is not None)
    return (0.0, 0.0, 1.84 if is_h else 2.22), (0.35 if is_h else 0.40)


def _add_custom_cap(root_obj, piv_head, mat_cap, mat_brim=None, rot_z=0.0, tag="cap"):
    """Construye una gorra completa de 6 paneles con copa, boton y visera curva anclada a pHead."""
    hc, hr = _head_center_root(root_obj)
    pr = rm._pivot_in_root(piv_head, root_obj) if piv_head else (0.0, 0.0, 0.0)
    loc_h = (hc[0] - pr[0], hc[1] - pr[1], hc[2] - pr[2])
    # Ocultar hair_top base para evitar clipping con la copa de la gorra nueva
    ht = bpy.data.objects.get(f"{root_obj.name}_hair_top")
    if ht is not None:
        ht.hide_viewport = True
        ht.hide_render = True
    grp = cab.build_baseball_cap(
        piv_head or root_obj,
        f"{root_obj.name}_varov_{tag}",
        cap_col=(0.8, 0.2, 0.2, 1.0),
        head_center=loc_h, head_r=hr,
        cap_rot_z=rot_z, tilt_x=-0.04, tilt_y=0.04,
    )
    mb = mat_brim or mat_cap
    for ch in grp.children_recursive:
        if ch.type == "MESH" and ch.data.materials:
            if "vis" in ch.name or "brim" in ch.name:
                ch.data.materials[0] = mb
            elif "crown" in ch.name:
                ch.data.materials[0] = mat_cap
    return grp


def _add_shades(root_obj, piv_head, col_lens=(0.05, 0.05, 0.06, 1.0), col_frame=(0.08, 0.08, 0.09, 1.0), big=False, round_teal=False):
    m_l = _mat_solid(f"V4_Lens_{int(col_lens[0]*100)}_{int(col_lens[2]*100)}", col_lens, 0.14, 0.25)
    m_f = _mat_solid(f"V4_Frm_{int(col_frame[0]*100)}_{int(col_frame[1]*100)}", col_frame, 0.35, 0.2)
    z = 2.26
    y = -0.445
    if round_teal:
        for s, sx in (("L", -0.155), ("R", 0.155)):
            _box(root_obj, piv_head, f"shF_{s}", (0.19, 0.032, 0.18), (sx, y, z), m_f, bw=0.052)
            _box(root_obj, piv_head, f"shG_{s}", (0.13, 0.040, 0.12), (sx, y - 0.005, z), _mat_solid("V4_GlassClr", (0.78, 0.92, 0.95, 1.0), 0.10, 0.0), bw=0.032)
        _box(root_obj, piv_head, "shBr", (0.10, 0.032, 0.032), (0.0, y, z + 0.02), m_f, bw=0.008)
    else:
        w = 0.21 if big else 0.18
        h = 0.15 if big else 0.11
        for s, sx in (("L", -0.16), ("R", 0.16)):
            _box(root_obj, piv_head, f"shF_{s}", (w + 0.024, 0.035, h + 0.024), (sx, y, z), m_f, bw=0.014)
            _box(root_obj, piv_head, f"shL_{s}", (w, 0.042, h), (sx, y - 0.006, z), m_l, bw=0.010)
        _box(root_obj, piv_head, "shBr", (0.10, 0.032, 0.030), (0.0, y, z + 0.022), m_f, bw=0.008)
    for s, sx in (("L", -0.35), ("R", 0.35)):
        _box(root_obj, piv_head, f"shArm_{s}", (0.026, 0.36, 0.026), (sx, -0.24, z + 0.01), m_f, bw=0.006)


def _add_hood_up(root_obj, piv_head, mat_hood):
    """Capucha puesta ajustada alrededor de la cabeza dejando rostro visible."""
    _box(root_obj, piv_head, "hood_top", (0.86, 0.80, 0.16), (0.0, 0.05, 2.64), mat_hood, bw=0.065)
    _box(root_obj, piv_head, "hood_bk",  (0.84, 0.18, 0.78), (0.0, 0.41, 2.26), mat_hood, bw=0.06)
    _box(root_obj, piv_head, "hood_L",   (0.14, 0.72, 0.76), (-0.43, 0.05, 2.26), mat_hood, bw=0.055)
    _box(root_obj, piv_head, "hood_R",   (0.14, 0.72, 0.76), ( 0.43, 0.05, 2.26), mat_hood, bw=0.055)


def _add_ushanka_fluffy(root_obj, piv_head):
    """Gorro afelpado crema estilo Y2K (yuli_01)."""
    ht = bpy.data.objects.get(f"{root_obj.name}_hair_top")
    if ht is not None:
        ht.hide_viewport = True; ht.hide_render = True
    m_f = _mat_solid("V4_Ushanka", (0.94, 0.90, 0.82, 1.0), 0.94)
    _ico(root_obj, piv_head, "ush_top", 0.54, (0.0, 0.02, 2.55), m_f, scale=(1.08, 1.02, 0.62), subdiv=2)
    for s, sx in (("L", -0.47), ("R", 0.47)):
        _ico(root_obj, piv_head, f"ush_ear_{s}", 0.20, (sx, -0.02, 2.16), m_f, scale=(0.75, 0.95, 1.35), subdiv=1)


def _add_neck_headphones(root_obj, piv_torso, col=(0.94, 0.94, 0.96, 1.0)):
    m_hp = _mat_solid("V4_Headphones", col, 0.35, 0.15)
    m_pd = _mat_solid("V4_HPad", (0.86, 0.34, 0.54, 1.0), 0.75)
    _box(root_obj, piv_torso, "hp_arc", (0.48, 0.40, 0.06), (0.0, 0.04, 1.86), m_hp, bw=0.02)
    for s, sx in (("L", -0.23), ("R", 0.23)):
        _ico(root_obj, piv_torso, f"hp_cup_{s}", 0.11, (sx, -0.16, 1.80), m_hp, scale=(0.85, 1.0, 1.1), subdiv=1)
        _ico(root_obj, piv_torso, f"hp_pad_{s}", 0.08, (sx, -0.18, 1.80), m_pd, scale=(0.85, 0.6, 0.95), subdiv=1)


def _add_crossbody(root_obj, piv_torso, mat_bag, side_x=0.22, checker=False, organizer=False):
    m_st = _mat_solid("V4_StrapBlk", (0.08, 0.08, 0.09, 1.0), 0.72)
    _box(root_obj, piv_torso, "cb_strap", (0.06, 0.46, 0.76), (0.0, -0.01, 1.46), m_st, rot=(0.0, 0.62, 0.0), bw=0.01)
    bsz = (0.28, 0.14, 0.30) if organizer else (0.24, 0.12, 0.26)
    _box(root_obj, piv_torso, "cb_bag", bsz, (side_x, -0.23, 1.18), mat_bag, bw=0.035)
    if organizer:
        m_y = _mat_solid("V4_OrgPen", (0.96, 0.80, 0.16, 1.0), 0.5)
        _box(root_obj, piv_torso, "cb_clip", (0.16, 0.04, 0.14), (side_x, -0.30, 1.22), m_y, bw=0.008)


def _add_fanny_pack(root_obj, piv_torso, mat_bag):
    _box(root_obj, piv_torso, "fp_belt", (0.72, 0.46, 0.06), (0.0, 0.0, 1.08), mat_bag, bw=0.012)
    _box(root_obj, piv_torso, "fp_pouch", (0.34, 0.14, 0.14), (0.0, -0.26, 1.08), mat_bag, bw=0.03)


def _add_cargo_pockets(root_obj, p, mat_pants):
    for s, sx, pL in (("L", -0.19, p["pLL"]), ("R", 0.19, p["pLR"])):
        out_x = sx + (-0.145 if s == "L" else 0.145)
        _box(root_obj, pL, f"cgpkt_{s}", (0.06, 0.18, 0.18), (out_x, 0.0, 0.72), mat_pants, bw=0.015)


def _add_ripped_jeans_bars(root_obj, p):
    m_sk = _mat_solid("V4_KneeRip", (0.12, 0.13, 0.16, 1.0), 0.90)
    m_th = _mat_solid("V4_RipThread", (0.86, 0.88, 0.92, 1.0), 0.85)
    for s, sx, pL, pK in (("L", -0.19, p["pLL"], p["pKL"]), ("R", 0.19, p["pLR"], p["pKR"])):
        _box(root_obj, pL, f"rip1_{s}", (0.20, 0.04, 0.06), (sx, -0.155, 0.76), m_sk, bw=0.008)
        _box(root_obj, pL, f"rip1t_{s}", (0.21, 0.045, 0.015), (sx, -0.16, 0.76), m_th, bw=0.004)
        _box(root_obj, pK, f"rip2_{s}", (0.20, 0.04, 0.07), (sx, -0.155, 0.50), m_sk, bw=0.008)


def _add_track_stripes(root_obj, p, mat_stripe):
    for s, sx, pL, pK in (("L", -0.19, p["pLL"], p["pKL"]), ("R", 0.19, p["pLR"], p["pKR"])):
        out_x = sx + (-0.145 if s == "L" else 0.145)
        _box(root_obj, pL, f"tstrU_{s}", (0.03, 0.07, 0.34), (out_x, 0.0, 0.76), mat_stripe, bw=0.006)
        _box(root_obj, pK, f"tstrL_{s}", (0.03, 0.07, 0.38), (out_x, 0.0, 0.39), mat_stripe, bw=0.006)


def _add_shoe_style(root_obj, p, col_main, col_sole=(0.95, 0.95, 0.94, 1.0), col_acc=None, chunky=False, boot=False):
    m_m = _mat_solid(f"V4_Sho_{int(col_main[0]*100)}_{int(col_main[1]*100)}_{int(col_main[2]*100)}", col_main, 0.65)
    m_s = _mat_solid(f"V4_Sol_{int(col_sole[0]*100)}_{int(col_sole[1]*100)}", col_sole, 0.80)
    m_a = _mat_solid(f"V4_ShA_{int(col_acc[0]*100)}_{int(col_acc[1]*100)}", col_acc, 0.62) if col_acc else None
    for s, sx, pK in (("L", -0.19, p["pKL"]), ("R", 0.19, p["pKR"])):
        if boot:
            _box(root_obj, pK, f"boot_{s}", (0.29, 0.31, 0.36), (sx, 0.0, 0.28), m_m, bw=0.04)
            _box(root_obj, pK, f"bsole_{s}", (0.31, 0.42, 0.08), (sx, -0.05, 0.045), m_s, bw=0.015)
            if m_a:
                _ico(root_obj, pK, f"bdrop_{s}", 0.03, (sx, -0.16, 0.26), m_a, subdiv=1)
        else:
            sh_h = 0.19 if chunky else 0.14
            sol_h = 0.09 if chunky else 0.055
            _box(root_obj, pK, f"snk_{s}", (0.28, 0.42, sh_h), (sx, -0.05, 0.10 + sh_h * 0.3), m_m, bw=0.04)
            _box(root_obj, pK, f"ssol_{s}", (0.30, 0.44, sol_h), (sx, -0.05, sol_h * 0.52), m_s, bw=0.014)
            if m_a:
                _box(root_obj, pK, f"sacc_{s}", (0.29, 0.16, 0.065), (sx, -0.14, 0.15), m_a, bw=0.012)


def _add_jacket_panels(root_obj, piv_torso, mat_jkt, mat_inner, mat_collar=None):
    _box(root_obj, piv_torso, "jkt_in", (0.32, 0.05, 0.68), (0.0, -0.20, 1.47), mat_inner, bw=0.012)
    _box(root_obj, piv_torso, "jkt_L",  (0.24, 0.46, 0.72), (-0.24, -0.005, 1.47), mat_jkt, bw=0.045)
    _box(root_obj, piv_torso, "jkt_R",  (0.24, 0.46, 0.72), ( 0.24, -0.005, 1.47), mat_jkt, bw=0.045)
    _box(root_obj, piv_torso, "jkt_col", (0.38, 0.32, 0.10), (0.0, 0.01, 1.84), mat_collar or mat_jkt, bw=0.02)


def _add_hoodie_front(root_obj, piv_torso, mat_h, mat_cuff=None, hood_down=True):
    _box(root_obj, piv_torso, "hd_tor", (0.72, 0.46, 0.74), (0.0, 0.0, 1.47), mat_h, bw=0.055)
    _box(root_obj, piv_torso, "hd_pkt", (0.44, 0.08, 0.22), (0.0, -0.23, 1.24), mat_cuff or mat_h, bw=0.025)
    _box(root_obj, piv_torso, "hd_hem", (0.73, 0.47, 0.08), (0.0, 0.0, 1.11), mat_cuff or mat_h, bw=0.02)
    if hood_down:
        _box(root_obj, piv_torso, "hd_col", (0.46, 0.36, 0.14), (0.0, 0.12, 1.85), mat_h, bw=0.04)


def _add_twin_puffs_bows(root_obj, piv_head, hair_col=(0.12, 0.08, 0.06, 1.0), bow_col=(0.86, 0.14, 0.16, 1.0)):
    m_h = _mat_solid("V4_PuffHair", hair_col, 0.88)
    m_b = _mat_solid("V4_PuffBow", bow_col, 0.65)
    for s, sx in (("L", -0.48), ("R", 0.48)):
        _ico(root_obj, piv_head, f"puff_{s}", 0.24, (sx, 0.04, 2.62), m_h, scale=(1.05, 0.95, 1.05), subdiv=2)
        _box(root_obj, piv_head, f"bow_{s}", (0.19, 0.08, 0.11), (sx * 0.72, -0.10, 2.54), m_b, rot=(0.0, 0.35 if s == "L" else -0.35, 0.0), bw=0.02)


def _add_twin_braids(root_obj, piv_head, hair_col=(0.08, 0.07, 0.08, 1.0)):
    m_h = _mat_solid("V4_BraidH", hair_col, 0.86)
    m_t = _mat_solid("V4_BraidTie", (0.94, 0.24, 0.56, 1.0), 0.65)
    for s, sx in (("L", -0.37), ("R", 0.37)):
        for i, bz in enumerate((2.04, 1.88, 1.72)):
            _ico(root_obj, piv_head, f"brd_{s}_{i}", 0.10, (sx, -0.06, bz), m_h, scale=(0.9, 0.9, 1.15), subdiv=1)
        _box(root_obj, piv_head, f"brdt_{s}", (0.11, 0.11, 0.05), (sx, -0.06, 1.60), m_t, bw=0.01)


def _add_big_bow(root_obj, piv_head, col=(0.95, 0.42, 0.66, 1.0)):
    m_b = _mat_solid("V4_BigBow", col, 0.68)
    _box(root_obj, piv_head, "bbow_L", (0.26, 0.09, 0.16), (-0.17, -0.04, 2.68), m_b, rot=(0.0, 0.22, 0.0), bw=0.025)
    _box(root_obj, piv_head, "bbow_R", (0.26, 0.09, 0.16), ( 0.17, -0.04, 2.68), m_b, rot=(0.0, -0.22, 0.0), bw=0.025)
    _ico(root_obj, piv_head, "bbow_C", 0.08, (0.0, -0.06, 2.67), _mat_solid("V4_BigBowC", (0.96, 0.96, 0.96, 1.0), 0.68), subdiv=1)


# ---------------------------------------------------------------------------
# 4. APLICADOR MAESTRO DE LOS 24 OUTFITS + VARIANTES COTIDIANAS EXTRA
# ---------------------------------------------------------------------------
def aplicar_outfit(root_obj, outfit_id: str):
    """
    Aplica uno de los 24 outfits de referencia v4.0 o una variante cotidiana extra
    sobre cualquier personaje riggeado (100% reversible con variantes_ropa.restaurar_ropa_base).
    """
    import variantes_ropa as vr

    if outfit_id in VARIANTES_COTIDIANAS_EXTRA:
        return _aplicar_cotidiana_extra(root_obj, outfit_id)
    if outfit_id not in OUTFITS_24:
        raise ValueError(f"Outfit v4 desconocido: '{outfit_id}'. Disponibles: {list(OUTFITS_24) + list(VARIANTES_COTIDIANAS_EXTRA)}")

    nm = root_obj.name
    vr._save_base_backup(root_obj)
    vr.restaurar_ropa_base(root_obj)
    vr._save_base_backup(root_obj)

    p = _pivots(root_obj)
    pT, pH = p["pTorso"], p["pHead"]

    # Ocultar accesorios base + detalles de ropa base para evitar encimes (soporta clones .001!)
    base_nm = nm.split(".")[0].lower()
    _hide_extra = ("dr_bust", "dr_hip", "dr_skirt", "dr_waist", "capgrp", "cap_crown", "cap_vis", "cap_btn", "cap_strap", "cap_brim")
    for o in vr._descendants(root_obj):
        if "_varov_" in o.name:
            continue
        ol = o.name.lower().split(".")[0]
        part = ol[len(base_nm) + 1:] if ol.startswith(base_nm + "_") else ol
        if part in vr._ACCESSORY_EXACT or part.startswith(vr._BASE_CLOTH_PREFIXES) or part.startswith(_hide_extra):
            vr._hide_obj(o, True)

    # Por defecto en los 24 outfits ocultamos la gorra base (el outfit pone su propia gorra/peinado)
    if cab.has_headwear(root_obj):
        cab.set_headwear_visible(root_obj, visible=False)

    # Paletas comunes reutilizables
    m_blk = _mat_solid("V4_Blk", (0.08, 0.08, 0.09, 1.0), 0.78)
    m_wht = _mat_solid("V4_Wht", (0.95, 0.95, 0.93, 1.0), 0.80)
    m_red = _mat_solid("V4_Red", (0.82, 0.11, 0.13, 1.0), 0.76)
    m_gld = _mat_solid("V4_Gld", (0.94, 0.76, 0.16, 1.0), 0.35, 0.75)
    m_slv = _mat_solid("V4_Slv", (0.84, 0.86, 0.90, 1.0), 0.25, 0.85)
    m_pnk = _mat_solid("V4_Pnk", (0.94, 0.44, 0.68, 1.0), 0.80)
    m_nvy = _mat_solid("V4_Nvy", (0.09, 0.14, 0.30, 1.0), 0.82)
    m_denL = _mat_solid("V4_DenL", (0.50, 0.66, 0.82, 1.0), 0.88)
    m_denD = _mat_solid("V4_DenD", (0.16, 0.24, 0.40, 1.0), 0.88)

    # Colores base para recolorar torso/muslos base del modelo
    m_tor = m_wht
    m_pan = m_blk

    # ==================== BRAYAN (4) ====================
    if outfit_id == "bryan_01":
        m_dood = _mat_pattern("V4_Bry01_Dood", "doodle", [
            (0.95, 0.95, 0.94, 1.0), (0.92, 0.18, 0.20, 1.0),
            (0.16, 0.66, 0.94, 1.0), (0.98, 0.82, 0.14, 1.0), (0.22, 0.78, 0.36, 1.0)
        ], scale=11.0)
        m_tor, m_pan = m_dood, m_denL
        _add_hoodie_front(root_obj, pT, m_dood, m_wht)
        rm.add_variant_sleeves(root_obj, "long", m_dood, mat_cuff=m_wht)
        rm.add_variant_long_pants(root_obj, m_denL)
        _add_ripped_jeans_bars(root_obj, p)
        _box(root_obj, pT, "belt_sh", (0.74, 0.46, 0.08), (0.0, 0.0, 1.05), m_slv, bw=0.015)
        _box(root_obj, pT, "belt_bk", (0.16, 0.05, 0.10), (0.0, -0.24, 1.05), m_gld, bw=0.012)
        _add_crossbody(root_obj, pT, m_red, side_x=0.22)
        _add_custom_cap(root_obj, pH, m_red, m_red, rot_z=0.06)
        _add_shoe_style(root_obj, p, (0.84, 0.12, 0.14, 1.0), col_sole=(0.95, 0.95, 0.94, 1.0), col_acc=(0.95, 0.95, 0.94, 1.0))

    elif outfit_id == "bryan_02":
        m_tor, m_pan = m_red, m_blk
        _box(root_obj, pT, "bask_j", (0.70, 0.45, 0.72), (0.0, 0.0, 1.47), m_red, bw=0.045)
        _box(root_obj, pT, "bask_t1", (0.38, 0.04, 0.10), (0.0, -0.23, 1.60), m_wht, bw=0.01)
        _box(root_obj, pT, "bask_t2", (0.20, 0.04, 0.14), (0.0, -0.23, 1.42), m_blk, bw=0.01)
        rm.add_variant_sleeves(root_obj, "short", m_blk)
        rm.add_variant_long_pants(root_obj, m_blk)
        _add_custom_cap(root_obj, pH, m_blk, m_red, rot_z=math.pi - 0.18)
        _add_shades(root_obj, pH, big=False)
        _box(root_obj, p["pER"], "watch", (0.24, 0.24, 0.06), (0.43, 0.0, 1.24), m_blk, bw=0.012)
        _add_shoe_style(root_obj, p, (0.82, 0.12, 0.14, 1.0), col_sole=(0.95, 0.95, 0.94, 1.0), col_acc=(0.08, 0.08, 0.09, 1.0))

    elif outfit_id == "bryan_03":
        m_lt = _mat_pattern("V4_Bry03_Geo", "lightning", [
            (0.95, 0.95, 0.94, 1.0), (0.14, 0.48, 0.88, 1.0),
            (0.98, 0.78, 0.12, 1.0), (0.86, 0.16, 0.18, 1.0)
        ], scale=5.5)
        m_tor, m_pan = m_lt, m_lt
        _add_hoodie_front(root_obj, pT, m_lt, m_wht, hood_down=False)
        _add_hood_up(root_obj, pH, m_lt)
        _add_custom_cap(root_obj, pH, _mat_solid("V4_Mauve", (0.58, 0.36, 0.48, 1.0)), rot_z=0.0)
        _add_shades(root_obj, pH, big=True)
        rm.add_variant_sleeves(root_obj, "long", m_lt, mat_cuff=m_wht)
        rm.add_variant_long_pants(root_obj, m_lt)
        _add_crossbody(root_obj, pT, m_blk, side_x=0.04)
        _add_shoe_style(root_obj, p, (0.94, 0.44, 0.10, 1.0), col_sole=(0.95, 0.95, 0.94, 1.0), col_acc=(0.95, 0.95, 0.94, 1.0))

    elif outfit_id == "bryan_04":
        m_tor, m_pan = m_nvy, m_denL
        _add_jacket_panels(root_obj, pT, m_wht, m_nvy, m_wht)
        _box(root_obj, pT, "num89", (0.20, 0.03, 0.18), (0.0, -0.228, 1.48), m_wht, bw=0.006)
        _box(root_obj, pT, "chain_s", (0.26, 0.04, 0.04), (0.0, -0.225, 1.72), m_slv, bw=0.008)
        rm.add_variant_sleeves(root_obj, "long", m_wht, mat_cuff=m_wht)
        rm.add_variant_long_pants(root_obj, m_denL)
        _add_ripped_jeans_bars(root_obj, p)
        m_chk = _mat_pattern("V4_ChkBag", "monogram", [(0.12, 0.12, 0.14, 1.0), (0.36, 0.37, 0.40, 1.0)], scale=22.0)
        _add_crossbody(root_obj, pT, m_chk, side_x=0.22)
        _add_custom_cap(root_obj, pH, m_wht, m_wht, rot_z=-0.05)
        _add_shoe_style(root_obj, p, (0.95, 0.95, 0.94, 1.0), col_sole=(0.95, 0.95, 0.94, 1.0), col_acc=(0.86, 0.14, 0.16, 1.0))

    # ==================== KEVIN (4) ====================
    elif outfit_id == "kevin_01":
        m_camo = _mat_pattern("V4_Kev01_Camo", "camo_split", [
            (0.10, 0.30, 0.78, 1.0), (0.24, 0.56, 0.95, 1.0), (0.06, 0.16, 0.46, 1.0),
            (0.84, 0.22, 0.56, 1.0), (0.96, 0.48, 0.76, 1.0), (0.50, 0.10, 0.34, 1.0),
        ], scale=6.5)
        m_tor, m_pan = m_camo, m_blk
        _add_hoodie_front(root_obj, pT, m_camo, _mat_solid("V4_BlueC", (0.14, 0.48, 0.90, 1.0)))
        # Boca de tiburon estilizada al frente
        _box(root_obj, pT, "shrk_bg", (0.34, 0.04, 0.22), (0.0, -0.235, 1.48), m_red, bw=0.015)
        _box(root_obj, pT, "shrk_th", (0.28, 0.048, 0.07), (0.0, -0.24, 1.54), m_wht, bw=0.01)
        rm.add_variant_sleeves(root_obj, "long", m_camo, mat_cuff=m_blk)
        rm.add_variant_long_pants(root_obj, m_blk)
        _add_ripped_jeans_bars(root_obj, p)
        _add_custom_cap(root_obj, pH, m_blk, m_blk, rot_z=0.0)
        _add_shades(root_obj, pH, big=False)
        _add_shoe_style(root_obj, p, (0.10, 0.10, 0.12, 1.0), col_sole=(0.94, 0.42, 0.10, 1.0), col_acc=(0.18, 0.54, 0.94, 1.0))

    elif outfit_id == "kevin_02":
        m_mono = _mat_pattern("V4_Kev02_Mono", "monogram", [(0.08, 0.08, 0.09, 1.0), (0.92, 0.92, 0.90, 1.0)], scale=24.0)
        m_tor, m_pan = m_mono, m_mono
        _add_hoodie_front(root_obj, pT, m_mono, m_blk)
        rm.add_variant_sleeves(root_obj, "long", m_mono, mat_cuff=m_blk)
        rm.add_variant_long_pants(root_obj, m_mono)
        _add_custom_cap(root_obj, pH, m_wht, m_wht, rot_z=-0.06)
        _add_shoe_style(root_obj, p, (0.10, 0.10, 0.12, 1.0), col_sole=(0.95, 0.95, 0.94, 1.0), col_acc=(0.86, 0.14, 0.16, 1.0))

    elif outfit_id == "kevin_03":
        m_brn = _mat_pattern("V4_Kev03_Brn", "monogram", [(0.44, 0.30, 0.18, 1.0), (0.58, 0.43, 0.28, 1.0)], scale=20.0)
        m_grn = _mat_solid("V4_GrnLux", (0.06, 0.48, 0.22, 1.0), 0.78)
        m_tan = _mat_solid("V4_TanCap", (0.72, 0.54, 0.34, 1.0), 0.80)
        m_tor, m_pan = m_brn, m_brn
        _add_hoodie_front(root_obj, pT, m_brn, m_tan)
        _box(root_obj, pT, "chv_r", (0.58, 0.05, 0.10), (0.0, -0.23, 1.62), m_red, bw=0.01)
        _box(root_obj, pT, "chv_g", (0.52, 0.05, 0.10), (0.0, -0.23, 1.50), m_grn, bw=0.01)
        rm.add_variant_sleeves(root_obj, "long", m_brn, mat_cuff=m_tan)
        rm.add_variant_long_pants(root_obj, m_brn)
        _add_track_stripes(root_obj, p, m_grn)
        _add_crossbody(root_obj, pT, m_blk, side_x=-0.16)
        _add_custom_cap(root_obj, pH, m_tan, m_tan, rot_z=0.04)
        _add_shades(root_obj, pH, col_lens=(0.32, 0.10, 0.12, 1.0), col_frame=(0.86, 0.70, 0.22, 1.0))
        _box(root_obj, p["pER"], "gwatch", (0.24, 0.24, 0.065), (0.43, 0.0, 1.24), m_gld, bw=0.012)
        _add_shoe_style(root_obj, p, (0.95, 0.95, 0.94, 1.0), col_sole=(0.94, 0.94, 0.92, 1.0), col_acc=(0.08, 0.50, 0.22, 1.0))

    elif outfit_id == "kevin_04":
        m_bge = _mat_pattern("V4_Kev04_Bge", "monogram", [(0.74, 0.62, 0.44, 1.0), (0.56, 0.44, 0.30, 1.0)], scale=22.0)
        m_tor, m_pan = m_bge, m_bge
        _add_hoodie_front(root_obj, pT, m_bge, m_blk)
        _box(root_obj, pT, "blk_band", (0.74, 0.47, 0.20), (0.0, 0.0, 1.54), m_blk, bw=0.025)
        rm.add_variant_sleeves(root_obj, "long", m_blk, mat_cuff=m_blk)
        rm.add_variant_long_pants(root_obj, m_bge)
        _add_custom_cap(root_obj, pH, m_blk, m_blk, rot_z=0.0)
        _add_shoe_style(root_obj, p, (0.12, 0.12, 0.14, 1.0), col_sole=(0.90, 0.90, 0.90, 1.0), col_acc=(0.40, 0.42, 0.45, 1.0))

    # ==================== VALERIA (4) ====================
    elif outfit_id == "valeria_01":
        m_tor, m_pan = m_pnk, m_pnk
        _add_hoodie_front(root_obj, pT, m_pnk, m_wht, hood_down=False)
        rm.add_variant_sleeves(root_obj, "long", m_pnk, mat_cuff=m_wht)
        rm.add_variant_long_pants(root_obj, m_pnk)
        _add_track_stripes(root_obj, p, m_wht)
        _add_big_bow(root_obj, pH, (0.95, 0.42, 0.68, 1.0))
        # Bolsa blanca estilizada al costado derecho
        _box(root_obj, pT, "wbag", (0.20, 0.26, 0.24), (0.44, -0.08, 1.05), m_wht, bw=0.04)
        _add_shoe_style(root_obj, p, (0.95, 0.95, 0.94, 1.0), col_acc=(0.94, 0.44, 0.68, 1.0))

    elif outfit_id == "valeria_02":
        m_jrs = _mat_pattern("V4_Val02_Jrs", "stripes_h", [(0.95, 0.95, 0.94, 1.0), (0.94, 0.44, 0.68, 1.0)], scale=8.0)
        m_gry = _mat_solid("V4_GryPant", (0.76, 0.78, 0.82, 1.0), 0.86)
        m_tor, m_pan = m_jrs, m_gry
        _box(root_obj, pT, "vjrs", (0.70, 0.44, 0.70), (0.0, 0.0, 1.48), m_jrs, bw=0.045)
        rm.add_variant_sleeves(root_obj, "short", m_pnk, mat_cuff=m_wht)
        rm.add_variant_long_pants(root_obj, m_gry)
        _add_custom_cap(root_obj, pH, m_pnk, m_pnk, rot_z=0.05)
        _add_shoe_style(root_obj, p, (0.95, 0.95, 0.94, 1.0), col_acc=(0.94, 0.44, 0.68, 1.0))

    elif outfit_id == "valeria_03":
        m_lil = _mat_solid("V4_Lilac", (0.68, 0.50, 0.88, 1.0), 0.86)
        m_pld = _mat_pattern("V4_ValPlaid", "plaid", [(0.56, 0.34, 0.74, 1.0), (0.92, 0.64, 0.80, 1.0), (0.14, 0.12, 0.18, 1.0)], scale=12.0)
        m_tor, m_pan = m_lil, m_pld
        _box(root_obj, pT, "vsw", (0.70, 0.45, 0.70), (0.0, 0.0, 1.48), m_lil, bw=0.05)
        rm.add_variant_sleeves(root_obj, "long", m_lil, mat_cuff=m_wht)
        rm.add_variant_school_skirt(root_obj, m_pld)
        _box(root_obj, pT, "vneck", (0.28, 0.04, 0.04), (0.0, -0.225, 1.74), m_wht, bw=0.01)
        _add_shoe_style(root_obj, p, (0.09, 0.09, 0.11, 1.0), col_sole=(0.08, 0.08, 0.09, 1.0), chunky=True)

    elif outfit_id == "valeria_04":
        m_olv = _mat_solid("V4_Olive", (0.36, 0.42, 0.24, 1.0), 0.88)
        m_tor, m_pan = m_red, m_olv
        _add_jacket_panels(root_obj, pT, m_red, m_wht, m_wht)
        rm.add_variant_sleeves(root_obj, "long", m_red, mat_cuff=m_wht)
        rm.add_variant_long_pants(root_obj, m_olv)
        _add_cargo_pockets(root_obj, p, m_olv)
        _add_fanny_pack(root_obj, pT, m_blk)
        _add_shades(root_obj, pH, big=False)
        _add_shoe_style(root_obj, p, (0.95, 0.95, 0.94, 1.0), col_acc=(0.82, 0.12, 0.14, 1.0))

    # ==================== LA YULI (4 — Y2K) ====================
    elif outfit_id == "yuli_01":
        m_trq = _mat_solid("V4_Trq", (0.22, 0.72, 0.82, 1.0), 0.85)
        m_neo = _mat_solid("V4_NeonY", (0.86, 0.96, 0.22, 1.0), 0.65)
        m_tor, m_pan = m_pnk, m_trq
        _add_hoodie_front(root_obj, pT, m_pnk, m_neo)
        # Mariposa neon en el pecho
        _box(root_obj, pT, "bflyL", (0.14, 0.04, 0.16), (-0.09, -0.235, 1.52), m_neo, rot=(0.0, 0.28, 0.0), bw=0.02)
        _box(root_obj, pT, "bflyR", (0.14, 0.04, 0.16), ( 0.09, -0.235, 1.52), m_neo, rot=(0.0, -0.28, 0.0), bw=0.02)
        rm.add_variant_sleeves(root_obj, "long", m_pnk, mat_cuff=m_neo)
        rm.add_variant_long_pants(root_obj, m_trq)
        _add_cargo_pockets(root_obj, p, m_trq)
        # Calentadores rosas afelpados sobre pantorrillas
        for s, sx, pK in (("L", -0.19, p["pKL"]), ("R", 0.19, p["pKR"])):
            _box(root_obj, pK, f"legw_{s}", (0.33, 0.34, 0.22), (sx, 0.0, 0.26), m_pnk, bw=0.055)
        _add_ushanka_fluffy(root_obj, pH)
        _add_neck_headphones(root_obj, pT)
        _add_shoe_style(root_obj, p, (0.96, 0.96, 0.95, 1.0), col_sole=(0.92, 0.92, 0.92, 1.0), chunky=True)

    elif outfit_id == "yuli_02":
        m_pld = _mat_pattern("V4_YulPlaid", "plaid", [(0.68, 0.10, 0.14, 1.0), (0.08, 0.28, 0.16, 1.0), (0.06, 0.06, 0.07, 1.0)], scale=13.0)
        m_tor, m_pan = m_blk, m_pld
        _box(root_obj, pT, "ytee", (0.68, 0.44, 0.68), (0.0, 0.0, 1.48), m_blk, bw=0.045)
        _box(root_obj, pT, "yhrt", (0.20, 0.04, 0.20), (0.0, -0.23, 1.52), m_pnk, rot=(0.0, 0.78, 0.0), bw=0.02)
        rm.add_variant_sleeves(root_obj, "short", m_blk)
        rm.add_variant_school_skirt(root_obj, m_pld)
        _add_twin_braids(root_obj, pH)
        _add_shades(root_obj, pH, big=False)
        _box(root_obj, p["pEL"], "stud", (0.24, 0.24, 0.07), (-0.43, 0.0, 1.24), m_blk, bw=0.012)
        _add_shoe_style(root_obj, p, (0.08, 0.08, 0.09, 1.0), col_sole=(0.06, 0.06, 0.07, 1.0), chunky=True)

    elif outfit_id == "yuli_03":
        m_crm = _mat_solid("V4_Cream", (0.90, 0.86, 0.78, 1.0), 0.80)
        m_gry = _mat_solid("V4_GryC", (0.58, 0.60, 0.65, 1.0), 0.82)
        m_tor, m_pan = m_pnk, m_pnk
        _add_hoodie_front(root_obj, pT, m_pnk, m_wht, hood_down=False)
        _box(root_obj, pT, "leop_col", (0.44, 0.34, 0.11), (0.0, -0.02, 1.83), _mat_pattern("V4_Leo", "doodle", [(0.78, 0.66, 0.50, 1.0), (0.14, 0.10, 0.08, 1.0), (0.42, 0.28, 0.16, 1.0), (0.14, 0.10, 0.08, 1.0), (0.78, 0.66, 0.50, 1.0)], scale=24.0), bw=0.02)
        rm.add_variant_sleeves(root_obj, "long", m_pnk, mat_cuff=m_wht)
        rm.add_variant_long_pants(root_obj, m_pnk)
        _add_track_stripes(root_obj, p, m_wht)
        _box(root_obj, p["pLL"], "ystar", (0.14, 0.04, 0.14), (-0.19, -0.155, 0.70), m_wht, rot=(0.0, 0.78, 0.0), bw=0.015)
        _box(root_obj, pT, "shbag", (0.20, 0.28, 0.26), (-0.42, -0.06, 1.24), m_crm, bw=0.04)
        _add_custom_cap(root_obj, pH, m_gry, m_pnk, rot_z=-0.05)
        _add_shades(root_obj, pH, col_lens=(0.82, 0.90, 0.94, 1.0), col_frame=(0.08, 0.08, 0.09, 1.0))
        _add_shoe_style(root_obj, p, (0.94, 0.44, 0.68, 1.0), col_sole=(0.95, 0.95, 0.94, 1.0), col_acc=(0.95, 0.95, 0.94, 1.0))

    elif outfit_id == "yuli_04":
        m_acid = _mat_pattern("V4_Acid", "acid_denim", [(0.14, 0.15, 0.18, 1.0), (0.36, 0.38, 0.42, 1.0)], scale=8.0)
        m_pldR = _mat_pattern("V4_CapPlaidR", "plaid", [(0.82, 0.10, 0.12, 1.0), (0.08, 0.08, 0.09, 1.0), (0.05, 0.05, 0.06, 1.0)], scale=14.0)
        m_tor, m_pan = m_blk, m_acid
        _box(root_obj, pT, "ytee4", (0.68, 0.44, 0.68), (0.0, 0.0, 1.48), m_blk, bw=0.045)
        _box(root_obj, pT, "ywings", (0.34, 0.04, 0.24), (0.0, -0.23, 1.52), _mat_solid("V4_IceB", (0.56, 0.78, 0.95, 1.0)), bw=0.015)
        rm.add_variant_sleeves(root_obj, "short", m_blk)
        rm.add_variant_long_pants(root_obj, m_acid)
        _box(root_obj, pT, "belt4", (0.74, 0.46, 0.07), (0.0, 0.0, 1.06), m_blk, bw=0.012)
        _box(root_obj, p["pLL"], "ch_side", (0.04, 0.22, 0.20), (-0.34, -0.05, 0.88), m_slv, bw=0.008)
        _add_custom_cap(root_obj, pH, m_pldR, m_red, rot_z=0.14)
        _add_shoe_style(root_obj, p, (0.82, 0.12, 0.14, 1.0), col_sole=(0.95, 0.95, 0.94, 1.0), col_acc=(0.08, 0.08, 0.09, 1.0))

    # ==================== EL MIKE (2) ====================
    elif outfit_id == "mike_01":
        m_fgr = _mat_pattern("V4_Mik01_Geo", "soccer_geo", [(0.05, 0.40, 0.20, 1.0), (0.10, 0.56, 0.28, 1.0)], scale=8.0)
        m_tor, m_pan = m_fgr, m_blk
        _box(root_obj, pT, "mk_jrs", (0.70, 0.45, 0.72), (0.0, 0.0, 1.47), m_fgr, bw=0.045)
        _box(root_obj, pT, "mk_10",  (0.24, 0.04, 0.18), (0.0, -0.232, 1.48), m_wht, bw=0.01)
        _box(root_obj, pT, "mk_v",   (0.24, 0.04, 0.06), (0.0, -0.23, 1.78), m_wht, bw=0.01)
        rm.add_variant_sleeves(root_obj, "short", m_fgr, mat_cuff=m_wht)
        # Brazalete de capitan amarillo en brazo izquierdo!
        _box(root_obj, p["pAL"], "cap_arm", (0.26, 0.27, 0.10), (-0.43, 0.0, 1.56), m_gld, bw=0.015)
        # Calcetas de futbol verdes con franja blanca
        m_sockG = _mat_solid("V4_MkSock", (0.06, 0.42, 0.20, 1.0), 0.84)
        for s, sx, pK in (("L", -0.19, p["pKL"]), ("R", 0.19, p["pKR"])):
            _box(root_obj, pK, f"fsock_{s}", (0.235, 0.245, 0.28), (sx, 0.0, 0.34), m_sockG, bw=0.03)
            _box(root_obj, pK, f"fsockw_{s}", (0.245, 0.255, 0.05), (sx, 0.0, 0.45), m_wht, bw=0.01)
        _add_shoe_style(root_obj, p, (0.08, 0.08, 0.09, 1.0), col_sole=(0.06, 0.06, 0.07, 1.0), col_acc=(0.94, 0.94, 0.92, 1.0))

    elif outfit_id == "mike_02":
        m_dg = _mat_solid("V4_MkDGrn", (0.05, 0.34, 0.19, 1.0), 0.80)
        m_tor, m_pan = m_dg, m_dg
        _add_hoodie_front(root_obj, pT, m_dg, m_gld, hood_down=False)
        _box(root_obj, pT, "mk_zip", (0.04, 0.04, 0.66), (0.0, -0.235, 1.48), m_wht, bw=0.008)
        _box(root_obj, pT, "mk_whis", (0.09, 0.10, 0.14), (0.0, -0.25, 1.62), m_gld, bw=0.02)
        rm.add_variant_sleeves(root_obj, "long", m_dg, mat_cuff=m_gld)
        rm.add_variant_long_pants(root_obj, m_dg)
        _add_track_stripes(root_obj, p, m_gld)
        _add_shoe_style(root_obj, p, (0.95, 0.95, 0.94, 1.0), col_sole=(0.94, 0.94, 0.92, 1.0))

    # ==================== EL GÜERO (2) ====================
    elif outfit_id == "guero_01":
        m_org = _mat_solid("V4_GueOrg", (0.94, 0.40, 0.10, 1.0), 0.82)
        m_tor, m_pan = m_org, m_denL
        _box(root_obj, pT, "g_tee", (0.69, 0.44, 0.70), (0.0, 0.0, 1.48), m_org, bw=0.045)
        # Robot grafico en pecho
        _box(root_obj, pT, "g_robH", (0.16, 0.04, 0.12), (0.0, -0.23, 1.60), m_slv, bw=0.01)
        _box(root_obj, pT, "g_robB", (0.20, 0.04, 0.16), (0.0, -0.23, 1.44), m_slv, bw=0.01)
        _box(root_obj, pT, "g_robL", (0.06, 0.045, 0.08), (0.0, -0.235, 1.44), m_gld, bw=0.008)
        rm.add_variant_sleeves(root_obj, "short", m_org)
        rm.add_variant_long_pants(root_obj, m_denL)
        _add_ripped_jeans_bars(root_obj, p)
        _box(root_obj, p["pLR"], "g_patch", (0.14, 0.04, 0.14), (0.19, -0.155, 0.74), m_denD, bw=0.01)
        _box(root_obj, p["pLL"], "g_tool", (0.05, 0.05, 0.18), (-0.32, -0.06, 0.94), m_red, bw=0.008)
        _add_custom_cap(root_obj, pH, m_org, m_org, rot_z=math.pi + 0.15)
        _add_shoe_style(root_obj, p, (0.94, 0.40, 0.10, 1.0), col_sole=(0.95, 0.95, 0.94, 1.0), col_acc=(0.95, 0.95, 0.94, 1.0))

    elif outfit_id == "guero_02":
        m_flan = _mat_pattern("V4_GueFlan", "plaid", [(0.16, 0.34, 0.64, 1.0), (0.92, 0.44, 0.14, 1.0), (0.94, 0.90, 0.82, 1.0)], scale=11.0)
        m_crm  = _mat_solid("V4_GueCrm", (0.94, 0.91, 0.84, 1.0), 0.84)
        m_khk  = _mat_solid("V4_GueKhk", (0.68, 0.56, 0.38, 1.0), 0.86)
        m_tor, m_pan = m_crm, m_khk
        _add_jacket_panels(root_obj, pT, m_flan, m_crm, m_flan)
        rm.add_variant_sleeves(root_obj, "short", m_flan, mat_cuff=m_flan)
        rm.add_variant_long_pants(root_obj, m_khk)
        _add_cargo_pockets(root_obj, p, m_khk)
        # Lapiz detras de la oreja derecha!
        _box(root_obj, pH, "g_pencil", (0.04, 0.30, 0.04), (0.42, -0.02, 2.28), m_gld, rot=(0.35, 0.0, 0.0), bw=0.008)
        _add_shoe_style(root_obj, p, (0.14, 0.24, 0.44, 1.0), col_sole=(0.95, 0.95, 0.94, 1.0), col_acc=(0.95, 0.95, 0.94, 1.0))

    # ==================== XIMENA (2) ====================
    elif outfit_id == "ximena_01":
        m_stT = _mat_pattern("V4_XimStr", "stripes_h", [(0.20, 0.72, 0.68, 1.0), (0.95, 0.95, 0.93, 1.0)], scale=11.0)
        m_tor, m_pan = m_stT, m_denD
        rm.add_variant_sleeves(root_obj, "short", m_stT)
        # Peto de overol de mezclilla + tirantes + parches espaciales (Saturno + cohete)
        _box(root_obj, pT, "ovr_bib", (0.50, 0.06, 0.56), (0.0, -0.215, 1.40), m_denD, bw=0.02)
        for s, sx in (("L", -0.18), ("R", 0.18)):
            _box(root_obj, pT, f"ovr_st_{s}", (0.08, 0.44, 0.14), (sx, 0.0, 1.76), m_denD, bw=0.015)
        rm.add_variant_long_pants(root_obj, m_denD)
        _add_cargo_pockets(root_obj, p, m_denD)
        _ico(root_obj, p["pLL"], "x_sat", 0.06, (-0.19, -0.16, 0.78), _mat_solid("V4_Sat", (0.96, 0.62, 0.14, 1.0)), subdiv=1)
        _box(root_obj, p["pKR"], "x_rkt", (0.07, 0.04, 0.12), (0.19, -0.16, 0.44), m_red, bw=0.01)
        _add_shades(root_obj, pH, col_frame=(0.12, 0.62, 0.60, 1.0), round_teal=True)
        _add_shoe_style(root_obj, p, (0.94, 0.74, 0.16, 1.0), col_sole=(0.95, 0.95, 0.94, 1.0), col_acc=(0.95, 0.95, 0.94, 1.0))

    elif outfit_id == "ximena_02":
        m_rain = _mat_solid("V4_RainY", (0.96, 0.76, 0.12, 1.0), 0.55)
        m_teal = _mat_solid("V4_XimTeal", (0.14, 0.52, 0.54, 1.0), 0.80)
        m_orgN = _mat_solid("V4_XimNb", (0.94, 0.46, 0.14, 1.0), 0.78)
        m_tor, m_pan = m_rain, m_denD
        _add_hoodie_front(root_obj, pT, m_rain, m_rain, hood_down=False)
        _add_hood_up(root_obj, pH, m_rain)
        _box(root_obj, pT, "x_nbpk", (0.14, 0.04, 0.16), (0.14, -0.245, 1.28), m_orgN, bw=0.01)
        _box(root_obj, pT, "x_bpk",  (0.46, 0.22, 0.52), (0.0, 0.30, 1.48), m_teal, bw=0.05)
        rm.add_variant_sleeves(root_obj, "long", m_rain, mat_cuff=m_wht)
        rm.add_variant_long_pants(root_obj, m_denD)
        _add_shades(root_obj, pH, col_frame=(0.12, 0.62, 0.60, 1.0), round_teal=True)
        _add_shoe_style(root_obj, p, (0.38, 0.78, 0.68, 1.0), col_sole=(0.94, 0.94, 0.92, 1.0), col_acc=(0.95, 0.95, 0.94, 1.0), boot=True)

    # ==================== LA CHAYO (2) ====================
    elif outfit_id == "chayo_01":
        m_blu = _mat_solid("V4_ChaBlu", (0.18, 0.28, 0.78, 1.0), 0.85)
        m_tor, m_pan = m_red, m_blu
        _box(root_obj, pT, "ch_jrs", (0.70, 0.45, 0.72), (0.0, 0.0, 1.47), m_red, bw=0.045)
        _box(root_obj, pT, "ch_plk", (0.05, 0.04, 0.68), (0.0, -0.23, 1.47), m_wht, bw=0.008)
        _box(root_obj, pT, "ch_st1", (0.14, 0.04, 0.14), (0.16, -0.235, 1.56), m_gld, rot=(0.0, 0.78, 0.0), bw=0.015)
        _box(root_obj, pT, "ch_st2", (0.10, 0.04, 0.10), (0.16, -0.235, 1.40), m_wht, rot=(0.0, 0.78, 0.0), bw=0.012)
        rm.add_variant_sleeves(root_obj, "short", m_red, mat_cuff=m_wht)
        rm.add_variant_long_pants(root_obj, m_blu)
        _add_cargo_pockets(root_obj, p, m_blu)
        _add_crossbody(root_obj, pT, m_blk, side_x=-0.18, organizer=True)
        _add_twin_puffs_bows(root_obj, pH)
        _add_shoe_style(root_obj, p, (0.82, 0.12, 0.14, 1.0), col_sole=(0.95, 0.95, 0.94, 1.0), col_acc=(0.95, 0.95, 0.94, 1.0))

    elif outfit_id == "chayo_02":
        m_blu = _mat_solid("V4_ChaVarB", (0.12, 0.24, 0.72, 1.0), 0.78)
        m_tor, m_pan = m_wht, m_red
        _add_jacket_panels(root_obj, pT, m_blu, m_wht, m_wht)
        _box(root_obj, pT, "ch_vst", (0.12, 0.04, 0.12), (0.22, -0.235, 1.54), m_red, rot=(0.0, 0.78, 0.0), bw=0.015)
        rm.add_variant_sleeves(root_obj, "long", m_blu, mat_cuff=m_wht)
        rm.add_variant_long_pants(root_obj, m_red)
        _add_track_stripes(root_obj, p, m_wht)
        _add_twin_puffs_bows(root_obj, pH)
        _add_shoe_style(root_obj, p, (0.14, 0.26, 0.74, 1.0), col_sole=(0.95, 0.95, 0.94, 1.0), col_acc=(0.95, 0.95, 0.94, 1.0))

    # Recolorar las mallas base de torso y muslos para que armonicen sin bordes sueltos
    for o in vr._descendants(root_obj):
        if "_varov_" in o.name or o.type != "MESH" or not o.data.materials:
            continue
        ol = o.name.lower().split(".")[0]
        part = ol[len(base_nm) + 1:] if ol.startswith(base_nm + "_") else ol
        if part in ("tor", "torso", "shirt", "belly", "bl", "dr_bustl", "dr_bustr", "dr_hipl", "dr_hipr") or part.startswith("sh_"):
            o.data.materials[0] = m_tor
        elif part.startswith(("pt_", "pant_")) or part in ("hip", "hip_w"):
            o.data.materials[0] = m_pan

    return OUTFITS_24[outfit_id]


def _aplicar_cotidiana_extra(root_obj, vid: str):
    import variantes_ropa as vr
    spec = VARIANTES_COTIDIANAS_EXTRA[vid]
    vr._save_base_backup(root_obj)
    vr.restaurar_ropa_base(root_obj)
    vr._save_base_backup(root_obj)
    p = _pivots(root_obj)
    m_sh = _mat_solid(f"V4C_{vid}_sh", spec["shirt"], 0.80)
    m_pa = _mat_solid(f"V4C_{vid}_pa", spec["pants"], 0.84)
    m_sho = _mat_solid(f"V4C_{vid}_sho", spec["shoe"], 0.72)
    rm.add_variant_sleeves(root_obj, spec["sleeves"], m_sh)
    if spec.get("long_pants"):
        rm.add_variant_long_pants(root_obj, m_pa)
    if spec.get("hood"):
        _add_hood_up(root_obj, p["pHead"], m_sh)
    if spec.get("tie"):
        _box(root_obj, p["pTorso"], "tie_v4", (0.10, 0.04, 0.42), (0.0, -0.225, 1.50), _mat_solid("V4_TieR", (0.76, 0.12, 0.16, 1.0)), bw=0.01)
    if spec.get("cape"):
        _box(root_obj, p["pTorso"], "cape_v4", (0.74, 0.05, 0.96), (0.0, 0.25, 1.32), _mat_solid("V4_CapeR", (0.86, 0.12, 0.14, 1.0)), rot=(0.12, 0.0, 0.0), bw=0.015)
    pref_nm = f"{root_obj.name}_"
    for o in vr._descendants(root_obj):
        if "_varov_" in o.name:
            continue
        part = o.name[len(pref_nm):].lower() if o.name.startswith(pref_nm) else o.name.lower()
        if part in vr._ACCESSORY_EXACT or part.startswith(vr._BASE_CLOTH_PREFIXES):
            vr._hide_obj(o, True)
            continue
        if o.type != "MESH" or not o.data.materials:
            continue
        if part in ("tor", "torso", "shirt", "belly", "bl") or part.startswith("sh_"):
            o.data.materials[0] = m_sh
        elif part.startswith(("pt_", "pant_")) or part in ("hip", "hip_w"):
            o.data.materials[0] = m_pa
        elif part.startswith(("shoe_", "sho_")):
            o.data.materials[0] = m_sho
    return spec


def exportar_catalogo_json(path: Path | None = None):
    out = path or (ROOT / "CATALOGO_VESTUARIO.json")
    data = {
        "version": "4.0",
        "total_outfits_referencia": len(OUTFITS_24),
        "variantes_universales_base": [
            "uniforme_escolar", "uniforme_conalep", "jersey", "pijama",
            "invierno", "deportivo", "fiesta", "trabajo"
        ],
        "variantes_cotidianas_extra": list(VARIANTES_COTIDIANAS_EXTRA.keys()),
        "outfits_24": OUTFITS_24,
    }
    out.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    return out


if __name__ == "__main__":
    p = exportar_catalogo_json()
    print(f"OK! Exportado {p} con {len(OUTFITS_24)} outfits + {len(VARIANTES_COTIDIANAS_EXTRA)} cotidianas extra.")

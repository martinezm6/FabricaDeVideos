"""
Registro Central de Recursos V5.0 para "El Brian".

Fuente unica consultable tanto desde Python estandar (sin bpy) como desde Blender.
Extrae automaticamente los catalogos reales desde los archivos fuente de personajes/
y los JSON canonicos del proyecto, diferenciando explicitamente:
  - recursos ejecutables con geometria/logica dedicada
  - recursos ejecutables mediante plantilla modular
  - recursos registrados unicamente como estado logico (no vendidos falsamente como efecto 3D)
  - estado de validacion (validado_visualmente | validado_funcionalmente | pendiente_validacion)
"""

from __future__ import annotations

import ast
import difflib
import json
import re
from pathlib import Path
from typing import Any

from motor_v5.entorno import PERSONAJES_DIR, PROJECT_ROOT, read_json, write_json

# ---------------------------------------------------------------------------
# EXTRACTOR AST SEGURO (FUNCIONA SIN IMPORTAR bpy)
# ---------------------------------------------------------------------------

def _ast_const_eval(node: ast.AST) -> Any:
    """Evalua literales Python y expresiones aritmeticas simples (ej. math.pi * 0.5) sin ejecutar codigo."""
    if isinstance(node, ast.Constant):
        return node.value
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
        val = _ast_const_eval(node.operand)
        return +val if isinstance(node.op, ast.UAdd) else -val
    if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Sub, ast.Mult, ast.Div)):
        a, b = _ast_const_eval(node.left), _ast_const_eval(node.right)
        if isinstance(a, (int, float)) and isinstance(b, (int, float)):
            if isinstance(node.op, ast.Add):
                return a + b
            if isinstance(node.op, ast.Sub):
                return a - b
            if isinstance(node.op, ast.Mult):
                return a * b
            if isinstance(node.op, ast.Div) and b != 0:
                return a / b
        return None
    if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id == "math" and node.attr == "pi":
        return 3.141592653589793
    if isinstance(node, ast.Tuple):
        return tuple(_ast_const_eval(e) for e in node.elts)
    if isinstance(node, ast.List):
        return [_ast_const_eval(e) for e in node.elts]
    if isinstance(node, ast.Set):
        return {_ast_const_eval(e) for e in node.elts}
    if isinstance(node, ast.Dict):
        out = {}
        for k, v in zip(node.keys, node.values):
            if k is None:
                continue
            ek = _ast_const_eval(k)
            if ek is not None:
                out[ek] = _ast_const_eval(v)
        return out
    return None


def _extract_dict_keys_and_meta(py_path: Path, var_names: list[str]) -> dict[str, dict[str, Any]]:
    """Extrae diccionarios de configuracion de un modulo Python usando AST sin importar bpy."""
    result: dict[str, dict[str, Any]] = {}
    if not py_path.exists():
        return result
    tree = ast.parse(py_path.read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name) and t.id in var_names:
                    val = _ast_const_eval(node.value)
                    if isinstance(val, dict):
                        result[t.id] = val
    return result


# ---------------------------------------------------------------------------
# CONSTANTES DE CLASIFICACION HONESTA (SIN MENTIR SOBRE ESTADO REAL)
# ---------------------------------------------------------------------------

HUMANOS_CANON_24 = [
    "ElBrian", "ElKevin", "ElMike", "ElGuero", "LaChayo", "Ximena", "ElSanti",
    "Mama", "DonRicardo", "DonaLety", "DonTono", "TioRafa", "SenoraPatricia",
    "MaestraVero", "LaValeria", "LaYuli", "DonaMeche", "AbueLupita", "DonChepe",
    "TioBeto", "DonBeto", "ElFlaco", "ElChuy", "ElGuicho",
]

HUMANOS_SATIRICOS_10 = [
    "LicTrujillo", "ElMaster", "DonaConchita", "OficialRamirez", "BrandonFitness",
    "DonEustaquio", "DonaCubetas", "ElLicenciado", "ElRegio", "ElNomadaDigital",
]

ANIMALES_6 = [
    "Tyson_Pitbull", "Princesa_Chihuahua", "ElMicho", "LaManchitas", "ElSolovino", "ElPrieto",
]

ACCIONES_ANIMALES_12 = [
    "caminar", "reposo", "sentarse", "acostarse", "levantarse", "mirar_sonido",
    "inclinar_cabeza", "olfatear", "mover_cola", "estirarse", "dormir", "rodear_personaje",
]

ACCIONES_SUENO = [
    "CORRER_SIN_AVANZAR", "DESLIZARSE_SIN_CAMINAR", "FLOTAR_GRAVEDAD_BAJA",
    "SALTO_GRAVEDAD_REDUCIDA", "CAMINAR_EN_EL_AIRE", "CALLE_INTERMINABLE",
]

ACCIONES_CUARTA_PARED = {
    "mirar_camara", "mirar_camara_cine", "mirar_camara_ayuda",
    "mirar_camara_decepcionado", "mirar_camara_mentira", "camara_post_estupidez",
}

ESCENARIOS_COLONIA = {
    "COLONIA_CALLE_BRIAN":  {"tipo": "colonia_zone", "origen": [-14.0, 0.0, 0.0], "desc": "Av. Principal frente a Casa de Brian (#205) y La Guadalupana (#204)."},
    "COLONIA_GUADALUPANA":  {"tipo": "colonia_zone", "origen": [-14.0, 4.7, 0.16], "desc": "Exterior de Abarrotes La Guadalupana (#204) sobre banqueta norte."},
    "COLONIA_CALLEJON":     {"tipo": "colonia_zone", "origen": [-26.0, 16.8, 0.02], "desc": "Callejon del Aguacate con grafitis, fogata en tambo y El Punto."},
    "COLONIA_CANCHA":       {"tipo": "colonia_zone", "origen": [19.0, 21.5, 0.02], "desc": "Cancha rapida de barrio para retas de futbol."},
    "COLONIA_PLACITA":      {"tipo": "colonia_zone", "origen": [35.8, 41.4, 0.16], "desc": "Placita triangular con monumento, bancas, elotes y jacarandas."},
    "COLONIA_KIOSCO":       {"tipo": "colonia_zone", "origen": [25.0, -22.0, 0.16], "desc": "Plaza del kiosco en la zona sur de San Judas del Sur."},
    "ESTUDIO_NEUTRO":       {"tipo": "estudio_neutro", "origen": [0.0, 0.0, 0.0], "desc": "Estudio neutro beige-gris para auditoria, entrevistas o meta-comedia."},
}

INTERIORES_MODULARES_10 = [
    "interior_tortilleria", "interior_casa_brian_sala_cocina", "interior_la_guadalupana",
    "interior_salon_clases", "interior_habitacion_brian", "interior_habitacion_ximena",
    "interior_casa_kevin", "interior_papeleria", "interior_estetica_karen",
    "interior_taller_bicicletas",
]

ESCENARIOS_MENTE_2 = ["mente_sala_control", "mente_vacia"]

# Escenarios v4 que tienen geometria especifica dedicada vs plantilla modular generica
ESCENARIOS_V4_DEDICADOS = {
    "templete_politico", "inauguracion_obra", "evento_campana",
    "mansion_lujo", "estadio", "laboratorio_ficticio",
    "tianguis", "mercado", "taqueria", "puesto_esquites", "puesto_tamales",
    "puesto_garnachas", "banqueta_ambulantes",
    "estudio_noticias", "programa_entrevistas", "programa_concursos",
    "set_podcast", "set_influencer", "conferencia_motivacional",
    "comercial_tv", "cabina_comentaristas", "estudio_grabacion",
    "debate_electoral", "conferencia_prensa",
    "espacio_exterior", "desierto", "playa", "futuro_distopico", "ciudad_futurista",
    "azotea", "gimnasio_barrio", "tribunal_ficticio", "tribunal_imaginario",
}

# Escenarios v4 callejeros que se superponen naturalmente sobre la Colonia CDMX
ESCENARIOS_V4_CALLEJEROS = {
    "templete_politico", "inauguracion_obra", "evento_campana",
}

# Gags que cuentan con construccion/animacion 3D real vs solo estado logico
GAGS_CON_VISUAL_3D = {
    "GAG_01_ESTACIONANDO", "GAG_05_BACHE_CRECIENTE", "GAG_06_OBRA_ABANDONADA", "GAG_09_DONA_CUBETAS",
}

FX_COMEDIA_17 = {
    "gota_sudor":           {"fn": "add_gota_sudor",            "tipo": "3d_cabeza",  "params": ["personaje", "inicio_s", "fin_s"]},
    "signo_exclamacion":    {"fn": "add_signo_exclamacion",     "tipo": "3d_cabeza",  "params": ["personaje", "inicio_s", "fin_s"]},
    "nube_polvo":           {"fn": "add_nube_polvo",            "tipo": "3d_suelo",   "params": ["personaje", "loc", "inicio_s", "fin_s"]},
    "signo_interrogacion":  {"fn": "add_signo_interrogacion",   "tipo": "3d_cabeza",  "params": ["personaje", "inicio_s", "fin_s"]},
    "lineas_sorpresa":      {"fn": "add_lineas_sorpresa",       "tipo": "3d_cabeza",  "params": ["personaje", "inicio_s", "fin_s"]},
    "estrellas_comicas":    {"fn": "add_estrellas_comicas",     "tipo": "3d_cabeza",  "params": ["personaje", "inicio_s", "fin_s"]},
    "indicador_confusion":  {"fn": "add_indicador_confusion",   "tipo": "3d_cabeza",  "params": ["personaje", "inicio_s", "fin_s"]},
    "triple_interrogacion": {"fn": "add_triple_interrogacion",  "tipo": "3d_cabeza",  "params": ["personaje", "inicio_s", "fin_s"]},
    "lineas_preocupacion":  {"fn": "add_lineas_preocupacion",   "tipo": "3d_rostro",  "params": ["personaje", "inicio_s", "fin_s"]},
    "lineas_velocidad":     {"fn": "add_lineas_velocidad",      "tipo": "3d_cuerpo",  "params": ["personaje", "inicio_s", "fin_s"]},
    "lineas_impacto":       {"fn": "add_lineas_impacto",        "tipo": "3d_cuerpo",  "params": ["personaje", "inicio_s", "fin_s"]},
    "ojos_abiertos":        {"fn": "set_ojos_reaccion",         "tipo": "rig_ojos",   "params": ["personaje", "inicio_s", "fin_s"]},
    "pupilas_reducidas":    {"fn": "set_ojos_reaccion",         "tipo": "rig_ojos",   "params": ["personaje", "inicio_s", "fin_s"]},
    "mirada_perdida":       {"fn": "set_ojos_reaccion",         "tipo": "rig_ojos",   "params": ["personaje", "inicio_s", "fin_s"]},
    "sombra_rostro":        {"fn": "add_sombra_rostro",         "tipo": "3d_rostro",  "params": ["personaje", "intensidad"]},
    "sonrojo":              {"fn": "set_color_facial_temporal", "tipo": "mat_rostro", "params": ["personaje"]},
    "palido":               {"fn": "set_color_facial_temporal", "tipo": "mat_rostro", "params": ["personaje"]},
    "morado":               {"fn": "set_color_facial_temporal", "tipo": "mat_rostro", "params": ["personaje"]},
    "verde_mareo":          {"fn": "set_color_facial_temporal", "tipo": "mat_rostro", "params": ["personaje"]},
    "fondo_oscuro":         {"fn": "add_fondo_dramatico",       "tipo": "3d_fondo",   "params": ["personaje"]},
    "fondo_blanco":         {"fn": "add_fondo_dramatico",       "tipo": "3d_fondo",   "params": ["personaje"]},
    "fondo_radial":         {"fn": "add_fondo_dramatico",       "tipo": "3d_fondo",   "params": ["personaje"]},
    "temblor_comico":       {"fn": "apply_temblor_comico",      "tipo": "rig_mov",    "params": ["personaje", "inicio_s", "fin_s", "intensidad"]},
}

EFECTOS_TEMPORALES_POST = {
    "congelamiento":        {"modulo": "fx_narrativos.py", "fn": "congelamiento_imagen",        "ejecutable": True},
    "camara_lenta":         {"modulo": "fx_narrativos.py", "fn": "camara_lenta",                "ejecutable": True},
    "camara_rapida":        {"modulo": "fx_narrativos.py", "fn": "camara_rapida",               "ejecutable": True},
    "rebobinado":           {"modulo": "fx_narrativos.py", "fn": "rebobinado",                  "ejecutable": True},
    "repeticion":           {"modulo": "fx_narrativos.py", "fn": "repeticion_instantanea",      "ejecutable": True},
    "tarjeta_narrativa":    {"modulo": "fx_narrativos.py", "fn": "tarjeta_narrativa",           "ejecutable": True},
    "etiqueta_narrativa":   {"modulo": "fx_narrativos.py", "fn": "estampar_etiqueta_narrativa", "ejecutable": True},
    "pantalla_dividida":    {"modulo": "fx_narrativos.py", "fn": "pantalla_dividida",           "ejecutable": True},
}

CUARTA_PARED_FX = {
    "modo_malla":        {"modulo": "cuarta_pared.py", "fn": "activar_modo_malla_temporal", "ejecutable": True},
    "revelar_estudio":   {"modulo": "cuarta_pared.py", "fn": "revelar_estudio_fondo",       "ejecutable": True},
    "encuentro_lowpoly": {"modulo": "cuarta_pared.py", "fn": "crear_encuentro_lowpoly",     "ejecutable": True},
    "senalar_subtitulo": {"modulo": "cuarta_pared.py", "fn": "senalar_hacia_ui",            "ejecutable": True},
    "senalar_hud":       {"modulo": "cuarta_pared.py", "fn": "senalar_hacia_ui",            "ejecutable": True},
}

TIPOS_REALIDAD_TEMPORAL = [
    "sueno", "pesadilla", "recuerdo", "fantasia", "exageracion",
    "mentira", "realidad_alternativa", "cutaway", "cuarta_pared", "mente_interior",
]

HORARIOS_VALIDOS = ["manana", "mediodia", "tarde", "atardecer", "noche"]
CLIMAS_VALIDOS = ["despejado", "lluvia", "nublado", "dia_de_muertos", "navidad", "primavera_jacarandas", "papel_picado"]
MODOS_VOZ_DIALOGO = [
    "normal", "susurro", "grito", "sarcasmo", "nervioso", "presumido",
    "enojado", "lloriqueo", "fuera_de_cuadro", "pensamiento", "interrumpido", "simultaneo",
]
MODOS_CENSURA = ["sin_censura", "parcial", "asteriscos", "pitido_visual"]
POSICIONES_SEMANTICAS_BASE = [
    "izquierda", "derecha", "centro", "fondo", "primer_plano",
    "frente_izq", "frente_der", "atras_izq", "atras_der",
    "junto_a_puerta", "puerta_umbral", "frente_mostrador", "detras_mostrador",
    "cliente_mostrador_1", "cliente_mostrador_2", "superficie_mostrador",
    "sentado_silla", "junto_ventana", "frente_casa",
    "banqueta_norte_centro", "banqueta_norte_der", "banqueta_norte_izq",
    "banqueta_sur_centro", "banqueta_sur_der", "banqueta_sur_izq",
    "calle_centro", "junto_bache", "atril", "liston", "bache",
    "sofa_izq", "sofa_der", "mesa_silla_izq", "escritorio_maestra",
    "pupitre_brian", "pupitre_kevin",
    "detras_personaje", "junto_personaje", "dentro_vehiculo",
]


class RegistroRecursos:
    """Registro centralizado e introspectivo de todos los recursos del universo El Brian V5.0."""

    def __init__(self) -> None:
        self._data: dict[str, dict[str, dict[str, Any]]] = {}
        self._build()

    def _build(self) -> None:
        # 1. Extraer catalogos reales desde codigo fuente (AST sin bpy)
        est_dicts = _extract_dict_keys_and_meta(PERSONAJES_DIR / "estilos_narrativos.py", ["ESTILOS_CONFIG"])
        esc4_dicts = _extract_dict_keys_and_meta(PERSONAJES_DIR / "escenarios_v4.py", ["CATALOGO_ESCENARIOS_V4"])
        props_dicts = _extract_dict_keys_and_meta(PERSONAJES_DIR / "props_v4.py", ["PROPS_CATALOG"])
        cam_p_dicts = _extract_dict_keys_and_meta(PERSONAJES_DIR / "camaras_preset.py", ["PRESETS", "FRAMING_VARIANTS"])
        cam_e_dicts = _extract_dict_keys_and_meta(PERSONAJES_DIR / "camaras_especiales.py", ["SPECIAL_CAMERA_PRESETS"])
        trn_dicts = _extract_dict_keys_and_meta(PERSONAJES_DIR / "transiciones_narrativas.py", ["TRANSICIONES_CATALOGO"])
        act_dicts = _extract_dict_keys_and_meta(
            PERSONAJES_DIR / "biblioteca_actuacion.py",
            ["ACTUACIONES", "ACTUACIONES_CINE", "ACTUACIONES_V3", "ACTUACIONES_V4"],
        )
        gags_dicts = _extract_dict_keys_and_meta(PERSONAJES_DIR / "gags_fondo.py", ["GAGS_CATALOGO"])
        ritmo_dicts = _extract_dict_keys_and_meta(PERSONAJES_DIR / "ritmo_comico.py", ["BEATS_COMICOS"])
        veh_dicts = _extract_dict_keys_and_meta(PERSONAJES_DIR / "transporte_v4.py", ["VEHICULOS_20"])
        inc_dicts = _extract_dict_keys_and_meta(PERSONAJES_DIR / "generador_incidentales.py", ["ROLES_INCIDENTALES"])
        vropa_dicts = _extract_dict_keys_and_meta(PERSONAJES_DIR / "variantes_ropa.py", ["VARIANTES"])
        vest4_dicts = _extract_dict_keys_and_meta(PERSONAJES_DIR / "vestuario_v4.py", ["OUTFITS_24", "VARIANTES_COTIDIANAS_EXTRA"])
        hud_dicts = _extract_dict_keys_and_meta(PERSONAJES_DIR / "hud_comedia.py", ["STAT_COLORS"])
        sat_dicts = _extract_dict_keys_and_meta(PERSONAJES_DIR / "satira_grafica.py", ["PARTIDOS_FICTICIOS"])

        # Personalidades JSON (si existe)
        pers_map: dict[str, Any] = {}
        pers_path = PROJECT_ROOT / "PERSONALIDADES_PERSONAJES.json"
        if pers_path.exists():
            pers_map = read_json(pers_path).get("personajes", {})

        # --- PERSONAJES HUMANOS (34) ---
        personajes: dict[str, dict[str, Any]] = {}
        for cid in HUMANOS_CANON_24:
            personajes[cid] = {
                "id": cid, "categoria": "personaje_humano", "subtipo": "canon_24",
                "modulo": "estudio_showcase.py", "funcion": "build_single_human",
                "parametros": ["loc", "do_rig"], "dependencias": ["rig_vivo.py", "cabeza_accesorios.py"],
                "compatibilidades": {"vestuario_universal": True, "props_mano": True, "actuaciones_humanas": True},
                "restricciones": [],
                "implementacion": "ejecutable_dedicado", "ejecutable": True,
                "estado_validacion": "validado_visualmente",
                "tiene_personalidad": cid in pers_map,
            }
        for cid in HUMANOS_SATIRICOS_10:
            personajes[cid] = {
                "id": cid, "categoria": "personaje_humano", "subtipo": "satirico_v4",
                "modulo": "estudio_showcase.py", "funcion": "build_single_human",
                "parametros": ["loc", "do_rig"], "dependencias": ["build_satiricos_10.py", "rig_vivo.py"],
                "compatibilidades": {"vestuario_universal": True, "props_mano": True, "actuaciones_humanas": True},
                "restricciones": [],
                "implementacion": "ejecutable_dedicado", "ejecutable": True,
                "estado_validacion": "validado_visualmente",
                "tiene_personalidad": cid in pers_map,
            }
        self._data["personajes"] = personajes

        # --- ANIMALES (6) ---
        animales: dict[str, dict[str, Any]] = {}
        for aid in ANIMALES_6:
            animales[aid] = {
                "id": aid, "categoria": "animal", "modulo": "estudio_showcase.py",
                "funcion": "build_single_animal", "parametros": ["loc", "do_rig"],
                "dependencias": ["rig_animal.py"],
                "compatibilidades": {"vestuario_universal": False, "props_mano": False, "actuaciones_animales": True},
                "restricciones": ["No admite vestuario humano ni agarre de props en mano."],
                "implementacion": "ejecutable_dedicado", "ejecutable": True,
                "estado_validacion": "validado_visualmente",
            }
        self._data["animales"] = animales

        # --- ROLES INCIDENTALES (17) ---
        incidentales: dict[str, dict[str, Any]] = {}
        for rol, spec in inc_dicts.get("ROLES_INCIDENTALES", {}).items():
            incidentales[rol] = {
                "id": rol, "categoria": "incidental", "patron_id": f"Inc_{rol}_<num>",
                "modulo": "generador_incidentales.py", "funcion": "generar_incidental",
                "parametros": ["rol", "idx", "loc", "seed", "do_rig", "with_prop"],
                "dependencias": ["build_nuevos_5.py", "rig_vivo.py", "props_v4.py"],
                "prop_defecto": spec.get("prop") if isinstance(spec, dict) else None,
                "compatibilidades": {"vestuario_universal": True, "props_mano": True},
                "restricciones": ["ID en guion debe seguir patron Inc_<rol>_<numero>"],
                "implementacion": "ejecutable_parametrico", "ejecutable": True,
                "estado_validacion": "validado_visualmente" if rol in {"funcionario", "reportero", "fotografo", "vecino", "trabajador", "cliente", "comerciante", "publico"} else "validado_funcionalmente",
            }
        self._data["incidentales"] = incidentales

        # --- ESCENARIOS (91) ---
        escenarios: dict[str, dict[str, Any]] = {}
        for sid, meta in ESCENARIOS_COLONIA.items():
            escenarios[sid] = {
                "id": sid, "categoria": "escenario", "subtipo": meta["tipo"],
                "modulo": "estudio_showcase.py" if sid == "ESTUDIO_NEUTRO" else "colonia_cdmx_v3.py",
                "funcion": "setup_neutral_studio" if sid == "ESTUDIO_NEUTRO" else "build_colonia_v3",
                "origen_defecto": meta["origen"], "descripcion": meta["desc"],
                "parametros": [], "dependencias": ["lookdev_mx.py", "compositor_mx.py"],
                "compatibilidades": {"horario": True, "clima": sid != "ESTUDIO_NEUTRO"},
                "restricciones": [],
                "implementacion": "ejecutable_dedicado", "ejecutable": True,
                "estado_validacion": "validado_visualmente",
            }
        for iid in INTERIORES_MODULARES_10:
            escenarios[iid] = {
                "id": iid, "categoria": "escenario", "subtipo": "interior_modular",
                "modulo": "interiores_modulares.py", "funcion": "build_interior",
                "origen_defecto": [0.0, 0.0, 0.0],
                "parametros": ["tipo", "origin"], "dependencias": ["escena_produccion.py"],
                "compatibilidades": {"horario": True, "clima": False},
                "restricciones": ["Usar anclajes de mobiliario para evitar colisiones con mostrador/mesas."],
                "implementacion": "ejecutable_dedicado", "ejecutable": True,
                "estado_validacion": "validado_visualmente",
            }
        for mid in ESCENARIOS_MENTE_2:
            escenarios[mid] = {
                "id": mid, "categoria": "escenario", "subtipo": "mente_interior",
                "modulo": "mundo_interior.py", "funcion": "build_mente_interior",
                "origen_defecto": [0.0, 0.0, 0.0],
                "parametros": ["origin", "modo", "alerta_roja", "bsod", "inteligencia_pct"],
                "dependencias": ["universos_temporales.py"],
                "compatibilidades": {"horario": False, "clima": False},
                "restricciones": [],
                "implementacion": "ejecutable_dedicado", "ejecutable": True,
                "estado_validacion": "validado_visualmente",
            }
        v4_visual = {"inauguracion_obra", "mansion_lujo", "estadio", "laboratorio_ficticio", "puesto_tamales", "azotea"}
        for sid, meta in esc4_dicts.get("CATALOGO_ESCENARIOS_V4", {}).items():
            is_ded = sid in ESCENARIOS_V4_DEDICADOS
            is_street = sid in ESCENARIOS_V4_CALLEJEROS
            escenarios[sid] = {
                "id": sid, "categoria": "escenario",
                "subtipo": "colonia_overlay" if is_street else "escenario_v4",
                "grupo_v4": meta.get("cat", "barrio") if isinstance(meta, dict) else "barrio",
                "descripcion": meta.get("desc", "") if isinstance(meta, dict) else "",
                "modulo": "escenarios_v4.py", "funcion": "load_escenario",
                "origen_defecto": [-18.0, 2.2, 0.02] if is_street else [0.0, 0.0, 0.0],
                "parametros": ["escenario_id", "origin"],
                "dependencias": ["colonia_cdmx_v3.py"] if is_street else [],
                "compatibilidades": {"horario": True, "clima": is_street},
                "restricciones": [] if is_ded else ["Usa plantilla modular generica (cuarto+escritorio); previsualizar antes de uso protagonico."],
                "implementacion": "ejecutable_dedicado" if is_ded else "ejecutable_plantilla_modular",
                "ejecutable": True,
                "estado_validacion": "validado_visualmente" if sid in v4_visual else "validado_funcionalmente",
            }
        self._data["escenarios"] = escenarios

        # --- VESTUARIOS (37) ---
        vestuarios: dict[str, dict[str, Any]] = {
            "base": {
                "id": "base", "categoria": "vestuario", "subtipo": "base",
                "modulo": "variantes_ropa.py", "funcion": "restaurar_ropa_base",
                "personaje_exclusivo": None, "solo_humanos": True,
                "parametros": ["root_obj"], "dependencias": [],
                "compatibilidades": {"humanos": True, "animales": False},
                "restricciones": [], "implementacion": "ejecutable_dedicado", "ejecutable": True,
                "estado_validacion": "validado_visualmente",
            }
        }
        for vid in vropa_dicts.get("VARIANTES", {}):
            vestuarios[vid] = {
                "id": vid, "categoria": "vestuario", "subtipo": "variante_universal",
                "modulo": "variantes_ropa.py", "funcion": "aplicar_variante_ropa",
                "personaje_exclusivo": None, "solo_humanos": True,
                "parametros": ["root_obj", "variante", "sin_gorra", "equipo"],
                "dependencias": ["ropa_y_mangas.py", "cabeza_accesorios.py"],
                "compatibilidades": {"humanos": True, "animales": False},
                "restricciones": ["No compatible con animales."],
                "implementacion": "ejecutable_dedicado", "ejecutable": True,
                "estado_validacion": "validado_visualmente",
            }
        for vid, meta in vest4_dicts.get("VARIANTES_COTIDIANAS_EXTRA", {}).items():
            vestuarios[vid] = {
                "id": vid, "categoria": "vestuario", "subtipo": "cotidiana_extra_v4",
                "modulo": "vestuario_v4.py", "funcion": "aplicar_outfit",
                "personaje_exclusivo": None, "solo_humanos": True,
                "parametros": ["root_obj", "outfit_id"], "dependencias": ["variantes_ropa.py"],
                "compatibilidades": {"humanos": True, "animales": False},
                "restricciones": ["No compatible con animales."],
                "implementacion": "ejecutable_dedicado", "ejecutable": True,
                "estado_validacion": "validado_funcionalmente",
            }
        for oid, meta in vest4_dicts.get("OUTFITS_24", {}).items():
            owner = meta.get("personaje") if isinstance(meta, dict) else None
            vestuarios[oid] = {
                "id": oid, "categoria": "vestuario", "subtipo": "outfit_referencia_v4",
                "nombre": meta.get("nombre", oid) if isinstance(meta, dict) else oid,
                "modulo": "vestuario_v4.py", "funcion": "aplicar_outfit",
                "personaje_exclusivo": owner, "solo_humanos": True,
                "parametros": ["root_obj", "outfit_id"], "dependencias": ["variantes_ropa.py", "cabeza_accesorios.py"],
                "compatibilidades": {"humanos": True, "animales": False, "personaje_unico": owner},
                "restricciones": [f"Exclusivo del personaje '{owner}'."] if owner else [],
                "implementacion": "ejecutable_dedicado", "ejecutable": True,
                "estado_validacion": "validado_visualmente",
            }
        self._data["vestuarios"] = vestuarios

        # --- PROPS (57) ---
        props: dict[str, dict[str, Any]] = {
            "bolsa_tortillas": {
                "id": "bolsa_tortillas", "categoria": "prop",
                "modulo": "rig_vivo.py", "funcion": "make_prop_mano",
                "slot_defecto": "hand_R", "parametros": ["tipo", "name"],
                "dependencias": ["rig_vivo.py"],
                "compatibilidades": {"humanos": True, "animales": False, "superficie": True},
                "restricciones": [], "implementacion": "ejecutable_dedicado", "ejecutable": True,
                "estado_validacion": "validado_visualmente",
            }
        }
        for pid, meta in props_dicts.get("PROPS_CATALOG", {}).items():
            grip = meta.get("grip", "hand_R") if isinstance(meta, dict) else "hand_R"
            props[pid] = {
                "id": pid, "categoria": "prop",
                "modulo": "props_v4.py", "funcion": "build_prop",
                "slot_defecto": grip, "parametros": ["prop_id", "name", "loc"],
                "dependencias": ["rig_vivo.py"],
                "compatibilidades": {"humanos": True, "animales": False, "superficie": True},
                "restricciones": ["Props tipo 'ground' se colocan en suelo/superficie en lugar de mano."] if grip == "ground" else [],
                "implementacion": "ejecutable_dedicado", "ejecutable": True,
                "estado_validacion": "validado_visualmente" if pid in {"refresco", "libreta", "boletos_rifa", "billete", "microfono", "carpeta", "celular", "balon", "tijeras_gigantes", "cubeta", "bolsa_mandado", "mochila"} else "validado_funcionalmente",
            }
        self._data["props"] = props

        # --- CAMARAS (58 incluyendo AUTO) ---
        camaras: dict[str, dict[str, Any]] = {
            "AUTO": {
                "id": "AUTO", "categoria": "camara", "subtipo": "automatica",
                "modulo": "motor_v5/director_fotografia.py", "funcion": "crear_camara_toma",
                "parametros": ["personajes", "acciones", "eje_accion"],
                "dependencias": ["camaras_preset.py", "camaras_especiales.py", "validar_camaras.py"],
                "compatibilidades": {"auto_correccion": True}, "restricciones": [],
                "implementacion": "ejecutable_dedicado", "ejecutable": True,
                "estado_validacion": "validado_funcionalmente",
            }
        }
        for cid, cfg in cam_p_dicts.get("PRESETS", {}).items():
            camaras[cid] = {
                "id": cid, "categoria": "camara", "subtipo": "preset_base",
                "modulo": "camaras_preset.py", "funcion": "make_preset_camera",
                "parametros": ["name", "preset", "target_loc", "facing_yaw", "lens_override", "fstop_override"],
                "dependencias": ["validar_camaras.py"], "compatibilidades": {"auto_correccion": True},
                "restricciones": [], "implementacion": "ejecutable_dedicado", "ejecutable": True,
                "estado_validacion": "validado_visualmente",
            }
        for cid, cfg in cam_p_dicts.get("FRAMING_VARIANTS", {}).items():
            camaras[cid] = {
                "id": cid, "categoria": "camara", "subtipo": "framing_vertical",
                "modulo": "camaras_preset.py", "funcion": "make_framing_camera",
                "parametros": ["name", "rigs", "variante", "facing_yaw", "look_room"],
                "dependencias": ["validar_camaras.py"], "compatibilidades": {"auto_correccion": True},
                "restricciones": [], "implementacion": "ejecutable_dedicado", "ejecutable": True,
                "estado_validacion": "validado_visualmente",
            }
        for cid, cfg in cam_e_dicts.get("SPECIAL_CAMERA_PRESETS", {}).items():
            camaras[cid] = {
                "id": cid, "categoria": "camara", "subtipo": "especial_v3",
                "modulo": "camaras_especiales.py", "funcion": "make_special_camera",
                "excepciones_default": cfg.get("exc", []) if isinstance(cfg, dict) else [],
                "parametros": ["name", "preset", "target_loc", "facing_yaw", "frame_start", "frame_end"],
                "dependencias": ["validar_camaras.py"], "compatibilidades": {"auto_correccion": True},
                "restricciones": [], "implementacion": "ejecutable_dedicado", "ejecutable": True,
                "estado_validacion": "validado_visualmente" if cid in {"contrapicado_heroico", "zoom_comico_repentino", "orbital", "pov_brian", "camara_seguridad", "camara_documental", "camara_celular", "picado_vulnerabilidad", "acercamiento_dramatico"} else "validado_funcionalmente",
            }
        self._data["camaras"] = camaras

        # --- ACTUACIONES (Humanas 133 + Sueno 6 + Animales 12) ---
        actuaciones: dict[str, dict[str, Any]] = {}
        for group_name, subtipo in (
            ("ACTUACIONES", "base_emocion"),
            ("ACTUACIONES_CINE", "cinematografica"),
            ("ACTUACIONES_V3", "narrativa_v3"),
            ("ACTUACIONES_V4", "comedia_satira_v4"),
        ):
            for aid in act_dicts.get(group_name, {}):
                actuaciones[aid] = {
                    "id": aid, "categoria": "actuacion", "subtipo": subtipo,
                    "modulo": "biblioteca_actuacion.py", "funcion": "apply_acting",
                    "solo_humanos": True, "rompe_cuarta_pared": aid in ACCIONES_CUARTA_PARED,
                    "parametros": ["intensidad", "direccion", "perfil", "look_target"],
                    "dependencias": ["rig_vivo.py"],
                    "compatibilidades": {"humanos": True, "animales": False},
                    "restricciones": [], "implementacion": "ejecutable_dedicado", "ejecutable": True,
                    "estado_validacion": "validado_visualmente",
                }
        for aid in ACCIONES_SUENO:
            actuaciones[aid] = {
                "id": aid, "categoria": "actuacion", "subtipo": "logica_sueno",
                "modulo": "estilos_narrativos.py", "funcion": aid.lower(),
                "solo_humanos": True, "rompe_cuarta_pared": False,
                "parametros": ["inicio_s", "fin_s"], "dependencias": ["rig_vivo.py"],
                "compatibilidades": {"humanos": True, "animales": False},
                "restricciones": ["Recomendada dentro de realidad_temporal tipo sueno o pesadilla."],
                "implementacion": "ejecutable_dedicado", "ejecutable": True,
                "estado_validacion": "validado_visualmente",
            }
        for aid in ACCIONES_ANIMALES_12:
            actuaciones[f"animal:{aid}"] = {
                "id": aid, "categoria": "actuacion_animal", "subtipo": "cuadrupedo",
                "modulo": "rig_animal.py", "funcion": "apply_animal_action",
                "solo_humanos": False, "solo_animales": True,
                "parametros": ["action", "phase", "orbit_center", "orbit_radius"],
                "dependencias": ["rig_animal.py"],
                "compatibilidades": {"humanos": False, "animales": True},
                "restricciones": ["Exclusiva para animales cuadrupedos."],
                "implementacion": "ejecutable_dedicado", "ejecutable": True,
                "estado_validacion": "validado_visualmente",
            }
        self._data["actuaciones"] = actuaciones

        # --- ESTILOS NARRATIVOS (21) ---
        estilos: dict[str, dict[str, Any]] = {}
        for eid, cfg in est_dicts.get("ESTILOS_CONFIG", {}).items():
            estilos[eid] = {
                "id": eid, "categoria": "estilo_narrativo",
                "nombre": cfg.get("nombre", eid) if isinstance(cfg, dict) else eid,
                "modulo": "estilos_narrativos.py", "funcion": "aplicar_estilo_narrativo",
                "internal_res": list(cfg.get("internal_res", (1080, 1920))) if isinstance(cfg, dict) else [1080, 1920],
                "step_fps": cfg.get("step_fps", 30) if isinstance(cfg, dict) else 30,
                "lod_level": cfg.get("lod_level") if isinstance(cfg, dict) else None,
                "parametros": ["intensidad", "subject_loc"],
                "dependencias": ["compositor_mx.py", "hud_comedia.py"],
                "compatibilidades": {"reversible": True}, "restricciones": [],
                "implementacion": "ejecutable_dedicado", "ejecutable": True,
                "estado_validacion": "validado_visualmente",
            }
        self._data["estilos"] = estilos

        # --- TRANSICIONES (29) ---
        transiciones: dict[str, dict[str, Any]] = {}
        for tid, cfg in trn_dicts.get("TRANSICIONES_CATALOGO", {}).items():
            transiciones[tid] = {
                "id": tid, "categoria": "transicion",
                "kind": cfg.get("kind", "cut") if isinstance(cfg, dict) else "cut",
                "duracion_defecto_s": cfg.get("dur", 0.0) if isinstance(cfg, dict) else 0.0,
                "modulo": "transiciones_narrativas.py", "funcion": "unir_con_transicion",
                "parametros": ["dur_s", "dur_frames"], "dependencias": ["ffmpeg"],
                "compatibilidades": {"conserva_duracion_en_v5": True}, "restricciones": [],
                "implementacion": "ejecutable_dedicado", "ejecutable": True,
                "estado_validacion": "validado_visualmente",
            }
        self._data["transiciones"] = transiciones

        # --- EFECTOS COMICOS, TEMPORALES, CUARTA PARED, HUD, SATIRA ---
        efectos: dict[str, dict[str, Any]] = {}
        for fxid, meta in FX_COMEDIA_17.items():
            efectos[fxid] = {
                "id": fxid, "categoria": "efecto_comedia_3d", "subtipo": meta["tipo"],
                "modulo": "fx_comedia.py", "funcion": meta["fn"],
                "parametros": meta["params"], "dependencias": ["rig_vivo.py"],
                "compatibilidades": {"combinable": True}, "restricciones": [],
                "implementacion": "ejecutable_dedicado", "ejecutable": True,
                "estado_validacion": "validado_visualmente",
            }
        for fxid, meta in EFECTOS_TEMPORALES_POST.items():
            efectos[fxid] = {
                "id": fxid, "categoria": "efecto_temporal_post",
                "modulo": meta["modulo"], "funcion": meta["fn"],
                "parametros": ["inicio_s", "duracion_s", "factor", "titulo", "subtitulo"],
                "dependencias": ["ffmpeg", "PIL"], "compatibilidades": {"combinable": True},
                "restricciones": [], "implementacion": "ejecutable_dedicado", "ejecutable": True,
                "estado_validacion": "validado_visualmente",
            }
        for fxid, meta in CUARTA_PARED_FX.items():
            efectos[fxid] = {
                "id": fxid, "categoria": "efecto_cuarta_pared",
                "modulo": meta["modulo"], "funcion": meta["fn"],
                "parametros": ["personaje", "objetos"], "dependencias": ["universos_temporales.py"],
                "compatibilidades": {"reversible": True}, "restricciones": [],
                "implementacion": "ejecutable_dedicado", "ejecutable": True,
                "estado_validacion": "validado_visualmente",
            }
        self._data["efectos"] = efectos

        # --- GAGS DE FONDO (13: diferenciando 3D vs estado logico!) ---
        gags: dict[str, dict[str, Any]] = {}
        for gid, meta in gags_dicts.get("GAGS_CATALOGO", {}).items():
            has_3d = gid in GAGS_CON_VISUAL_3D
            gags[gid] = {
                "id": gid, "categoria": "gag_fondo",
                "nombre": meta.get("nombre", gid) if isinstance(meta, dict) else gid,
                "ubicacion": meta.get("ubicacion", "") if isinstance(meta, dict) else "",
                "modulo": "gags_fondo.py", "funcion": "spawn_gag_visual" if has_3d else "activar_gag",
                "parametros": ["loc", "nivel"] if has_3d else ["activo"],
                "dependencias": ["colonia_cdmx_v3.py"] if has_3d else [],
                "compatibilidades": {"visual_3d": has_3d},
                "restricciones": [] if has_3d else ["Solo registro de estado logico; no genera geometria 3D dedicada todavia."],
                "implementacion": "ejecutable_3d" if has_3d else "solo_estado_logico",
                "ejecutable": has_3d,
                "estado_validacion": "validado_visualmente" if gid in {"GAG_01_ESTACIONANDO", "GAG_06_OBRA_ABANDONADA", "GAG_09_DONA_CUBETAS"} else ("validado_funcionalmente" if has_3d else "solo_catalogo"),
            }
        self._data["gags"] = gags

        # --- VEHICULOS INTERACTIVOS (20) ---
        vehiculos: dict[str, dict[str, Any]] = {}
        for vid, meta in veh_dicts.get("VEHICULOS_20", {}).items():
            vehiculos[vid] = {
                "id": vid, "categoria": "vehiculo",
                "modulo": "transporte_v4.py", "funcion": "build_vehiculo",
                "parametros": ["tipo", "name", "loc", "rot_z", "color_override"],
                "dependencias": ["transporte_v4.py"],
                "compatibilidades": {"puerta": True, "luces": True, "pasajeros": True},
                "restricciones": [], "implementacion": "ejecutable_dedicado", "ejecutable": True,
                "estado_validacion": "validado_visualmente" if vid in {"auto_compacto", "microbus", "taxi", "patrulla_ficticia", "moto_reparto", "bicicleta"} else "validado_funcionalmente",
            }
        self._data["vehiculos"] = vehiculos

        # --- RITMO COMICO, HORARIOS, CLIMAS, HUD, POSICIONES, REALIDADES ---
        self._data["ritmo_comico"] = {
            bid: {
                "id": bid, "categoria": "ritmo_comico",
                "duracion_s": meta.get("duracion_s", 0.0) if isinstance(meta, dict) else 0.0,
                "frames": meta.get("frames", 0) if isinstance(meta, dict) else 0,
                "modulo": "ritmo_comico.py", "funcion": "construir_linea_tiempo_comica",
                "implementacion": "ejecutable_dedicado", "ejecutable": True,
                "estado_validacion": "validado_visualmente" if bid == "silencio_post_remate" else "validado_funcionalmente",
            }
            for bid, meta in ritmo_dicts.get("BEATS_COMICOS", {}).items()
        }
        self._data["horarios"] = {
            h: {
                "id": h, "categoria": "horario", "modulo": "ambiente_modular.py",
                "funcion": "aplicar_horario", "ejecutable": True,
                "implementacion": "ejecutable_dedicado", "estado_validacion": "validado_visualmente",
            }
            for h in HORARIOS_VALIDOS
        }
        self._data["climas"] = {
            c: {
                "id": c, "categoria": "clima", "modulo": "ambiente_modular.py",
                "funcion": "aplicar_clima_temporada", "ejecutable": True,
                "implementacion": "ejecutable_dedicado",
                "estado_validacion": "validado_visualmente" if c in {"despejado", "lluvia", "nublado", "dia_de_muertos", "navidad"} else "validado_funcionalmente",
            }
            for c in CLIMAS_VALIDOS
        }
        self._data["hud_stats"] = {
            sn: {
                "id": sn, "categoria": "hud_stat", "modulo": "hud_comedia.py",
                "funcion": "draw_stat_bars", "ejecutable": True,
                "admite_negativos_y_sobrecarga": True,
                "implementacion": "ejecutable_dedicado", "estado_validacion": "validado_visualmente",
            }
            for sn in hud_dicts.get("STAT_COLORS", {})
        }
        self._data["partidos_ficticios"] = {
            pk: {
                "id": pk, "categoria": "satira_partido", "modulo": "satira_grafica.py",
                "funcion": "generar_lona_obra", "ejecutable": True,
                "nombre": pv.get("nombre", pk) if isinstance(pv, dict) else pk,
                "implementacion": "ejecutable_dedicado", "estado_validacion": "validado_visualmente",
            }
            for pk, pv in sat_dicts.get("PARTIDOS_FICTICIOS", {}).items()
        }
        self._data["posiciones"] = {
            pos: {
                "id": pos, "categoria": "posicion_semantica",
                "modulo": "motor_v5/posicionamiento_automatico.py", "funcion": "resolver_posicion_semantica",
                "ejecutable": True, "implementacion": "ejecutable_dedicado",
                "estado_validacion": "validado_funcionalmente",
            }
            for pos in POSICIONES_SEMANTICAS_BASE
        }
        self._data["realidades_temporales"] = {
            rt: {
                "id": rt, "categoria": "realidad_temporal",
                "modulo": "universos_temporales.py", "funcion": "RealidadTemporal",
                "ejecutable": True, "anidable": True, "reversible": True,
                "implementacion": "ejecutable_dedicado", "estado_validacion": "validado_visualmente",
            }
            for rt in TIPOS_REALIDAD_TEMPORAL
        }

    # --- CONSULTAS ---

    def categoria(self, nombre: str) -> dict[str, dict[str, Any]]:
        return self._data.get(nombre, {})

    def categorias(self) -> list[str]:
        return list(self._data.keys())

    def parsear_incidental(self, char_id: str) -> tuple[str, int] | None:
        """Reconoce IDs tipo 'Inc_reportero_1' o 'Inc_vecino_03' -> (rol, idx) si el rol existe."""
        m = re.match(r"^Inc_([a-zA-Z0-9_]+?)_(\d+)$", str(char_id))
        if not m:
            return None
        rol = m.group(1).lower()
        idx = int(m.group(2))
        if rol in self._data["incidentales"]:
            return rol, max(1, idx)
        return None

    def es_personaje_valido(self, char_id: str) -> bool:
        return (
            char_id in self._data["personajes"]
            or char_id in self._data["animales"]
            or self.parsear_incidental(char_id) is not None
        )

    def tipo_entidad(self, char_id: str) -> str | None:
        if char_id in self._data["personajes"]:
            return "humano"
        if char_id in self._data["animales"]:
            return "animal"
        if self.parsear_incidental(char_id) is not None:
            return "incidental"
        return None

    def es_vestuario_compatible(self, char_id: str, outfit_id: str) -> tuple[bool, str]:
        if outfit_id not in self._data["vestuarios"]:
            sugs = self.sugerir("vestuarios", outfit_id)
            return False, f"Vestuario inexistente '{outfit_id}'. Sugerencias: {sugs}"
        ent = self.tipo_entidad(char_id)
        if ent is None:
            return False, f"Personaje desconocido '{char_id}' para vestuario '{outfit_id}'."
        if ent == "animal":
            return False, f"Vestuario '{outfit_id}' incompatible con animal '{char_id}' (los animales no usan ropa humana)."
        spec = self._data["vestuarios"][outfit_id]
        owner = spec.get("personaje_exclusivo")
        if owner and owner != char_id:
            sugs = [
                k for k, v in self._data["vestuarios"].items()
                if v.get("personaje_exclusivo") in (None, char_id)
            ][:8]
            return False, (
                f"Vestuario '{outfit_id}' es exclusivo de '{owner}' y no es compatible con '{char_id}'. "
                f"Opciones compatibles para '{char_id}': {sugs}"
            )
        return True, "ok"

    def es_actuacion_valida(self, char_id: str, accion_id: str) -> tuple[bool, str]:
        ent = self.tipo_entidad(char_id)
        if ent == "animal":
            if f"animal:{accion_id}" in self._data["actuaciones"] or accion_id in ACCIONES_ANIMALES_12:
                return True, "ok"
            sugs = difflib.get_close_matches(accion_id, ACCIONES_ANIMALES_12, n=5, cutoff=0.3)
            return False, f"Accion '{accion_id}' no compatible con animal '{char_id}'. Acciones animales: {sugs or ACCIONES_ANIMALES_12[:6]}"
        # Humano o incidental
        if accion_id in self._data["actuaciones"] or accion_id.lower() in self._data["actuaciones"]:
            return True, "ok"
        human_acts = [k for k, v in self._data["actuaciones"].items() if not k.startswith("animal:")]
        sugs = difflib.get_close_matches(accion_id, human_acts, n=5, cutoff=0.4)
        return False, f"Actuacion desconocida '{accion_id}'. Sugerencias: {sugs}"

    def sugerir(self, categoria: str, valor: str, n: int = 5) -> list[str]:
        keys = list(self._data.get(categoria, {}).keys())
        if categoria == "personajes":
            keys += list(self._data.get("animales", {}).keys())
            keys += [f"Inc_{r}_1" for r in self._data.get("incidentales", {}).keys()]
        return difflib.get_close_matches(str(valor), keys, n=n, cutoff=0.35)

    def resumen_conteos(self) -> dict[str, int]:
        return {k: len(v) for k, v in self._data.items()}

    def exportar_dict(self) -> dict[str, Any]:
        return {
            "version": "5.0",
            "descripcion": "Registro centralizado de recursos ejecutables y logicos del motor universal El Brian V5.0.",
            "conteos": self.resumen_conteos(),
            "recursos": self._data,
        }

    def exportar_json(self, path: str | Path) -> Path:
        return write_json(path, self.exportar_dict())


_SINGLETON: RegistroRecursos | None = None


def get_registro(reload: bool = False) -> RegistroRecursos:
    global _SINGLETON
    if _SINGLETON is None or reload:
        _SINGLETON = RegistroRecursos()
    return _SINGLETON

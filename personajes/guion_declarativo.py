"""
Motor Declarativo de Guiones JSON v3.0 para "El Brian" (Sección 10).

Permite al guionista describir episodios completos y combinar estilos narrativos,
realidades temporales, cámaras especiales, actuaciones, vestuarios, efectos,
HUDs cómicos, transiciones y espacios reservados de diálogo SIN escribir Python.

Se integra directamente con `produccion_larga.py` (reanudación por toma, limpieza
de memoria, semillas reproducibles y validación estricta antes de renderizar).
"""

import json
from pathlib import Path

VALID_CHAR_IDS = {
    # 24 canon + 6 animales
    "ElBrian", "ElKevin", "ElMike", "ElGuero", "LaChayo", "Ximena", "ElSanti",
    "Mama", "DonRicardo", "DonaLety", "DonTono", "TioRafa", "SenoraPatricia",
    "MaestraVero", "LaValeria", "LaYuli", "DonaMeche", "AbueLupita", "DonChepe",
    "TioBeto", "DonBeto", "ElFlaco", "ElChuy", "ElGuicho",
    "Tyson_Pitbull", "Princesa_Chihuahua", "ElMicho", "LaManchitas", "ElSolovino", "ElPrieto",
    # 10 personajes secundarios satiricos v4.0
    "LicTrujillo", "ElMaster", "DonaConchita", "OficialRamirez", "BrandonFitness",
    "DonEustaquio", "DonaCubetas", "ElLicenciado", "ElRegio", "ElNomadaDigital",
}

VALID_CONTINUITY_MODES = {"AUTOCONCLUSIVO", "CONTINUIDAD_PARCIAL", "CONTINUIDAD_TOTAL"}

VALID_SCENARIOS = {
    "COLONIA_CALLE_BRIAN", "COLONIA_GUADALUPANA", "COLONIA_CALLEJON", "COLONIA_CANCHA",
    "COLONIA_PLACITA", "COLONIA_KIOSCO", "ESTUDIO_NEUTRO",
    "interior_tortilleria", "interior_casa_brian_sala_cocina", "interior_la_guadalupana",
    "interior_salon_clases", "interior_habitacion_brian", "interior_habitacion_ximena",
    "interior_casa_kevin", "interior_papeleria", "interior_estetica_karen",
    "interior_taller_bicicletas", "mente_sala_control", "mente_vacia",
}

VALID_HOURS = {"manana", "mediodia", "tarde", "atardecer", "noche"}
VALID_WEATHERS = {"despejado", "lluvia", "nublado", "dia_de_muertos", "navidad", "primavera_jacarandas", "papel_picado"}
VALID_OUTFITS = {
    "base", "uniforme_escolar", "uniforme_conalep", "deportivo", "pijama", "invierno", "fiesta", "jersey", "trabajo",
    "ropa_casa", "lluvia", "elegante", "disfraz_superheroe",
    "bryan_01", "bryan_02", "bryan_03", "bryan_04",
    "kevin_01", "kevin_02", "kevin_03", "kevin_04",
    "valeria_01", "valeria_02", "valeria_03", "valeria_04",
    "yuli_01", "yuli_02", "yuli_03", "yuli_04",
    "mike_01", "mike_02", "guero_01", "guero_02",
    "ximena_01", "ximena_02", "chayo_01", "chayo_02",
}
VALID_DREAM_ACTIONS = {
    "CORRER_SIN_AVANZAR", "DESLIZARSE_SIN_CAMINAR", "FLOTAR_GRAVEDAD_BAJA",
    "SALTO_GRAVEDAD_REDUCIDA", "CAMINAR_EN_EL_AIRE", "CALLE_INTERMINABLE",
}


def validar_guion_json(data: dict) -> dict:
    """
    Valida referencias, tiempos, estilos, cámaras, personajes, vestuarios, actuaciones,
    transiciones y compatibilidad de un guion declarativo JSON antes de renderizar.
    Retorna {"ok": bool, "errores": [...], "advertencias": [...], "duracion_total_s": float}.
    """
    import estilos_narrativos as estn
    import camaras_preset as cp
    import camaras_especiales as ce
    import transiciones_narrativas as trn
    import biblioteca_actuacion as act
    import escenarios_v4 as esc4
    import props_v4 as pr4
    import gags_fondo as gf

    errores = []
    advertencias = []
    recursos_nuevos_requeridos = []

    modo_cont = data.get("tipo_continuidad", "AUTOCONCLUSIVO")
    if modo_cont not in VALID_CONTINUITY_MODES:
        errores.append(f"tipo_continuidad invalido: '{modo_cont}'. Opciones: {sorted(VALID_CONTINUITY_MODES)}")

    tomas = data.get("tomas")
    if not isinstance(tomas, list) or not tomas:
        return {"ok": False, "errores": ["El guion debe contener una lista no vacía en 'tomas'."], "advertencias": [], "recursos_nuevos_requeridos": [], "duracion_total_s": 0.0}

    valid_scens = VALID_SCENARIOS | set(esc4.CATALOGO_ESCENARIOS_V4.keys())
    valid_cams = set(cp.PRESETS.keys()) | set(cp.FRAMING_VARIANTS.keys()) | set(ce.SPECIAL_CAMERA_PRESETS.keys())
    valid_acts = set(act.ALL_ACTUACIONES.keys()) | VALID_DREAM_ACTIONS
    valid_props = set(pr4.PROPS_CATALOG.keys()) | {"bolsa_tortillas"}

    ids_vistos = set()
    dur_total = 0.0
    for idx, t in enumerate(tomas):
        tid = t.get("id", f"TOMA_{idx+1:02d}")
        if tid in ids_vistos:
            errores.append(f"[{tid}] ID de toma duplicado.")
        ids_vistos.add(tid)

        dur = t.get("duracion_segundos")
        if not isinstance(dur, (int, float)) or dur <= 0:
            errores.append(f"[{tid}] 'duracion_segundos' debe ser un número positivo.")
        else:
            dur_total += float(dur)

        esc = t.get("escenario", "COLONIA_CALLE_BRIAN")
        if esc not in valid_scens:
            if t.get("permitir_recurso_nuevo"):
                recursos_nuevos_requeridos.append({"toma": tid, "tipo": "escenario", "id": esc})
            else:
                errores.append(f"[{tid}] Escenario desconocido: '{esc}'.")

        estilo = t.get("estilo", "REALIDAD")
        if estilo not in estn.ESTILOS_CONFIG:
            errores.append(f"[{tid}] Estilo narrativo desconocido: '{estilo}'.")

        hora = t.get("hora", "atardecer")
        if hora not in VALID_HOURS:
            errores.append(f"[{tid}] Hora desconocida: '{hora}'.")

        clima = t.get("clima", "despejado")
        if clima not in VALID_WEATHERS:
            errores.append(f"[{tid}] Clima desconocido: '{clima}'.")

        cam = t.get("camara", "plano_medio")
        if cam.lower() not in valid_cams:
            errores.append(f"[{tid}] Cámara desconocida: '{cam}'.")

        for ch in t.get("personajes", []):
            cid = ch["id"] if isinstance(ch, dict) else ch
            if cid not in VALID_CHAR_IDS and not str(cid).startswith("Inc_"):
                if t.get("permitir_recurso_nuevo"):
                    recursos_nuevos_requeridos.append({"toma": tid, "tipo": "personaje", "id": cid})
                else:
                    errores.append(f"[{tid}] Personaje inexistente en el canon: '{cid}'.")

        for pr in t.get("props", []):
            pid = pr["id"] if isinstance(pr, dict) else pr
            if pid not in valid_props:
                if t.get("permitir_recurso_nuevo"):
                    recursos_nuevos_requeridos.append({"toma": tid, "tipo": "prop", "id": pid})
                else:
                    advertencias.append(f"[{tid}] Prop no catalogado: '{pid}'.")

        for gid in t.get("gags_fondo", []):
            if gid not in gf.GAGS_CATALOGO:
                advertencias.append(f"[{tid}] Gag de fondo no registrado: '{gid}'.")

        for instr in t.get("instrucciones_especiales", []):
            recursos_nuevos_requeridos.append({"toma": tid, "tipo": "instruccion_especial", "detalle": instr})

        for cid, var in (t.get("vestuario") or {}).items():
            if cid not in VALID_CHAR_IDS:
                errores.append(f"[{tid}] Vestuario asignado a personaje desconocido: '{cid}'.")
            if var not in VALID_OUTFITS:
                errores.append(f"[{tid}] Variante de vestuario desconocida: '{var}'.")

        for acc in t.get("acciones", []):
            ac_nm = acc.get("accion", "")
            if ac_nm not in valid_acts and ac_nm.lower() not in valid_acts:
                errores.append(f"[{tid}] Acción/actuación desconocida: '{ac_nm}'.")

        for tk in ("transicion_entrada", "transicion_salida"):
            tv = t.get(tk)
            if tv and tv.lower() not in trn.TRANSICIONES_CATALOGO:
                errores.append(f"[{tid}] {tk} desconocida: '{tv}'.")

        # Advertencias de compatibilidad útil
        if estilo in ("SUENO_RETRO", "SUENO_RETRO_EXTREMO", "PESADILLA") and not t.get("realidad_temporal"):
            advertencias.append(f"[{tid}] Estilo '{estilo}' sin 'realidad_temporal' explícita (se aislará automáticamente).")

    return {
        "ok": len(errores) == 0,
        "errores": errores,
        "advertencias": advertencias,
        "recursos_nuevos_requeridos": recursos_nuevos_requeridos,
        "tipo_continuidad": modo_cont,
        "total_tomas": len(tomas),
        "duracion_total_s": round(dur_total, 2),
    }


def cargar_y_validar_guion(json_path: str | Path) -> tuple[dict, dict]:
    p = Path(json_path)
    data = json.loads(p.read_text(encoding="utf-8"))
    rep = validar_guion_json(data)
    if not rep["ok"]:
        raise ValueError("Errores en guion declarativo:\n - " + "\n - ".join(rep["errores"]))
    return data, rep

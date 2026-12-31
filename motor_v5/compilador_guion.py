"""
Compilador Declarativo de Guiones JSON V5.0 para "El Brian".

Convierte cualquier guion JSON compatible con v4 o v5 (incluyendo ejemplo_guion_v4.json
sin modificar su contenido) en un manifiesto compilado determinista, validando estrictamente:
  - Estructura, tipos y ausencia de codigo arbitrario.
  - Existencia y compatibilidad de todos los recursos contra RegistroRecursos.
  - Duraciones positivas e intervalos de acciones/movimientos/dialogos dentro de la toma.
  - Compatibilidad de vestuario por personaje (y rechazo de ropa humana en animales).
  - Conflictos de props (doble ocupacion de mano, portador ausente, transferencia invalida).
  - Solapamiento de posiciones entre personajes en una misma toma.
  - Integridad de la pila de realidades temporales (imposible salir de una realidad inexistente).
  - Distincion honesta entre recursos 3D ejecutables y recursos de solo estado logico.
"""

from __future__ import annotations

import hashlib
import math
import re
from pathlib import Path
from typing import Any

from motor_v5 import __version__ as MOTOR_VERSION
from motor_v5.entorno import read_json, write_json
from motor_v5.registro_recursos import (
    CLIMAS_VALIDOS,
    HORARIOS_VALIDOS,
    MODOS_CENSURA,
    MODOS_VOZ_DIALOGO,
    POSICIONES_SEMANTICAS_BASE,
    TIPOS_REALIDAD_TEMPORAL,
    RegistroRecursos,
    get_registro,
)

VALID_CONTINUITY_MODES = {"AUTOCONCLUSIVO", "CONTINUIDAD_PARCIAL", "CONTINUIDAD_TOTAL"}
_FORBIDDEN_CODE_KEYS = {"python", "code", "eval", "exec", "script_code", "lambda", "__code__"}
_FORBIDDEN_CODE_PATTERNS = re.compile(r"(__import__\s*\(|eval\s*\(|exec\s*\(|os\.system\s*\(|subprocess\.)", re.I)


def _err(path: str, code: str, mensaje: str, sugerencias: list[str] | None = None) -> dict[str, Any]:
    d: dict[str, Any] = {"path": path, "code": code, "mensaje": mensaje}
    if sugerencias:
        d["sugerencias"] = sugerencias
    return d


def _warn(path: str, code: str, mensaje: str) -> dict[str, Any]:
    return {"path": path, "code": code, "mensaje": mensaje}


def _scan_unsafe_code(obj: Any, path: str, errores: list[dict[str, Any]]) -> None:
    if isinstance(obj, dict):
        for k, v in obj.items():
            kl = str(k).lower()
            p = f"{path}.{k}"
            if kl in _FORBIDDEN_CODE_KEYS:
                errores.append(_err(p, "ARBITRARY_CODE_FORBIDDEN", f"Clave prohibida '{k}': el guion solo admite datos declarativos."))
            _scan_unsafe_code(v, p, errores)
    elif isinstance(obj, list):
        for i, item in enumerate(obj):
            _scan_unsafe_code(item, f"{path}[{i}]", errores)
    elif isinstance(obj, str):
        if _FORBIDDEN_CODE_PATTERNS.search(obj):
            errores.append(_err(path, "ARBITRARY_CODE_FORBIDDEN", "Se detecto patron de ejecucion de codigo arbitrario en texto declarativo."))


def _seed_from_id(text: str) -> int:
    return int(hashlib.sha256(text.encode("utf-8")).hexdigest()[:8], 16) % 1_000_000


def _normalize_camara(cam_raw: Any) -> dict[str, Any]:
    if isinstance(cam_raw, str):
        return {
            "tipo": cam_raw,
            "objetivo": None,
            "movimiento": None,
            "lente": None,
            "fstop": None,
            "distancia": None,
            "angulo_yaw": None,
            "altura_offset": 0.0,
            "look_room": 0.0,
            "excepciones": [],
            "ubicacion_forzada": None,
            "objetivo_forzado": None,
        }
    if isinstance(cam_raw, dict):
        return {
            "tipo": cam_raw.get("tipo", cam_raw.get("preset", "AUTO")),
            "objetivo": cam_raw.get("objetivo"),
            "movimiento": cam_raw.get("movimiento"),
            "lente": cam_raw.get("lente"),
            "fstop": cam_raw.get("fstop"),
            "distancia": cam_raw.get("distancia"),
            "angulo_yaw": cam_raw.get("angulo_yaw"),
            "altura_offset": cam_raw.get("altura_offset", 0.0),
            "look_room": cam_raw.get("look_room", 0.0),
            "excepciones": list(cam_raw.get("excepciones", [])) if isinstance(cam_raw.get("excepciones", []), list) else [],
            "ubicacion_forzada": cam_raw.get("ubicacion_forzada"),
            "objetivo_forzado": cam_raw.get("objetivo_forzado"),
        }
    return {
        "tipo": "AUTO",
        "objetivo": None,
        "movimiento": None,
        "lente": None,
        "fstop": None,
        "distancia": None,
        "angulo_yaw": None,
        "altura_offset": 0.0,
        "look_room": 0.0,
        "excepciones": [],
        "ubicacion_forzada": None,
        "objetivo_forzado": None,
    }


def _estimate_dialogue_duration(texto: str, modo: str = "normal", chars_per_sec: float = 13.0) -> float:
    """Estima duracion provisional (en segundos) de una linea de dialogo sin modificar sistemas de audio."""
    clean = re.sub(r"\s+", " ", (texto or "").strip())
    if not clean:
        return 0.6
    mult = {
        "grito": 0.92,
        "susurro": 1.18,
        "sarcasmo": 1.12,
        "nervioso": 0.88,
        "interrumpido": 0.78,
    }.get(modo, 1.0)
    est = (len(clean) / max(6.0, chars_per_sec)) * mult + 0.25
    return round(max(0.6, min(14.0, est)), 3)


def compilar_guion(
    raw_data: dict[str, Any],
    registro: RegistroRecursos | None = None,
    seed_override: int | None = None,
    audio_durations: dict[str, float] | None = None,
) -> dict[str, Any]:
    """
    Valida y compila un guion JSON declarativo en instrucciones internas normalizadas.
    Retorna:
      {
        "ok": bool,
        "errores": [...],
        "advertencias": [...],
        "recursos_nuevos_requeridos": [...],
        "guion_compilado": {...} | None,
      }
    """
    reg = registro or get_registro()
    errores: list[dict[str, Any]] = []
    advertencias: list[dict[str, Any]] = []
    recursos_nuevos: list[dict[str, Any]] = []

    if not isinstance(raw_data, dict):
        return {
            "ok": False,
            "errores": [_err("$", "INVALID_ROOT", "La raiz del guion JSON debe ser un objeto.")],
            "advertencias": [],
            "recursos_nuevos_requeridos": [],
            "guion_compilado": None,
        }

    # 0. Seguridad: bloquear cualquier intento de codigo ejecutable embebido
    _scan_unsafe_code(raw_data, "$", errores)

    # 1. Metadatos de episodio
    ep_id = str(raw_data.get("episodio_id", "")).strip()
    if not ep_id:
        errores.append(_err("$.episodio_id", "MISSING_EPISODE_ID", "Falta 'episodio_id' (identificador unico del episodio)."))
        ep_id = "EP_SIN_ID"

    titulo = str(raw_data.get("titulo", ep_id)).strip()
    sinopsis = str(raw_data.get("sinopsis", "")).strip()

    modo_cont = raw_data.get("tipo_continuidad", "AUTOCONCLUSIVO")
    if modo_cont not in VALID_CONTINUITY_MODES:
        errores.append(_err(
            "$.tipo_continuidad", "INVALID_CONTINUITY_MODE",
            f"tipo_continuidad invalido: '{modo_cont}'.", sorted(VALID_CONTINUITY_MODES),
        ))

    censura = raw_data.get("censura_subtitulos", "sin_censura")
    if censura not in MODOS_CENSURA:
        errores.append(_err(
            "$.censura_subtitulos", "INVALID_CENSORSHIP_MODE",
            f"censura_subtitulos invalido: '{censura}'.", MODOS_CENSURA,
        ))

    raw_fps = raw_data.get("fps", 30)
    if isinstance(raw_fps, bool) or not isinstance(raw_fps, (int, float)) or not math.isfinite(float(raw_fps)) or float(raw_fps) != int(raw_fps):
        errores.append(_err("$.fps", "INVALID_FPS", f"fps invalido: {raw_fps!r}. Debe ser un entero entre 1 y 120 (canon: 30)."))
        fps = 30
    else:
        fps = int(raw_fps)
        if fps <= 0 or fps > 120:
            errores.append(_err("$.fps", "INVALID_FPS", f"fps invalido: {fps}. Debe ser 30 (o 1..120)."))
            fps = 30

    raw_seed = seed_override if seed_override is not None else raw_data.get("semilla", _seed_from_id(ep_id))
    if isinstance(raw_seed, bool) or not isinstance(raw_seed, (int, float)) or not math.isfinite(float(raw_seed)) or float(raw_seed) != int(raw_seed):
        errores.append(_err("$.semilla", "INVALID_SEED", f"semilla invalida: {raw_seed!r}. Debe ser un entero."))
        base_seed = _seed_from_id(ep_id)
    else:
        base_seed = int(raw_seed)
    consecuencias = list(raw_data.get("consecuencias_permanentes", []))
    refs_ext = dict(raw_data.get("referencias_temporales_externas", {}))

    tomas_raw = raw_data.get("tomas")
    if not isinstance(tomas_raw, list) or not tomas_raw:
        errores.append(_err("$.tomas", "MISSING_SHOTS", "El guion debe contener una lista no vacia en 'tomas'."))
        return {
            "ok": False, "errores": errores, "advertencias": advertencias,
            "recursos_nuevos_requeridos": recursos_nuevos, "guion_compilado": None,
        }

    # 2. Compilar cada toma + verificar pila de realidades temporales y continuidad de props
    tomas_comp: list[dict[str, Any]] = []
    ids_vistos: set[str] = set()
    reality_stack: list[dict[str, Any]] = []
    # Seguimiento de portadores de props a lo largo del episodio (para validar transferencias entre tomas)
    known_prop_holders: dict[str, str] = {}
    recursos_usados: dict[str, set[str]] = {
        "personajes": set(), "animales": set(), "incidentales": set(),
        "escenarios": set(), "vestuarios": set(), "props": set(),
        "camaras": set(), "actuaciones": set(), "estilos": set(),
        "transiciones": set(), "efectos": set(), "gags": set(),
        "vehiculos": set(),
    }

    dur_map = audio_durations or {}
    esc_cat = reg.categoria("escenarios")
    est_cat = reg.categoria("estilos")
    cam_cat = reg.categoria("camaras")
    trn_cat = reg.categoria("transiciones")
    prop_cat = reg.categoria("props")
    fx_cat = reg.categoria("efectos")
    gag_cat = reg.categoria("gags")
    veh_cat = reg.categoria("vehiculos")
    ritmo_cat = reg.categoria("ritmo_comico")
    cam_keys_lower = {k.lower(): k for k in cam_cat}

    for idx, t in enumerate(tomas_raw):
        tpath = f"$.tomas[{idx}]"
        if not isinstance(t, dict):
            errores.append(_err(tpath, "INVALID_SHOT", "Cada toma debe ser un objeto JSON."))
            continue

        tid = str(t.get("id", f"T{idx + 1:02d}")).strip()
        if tid in ids_vistos:
            errores.append(_err(f"{tpath}.id", "DUPLICATE_SHOT_ID", f"ID de toma duplicado: '{tid}'."))
        ids_vistos.add(tid)

        allow_new = bool(t.get("permitir_recurso_nuevo", False))

        # Duracion
        dur_raw = t.get("duracion_segundos")
        if not isinstance(dur_raw, (int, float)) or dur_raw <= 0:
            errores.append(_err(
                f"{tpath}.duracion_segundos", "INVALID_DURATION",
                f"[{tid}] 'duracion_segundos' debe ser un numero positivo (recibido: {dur_raw!r}).",
            ))
            dur_s = 1.0
        else:
            dur_s = float(dur_raw)

        # Escenario
        esc = str(t.get("escenario", "COLONIA_CALLE_BRIAN"))
        if esc not in esc_cat:
            if allow_new:
                recursos_nuevos.append({"toma": tid, "tipo": "escenario", "id": esc})
            else:
                errores.append(_err(
                    f"{tpath}.escenario", "UNKNOWN_SCENARIO",
                    f"[{tid}] Escenario inexistente: '{esc}'.", reg.sugerir("escenarios", esc),
                ))
        else:
            recursos_usados["escenarios"].add(esc)
            if esc_cat[esc].get("implementacion") == "ejecutable_plantilla_modular":
                advertencias.append(_warn(
                    f"{tpath}.escenario", "GENERIC_SCENARIO_TEMPLATE",
                    f"[{tid}] Escenario '{esc}' usa plantilla modular generica; recomendable previsualizar.",
                ))

        # Estilo
        estilo = str(t.get("estilo", "REALIDAD"))
        if estilo not in est_cat:
            errores.append(_err(
                f"{tpath}.estilo", "UNKNOWN_STYLE",
                f"[{tid}] Estilo narrativo inexistente: '{estilo}'.", reg.sugerir("estilos", estilo),
            ))
        else:
            recursos_usados["estilos"].add(estilo)

        # Hora y clima
        hora = str(t.get("hora", "atardecer"))
        if hora not in HORARIOS_VALIDOS:
            errores.append(_err(f"{tpath}.hora", "UNKNOWN_HOUR", f"[{tid}] Hora invalida: '{hora}'.", HORARIOS_VALIDOS))

        clima = str(t.get("clima", "despejado"))
        if clima not in CLIMAS_VALIDOS:
            errores.append(_err(f"{tpath}.clima", "UNKNOWN_WEATHER", f"[{tid}] Clima invalido: '{clima}'.", CLIMAS_VALIDOS))

        # Camara
        cam_norm = _normalize_camara(t.get("camara", "AUTO"))
        cam_tipo = str(cam_norm["tipo"])
        if cam_tipo.lower() not in cam_keys_lower:
            errores.append(_err(
                f"{tpath}.camara", "UNKNOWN_CAMERA",
                f"[{tid}] Camara desconocida: '{cam_tipo}'.", reg.sugerir("camaras", cam_tipo),
            ))
        else:
            cam_norm["tipo"] = cam_keys_lower[cam_tipo.lower()]
            recursos_usados["camaras"].add(cam_norm["tipo"])

        raw_yaw = cam_norm.get("angulo_yaw")
        if raw_yaw is not None:
            if isinstance(raw_yaw, bool) or not isinstance(raw_yaw, (int, float)) or not math.isfinite(float(raw_yaw)):
                errores.append(_err(
                    f"{tpath}.camara.angulo_yaw", "INVALID_CAMERA_YAW",
                    f"[{tid}] 'camara.angulo_yaw' debe ser un numero finito en radianes o null (recibido: {raw_yaw!r}).",
                ))
                cam_norm["angulo_yaw"] = None
            else:
                cam_norm["angulo_yaw"] = float(raw_yaw)

        for field_name, err_code_cam in (
            ("altura_offset", "INVALID_CAMERA_HEIGHT_OFFSET"),
            ("look_room", "INVALID_CAMERA_LOOK_ROOM"),
        ):
            raw_val = cam_norm.get(field_name)
            if raw_val is None:
                cam_norm[field_name] = 0.0
            elif isinstance(raw_val, bool) or not isinstance(raw_val, (int, float)) or not math.isfinite(float(raw_val)):
                errores.append(_err(
                    f"{tpath}.camara.{field_name}", err_code_cam,
                    f"[{tid}] 'camara.{field_name}' debe ser un numero finito (recibido: {raw_val!r}).",
                ))
                cam_norm[field_name] = 0.0
            else:
                cam_norm[field_name] = float(raw_val)

        # Realidad temporal (soporta entrada, salida, aislada/cutaway y anidamiento)
        rt_raw = t.get("realidad_temporal")
        rt_norm: dict[str, Any] | None = None
        if rt_raw is not None:
            if not isinstance(rt_raw, dict):
                errores.append(_err(f"{tpath}.realidad_temporal", "INVALID_TEMPORAL_REALITY", "realidad_temporal debe ser un objeto."))
            else:
                rt_accion = str(rt_raw.get("accion", "aislada")).lower()
                rt_tipo = str(rt_raw.get("tipo", "cutaway")).lower()
                rt_nombre = str(rt_raw.get("nombre", f"rt_{tid}"))
                if rt_accion not in ("entrar", "salir", "aislada", "mantener"):
                    errores.append(_err(
                        f"{tpath}.realidad_temporal.accion", "INVALID_REALITY_ACTION",
                        f"[{tid}] Accion de realidad temporal invalida: '{rt_accion}'.",
                        ["aislada", "entrar", "mantener", "salir"],
                    ))
                if rt_accion != "salir" and rt_tipo not in TIPOS_REALIDAD_TEMPORAL:
                    errores.append(_err(
                        f"{tpath}.realidad_temporal.tipo", "UNKNOWN_REALITY_TYPE",
                        f"[{tid}] Tipo de realidad temporal invalido: '{rt_tipo}'.", TIPOS_REALIDAD_TEMPORAL,
                    ))
                if rt_accion == "salir":
                    if not reality_stack:
                        errores.append(_err(
                            f"{tpath}.realidad_temporal", "EXIT_NONEXISTENT_REALITY",
                            f"[{tid}] Intento de salir de una realidad temporal ('{rt_nombre}') cuando no hay ninguna realidad temporal activa.",
                        ))
                    else:
                        top = reality_stack[-1]
                        if rt_raw.get("nombre") and top["nombre"] != rt_nombre:
                            errores.append(_err(
                                f"{tpath}.realidad_temporal.nombre", "REALITY_STACK_MISMATCH",
                                f"[{tid}] Intento de salir de realidad '{rt_nombre}' pero la realidad activa es '{top['nombre']}'.",
                            ))
                        else:
                            reality_stack.pop()
                elif rt_accion == "entrar":
                    reality_stack.append({"nombre": rt_nombre, "tipo": rt_tipo, "toma_inicio": tid})
                # "aislada" entra y sale dentro de esta misma toma (ej. cutaway de una sola toma)
                rt_norm = {
                    "accion": rt_accion,
                    "tipo": rt_tipo,
                    "nombre": rt_nombre,
                    "revertir_al_salir": bool(rt_raw.get("revertir_al_salir", True)),
                    "nivel_anidamiento": len(reality_stack) + (1 if rt_accion == "aislada" else 0),
                }
        elif estilo in ("SUENO_RETRO", "SUENO_RETRO_EXTREMO", "PESADILLA") and not reality_stack:
            advertencias.append(_warn(
                f"{tpath}.estilo", "AUTO_ISOLATED_REALITY",
                f"[{tid}] Estilo '{estilo}' sin 'realidad_temporal' explicita: se aislara automaticamente sin propagar cambios al canon.",
            ))

        # Personajes
        chars_comp: list[dict[str, Any]] = []
        chars_in_shot: set[str] = set()
        seen_anchors: dict[str, str] = {}
        seen_explicit_coords: list[tuple[str, tuple[float, float, float]]] = []
        excepciones_vis = set(t.get("excepciones_visuales", []))

        for c_idx, ch in enumerate(t.get("personajes", [])):
            cpath = f"{tpath}.personajes[{c_idx}]"
            if isinstance(ch, str):
                ch_d: dict[str, Any] = {"id": ch}
            elif isinstance(ch, dict):
                ch_d = dict(ch)
            else:
                errores.append(_err(cpath, "INVALID_CHARACTER_SPEC", "Cada personaje debe ser string o objeto."))
                continue

            cid = str(ch_d.get("id", "")).strip()
            if not reg.es_personaje_valido(cid):
                if allow_new:
                    recursos_nuevos.append({"toma": tid, "tipo": "personaje", "id": cid})
                else:
                    errores.append(_err(
                        f"{cpath}.id", "UNKNOWN_CHARACTER",
                        f"[{tid}] Personaje inexistente: '{cid}'.", reg.sugerir("personajes", cid),
                    ))
                continue

            if cid in chars_in_shot:
                errores.append(_err(f"{cpath}.id", "DUPLICATE_CHARACTER_IN_SHOT", f"[{tid}] Personaje '{cid}' duplicado en la misma toma."))
                continue

            chars_in_shot.add(cid)
            ent_type = reg.tipo_entidad(cid)
            if ent_type == "humano":
                recursos_usados["personajes"].add(cid)
            elif ent_type == "animal":
                recursos_usados["animales"].add(cid)
            else:
                recursos_usados["incidentales"].add(cid)

            pos_spec = ch_d.get("pos", "centro")
            # Validar solapamiento de posiciones entre personajes
            if "permitir_solapamiento" not in excepciones_vis:
                if isinstance(pos_spec, str) and not pos_spec.startswith(("detras_personaje", "junto_personaje")):
                    if pos_spec in seen_anchors:
                        errores.append(_err(
                            f"{cpath}.pos", "OVERLAPPING_CHARACTERS",
                            f"[{tid}] Personaje '{cid}' se superpone con '{seen_anchors[pos_spec]}' en la misma posicion '{pos_spec}'.",
                        ))
                    else:
                        seen_anchors[pos_spec] = cid
                elif isinstance(pos_spec, (list, tuple)) and len(pos_spec) >= 2:
                    px, py = float(pos_spec[0]), float(pos_spec[1])
                    pz = float(pos_spec[2]) if len(pos_spec) >= 3 else 0.0
                    for prev_cid, (ox, oy, oz) in seen_explicit_coords:
                        dist = math.hypot(px - ox, py - oy)
                        if dist < 0.50 and abs(pz - oz) < 1.2:
                            errores.append(_err(
                                f"{cpath}.pos", "OVERLAPPING_CHARACTERS",
                                f"[{tid}] Personajes '{cid}' y '{prev_cid}' superpuestos a {dist:.2f} m (< 0.50 m).",
                            ))
                    seen_explicit_coords.append((cid, (px, py, pz)))

            chars_comp.append({
                "id": cid,
                "entidad": ent_type,
                "pos": pos_spec,
                "pos_ref": ch_d.get("pos_ref"),
                "mirada": ch_d.get("mirada"),
                "yaw": ch_d.get("yaw"),
                "sentado": bool(ch_d.get("sentado", False)),
                "escala": ch_d.get("escala"),
                "entrada": ch_d.get("entrada"),
                "salida": ch_d.get("salida"),
                "vehiculo": ch_d.get("vehiculo"),
                "asiento_idx": int(ch_d.get("asiento_idx", 0)),
            })

        # Vestuario (con validacion estricta de compatibilidad por personaje!)
        vestuario_comp: dict[str, str] = {}
        for cid, var in (t.get("vestuario") or {}).items():
            vpath = f"{tpath}.vestuario.{cid}"
            if not reg.es_personaje_valido(cid):
                errores.append(_err(vpath, "UNKNOWN_CHARACTER", f"[{tid}] Vestuario asignado a personaje inexistente: '{cid}'.", reg.sugerir("personajes", cid)))
                continue
            ok_v, msg_v = reg.es_vestuario_compatible(cid, str(var))
            if not ok_v:
                errores.append(_err(vpath, "INCOMPATIBLE_OUTFIT", f"[{tid}] {msg_v}"))
                continue
            vestuario_comp[cid] = str(var)
            recursos_usados["vestuarios"].add(str(var))

        # Props y deteccion estricta de conflictos de mano / portador!
        props_comp: list[dict[str, Any]] = []
        hand_occupancy: dict[tuple[str, str], str] = {}
        shot_prop_holders: dict[str, str] = dict(known_prop_holders)
        for p_idx, pr in enumerate(t.get("props", [])):
            ppath = f"{tpath}.props[{p_idx}]"
            if isinstance(pr, str):
                pr_d: dict[str, Any] = {"id": pr}
            elif isinstance(pr, dict):
                pr_d = dict(pr)
            else:
                errores.append(_err(ppath, "INVALID_PROP_SPEC", "Cada prop debe ser string o objeto."))
                continue

            pid = str(pr_d.get("id", "")).strip()
            if pid not in prop_cat:
                if allow_new:
                    recursos_nuevos.append({"toma": tid, "tipo": "prop", "id": pid})
                else:
                    errores.append(_err(
                        f"{ppath}.id", "UNKNOWN_PROP",
                        f"[{tid}] Prop inexistente: '{pid}'.", reg.sugerir("props", pid),
                    ))
                continue

            recursos_usados["props"].add(pid)
            portador = pr_d.get("portador")
            slot = pr_d.get("mano") or pr_d.get("slot") or prop_cat[pid].get("slot_defecto", "hand_R")
            inst_id = str(pr_d.get("instancia_id") or pid)

            if portador is not None:
                if not reg.es_personaje_valido(str(portador)):
                    errores.append(_err(f"{ppath}.portador", "UNKNOWN_CHARACTER", f"[{tid}] Portador inexistente '{portador}' para prop '{pid}'."))
                elif str(portador) not in chars_in_shot:
                    errores.append(_err(f"{ppath}.portador", "PROP_HOLDER_NOT_IN_SHOT", f"[{tid}] Portador '{portador}' del prop '{pid}' no aparece en la toma."))
                elif reg.tipo_entidad(str(portador)) == "animal":
                    errores.append(_err(f"{ppath}.portador", "PROP_CONFLICT", f"[{tid}] El animal '{portador}' no puede sostener el prop '{pid}' en mano."))
                elif slot in ("hand_R", "hand_L", "back"):
                    key = (str(portador), str(slot))
                    if key in hand_occupancy:
                        errores.append(_err(
                            ppath, "PROP_HAND_CONFLICT",
                            f"[{tid}] Conflicto de objetos: '{portador}' ya sostiene '{hand_occupancy[key]}' en '{slot}' y no puede sostener '{pid}' simultaneamente en la misma mano.",
                        ))
                    else:
                        hand_occupancy[key] = pid
                        shot_prop_holders[inst_id] = str(portador)
                        shot_prop_holders[pid] = str(portador)

            props_comp.append({
                "id": pid,
                "instancia_id": inst_id,
                "portador": portador,
                "slot": slot,
                "pos": pr_d.get("pos") or pr_d.get("superficie"),
                "rot": pr_d.get("rot"),
                "heredar": bool(pr_d.get("heredar", False)),
            })

        # Transferencias de props (ej. Dona Lety coloca refresco -> Brian toma refresco!)
        transf_comp: list[dict[str, Any]] = []
        for tr_idx, tr in enumerate(t.get("transferencias_props", [])):
            trpath = f"{tpath}.transferencias_props[{tr_idx}]"
            if not isinstance(tr, dict):
                errores.append(_err(trpath, "INVALID_TRANSFER", "Cada transferencia de prop debe ser un objeto."))
                continue
            pid = str(tr.get("prop_id", tr.get("prop", ""))).strip()
            if pid not in prop_cat:
                errores.append(_err(f"{trpath}.prop_id", "UNKNOWN_PROP", f"[{tid}] Prop inexistente en transferencia: '{pid}'.", reg.sugerir("props", pid)))
                continue
            ts = float(tr.get("tiempo_s", 0.0))
            if ts < 0 or ts > dur_s:
                errores.append(_err(f"{trpath}.tiempo_s", "TRANSFER_OUT_OF_RANGE", f"[{tid}] Transferencia en {ts}s fuera de [0, {dur_s}]."))
            de = tr.get("de")
            a = tr.get("a")
            slot_a = tr.get("mano") or tr.get("slot") or prop_cat[pid].get("slot_defecto", "hand_R")
            if de and de not in ("superficie", "mostrador", "mesa", "suelo", "escenario") and not str(de).startswith("superficie_"):
                if str(de) not in chars_in_shot:
                    errores.append(_err(f"{trpath}.de", "PROP_CONFLICT", f"[{tid}] Origen de transferencia '{de}' no esta en la toma."))
            if a and a not in ("superficie", "mostrador", "mesa", "suelo", "escenario") and not str(a).startswith("superficie_"):
                if str(a) not in chars_in_shot:
                    errores.append(_err(f"{trpath}.a", "PROP_CONFLICT", f"[{tid}] Destino de transferencia '{a}' no esta en la toma."))
                elif reg.tipo_entidad(str(a)) == "animal":
                    errores.append(_err(f"{trpath}.a", "PROP_CONFLICT", f"[{tid}] El animal '{a}' no puede recibir '{pid}' en mano."))
                else:
                    shot_prop_holders[pid] = str(a)
            elif a:
                shot_prop_holders[pid] = str(a)

            transf_comp.append({
                "prop_id": pid,
                "instancia_id": str(tr.get("instancia_id") or pid),
                "de": de,
                "a": a,
                "slot": slot_a,
                "superficie": tr.get("superficie"),
                "tiempo_s": ts,
            })

        # Actualizar mapa global de portadores si no es realidad aislada que revierte
        if not (rt_norm and rt_norm["accion"] == "aislada" and rt_norm["revertir_al_salir"]):
            known_prop_holders.update(shot_prop_holders)

        # Vehiculos interactivos
        vehiculos_comp: list[dict[str, Any]] = []
        for v_idx, vh in enumerate(t.get("vehiculos", [])):
            vpath = f"{tpath}.vehiculos[{v_idx}]"
            if not isinstance(vh, dict):
                errores.append(_err(vpath, "INVALID_VEHICLE", "Cada vehiculo debe ser un objeto."))
                continue
            vtipo = str(vh.get("tipo", ""))
            if vtipo not in veh_cat:
                errores.append(_err(f"{vpath}.tipo", "UNKNOWN_VEHICLE", f"[{tid}] Vehiculo inexistente: '{vtipo}'.", reg.sugerir("vehiculos", vtipo)))
                continue
            recursos_usados["vehiculos"].add(vtipo)
            vehiculos_comp.append({
                "id": str(vh.get("id", f"Veh_{vtipo}_{v_idx+1}")),
                "tipo": vtipo,
                "pos": vh.get("pos", "calle_centro"),
                "rot_z": float(vh.get("rot_z", 0.0)),
                "luces": bool(vh.get("luces", False)),
                "puerta_abierta": bool(vh.get("puerta_abierta", False)),
                "color": vh.get("color"),
                "movimiento": vh.get("movimiento"),
            })

        # Gags de fondo (diferenciando 3D vs estado logico!)
        gags_comp: list[dict[str, Any]] = []
        for g_idx, g in enumerate(t.get("gags_fondo", [])):
            gpath = f"{tpath}.gags_fondo[{g_idx}]"
            gid = g["id"] if isinstance(g, dict) else str(g)
            if gid not in gag_cat:
                errores.append(_err(gpath, "UNKNOWN_GAG", f"[{tid}] Gag de fondo inexistente: '{gid}'.", reg.sugerir("gags", gid)))
                continue
            recursos_usados["gags"].add(gid)
            gmeta = gag_cat[gid]
            if not gmeta.get("ejecutable"):
                advertencias.append(_warn(
                    gpath, "LOGICAL_ONLY_GAG",
                    f"[{tid}] Gag '{gid}' solo existe como registro logico (sin geometria 3D dedicada todavia).",
                ))
            gags_comp.append({
                "id": gid,
                "nivel": int(g.get("nivel", 1)) if isinstance(g, dict) else 1,
                "pos": g.get("pos") if isinstance(g, dict) else None,
                "ejecutable_3d": bool(gmeta.get("ejecutable")),
            })

        # Acciones (validacion de existencia + compatibilidad + intervalo estricto dentro de [0, dur_s])
        acciones_comp: list[dict[str, Any]] = []
        for a_idx, acc in enumerate(t.get("acciones", [])):
            apath = f"{tpath}.acciones[{a_idx}]"
            if not isinstance(acc, dict):
                errores.append(_err(apath, "INVALID_ACTION", "Cada accion debe ser un objeto."))
                continue
            pid = str(acc.get("personaje", "")).strip()
            act_id = str(acc.get("accion", "")).strip()
            if not reg.es_personaje_valido(pid):
                errores.append(_err(f"{apath}.personaje", "UNKNOWN_CHARACTER", f"[{tid}] Personaje inexistente en accion: '{pid}'.", reg.sugerir("personajes", pid)))
                continue
            if pid not in chars_in_shot:
                errores.append(_err(f"{apath}.personaje", "ACTOR_NOT_IN_SHOT", f"[{tid}] Accion asignada a '{pid}' que no aparece en personajes de la toma."))
            ok_a, msg_a = reg.es_actuacion_valida(pid, act_id)
            if not ok_a:
                errores.append(_err(f"{apath}.accion", "UNKNOWN_ACTION", f"[{tid}] {msg_a}"))
                continue
            recursos_usados["actuaciones"].add(act_id)

            ini_s = float(acc.get("inicio_s", 0.0))
            fin_s = float(acc.get("fin_s", dur_s))
            if ini_s < -1e-6 or fin_s > dur_s + 1e-6 or fin_s < ini_s:
                errores.append(_err(
                    apath, "ACTION_OUT_OF_RANGE",
                    f"[{tid}] Accion '{act_id}' de '{pid}' tiene intervalo [{ini_s}, {fin_s}] fuera de la duracion de la toma [0, {dur_s}].",
                ))
            acciones_comp.append({
                "personaje": pid,
                "accion": act_id,
                "inicio_s": ini_s,
                "fin_s": fin_s,
                "intensidad": float(acc.get("intensidad", 1.0)),
                "direccion": float(acc.get("direccion", 0.0)),
                "prioridad": int(acc.get("prioridad", 10)),
                "transicion_pose": str(acc.get("transicion_pose", "smooth")),
                "mirada": acc.get("mirada"),
                "anticipacion_s": float(acc.get("anticipacion_s", 0.15)),
                "recuperacion_s": float(acc.get("recuperacion_s", 0.18)),
            })

        # Movimientos / Trayectorias (v5)
        movs_comp: list[dict[str, Any]] = []
        for m_idx, mv in enumerate(t.get("movimientos", []) or t.get("trayectorias", [])):
            mpath = f"{tpath}.movimientos[{m_idx}]"
            if not isinstance(mv, dict):
                errores.append(_err(mpath, "INVALID_MOVEMENT", "Cada movimiento debe ser un objeto."))
                continue
            pid = str(mv.get("personaje", "")).strip()
            if pid not in chars_in_shot:
                errores.append(_err(f"{mpath}.personaje", "ACTOR_NOT_IN_SHOT", f"[{tid}] Movimiento para '{pid}' que no aparece en la toma."))
                continue
            ini_s = float(mv.get("inicio_s", 0.0))
            fin_s = float(mv.get("fin_s", dur_s))
            if ini_s < -1e-6 or fin_s > dur_s + 1e-6 or fin_s <= ini_s:
                errores.append(_err(
                    mpath, "MOVEMENT_OUT_OF_RANGE",
                    f"[{tid}] Movimiento de '{pid}' tiene intervalo [{ini_s}, {fin_s}] invalido para toma [0, {dur_s}].",
                ))
            movs_comp.append({
                "personaje": pid,
                "tipo": str(mv.get("tipo", "caminar")),  # caminar | correr | entrar | salir | deslizar | girar
                "de": mv.get("de"),
                "a": mv.get("a"),
                "inicio_s": ini_s,
                "fin_s": fin_s,
                "yaw_final": mv.get("yaw_final"),
                "puerta": mv.get("puerta"),
            })

        # Cambios de mirada / emocion / posicion explicitos (v5)
        cambios_mirada = list(t.get("cambios_mirada", []))
        for cm_idx, cm in enumerate(cambios_mirada):
            ts = float(cm.get("tiempo_s", 0.0))
            if ts < 0 or ts > dur_s:
                errores.append(_err(f"{tpath}.cambios_mirada[{cm_idx}]", "EVENT_OUT_OF_RANGE", f"[{tid}] Cambio de mirada en {ts}s fuera de [0, {dur_s}]."))

        # Dialogos (referencia narrativa y temporal SIN generar audio!)
        dialogos_comp: list[dict[str, Any]] = []
        for d_idx, dlg in enumerate(t.get("dialogos", [])):
            dpath = f"{tpath}.dialogos[{d_idx}]"
            if not isinstance(dlg, dict):
                errores.append(_err(dpath, "INVALID_DIALOGUE", "Cada dialogo debe ser un objeto."))
                continue
            pid = str(dlg.get("personaje", "")).strip()
            if not reg.es_personaje_valido(pid):
                errores.append(_err(f"{dpath}.personaje", "UNKNOWN_CHARACTER", f"[{tid}] Personaje inexistente en dialogo: '{pid}'.", reg.sugerir("personajes", pid)))
                continue
            modo = str(dlg.get("modo", "normal"))
            if modo not in MODOS_VOZ_DIALOGO:
                errores.append(_err(f"{dpath}.modo", "UNKNOWN_VOICE_MODE", f"[{tid}] Modo de voz desconocido: '{modo}'.", MODOS_VOZ_DIALOGO))
            dlg_id = str(dlg.get("id") or f"{tid}_D{d_idx + 1:02d}")
            ini_s = float(dlg.get("inicio_s", 0.0))
            texto = str(dlg.get("texto", ""))
            # Duracion: prioridad externa (audio_durations) -> explicita en guion -> estimada provisional
            if dlg_id in dur_map:
                d_dur = float(dur_map[dlg_id])
                dur_estado = "definitiva"
            elif isinstance(dlg.get("duracion_s"), (int, float)) and dlg["duracion_s"] > 0:
                d_dur = float(dlg["duracion_s"])
                dur_estado = "explicita"
            else:
                d_dur = _estimate_dialogue_duration(texto, modo=modo)
                dur_estado = "provisional"
            if ini_s < -1e-6 or ini_s > dur_s + 1e-6:
                errores.append(_err(f"{dpath}.inicio_s", "DIALOGUE_OUT_OF_RANGE", f"[{tid}] Dialogo '{dlg_id}' inicia en {ini_s}s fuera de [0, {dur_s}]."))
            fin_dlg = min(dur_s, round(ini_s + d_dur, 3))
            dialogos_comp.append({
                "id": dlg_id,
                "personaje": pid,
                "texto": texto,
                "modo": modo,
                "intencion": str(dlg.get("intencion", "dialogo")),
                "emocion": str(dlg.get("emocion", "neutral")),
                "inicio_s": ini_s,
                "fin_s": fin_dlg,
                "duracion_s": round(d_dur, 3),
                "duracion_estado": dur_estado,
                "pausa_despues_s": float(dlg.get("pausa_despues_s", 0.0)),
                "interrumpe": bool(dlg.get("interrumpe", False)),
                "fonemas": dlg.get("fonemas"),
            })

        # FX Comedia 3D
        fx_comp: list[dict[str, Any]] = []
        for f_idx, fx in enumerate(t.get("fx_comedia", [])):
            fpath = f"{tpath}.fx_comedia[{f_idx}]"
            if isinstance(fx, str):
                fx_d: dict[str, Any] = {"tipo": fx}
            elif isinstance(fx, dict):
                fx_d = dict(fx)
            else:
                errores.append(_err(fpath, "INVALID_FX", "Cada fx_comedia debe ser string o objeto."))
                continue
            ftipo = str(fx_d.get("tipo", ""))
            if ftipo not in fx_cat or fx_cat[ftipo].get("categoria") != "efecto_comedia_3d":
                errores.append(_err(fpath, "UNKNOWN_FX", f"[{tid}] Efecto comico 3D desconocido: '{ftipo}'.", reg.sugerir("efectos", ftipo)))
                continue
            recursos_usados["efectos"].add(ftipo)
            fx_comp.append({
                "tipo": ftipo,
                "personaje": fx_d.get("personaje"),
                "inicio_s": float(fx_d.get("inicio_s", 0.0)),
                "fin_s": float(fx_d.get("fin_s", dur_s)),
                "intensidad": float(fx_d.get("intensidad", 1.0)),
            })

        # Efectos temporales / post (fx_narrativos)
        ef_temp_comp: list[dict[str, Any]] = []
        for et_idx, et in enumerate(t.get("efectos_temporales", [])):
            etpath = f"{tpath}.efectos_temporales[{et_idx}]"
            et_d = {"tipo": et} if isinstance(et, str) else dict(et)
            etipo = str(et_d.get("tipo", ""))
            if etipo not in fx_cat or fx_cat[etipo].get("categoria") != "efecto_temporal_post":
                errores.append(_err(etpath, "UNKNOWN_TEMPORAL_FX", f"[{tid}] Efecto temporal desconocido: '{etipo}'."))
                continue
            recursos_usados["efectos"].add(etipo)
            ef_temp_comp.append(et_d)

        # Cuarta pared
        cp_comp: list[dict[str, Any]] = []
        for cp_idx, cp_item in enumerate(t.get("cuarta_pared", [])):
            cppath = f"{tpath}.cuarta_pared[{cp_idx}]"
            cp_d = {"tipo": cp_item} if isinstance(cp_item, str) else dict(cp_item)
            ctipo = str(cp_d.get("tipo", ""))
            if ctipo not in fx_cat or fx_cat[ctipo].get("categoria") != "efecto_cuarta_pared":
                errores.append(_err(cppath, "UNKNOWN_FOURTH_WALL_FX", f"[{tid}] Efecto de cuarta pared desconocido: '{ctipo}'."))
                continue
            recursos_usados["efectos"].add(ctipo)
            cp_comp.append(cp_d)

        # Ritmo comico
        ritmo = t.get("ritmo_comico")
        if ritmo and str(ritmo) not in ritmo_cat:
            errores.append(_err(f"{tpath}.ritmo_comico", "UNKNOWN_COMIC_BEAT", f"[{tid}] Ritmo comico desconocido: '{ritmo}'.", list(ritmo_cat.keys())))

        # Transiciones
        tr_in = str(t.get("transicion_entrada", "corte_directo")).lower()
        tr_out = str(t.get("transicion_salida", "corte_directo")).lower()
        for tk, tv in (("transicion_entrada", tr_in), ("transicion_salida", tr_out)):
            if tv not in trn_cat:
                errores.append(_err(f"{tpath}.{tk}", "UNKNOWN_TRANSITION", f"[{tid}] {tk} desconocida: '{tv}'.", reg.sugerir("transiciones", tv)))
            else:
                recursos_usados["transiciones"].add(tv)

        shot_seed = int(t.get("semilla", (base_seed + (idx + 1) * 7919) % 1_000_000))

        tomas_comp.append({
            "indice": idx,
            "id": tid,
            "duracion_segundos": dur_s,
            "escenario": esc,
            "estilo": estilo,
            "hora": hora,
            "clima": clima,
            "camara": cam_norm,
            "personajes": chars_comp,
            "vestuario": vestuario_comp,
            "props": props_comp,
            "transferencias_props": transf_comp,
            "vehiculos": vehiculos_comp,
            "gags_fondo": gags_comp,
            "acciones": acciones_comp,
            "movimientos": movs_comp,
            "cambios_mirada": cambios_mirada,
            "cambios_emocion": list(t.get("cambios_emocion", [])),
            "cambios_posicion": list(t.get("cambios_posicion", [])),
            "interacciones": list(t.get("interacciones", [])),
            "dialogos": dialogos_comp,
            "realidad_temporal": rt_norm,
            "hud": t.get("hud"),
            "satira_grafica": t.get("satira_grafica"),
            "fx_comedia": fx_comp,
            "efectos_temporales": ef_temp_comp,
            "cuarta_pared": cp_comp,
            "ritmo_comico": ritmo,
            "transicion_entrada": tr_in,
            "transicion_salida": tr_out,
            "transicion_duracion_s": t.get("transicion_duracion_s"),
            "transicion_duracion_frames": t.get("transicion_duracion_frames"),
            "excepciones_visuales": sorted(excepciones_vis),
            "instrucciones_direccion": t.get("instrucciones_direccion", ""),
            "semilla": shot_seed,
        })

    # Comprobar si quedo alguna realidad temporal abierta sin cerrar
    if reality_stack:
        advertencias.append(_warn(
            "$.tomas", "UNCLOSED_TEMPORAL_REALITY",
            f"Quedaron {len(reality_stack)} realidades temporales abiertas al final del episodio ({[r['nombre'] for r in reality_stack]}); se cerraran automaticamente al concluir.",
        ))

    if errores:
        return {
            "ok": False,
            "errores": errores,
            "advertencias": advertencias,
            "recursos_nuevos_requeridos": recursos_nuevos,
            "guion_compilado": None,
        }

    compiled = {
        "version_compilador": MOTOR_VERSION,
        "episodio_id": ep_id,
        "titulo": titulo,
        "sinopsis": sinopsis,
        "tipo_continuidad": modo_cont,
        "consecuencias_permanentes": consecuencias,
        "censura_subtitulos": censura,
        "fps": fps,
        "resolucion": [1080, 1920],
        "formato": "9:16",
        "sin_audio": True,
        "semilla": base_seed,
        "referencias_temporales_externas": refs_ext,
        "total_tomas": len(tomas_comp),
        "duracion_total_s": round(sum(x["duracion_segundos"] for x in tomas_comp), 4),
        "recursos_usados": {k: sorted(v) for k, v in recursos_usados.items()},
        "advertencias": advertencias,
        "recursos_nuevos_requeridos": recursos_nuevos,
        "tomas": tomas_comp,
    }

    return {
        "ok": True,
        "errores": [],
        "advertencias": advertencias,
        "recursos_nuevos_requeridos": recursos_nuevos,
        "guion_compilado": compiled,
    }


def compilar_archivo(
    json_path: str | Path,
    registro: RegistroRecursos | None = None,
    seed_override: int | None = None,
    audio_durations: dict[str, float] | None = None,
) -> dict[str, Any]:
    raw = read_json(json_path)
    return compilar_guion(raw, registro=registro, seed_override=seed_override, audio_durations=audio_durations)


def generar_esquema_json_v5(registro: RegistroRecursos | None = None) -> dict[str, Any]:
    """Genera un JSON Schema Draft 2020-12 completo y sincronizado con los recursos reales del proyecto."""
    reg = registro or get_registro()
    esc_enum = sorted(reg.categoria("escenarios").keys())
    est_enum = sorted(reg.categoria("estilos").keys())
    cam_enum = sorted(reg.categoria("camaras").keys())
    trn_enum = sorted(reg.categoria("transiciones").keys())
    vest_enum = sorted(reg.categoria("vestuarios").keys())
    prop_enum = sorted(reg.categoria("props").keys())
    gag_enum = sorted(reg.categoria("gags").keys())
    veh_enum = sorted(reg.categoria("vehiculos").keys())
    ritmo_enum = sorted(reg.categoria("ritmo_comico").keys())
    fx3d_enum = sorted(k for k, v in reg.categoria("efectos").items() if v.get("categoria") == "efecto_comedia_3d")
    act_enum = sorted(
        (v["id"] for v in reg.categoria("actuaciones").values())
    )

    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "$id": "https://elbrian.local/schemas/guion_v5.schema.json",
        "title": "Guion Declarativo Universal — El Brian V5.0",
        "description": "Esquema oficial retrocompatible con v4 (ejemplo_guion_v4.json) para produccion automatica JSON a Video 3D sin audio.",
        "type": "object",
        "required": ["episodio_id", "titulo", "tomas"],
        "additionalProperties": False,
        "properties": {
            "episodio_id": {"type": "string", "minLength": 1, "description": "Identificador unico del episodio (sin espacios recomendados)."},
            "titulo": {"type": "string", "minLength": 1},
            "tipo_continuidad": {"type": "string", "enum": sorted(VALID_CONTINUITY_MODES), "default": "AUTOCONCLUSIVO"},
            "sinopsis": {"type": "string", "default": ""},
            "consecuencias_permanentes": {"type": "array", "items": {"type": "string"}, "default": []},
            "censura_subtitulos": {"type": "string", "enum": MODOS_CENSURA, "default": "sin_censura"},
            "fps": {"type": "integer", "const": 30, "default": 30},
            "semilla": {"type": "integer", "minimum": 0, "description": "Semilla determinista para animaciones automaticas."},
            "referencias_temporales_externas": {"type": "object", "description": "Mapa opcional dialogo_id -> duracion_s externa."},
            "tomas": {
                "type": "array",
                "minItems": 1,
                "items": {
                    "type": "object",
                    "required": ["id", "duracion_segundos", "escenario"],
                    "properties": {
                        "id": {"type": "string", "minLength": 1},
                        "duracion_segundos": {"type": "number", "exclusiveMinimum": 0},
                        "escenario": {"type": "string", "enum": esc_enum},
                        "estilo": {"type": "string", "enum": est_enum, "default": "REALIDAD"},
                        "hora": {"type": "string", "enum": HORARIOS_VALIDOS, "default": "atardecer"},
                        "clima": {"type": "string", "enum": CLIMAS_VALIDOS, "default": "despejado"},
                        "camara": {
                            "oneOf": [
                                {"type": "string", "enum": cam_enum},
                                {
                                    "type": "object",
                                    "properties": {
                                        "tipo": {"type": "string", "enum": cam_enum, "default": "AUTO"},
                                        "objetivo": {"type": ["string", "null"]},
                                        "movimiento": {"type": ["string", "null"]},
                                        "lente": {"type": ["number", "null"], "minimum": 16, "maximum": 120},
                                        "fstop": {"type": ["number", "null"]},
                                        "distancia": {"type": ["number", "null"]},
                                        "angulo_yaw": {
                                            "type": ["number", "null"],
                                            "default": None,
                                            "description": "Angulo azimutal opcional de camara en radianes (0.0=-Y mirando a +Y; pi/3.1416=+Y mirando a -Y; +pi/2=+X mirando a -X; -pi/2=-X mirando a +X). Si es null, el motor lo resuelve automaticamente segun el sujeto enfocado y el escenario.",
                                        },
                                        "altura_offset": {"type": "number", "default": 0.0},
                                        "look_room": {"type": "number", "default": 0.0},
                                        "excepciones": {"type": "array", "items": {"type": "string"}},
                                        "ubicacion_forzada": {"type": "array", "items": {"type": "number"}, "minItems": 3, "maxItems": 3},
                                        "objetivo_forzado": {"type": "array", "items": {"type": "number"}, "minItems": 3, "maxItems": 3},
                                    },
                                },
                            ],
                            "default": "AUTO",
                        },
                        "personajes": {
                            "type": "array",
                            "items": {
                                "oneOf": [
                                    {"type": "string"},
                                    {
                                        "type": "object",
                                        "required": ["id"],
                                        "properties": {
                                            "id": {"type": "string"},
                                            "pos": {
                                                "oneOf": [
                                                    {"type": "string"},
                                                    {"type": "array", "items": {"type": "number"}, "minItems": 2, "maxItems": 3},
                                                ],
                                                "default": "centro",
                                            },
                                            "pos_ref": {"type": ["string", "null"]},
                                            "mirada": {"type": ["string", "array", "null"]},
                                            "yaw": {"type": ["number", "null"]},
                                            "sentado": {"type": "boolean", "default": False},
                                            "escala": {"type": ["number", "null"]},
                                            "entrada": {"type": ["string", "null"]},
                                            "salida": {"type": ["string", "null"]},
                                            "vehiculo": {"type": ["string", "null"]},
                                            "asiento_idx": {"type": "integer", "minimum": 0, "default": 0},
                                        },
                                    },
                                ]
                            },
                            "default": [],
                        },
                        "vestuario": {
                            "type": "object",
                            "additionalProperties": {"type": "string", "enum": vest_enum},
                            "default": {},
                        },
                        "props": {
                            "type": "array",
                            "items": {
                                "oneOf": [
                                    {"type": "string", "enum": prop_enum},
                                    {
                                        "type": "object",
                                        "required": ["id"],
                                        "properties": {
                                            "id": {"type": "string", "enum": prop_enum},
                                            "instancia_id": {"type": "string"},
                                            "portador": {"type": ["string", "null"]},
                                            "mano": {"type": "string", "enum": ["hand_R", "hand_L", "back", "ground"]},
                                            "slot": {"type": "string", "enum": ["hand_R", "hand_L", "back", "ground"]},
                                            "pos": {"oneOf": [{"type": "string"}, {"type": "array", "items": {"type": "number"}}, {"type": "null"}]},
                                            "superficie": {"type": ["string", "null"]},
                                            "heredar": {"type": "boolean", "default": False},
                                        },
                                    },
                                ]
                            },
                            "default": [],
                        },
                        "transferencias_props": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "required": ["prop_id", "tiempo_s"],
                                "properties": {
                                    "prop_id": {"type": "string", "enum": prop_enum},
                                    "instancia_id": {"type": "string"},
                                    "de": {"type": ["string", "null"]},
                                    "a": {"type": ["string", "null"]},
                                    "mano": {"type": "string", "enum": ["hand_R", "hand_L", "back"]},
                                    "superficie": {"type": ["string", "null"]},
                                    "tiempo_s": {"type": "number", "minimum": 0},
                                },
                            },
                            "default": [],
                        },
                        "vehiculos": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "required": ["tipo"],
                                "properties": {
                                    "id": {"type": "string"},
                                    "tipo": {"type": "string", "enum": veh_enum},
                                    "pos": {"oneOf": [{"type": "string"}, {"type": "array", "items": {"type": "number"}}]},
                                    "rot_z": {"type": "number", "default": 0.0},
                                    "luces": {"type": "boolean", "default": False},
                                    "puerta_abierta": {"type": "boolean", "default": False},
                                    "movimiento": {"type": ["object", "null"]},
                                },
                            },
                            "default": [],
                        },
                        "gags_fondo": {
                            "type": "array",
                            "items": {
                                "oneOf": [
                                    {"type": "string", "enum": gag_enum},
                                    {
                                        "type": "object",
                                        "required": ["id"],
                                        "properties": {
                                            "id": {"type": "string", "enum": gag_enum},
                                            "nivel": {"type": "integer", "minimum": 1, "default": 1},
                                            "pos": {"oneOf": [{"type": "string"}, {"type": "array", "items": {"type": "number"}}, {"type": "null"}]},
                                        },
                                    },
                                ]
                            },
                            "default": [],
                        },
                        "acciones": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "required": ["personaje", "accion"],
                                "properties": {
                                    "personaje": {"type": "string"},
                                    "accion": {"type": "string", "enum": act_enum},
                                    "inicio_s": {"type": "number", "minimum": 0, "default": 0.0},
                                    "fin_s": {"type": "number", "minimum": 0},
                                    "intensidad": {"type": "number", "minimum": 0.0, "maximum": 1.5, "default": 1.0},
                                    "direccion": {"type": "number", "minimum": -1.0, "maximum": 1.0, "default": 0.0},
                                    "prioridad": {"type": "integer", "default": 10},
                                    "transicion_pose": {"type": "string", "enum": ["smooth", "comic_snap", "overshoot"], "default": "smooth"},
                                    "mirada": {"type": ["string", "array", "null"]},
                                },
                            },
                            "default": [],
                        },
                        "movimientos": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "required": ["personaje", "a"],
                                "properties": {
                                    "personaje": {"type": "string"},
                                    "tipo": {"type": "string", "enum": ["caminar", "correr", "entrar", "salir", "deslizar", "girar"], "default": "caminar"},
                                    "de": {"oneOf": [{"type": "string"}, {"type": "array", "items": {"type": "number"}}, {"type": "null"}]},
                                    "a": {"oneOf": [{"type": "string"}, {"type": "array", "items": {"type": "number"}}]},
                                    "inicio_s": {"type": "number", "minimum": 0, "default": 0.0},
                                    "fin_s": {"type": "number", "exclusiveMinimum": 0},
                                    "yaw_final": {"type": ["number", "null"]},
                                    "puerta": {"type": ["string", "null"]},
                                },
                            },
                            "default": [],
                        },
                        "cambios_mirada": {"type": "array", "default": []},
                        "dialogos": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "required": ["personaje", "texto"],
                                "properties": {
                                    "id": {"type": "string"},
                                    "personaje": {"type": "string"},
                                    "inicio_s": {"type": "number", "minimum": 0, "default": 0.0},
                                    "duracion_s": {"type": "number", "exclusiveMinimum": 0},
                                    "modo": {"type": "string", "enum": MODOS_VOZ_DIALOGO, "default": "normal"},
                                    "texto": {"type": "string"},
                                    "intencion": {"type": "string", "default": "dialogo"},
                                    "emocion": {"type": "string", "default": "neutral"},
                                    "pausa_despues_s": {"type": "number", "minimum": 0, "default": 0.0},
                                    "interrumpe": {"type": "boolean", "default": False},
                                    "fonemas": {"type": ["array", "null"]},
                                },
                            },
                            "default": [],
                        },
                        "realidad_temporal": {
                            "type": ["object", "null"],
                            "properties": {
                                "accion": {"type": "string", "enum": ["aislada", "entrar", "mantener", "salir"], "default": "aislada"},
                                "tipo": {"type": "string", "enum": TIPOS_REALIDAD_TEMPORAL, "default": "cutaway"},
                                "nombre": {"type": "string"},
                                "revertir_al_salir": {"type": "boolean", "default": True},
                            },
                        },
                        "hud": {"type": ["object", "null"]},
                        "satira_grafica": {"type": ["object", "array", "null"]},
                        "fx_comedia": {
                            "type": "array",
                            "items": {
                                "oneOf": [
                                    {"type": "string", "enum": fx3d_enum},
                                    {
                                        "type": "object",
                                        "required": ["tipo"],
                                        "properties": {
                                            "tipo": {"type": "string", "enum": fx3d_enum},
                                            "personaje": {"type": ["string", "null"]},
                                            "inicio_s": {"type": "number", "minimum": 0},
                                            "fin_s": {"type": "number", "minimum": 0},
                                            "intensidad": {"type": "number", "default": 1.0},
                                        },
                                    },
                                ]
                            },
                            "default": [],
                        },
                        "efectos_temporales": {"type": "array", "default": []},
                        "cuarta_pared": {"type": "array", "default": []},
                        "ritmo_comico": {"type": ["string", "null"], "enum": ritmo_enum + [None]},
                        "transicion_entrada": {"type": "string", "enum": trn_enum, "default": "corte_directo"},
                        "transicion_salida": {"type": "string", "enum": trn_enum, "default": "corte_directo"},
                        "transicion_duracion_s": {"type": ["number", "null"], "minimum": 0},
                        "transicion_duracion_frames": {"type": ["integer", "null"], "minimum": 0},
                        "excepciones_visuales": {"type": "array", "items": {"type": "string"}, "default": []},
                        "instrucciones_direccion": {"type": "string", "default": ""},
                        "semilla": {"type": "integer", "minimum": 0},
                        "permitir_recurso_nuevo": {"type": "boolean", "default": False},
                    },
                },
            },
        },
    }


def exportar_esquema_json_v5(path: str | Path, registro: RegistroRecursos | None = None) -> Path:
    return write_json(path, generar_esquema_json_v5(registro=registro))

"""
Planificador Automatico de Linea Temporal V5.0 para "El Brian".

Caracteristicas clave:
  - Configuracion base: 30 fps, 1080x1920 vertical, duracion variable, SIN audio.
  - Calculo acumulado de limites en frames enteros con intervalos semiabiertos [inicio, fin)
    para evitar errores progresivos de redondeo y duplicacion de frames en cortes.
  - Politica explicita de deduplicacion y contencion de transiciones:
    * Dos tomas consecutivas con la misma transicion (salida == entrada) solo la aplican UNA vez.
    * Las transiciones tipo xfade/parpadeo se compensan mediante handles (handle_out / handle_in)
      de modo que el video ensamblado conserve EXACTAMENTE la duracion total en frames del episodio.
  - Exporta `timeline.json` y `timeline_dialogos.json` listos para integracion futura de audio externo,
    con soporte para recalcular tomas al importar duraciones externas reales.
"""

from __future__ import annotations

import copy
import math
from pathlib import Path
from typing import Any

from motor_v5.entorno import write_json
from motor_v5.registro_recursos import RegistroRecursos, get_registro


def _resolve_boundary_transition(
    shot_a: dict[str, Any],
    shot_b: dict[str, Any],
    reg: RegistroRecursos,
    fps: int,
) -> dict[str, Any]:
    """
    Deduplica la transicion entre dos tomas consecutivas A -> B y calcula los frames
    de transicion exactos para mantener la duracion total contenida sin encoger el episodio.
    """
    trn_cat = reg.categoria("transiciones")
    out_a = str(shot_a.get("transicion_salida", "corte_directo")).lower()
    in_b = str(shot_b.get("transicion_entrada", "corte_directo")).lower()

    is_cut_a = trn_cat.get(out_a, {}).get("kind", "cut") == "cut"
    is_cut_b = trn_cat.get(in_b, {}).get("kind", "cut") == "cut"

    deduplicada = False
    nota = ""
    if out_a == in_b:
        tipo = out_a
        deduplicada = not is_cut_a
        nota = "Deduplicada: salida de A y entrada de B declararon la misma transicion." if deduplicada else "Corte directo."
    elif is_cut_a and not is_cut_b:
        tipo = in_b
        nota = "Se aplica transicion de entrada de B."
    elif not is_cut_a and is_cut_b:
        tipo = out_a
        nota = "Se aplica transicion de salida de A."
    else:
        tipo = in_b
        nota = f"Conflicto salida '{out_a}' vs entrada '{in_b}': prevalece entrada de B."

    meta = trn_cat.get(tipo, {"kind": "cut", "duracion_defecto_s": 0.0})
    kind = meta.get("kind", "cut")

    if kind == "cut":
        return {
            "de_toma": shot_a["id"],
            "a_toma": shot_b["id"],
            "tipo": tipo,
            "kind": "cut",
            "dur_frames": 0,
            "dur_s": 0.0,
            "handle_out_a": 0,
            "handle_in_b": 0,
            "trim_out_a": 0,
            "trim_in_b": 0,
            "deduplicada": deduplicada,
            "nota": nota,
        }

    # Determinar duracion en frames exactos (preferir par para dividir simetricamente)
    df = shot_b.get("transicion_duracion_frames") or shot_a.get("transicion_duracion_frames")
    if df is None:
        ds = shot_b.get("transicion_duracion_s") or shot_a.get("transicion_duracion_s") or meta.get("duracion_defecto_s", 0.35)
        df = max(2, int(round(float(ds) * fps)))
    else:
        df = max(2, int(df))

    # Limitar duracion de transicion a un maximo razonable de las tomas vecinas
    max_df = max(2, int(min(shot_a["duracion_segundos"], shot_b["duracion_segundos"]) * fps * 0.35))
    df = min(df, max_df)
    if df % 2 == 1 and df > 2:
        df -= 1  # par para handles limpios

    if kind in ("xfade", "eyelids_close_open"):
        h_out = df // 2
        h_in = df - h_out
        return {
            "de_toma": shot_a["id"],
            "a_toma": shot_b["id"],
            "tipo": tipo,
            "kind": kind,
            "dur_frames": df,
            "dur_s": round(df / float(fps), 4),
            "handle_out_a": h_out,
            "handle_in_b": h_in,
            "trim_out_a": 0,
            "trim_in_b": 0,
            "deduplicada": deduplicada,
            "politica": "handles_compensados_duracion_exacta",
            "nota": nota,
        }

    # flash_cut / tv_static: se recorta df/2 al final de A y df/2 al inicio de B para insertar el flash sin alargar
    t_out = df // 2
    t_in = df - t_out
    return {
        "de_toma": shot_a["id"],
        "a_toma": shot_b["id"],
        "tipo": tipo,
        "kind": kind,
        "dur_frames": df,
        "dur_s": round(df / float(fps), 4),
        "handle_out_a": 0,
        "handle_in_b": 0,
        "trim_out_a": t_out,
        "trim_in_b": t_in,
        "deduplicada": deduplicada,
        "politica": "insercion_contenida_duracion_exacta",
        "nota": nota,
    }


def planificar_timeline(
    guion_compilado: dict[str, Any],
    registro: RegistroRecursos | None = None,
) -> tuple[dict[str, Any], dict[str, Any]]:
    """
    Construye:
      1. `timeline`: linea temporal maestra en frames exactos + segundos, handles de transicion y eventos.
      2. `timeline_dialogos`: interfaz independiente de dialogos lista para audio externo y fonemas.
    """
    reg = registro or get_registro()
    fps = int(guion_compilado.get("fps", 30))
    tomas = guion_compilado["tomas"]

    # 1. Resolver transiciones entre pares consecutivos (deduplicadas y con contencion de duracion)
    fronteras: list[dict[str, Any]] = []
    for i in range(len(tomas) - 1):
        fronteras.append(_resolve_boundary_transition(tomas[i], tomas[i + 1], reg, fps))

    # 2. Calcular intervalos acumulados exactos [start_frame, end_frame_excl) sin deriva progresiva
    tomas_tl: list[dict[str, Any]] = []
    dialogos_globales: list[dict[str, Any]] = []
    eventos_maestros: list[dict[str, Any]] = []
    cum_s = 0.0
    prev_end_frame = 0

    for i, sh in enumerate(tomas):
        dur_s = float(sh["duracion_segundos"])
        start_s = cum_s
        end_s = cum_s + dur_s
        start_f = prev_end_frame
        end_f_excl = int(round(end_s * fps))
        if end_f_excl <= start_f:
            end_f_excl = start_f + 1
        dur_f = end_f_excl - start_f
        last_f_incl = end_f_excl - 1

        # Handles de render para xfade contenido (NO alteran el rango nominal del episodio!)
        h_in = fronteras[i - 1]["handle_in_b"] if i > 0 else 0
        h_out = fronteras[i]["handle_out_a"] if i < len(fronteras) else 0
        render_frames = dur_f + h_in + h_out

        # Eventos locales y globales de la toma
        acciones_tl = []
        for acc in sh.get("acciones", []):
            af0 = int(round(acc["inicio_s"] * fps))
            af1 = max(af0 + 1, int(round(acc["fin_s"] * fps)))
            af1 = min(dur_f, af1)
            entry = {
                **acc,
                "frame_local_inicio": af0,
                "frame_local_fin_excl": af1,
                "frame_global_inicio": start_f + af0,
                "frame_global_fin_excl": start_f + af1,
            }
            acciones_tl.append(entry)
            eventos_maestros.append({
                "tipo": "actuacion",
                "toma_id": sh["id"],
                "personaje": acc["personaje"],
                "detalle": acc["accion"],
                "frame_global_inicio": start_f + af0,
                "frame_global_fin_excl": start_f + af1,
            })

        movs_tl = []
        for mv in sh.get("movimientos", []):
            mf0 = int(round(mv["inicio_s"] * fps))
            mf1 = max(mf0 + 1, int(round(mv["fin_s"] * fps)))
            mf1 = min(dur_f, mf1)
            movs_tl.append({
                **mv,
                "frame_local_inicio": mf0,
                "frame_local_fin_excl": mf1,
                "frame_global_inicio": start_f + mf0,
                "frame_global_fin_excl": start_f + mf1,
            })
            eventos_maestros.append({
                "tipo": "movimiento",
                "toma_id": sh["id"],
                "personaje": mv["personaje"],
                "detalle": f"{mv['tipo']} -> {mv['a']}",
                "frame_global_inicio": start_f + mf0,
                "frame_global_fin_excl": start_f + mf1,
            })

        transf_tl = []
        for tr in sh.get("transferencias_props", []):
            tf = min(dur_f - 1, max(0, int(round(tr["tiempo_s"] * fps))))
            transf_tl.append({**tr, "frame_local": tf, "frame_global": start_f + tf})
            eventos_maestros.append({
                "tipo": "transferencia_prop",
                "toma_id": sh["id"],
                "detalle": f"{tr['prop_id']}: {tr.get('de')} -> {tr.get('a')}",
                "frame_global_inicio": start_f + tf,
                "frame_global_fin_excl": start_f + tf + 1,
            })

        if sh.get("realidad_temporal"):
            rt = sh["realidad_temporal"]
            eventos_maestros.append({
                "tipo": "realidad_temporal",
                "toma_id": sh["id"],
                "detalle": f"{rt['accion']}:{rt['tipo']}:{rt['nombre']}",
                "frame_global_inicio": start_f,
                "frame_global_fin_excl": end_f_excl,
            })

        # Dialogos (marcadores para futuro audio externo — CERO generacion de voz)
        dlgs_tl = []
        for dlg in sh.get("dialogos", []):
            df0 = int(round(dlg["inicio_s"] * fps))
            df1 = max(df0 + 1, int(round(dlg["fin_s"] * fps)))
            df1 = min(dur_f, df1)
            g_ini_s = round(start_s + dlg["inicio_s"], 4)
            g_fin_s = round(start_s + dlg["fin_s"], 4)
            rec = {
                "episodio_id": guion_compilado["episodio_id"],
                "toma_id": sh["id"],
                "dialogo_id": dlg["id"],
                "personaje": dlg["personaje"],
                "texto_original": dlg["texto"],
                "intencion": dlg["intencion"],
                "emocion": dlg["emocion"],
                "modo_interpretacion": dlg["modo"],
                "tiempo_local_inicio_s": round(dlg["inicio_s"], 4),
                "tiempo_local_fin_s": round(dlg["fin_s"], 4),
                "tiempo_global_inicio_s": g_ini_s,
                "tiempo_global_fin_s": g_fin_s,
                "duracion_s": round(dlg["duracion_s"], 4),
                "frame_local_inicio": df0,
                "frame_local_fin_excl": df1,
                "frame_inicial": start_f + df0,
                "frame_final": start_f + df1 - 1,
                "pausa_despues_s": round(dlg["pausa_despues_s"], 4),
                "interrumpe": bool(dlg["interrumpe"]),
                "estado_duracion": dlg["duracion_estado"],
                "fonemas_externos": dlg.get("fonemas"),
            }
            dlgs_tl.append(rec)
            dialogos_globales.append(rec)
            eventos_maestros.append({
                "tipo": "dialogo_marcador",
                "toma_id": sh["id"],
                "personaje": dlg["personaje"],
                "detalle": dlg["id"],
                "frame_global_inicio": start_f + df0,
                "frame_global_fin_excl": start_f + df1,
            })

        tomas_tl.append({
            "indice": i,
            "id": sh["id"],
            "duracion_segundos": dur_s,
            "tiempo_global_inicio_s": round(start_s, 4),
            "tiempo_global_fin_s": round(end_s, 4),
            "frame_inicio_global": start_f,
            "frame_fin_global_exclusivo": end_f_excl,
            "frame_ultimo_global": last_f_incl,
            "frames_nominales": dur_f,
            "handle_in_frames": h_in,
            "handle_out_frames": h_out,
            "frames_render": render_frames,
            "escenario": sh["escenario"],
            "estilo": sh["estilo"],
            "realidad_temporal": sh.get("realidad_temporal"),
            "ritmo_comico": sh.get("ritmo_comico"),
            "acciones": acciones_tl,
            "movimientos": movs_tl,
            "transferencias_props": transf_tl,
            "dialogos": dlgs_tl,
            "fx_comedia": sh.get("fx_comedia", []),
            "efectos_temporales": sh.get("efectos_temporales", []),
        })

        cum_s = end_s
        prev_end_frame = end_f_excl

    total_frames = prev_end_frame
    total_s = round(total_frames / float(fps), 4)

    timeline = {
        "version": "5.0.0",
        "episodio_id": guion_compilado["episodio_id"],
        "titulo": guion_compilado["titulo"],
        "fps": fps,
        "resolucion": guion_compilado.get("resolucion", [1080, 1920]),
        "formato": "9:16",
        "sin_audio": True,
        "convencion_intervalos": "[frame_inicio, frame_fin_exclusivo) — inicio incluido, final excluido",
        "politica_transiciones": "Deduplicacion automatica de pares salida/entrada; handles compensados para que las transiciones queden contenidas dentro de la duracion exacta del episodio.",
        "duracion_total_segundos": total_s,
        "frames_totales": total_frames,
        "total_tomas": len(tomas_tl),
        "tomas": tomas_tl,
        "transiciones_frontera": fronteras,
        "eventos": eventos_maestros,
    }

    timeline_dialogos = {
        "version": "5.0.0",
        "episodio_id": guion_compilado["episodio_id"],
        "titulo": guion_compilado["titulo"],
        "fps": fps,
        "sin_audio": True,
        "nota_audio": "Archivo de sincronizacion para integracion externa de voces y fonemas Rhubarb. El motor visual V5.0 no genera ni modifica audio.",
        "duracion_total_segundos": total_s,
        "frames_totales": total_frames,
        "total_dialogos": len(dialogos_globales),
        "censura_subtitulos": guion_compilado.get("censura_subtitulos", "sin_censura"),
        "interfaz_fonemas_externos": {
            "formato_esperado": [{"t_inicio_s": 0.0, "t_fin_s": 0.12, "forma": "A"}],
            "formas_validas": ["X", "A", "B", "C", "D", "E", "F", "G", "H"],
            "comportamiento_sin_fonemas": "boca_en_reposo_X",
        },
        "dialogos": dialogos_globales,
    }

    return timeline, timeline_dialogos


def recalcular_guion_con_duraciones_externas(
    guion_raw: dict[str, Any],
    duraciones_externas: dict[str, float],
    margen_post_dialogo_s: float = 0.35,
) -> dict[str, Any]:
    """
    Importa duraciones reales de audio externo ({dialogo_id: duracion_s}) y ajusta
    automaticamente los tiempos de dialogos y la duracion de las tomas afectadas
    si el audio real excede el espacio originalmente previsto.
    """
    out = copy.deepcopy(guion_raw)
    out.setdefault("referencias_temporales_externas", {}).update(duraciones_externas)
    for idx, sh in enumerate(out.get("tomas", [])):
        tid = sh.get("id", f"T{idx + 1:02d}")
        dlgs = sh.get("dialogos", [])
        if not dlgs:
            continue
        cursor_s = 0.0
        max_end_s = float(sh.get("duracion_segundos", 1.0))
        changed = False
        for d_idx, dlg in enumerate(dlgs):
            did = str(dlg.get("id") or f"{tid}_D{d_idx + 1:02d}")
            if did in duraciones_externas:
                real_dur = float(duraciones_externas[did])
                ini = max(float(dlg.get("inicio_s", 0.0)), cursor_s) if not dlg.get("interrumpe") else float(dlg.get("inicio_s", 0.0))
                dlg["inicio_s"] = round(ini, 3)
                dlg["duracion_s"] = round(real_dur, 3)
                cursor_s = ini + real_dur + float(dlg.get("pausa_despues_s", 0.2))
                max_end_s = max(max_end_s, ini + real_dur + margen_post_dialogo_s)
                changed = True
        if changed and max_end_s > float(sh.get("duracion_segundos", 0.0)):
            old_dur = float(sh["duracion_segundos"])
            new_dur = round(max_end_s, 3)
            sh["duracion_segundos"] = new_dur
            # Extender acciones que llegaban hasta el final de la toma
            for acc in sh.get("acciones", []):
                if abs(float(acc.get("fin_s", old_dur)) - old_dur) < 0.05:
                    acc["fin_s"] = new_dur
    return out


def guardar_timelines(out_dir: str | Path, timeline: dict[str, Any], timeline_dialogos: dict[str, Any]) -> tuple[Path, Path]:
    d = Path(out_dir)
    p1 = write_json(d / "timeline.json", timeline)
    p2 = write_json(d / "timeline_dialogos.json", timeline_dialogos)
    return p1, p2

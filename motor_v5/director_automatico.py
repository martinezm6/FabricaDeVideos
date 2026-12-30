"""
Director Automatico Maestro V5.0 — Orquestador Universal JSON a Video para "El Brian".

Conecta todos los modulos del motor en un flujo comun para CUALQUIER episodio JSON:
  1. Compila y valida el guion (`compilador_guion.py` + `registro_recursos.py`).
  2. Planifica linea temporal exacta y `timeline_dialogos.json` (`planificador_timeline.py`).
  3. Resuelve continuidad de entrada/salida y pila de realidades temporales (`gestor_continuidad.py`).
  4. Calcula hashes deterministas de cache (`gestor_cache.py`) y ejecuta cada toma
     en un proceso Blender limpio (`ejecutor_render.py`) evitando fugas de memoria.
  5. Aplica postproceso visual/HUD/efectos sin audio (`ejecutor_efectos.py`).
  6. Ensambla el episodio con transiciones deduplicadas y duracion exacta (`ensamblador_episodio.py`).
  7. Ejecuta Control de Calidad Automatico y genera hoja de contacto + reporte (`control_calidad_visual.py`, `reporte_produccion.py`).

Cero codigo especifico por episodio. Cero modificaciones a sistemas de audio/voces.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from motor_v5 import __version__ as MOTOR_VERSION
from motor_v5.compilador_guion import compilar_guion
from motor_v5.control_calidad_visual import verificar_video_final
from motor_v5.ejecutor_efectos import aplicar_postproceso_toma
from motor_v5.ensamblador_episodio import ensamblar_episodio
from motor_v5.entorno import (
    MOTOR_DIR,
    compute_engine_fingerprint,
    compute_shot_engine_fingerprint,
    detect_blender,
    detect_ffmpeg,
    read_json,
    sha256_file,
    to_relative_posix,
    write_json,
)
from motor_v5.gestor_cache import GestorCache, calcular_hash_toma, es_sha256_valido, preparar_carpeta_episodio
from motor_v5.gestor_continuidad import confirmar_episodio_oficial, planificar_continuidad_episodio
from motor_v5.planificador_timeline import (
    guardar_timelines,
    planificar_timeline,
    recalcular_guion_con_duraciones_externas,
)
from motor_v5.registro_recursos import get_registro
from motor_v5.reporte_produccion import _atomic_write_json, generar_reporte_produccion


def producir_episodio(
    guion_path: str | Path,
    mode: str = "final",
    resume: bool = True,
    only_shots: list[str] | None = None,
    from_shot: str | None = None,
    assemble_only: bool = False,
    output_path: str | Path | None = None,
    work_base_dir: str | Path | None = None,
    clean_temp: bool = False,
    blender_exe: str | Path | None = None,
    ffmpeg_exe: str | Path | None = None,
    seed_override: int | None = None,
    audio_durations_path: str | Path | None = None,
    confirm_canon: bool = False,
    max_cam_attempts: int = 7,
    allow_cam_recovery: bool = True,
    contact_sheet_out: str | Path | None = None,
    report_out: str | Path | None = None,
) -> dict[str, Any]:
    """
    Punto de entrada programatico y CLI para producir cualquier episodio JSON de El Brian.
    Modos validos: 'validate' | 'storyboard' | 'animatic' | 'preview' | 'final'.
    """
    t_wall0 = time.perf_counter()
    now_start = datetime.now().astimezone()
    run_hex = uuid.uuid4().hex[:8]
    run_id = f"run_{now_start.strftime('%Y%m%d_%H%M%S')}_{run_hex}"
    gp = Path(guion_path)
    if not gp.exists():
        raise FileNotFoundError(f"No se encontro el archivo de guion JSON: {gp}")

    raw_data = read_json(gp)
    audio_durs: dict[str, float] | None = None
    if audio_durations_path:
        audio_durs = read_json(audio_durations_path)
        raw_data = recalcular_guion_con_duraciones_externas(raw_data, audio_durs)

    reg = get_registro()
    comp_res = compilar_guion(raw_data, registro=reg, seed_override=seed_override, audio_durations=audio_durs)
    if not comp_res["ok"]:
        fail_payload: dict[str, Any] = {
            "version_motor": MOTOR_VERSION,
            "run_id": run_id,
            "fecha_local_iso": now_start.isoformat(timespec="seconds"),
            "fecha_utc": now_start.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
            "ok": False,
            "estado": "failed",
            "etapa": "compilacion_y_validacion",
            "etapa_fallo": "compilacion_y_validacion",
            "errores": comp_res["errores"],
            "advertencias": comp_res["advertencias"],
            "recursos_nuevos_requeridos": comp_res["recursos_nuevos_requeridos"],
        }
        if report_out:
            rep_fail_p = Path(report_out)
            if rep_fail_p.exists():
                try:
                    pr = read_json(rep_fail_p)
                    if isinstance(pr, dict):
                        fail_payload["reporte_previo_referencia"] = {
                            "ruta": to_relative_posix(rep_fail_p),
                            "prev_run_id": pr.get("run_id"),
                            "prev_ok": pr.get("ok"),
                            "prev_fecha_utc": pr.get("fecha_utc"),
                        }
                except Exception:
                    fail_payload["reporte_previo_referencia"] = {"ruta": to_relative_posix(rep_fail_p), "legible": False}
            _atomic_write_json(rep_fail_p, fail_payload)
            fail_payload["reporte_path"] = str(rep_fail_p)
        return fail_payload

    compiled = comp_res["guion_compilado"]
    ep_id = compiled["episodio_id"]
    ep_dir = preparar_carpeta_episodio(ep_id, base_dir=work_base_dir)

    rep_path = Path(report_out) if report_out else (ep_dir / f"reporte_{ep_id}_{mode}.json")
    run_rep_path = ep_dir / "logs" / f"reporte_{run_id}.json"
    prev_rep_ref: dict[str, Any] | None = None
    if rep_path.exists():
        try:
            prev_raw = read_json(rep_path)
            if isinstance(prev_raw, dict):
                prev_rep_ref = {
                    "ruta": to_relative_posix(rep_path),
                    "prev_run_id": prev_raw.get("run_id"),
                    "prev_ok": prev_raw.get("ok"),
                    "prev_fecha_utc": prev_raw.get("fecha_utc"),
                }
        except Exception:
            prev_rep_ref = {"ruta": to_relative_posix(rep_path), "legible": False}

    # Registrar estado `in_progress` con `run_id` nuevo desde el inicio para nunca heredar un exito previo
    write_json(ep_dir / "estado_produccion.json", {
        "ok": False,
        "estado": "in_progress",
        "run_id": run_id,
        "fecha_inicio_iso": now_start.isoformat(timespec="seconds"),
        "episodio_id": ep_id,
        "mode": mode,
        "assemble_only": bool(assemble_only),
        "reporte_destino": to_relative_posix(rep_path),
        "reporte_intento": to_relative_posix(run_rep_path),
    })

    # Guardar archivos canonicos del episodio dentro de su carpeta independiente
    write_json(ep_dir / "guion_original.json", raw_data)
    write_json(ep_dir / "guion_compilado.json", compiled)
    timeline, timeline_dialogos = planificar_timeline(compiled, registro=reg)
    guardar_timelines(ep_dir, timeline, timeline_dialogos)
    continuidad = planificar_continuidad_episodio(compiled, registro=reg, out_dir=ep_dir)

    manifiesto = {
        "episodio_id": ep_id,
        "guion_origen": to_relative_posix(gp),
        "recursos_usados": compiled["recursos_usados"],
        "total_tomas": timeline["total_tomas"],
        "frames_totales": timeline["frames_totales"],
        "duracion_total_s": timeline["duracion_total_segundos"],
        "sin_audio": True,
    }
    write_json(ep_dir / "manifiesto_recursos.json", manifiesto)

    if confirm_canon:
        confirmar_episodio_oficial(compiled)

    if mode == "validate":
        estado = {
            "episodio_id": ep_id,
            "mode": "validate",
            "run_id": run_id,
            "ok": True,
            "estado": "ok",
            "tomas": timeline["total_tomas"],
            "frames_totales": timeline["frames_totales"],
            "duracion_total_s": timeline["duracion_total_segundos"],
            "advertencias": compiled["advertencias"],
            "carpeta_episodio": to_relative_posix(ep_dir),
        }
        write_json(ep_dir / "estado_produccion.json", estado)
        return estado

    if assemble_only and mode == "storyboard":
        err_msg = "No se puede ejecutar --assemble-only en modo 'storyboard' (no produce clips MP4)."
        rep_err = generar_reporte_produccion(
            compiled, timeline, continuidad, [], None, mode,
            time.perf_counter() - t_wall0, None, rep_path,
            run_id=run_id,
            extra_errors=[{"code": "ASSEMBLE_ONLY_UNSUPPORTED_MODE", "mensaje": err_msg}],
            etapa_fallo="validacion_ensamblado",
            reporte_previo_referencia=prev_rep_ref,
            immutable_run_report_path=run_rep_path,
        )
        write_json(ep_dir / "estado_produccion.json", {
            "ok": False,
            "estado": "failed",
            "run_id": run_id,
            "etapa": "validacion_ensamblado",
            "error_code": "ASSEMBLE_ONLY_UNSUPPORTED_MODE",
            "error": err_msg,
            "reporte": str(rep_path),
            "reporte_intento": str(run_rep_path),
        })
        return {
            "ok": False,
            "run_id": run_id,
            "etapa": "validacion_ensamblado",
            "error_code": "ASSEMBLE_ONLY_UNSUPPORTED_MODE",
            "error": err_msg,
            "reporte_path": str(rep_path),
            "reporte_intento_path": str(run_rep_path),
            "reporte": rep_err,
            "ep_dir": str(ep_dir),
        }

    # Detectar herramientas externas de manera portable
    ff_bin = detect_ffmpeg(ffmpeg_exe)
    bl_bin = None if assemble_only else detect_blender(blender_exe)

    cache = GestorCache(ep_dir, ffmpeg_exe=ff_bin)
    tl_by_id = {x["id"]: x for x in timeline["tomas"]}

    # Determinar que tomas ejecutar
    all_shot_ids = [s["id"] for s in compiled["tomas"]]
    selected_ids = list(all_shot_ids)
    if only_shots:
        missing = [sid for sid in only_shots if sid not in tl_by_id]
        if missing:
            raise ValueError(f"Toma(s) no encontrada(s) en el guion: {missing}. Disponibles: {all_shot_ids}")
        selected_ids = list(only_shots)
    elif from_shot:
        if from_shot not in tl_by_id:
            raise ValueError(f"Toma inicial --from-shot '{from_shot}' no encontrada. Disponibles: {all_shot_ids}")
        selected_ids = all_shot_ids[all_shot_ids.index(from_shot):]

    shot_results: list[dict[str, Any]] = []
    worker_script = MOTOR_DIR / "ejecutor_render.py"

    # --- BUCLE DE PRODUCCION POR TOMA (INDEPENDIENTE Y REANUDABLE) ---
    if not assemble_only:
        for shot in compiled["tomas"]:
            sid = shot["id"]
            if sid not in selected_ids:
                continue
            shot_tl = tl_by_id[sid]
            cont_toma = continuidad["por_toma"][sid]
            shot_engine_fp = compute_shot_engine_fingerprint(shot, cont_toma=cont_toma, mode=mode)
            shot_hash = calcular_hash_toma(shot, shot_tl, cont_toma, mode=mode, engine_fp=shot_engine_fp)
            exp_frames = int(shot_tl["frames_render"])

            if resume:
                ok_cache, cache_reason = cache.puede_reutilizar_toma(sid, shot_hash, mode, expected_frames=exp_frames)
                if ok_cache:
                    print(f"  [CACHE HIT] {sid} ({mode}) -> reutilizando ({cache_reason})")
                    shot_results.append({
                        "toma_id": sid,
                        "mode": mode,
                        "ok": True,
                        "desde_cache": True,
                        "motivo_cache": cache_reason,
                        "hash": shot_hash,
                        "tiempo_construccion_s": 0.0,
                        "tiempo_render_s": 0.0,
                        "frames_renderizados": 0,
                        "frames_reutilizados": exp_frames if mode != "storyboard" else 3,
                    })
                    continue
                print(f"  [RENDER] {sid} ({mode}) -> {cache_reason}")
            else:
                print(f"  [RENDER FORCE] {sid} ({mode})")

            prev_entry = dict(cache.data.get("shots", {}).get(f"{sid}:{mode}", {}))
            attempt_id = f"{run_id}_{sid}"
            try:
                frames_dir, frames_purgados, motivo_purga = cache.preparar_frames_dir(
                    sid, shot_hash, mode, expected_frames=exp_frames, resume=resume, prev_entry=prev_entry,
                )
            except Exception as ex:
                err_msg = f"No se pudo preparar un directorio de fotogramas limpio para '{sid}': {ex}"
                srep_err = {
                    "toma_id": sid,
                    "mode": mode,
                    "run_id": run_id,
                    "attempt_id": attempt_id,
                    "shot_hash": shot_hash,
                    "hash": shot_hash,
                    "desde_cache": False,
                    "ok": False,
                    "error_code": "FRAME_DIR_PURGE_FAILED",
                    "error": err_msg,
                }
                cache.marcar_toma(
                    sid, shot_hash, mode, status="failed",
                    meta={"run_id": run_id, "attempt_id": attempt_id, "error_code": "FRAME_DIR_PURGE_FAILED", "error": err_msg},
                )
                shot_results.append(srep_err)
                rep_pf = generar_reporte_produccion(
                    compiled, timeline, continuidad, shot_results, None, mode,
                    time.perf_counter() - t_wall0, None, rep_path,
                    run_id=run_id,
                    etapa_fallo="preparacion_cache",
                    reporte_previo_referencia=prev_rep_ref,
                    immutable_run_report_path=run_rep_path,
                )
                write_json(ep_dir / "estado_produccion.json", {
                    "ok": False,
                    "estado": "failed",
                    "run_id": run_id,
                    "attempt_id": attempt_id,
                    "etapa": "preparacion_cache",
                    "toma_fallida": sid,
                    "error_code": "FRAME_DIR_PURGE_FAILED",
                    "error": err_msg,
                    "reporte": str(rep_path),
                    "reporte_intento": str(run_rep_path),
                })
                return {
                    "ok": False,
                    "run_id": run_id,
                    "attempt_id": attempt_id,
                    "etapa": "preparacion_cache",
                    "toma_fallida": sid,
                    "error_code": "FRAME_DIR_PURGE_FAILED",
                    "error": err_msg,
                    "reporte_path": str(rep_path),
                    "reporte_intento_path": str(run_rep_path),
                    "reporte": rep_pf,
                    "ep_dir": str(ep_dir),
                }
            frames_dir_rel = to_relative_posix(frames_dir, base=ep_dir)
            cache.marcar_toma(
                sid, shot_hash, mode, status="in_progress",
                meta={
                    "run_id": run_id,
                    "attempt_id": attempt_id,
                    "frames_dir": frames_dir_rel,
                    "frames_purgados": frames_purgados,
                    "motivo_frames": motivo_purga,
                },
            )

            raw_mp4 = ep_dir / "tomas" / f"{sid}_{mode}_{run_hex}_raw.mp4"
            final_shot_mp4 = cache.shot_mp4_path(sid, mode)
            job_path = ep_dir / "cache" / f"job_{sid}_{mode}.json"
            attempt_res_path = ep_dir / "logs" / f"render_{sid}_{mode}_{run_hex}.json"
            latest_res_path = ep_dir / "logs" / f"render_{sid}_{mode}.json"
            log_path = ep_dir / "logs" / f"blender_{sid}_{mode}_{run_hex}.log"
            latest_log_path = ep_dir / "logs" / f"blender_{sid}_{mode}.log"

            prev_shot_info: dict[str, Any] | None = None
            if latest_res_path.exists():
                try:
                    pr = read_json(latest_res_path)
                    if isinstance(pr, dict):
                        prev_shot_info = {
                            "ruta": to_relative_posix(latest_res_path),
                            "prev_ok": pr.get("ok"),
                            "prev_run_id": pr.get("run_id"),
                            "prev_attempt_id": pr.get("attempt_id"),
                        }
                except Exception:
                    prev_shot_info = {"ruta": to_relative_posix(latest_res_path), "legible": False}

            write_json(job_path, {
                "shot": shot,
                "shot_tl": shot_tl,
                "cont_toma": cont_toma,
                "shot_hash": shot_hash,
                "run_id": run_id,
                "attempt_id": attempt_id,
                "mode": mode,
                "ep_dir": str(ep_dir),
                "frames_dir": str(frames_dir),
                "raw_mp4": str(raw_mp4),
                "result_path": str(attempt_res_path),
                "latest_result_path": str(latest_res_path),
                "resume": resume,
                "max_cam_attempts": max_cam_attempts,
                "allow_cam_recovery": allow_cam_recovery,
                "ffmpeg_exe": str(ff_bin),
            })

            # Fijar PYTHONHASHSEED determinista por toma (con --python-use-system-env y sin heredar
            # PYTHONPATH/PYTHONHOME externos) para que hash() en rigs/actuacion sea 100% reproducible
            # entre ejecuciones limpias y reanudaciones tras interrupcion.
            bl_env = os.environ.copy()
            bl_env.pop("PYTHONPATH", None)
            bl_env.pop("PYTHONHOME", None)
            bl_env["PYTHONHASHSEED"] = str(int(shot.get("semilla", 0)) % 4294967295)

            proc = subprocess.run(
                [
                    str(bl_bin), "--background", "--python-use-system-env",
                    "--python", str(worker_script), "--", "--job", str(job_path),
                ],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                env=bl_env,
            )
            log_text = (proc.stdout or "") + "\n--- STDERR ---\n" + (proc.stderr or "")
            log_path.write_text(log_text, encoding="utf-8")
            latest_log_path.write_text(log_text, encoding="utf-8")

            # Validar estrictamente que el reporte corresponde a ESTE run_id + attempt_id + shot_hash.
            # NUNCA reutilizar `render_<sid>_<mode>.json` de una ejecucion anterior!
            srep: dict[str, Any] | None = None
            report_invalid_reason: str | None = None
            if attempt_res_path.exists():
                try:
                    cand = read_json(attempt_res_path)
                    if (
                        isinstance(cand, dict)
                        and cand.get("run_id") == run_id
                        and cand.get("attempt_id") == attempt_id
                        and cand.get("shot_hash") == shot_hash
                        and cand.get("toma_id") == sid
                    ):
                        srep = cand
                    else:
                        report_invalid_reason = "identidad_de_reporte_no_coincide"
                except Exception as ex:
                    report_invalid_reason = f"reporte_corrupto:{ex}"
            else:
                report_invalid_reason = "reporte_del_intento_ausente"

            if srep is None:
                srep = {
                    "toma_id": sid,
                    "mode": mode,
                    "run_id": run_id,
                    "attempt_id": attempt_id,
                    "shot_hash": shot_hash,
                    "ok": False,
                    "error_code": "MISSING_OR_STALE_SHOT_REPORT",
                    "error": (
                        f"El intento '{attempt_id}' (run_id={run_id}) de '{sid}' finalizo con codigo "
                        f"{proc.returncode} sin reporte valido ({report_invalid_reason}; ver {log_path.name})."
                    ),
                    "reporte_previo_ignorado": prev_shot_info,
                }
            elif proc.returncode != 0:
                srep["ok"] = False
                if not srep.get("error"):
                    srep["error"] = f"Blender finalizo con codigo {proc.returncode} en intento '{attempt_id}' (ver {log_path.name})."

            srep["desde_cache"] = False
            srep["hash"] = shot_hash
            srep["run_id"] = run_id
            srep["attempt_id"] = attempt_id

            if proc.returncode != 0 or not srep.get("ok"):
                raw_mp4.unlink(missing_ok=True)
                cache.marcar_toma(
                    sid, shot_hash, mode, status="failed",
                    meta={
                        "run_id": run_id,
                        "attempt_id": attempt_id,
                        "error_code": srep.get("error_code"),
                        "error": srep.get("error"),
                    },
                )
                shot_results.append(srep)
                # No omitir silenciosamente ninguna toma: detener, escribir reporte fallido con run_id y reportar!
                rep = generar_reporte_produccion(
                    compiled, timeline, continuidad, shot_results, None, mode,
                    time.perf_counter() - t_wall0, None, rep_path,
                    run_id=run_id,
                    etapa_fallo="render_toma",
                    reporte_previo_referencia=prev_rep_ref,
                    immutable_run_report_path=run_rep_path,
                )
                write_json(ep_dir / "estado_produccion.json", {
                    "ok": False,
                    "estado": "failed",
                    "run_id": run_id,
                    "attempt_id": attempt_id,
                    "etapa": "render_toma",
                    "toma_fallida": sid,
                    "error_code": srep.get("error_code"),
                    "error": srep.get("error"),
                    "reporte": str(rep_path),
                    "reporte_intento": str(run_rep_path),
                })
                return {
                    "ok": False,
                    "run_id": run_id,
                    "attempt_id": attempt_id,
                    "etapa": "render_toma",
                    "toma_fallida": sid,
                    "error_code": srep.get("error_code"),
                    "error": srep.get("error"),
                    "reporte_path": str(rep_path),
                    "reporte_intento_path": str(run_rep_path),
                    "reporte": rep,
                    "ep_dir": str(ep_dir),
                }

            # Postproceso por toma (estilos, HUD, satira 2D, fx temporales — SIN audio!)
            clip_sha = None
            if mode != "storyboard":
                try:
                    aplicar_postproceso_toma(
                        raw_mp4, final_shot_mp4, shot, shot_tl, mode=mode, ffmpeg_exe=ff_bin, work_dir=ep_dir,
                    )
                    raw_mp4.unlink(missing_ok=True)
                    clip_sha = sha256_file(final_shot_mp4).lower()
                    if not es_sha256_valido(clip_sha):
                        raise RuntimeError(f"Huella SHA-256 invalida generada para '{final_shot_mp4.name}': {clip_sha!r}")
                    srep["clip_toma"] = to_relative_posix(final_shot_mp4)
                    srep["clip_sha256"] = clip_sha
                except Exception as ex:
                    raw_mp4.unlink(missing_ok=True)
                    srep["ok"] = False
                    srep["error_code"] = "POSTPROCESS_FAILED"
                    srep["error"] = f"Fallo postproceso en toma '{sid}' (intento '{attempt_id}'): {type(ex).__name__}: {ex}"
                    cache.marcar_toma(
                        sid, shot_hash, mode, status="failed",
                        meta={"run_id": run_id, "attempt_id": attempt_id, "error_code": "POSTPROCESS_FAILED", "error": srep["error"]},
                    )
                    shot_results.append(srep)
                    rep_pp = generar_reporte_produccion(
                        compiled, timeline, continuidad, shot_results, None, mode,
                        time.perf_counter() - t_wall0, None, rep_path,
                        run_id=run_id,
                        etapa_fallo="postproceso_toma",
                        reporte_previo_referencia=prev_rep_ref,
                        immutable_run_report_path=run_rep_path,
                    )
                    write_json(ep_dir / "estado_produccion.json", {
                        "ok": False,
                        "estado": "failed",
                        "run_id": run_id,
                        "attempt_id": attempt_id,
                        "etapa": "postproceso_toma",
                        "toma_fallida": sid,
                        "error_code": "POSTPROCESS_FAILED",
                        "error": srep["error"],
                        "reporte": str(rep_path),
                        "reporte_intento": str(run_rep_path),
                    })
                    return {
                        "ok": False,
                        "run_id": run_id,
                        "attempt_id": attempt_id,
                        "etapa": "postproceso_toma",
                        "toma_fallida": sid,
                        "error_code": "POSTPROCESS_FAILED",
                        "error": srep["error"],
                        "reporte_path": str(rep_path),
                        "reporte_intento_path": str(run_rep_path),
                        "reporte": rep_pp,
                        "ep_dir": str(ep_dir),
                    }

            cache.marcar_toma(sid, shot_hash, mode, status="completed", meta={
                "run_id": run_id,
                "attempt_id": attempt_id,
                "frames_dir": frames_dir_rel,
                "frames": exp_frames,
                "tiempo_render_s": srep.get("tiempo_render_s", 0.0),
                "mp4_sha256": clip_sha,
            })
            shot_results.append(srep)

    # --- ENSAMBLAJE FINAL Y CONTROL DE CALIDAD ---
    out_video: Path | None = None
    qc_report: dict[str, Any] | None = None

    if mode != "storyboard" and (assemble_only or set(selected_ids) == set(all_shot_ids)):
        # Validar estrictamente vigencia (hash + integridad + checksum) de TODOS los clips antes de ensamblar!
        clips: list[Path] = []
        invalid_clips: list[dict[str, Any]] = []
        verified_clips: list[dict[str, Any]] = []
        for shot in compiled["tomas"]:
            sid = shot["id"]
            shot_tl = tl_by_id[sid]
            cont_toma = continuidad["por_toma"][sid]
            shot_engine_fp = compute_shot_engine_fingerprint(shot, cont_toma=cont_toma, mode=mode)
            expected_hash = calcular_hash_toma(shot, shot_tl, cont_toma, mode=mode, engine_fp=shot_engine_fp)
            exp_frames = int(shot_tl["frames_render"])
            vchk = cache.validar_clip_ensamblado(sid, expected_hash, mode, expected_frames=exp_frames)
            if not vchk["ok"]:
                invalid_clips.append(vchk)
            else:
                verified_clips.append(vchk)
                clips.append(cache.shot_mp4_path(sid, mode))

        if invalid_clips:
            extra_errs = [
                {
                    "code": ic["code"],
                    "toma_id": ic["toma_id"],
                    "mensaje": (
                        f"Clip obsoleto o invalido para ensamblado en toma '{ic['toma_id']}': "
                        f"{ic['code']} ({ic['motivo']}; hash_esperado={ic['expected_hash']}, "
                        f"hash_en_cache={ic.get('cached_hash')})."
                    ),
                }
                for ic in invalid_clips
            ]
            if assemble_only:
                for vc in verified_clips:
                    shot_results.append({
                        "toma_id": vc["toma_id"],
                        "mode": mode,
                        "run_id": run_id,
                        "ok": True,
                        "desde_cache": True,
                        "verificado_ensamblado": True,
                        "hash": vc["expected_hash"],
                        "clip_sha256": vc["mp4_sha256"],
                        "frames_renderizados": 0,
                        "frames_reutilizados": vc["frames_esperados"],
                    })
                for ic in invalid_clips:
                    shot_results.append({
                        "toma_id": ic["toma_id"],
                        "mode": mode,
                        "run_id": run_id,
                        "ok": False,
                        "desde_cache": False,
                        "verificado_ensamblado": False,
                        "hash": ic["expected_hash"],
                        "cached_hash": ic.get("cached_hash"),
                        "error_code": ic["code"],
                        "error": (
                            f"Clip rechazado en ensamblado ({ic['code']}): {ic['motivo']} "
                            f"[esperado={ic['expected_hash']}, cache={ic.get('cached_hash')}]."
                        ),
                    })
            rep_err = generar_reporte_produccion(
                compiled, timeline, continuidad, shot_results, None, mode,
                time.perf_counter() - t_wall0, None, rep_path,
                run_id=run_id,
                extra_errors=extra_errs,
                etapa_fallo="validacion_ensamblado",
                reporte_previo_referencia=prev_rep_ref,
                immutable_run_report_path=run_rep_path,
            )
            err_summary = "; ".join(e["mensaje"] for e in extra_errs)
            write_json(ep_dir / "estado_produccion.json", {
                "ok": False,
                "estado": "failed",
                "run_id": run_id,
                "etapa": "validacion_ensamblado",
                "error_code": "STALE_OR_INVALID_CLIPS_FOR_ASSEMBLY",
                "clips_invalidos": invalid_clips,
                "error": err_summary,
                "reporte": str(rep_path),
                "reporte_intento": str(run_rep_path),
            })
            return {
                "ok": False,
                "run_id": run_id,
                "etapa": "validacion_ensamblado",
                "error_code": "STALE_OR_INVALID_CLIPS_FOR_ASSEMBLY",
                "clips_invalidos": invalid_clips,
                "error": err_summary,
                "reporte_path": str(rep_path),
                "reporte_intento_path": str(run_rep_path),
                "reporte": rep_err,
                "ep_dir": str(ep_dir),
            }

        if assemble_only:
            for vc in verified_clips:
                shot_results.append({
                    "toma_id": vc["toma_id"],
                    "mode": mode,
                    "run_id": run_id,
                    "ok": True,
                    "desde_cache": True,
                    "verificado_ensamblado": True,
                    "hash": vc["expected_hash"],
                    "clip_sha256": vc["mp4_sha256"],
                    "frames_renderizados": 0,
                    "frames_reutilizados": vc["frames_esperados"],
                })

        default_out = ep_dir / "exportacion" / f"{ep_id}_{mode}.mp4"
        out_video = Path(output_path) if output_path else default_out
        try:
            ensamblar_episodio(clips, timeline, out_video, ffmpeg_exe=ff_bin)
            # Mantener tambien copia en exportacion/ si el usuario pidio --output externo
            if out_video.resolve() != default_out.resolve():
                default_out.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(out_video, default_out)
        except Exception as ex:
            err_msg = f"Fallo al ensamblar el episodio (run_id={run_id}): {type(ex).__name__}: {ex}"
            rep_asm = generar_reporte_produccion(
                compiled, timeline, continuidad, shot_results, None, mode,
                time.perf_counter() - t_wall0, None, rep_path,
                run_id=run_id,
                extra_errors=[{"code": "ASSEMBLY_FAILED", "mensaje": err_msg}],
                etapa_fallo="ensamblado_video",
                reporte_previo_referencia=prev_rep_ref,
                immutable_run_report_path=run_rep_path,
            )
            write_json(ep_dir / "estado_produccion.json", {
                "ok": False,
                "estado": "failed",
                "run_id": run_id,
                "etapa": "ensamblado_video",
                "error_code": "ASSEMBLY_FAILED",
                "error": err_msg,
                "reporte": str(rep_path),
                "reporte_intento": str(run_rep_path),
            })
            return {
                "ok": False,
                "run_id": run_id,
                "etapa": "ensamblado_video",
                "error_code": "ASSEMBLY_FAILED",
                "error": err_msg,
                "reporte_path": str(rep_path),
                "reporte_intento_path": str(run_rep_path),
                "reporte": rep_asm,
                "ep_dir": str(ep_dir),
            }

        cs_target = Path(contact_sheet_out) if contact_sheet_out else (ep_dir / "control_calidad" / f"hoja_contacto_{ep_id}_{mode}.png")
        qc_report = verificar_video_final(
            out_video, timeline, mode=mode, out_qc_dir=ep_dir / "control_calidad",
            contact_sheet_path=cs_target, ffmpeg_exe=ff_bin,
        )

    if clean_temp:
        cache.limpiar_temporales(keep_final_tomas=True)

    report = generar_reporte_produccion(
        compiled, timeline, continuidad, shot_results, qc_report, mode,
        time.perf_counter() - t_wall0, out_video, rep_path,
        run_id=run_id,
        reporte_previo_referencia=prev_rep_ref,
        immutable_run_report_path=run_rep_path,
    )
    write_json(ep_dir / "estado_produccion.json", {
        "ok": report["ok"],
        "estado": report["estado"],
        "run_id": run_id,
        "episodio_id": ep_id,
        "mode": mode,
        "video": str(out_video) if (report["ok"] and out_video) else None,
        "reporte": str(rep_path),
        "reporte_intento": str(run_rep_path),
    })

    return {
        "ok": report["ok"],
        "run_id": run_id,
        "episodio_id": ep_id,
        "ep_dir": str(ep_dir),
        "video": str(out_video) if (report["ok"] and out_video) else None,
        "reporte_path": str(rep_path),
        "reporte_intento_path": str(run_rep_path),
        "reporte": report,
        "qc": qc_report,
    }

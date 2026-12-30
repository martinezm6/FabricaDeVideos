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

import shutil
import subprocess
import time
from pathlib import Path
from typing import Any

from motor_v5.compilador_guion import compilar_guion
from motor_v5.control_calidad_visual import verificar_video_final
from motor_v5.ejecutor_efectos import aplicar_postproceso_toma
from motor_v5.ensamblador_episodio import ensamblar_episodio
from motor_v5.entorno import (
    MOTOR_DIR,
    compute_engine_fingerprint,
    detect_blender,
    detect_ffmpeg,
    read_json,
    to_relative_posix,
    write_json,
)
from motor_v5.gestor_cache import GestorCache, calcular_hash_toma, preparar_carpeta_episodio
from motor_v5.gestor_continuidad import confirmar_episodio_oficial, planificar_continuidad_episodio
from motor_v5.planificador_timeline import (
    guardar_timelines,
    planificar_timeline,
    recalcular_guion_con_duraciones_externas,
)
from motor_v5.registro_recursos import get_registro
from motor_v5.reporte_produccion import generar_reporte_produccion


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
        return {
            "ok": False,
            "etapa": "compilacion_y_validacion",
            "errores": comp_res["errores"],
            "advertencias": comp_res["advertencias"],
            "recursos_nuevos_requeridos": comp_res["recursos_nuevos_requeridos"],
        }

    compiled = comp_res["guion_compilado"]
    ep_id = compiled["episodio_id"]
    ep_dir = preparar_carpeta_episodio(ep_id, base_dir=work_base_dir)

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
            "ok": True,
            "tomas": timeline["total_tomas"],
            "frames_totales": timeline["frames_totales"],
            "duracion_total_s": timeline["duracion_total_segundos"],
            "advertencias": compiled["advertencias"],
            "carpeta_episodio": to_relative_posix(ep_dir),
        }
        write_json(ep_dir / "estado_produccion.json", estado)
        return estado

    # Detectar herramientas externas de manera portable
    ff_bin = detect_ffmpeg(ffmpeg_exe)
    bl_bin = None if assemble_only else detect_blender(blender_exe)

    cache = GestorCache(ep_dir, ffmpeg_exe=ff_bin)
    engine_fp = compute_engine_fingerprint()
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
            shot_hash = calcular_hash_toma(shot, shot_tl, cont_toma, mode=mode, engine_fp=engine_fp)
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
            cache.marcar_toma(sid, shot_hash, mode, status="in_progress")
            frames_dir = cache.shot_frames_dir(sid, mode)
            # Si la cache de la toma cambio de hash, limpiar PNGs viejos para evitar mezclar frames viejos y nuevos!
            if not resume or (prev_entry and prev_entry.get("hash") != shot_hash):
                if frames_dir.exists():
                    shutil.rmtree(frames_dir, ignore_errors=True)
            frames_dir.mkdir(parents=True, exist_ok=True)

            raw_mp4 = ep_dir / "tomas" / f"{sid}_{mode}_raw.mp4"
            final_shot_mp4 = cache.shot_mp4_path(sid, mode)
            job_path = ep_dir / "cache" / f"job_{sid}_{mode}.json"
            res_path = ep_dir / "logs" / f"render_{sid}_{mode}.json"
            log_path = ep_dir / "logs" / f"blender_{sid}_{mode}.log"

            write_json(job_path, {
                "shot": shot,
                "shot_tl": shot_tl,
                "cont_toma": cont_toma,
                "mode": mode,
                "ep_dir": str(ep_dir),
                "frames_dir": str(frames_dir),
                "raw_mp4": str(raw_mp4),
                "result_path": str(res_path),
                "resume": resume,
                "max_cam_attempts": max_cam_attempts,
                "allow_cam_recovery": allow_cam_recovery,
                "ffmpeg_exe": str(ff_bin),
            })

            proc = subprocess.run(
                [str(bl_bin), "--background", "--python", str(worker_script), "--", "--job", str(job_path)],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
            )
            log_path.write_text((proc.stdout or "") + "\n--- STDERR ---\n" + (proc.stderr or ""), encoding="utf-8")

            srep = read_json(res_path) if res_path.exists() else {
                "toma_id": sid, "mode": mode, "ok": False,
                "error": f"Blender finalizo con codigo {proc.returncode} sin reporte (ver {log_path.name}).",
            }
            srep["desde_cache"] = False
            srep["hash"] = shot_hash

            if proc.returncode != 0 or not srep.get("ok"):
                cache.marcar_toma(sid, shot_hash, mode, status="failed", meta={"error": srep.get("error")})
                shot_results.append(srep)
                # No omitir silenciosamente ninguna toma: detener y reportar!
                rep_err_path = Path(report_out) if report_out else (ep_dir / f"reporte_{ep_id}.json")
                rep = generar_reporte_produccion(
                    compiled, timeline, continuidad, shot_results, None, mode,
                    time.perf_counter() - t_wall0, None, rep_err_path,
                )
                write_json(ep_dir / "estado_produccion.json", {"ok": False, "toma_fallida": sid, "error": srep.get("error")})
                return {"ok": False, "etapa": "render_toma", "toma_fallida": sid, "error": srep.get("error"), "reporte": rep, "ep_dir": str(ep_dir)}

            # Postproceso por toma (estilos, HUD, satira 2D, fx temporales — SIN audio!)
            if mode != "storyboard":
                aplicar_postproceso_toma(
                    raw_mp4, final_shot_mp4, shot, shot_tl, mode=mode, ffmpeg_exe=ff_bin, work_dir=ep_dir,
                )
                raw_mp4.unlink(missing_ok=True)
                srep["clip_toma"] = to_relative_posix(final_shot_mp4)

            cache.marcar_toma(sid, shot_hash, mode, status="completed", meta={
                "frames": exp_frames, "tiempo_render_s": srep.get("tiempo_render_s", 0.0),
            })
            shot_results.append(srep)

    # --- ENSAMBLAJE FINAL Y CONTROL DE CALIDAD ---
    out_video: Path | None = None
    qc_report: dict[str, Any] | None = None

    if mode != "storyboard" and (assemble_only or set(selected_ids) == set(all_shot_ids)):
        clips = [cache.shot_mp4_path(sid, mode) for sid in all_shot_ids]
        missing_clips = [str(c) for c in clips if not c.exists()]
        if missing_clips:
            raise FileNotFoundError(f"Faltan clips renderizados para ensamblar el episodio: {missing_clips}")
        default_out = ep_dir / "exportacion" / f"{ep_id}_{mode}.mp4"
        out_video = Path(output_path) if output_path else default_out
        ensamblar_episodio(clips, timeline, out_video, ffmpeg_exe=ff_bin)
        # Mantener tambien copia en exportacion/ si el usuario pidio --output externo
        if out_video.resolve() != default_out.resolve():
            default_out.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(out_video, default_out)

        cs_target = Path(contact_sheet_out) if contact_sheet_out else (ep_dir / "control_calidad" / f"hoja_contacto_{ep_id}_{mode}.png")
        qc_report = verificar_video_final(
            out_video, timeline, mode=mode, out_qc_dir=ep_dir / "control_calidad",
            contact_sheet_path=cs_target, ffmpeg_exe=ff_bin,
        )

    if clean_temp:
        cache.limpiar_temporales(keep_final_tomas=True)

    rep_path = Path(report_out) if report_out else (ep_dir / f"reporte_{ep_id}_{mode}.json")
    report = generar_reporte_produccion(
        compiled, timeline, continuidad, shot_results, qc_report, mode,
        time.perf_counter() - t_wall0, out_video, rep_path,
    )
    write_json(ep_dir / "estado_produccion.json", {
        "ok": report["ok"],
        "episodio_id": ep_id,
        "mode": mode,
        "video": str(out_video) if out_video else None,
        "reporte": str(rep_path),
    })

    return {
        "ok": report["ok"],
        "episodio_id": ep_id,
        "ep_dir": str(ep_dir),
        "video": str(out_video) if out_video else None,
        "reporte_path": str(rep_path),
        "reporte": report,
        "qc": qc_report,
    }

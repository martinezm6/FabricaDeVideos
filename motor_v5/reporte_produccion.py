"""
Generador de Reportes de Produccion y Rendimiento V5.0 para "El Brian".
Consolida tiempos de construccion/render, memoria RSS, aciertos de cache, recursos
cargados, validacion/recuperacion de camaras, control de calidad, errores y advertencias.
"""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from motor_v5 import __version__ as MOTOR_VERSION
from motor_v5.entorno import to_relative_posix


def _win_long(p: Path) -> Path:
    s = str(p.resolve())
    if os.name == "nt" and len(s) >= 245 and not s.startswith("\\\\?\\"):
        return Path("\\\\?\\" + s)
    return p


def _atomic_write_json(path: Path, payload: dict[str, Any]) -> None:
    target = _win_long(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = _win_long(path.with_suffix(path.suffix + ".tmp"))
    tmp.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp, target)


def generar_reporte_produccion(
    guion_compilado: dict[str, Any],
    timeline: dict[str, Any],
    continuidad: dict[str, Any],
    shot_results: list[dict[str, Any]],
    qc_report: dict[str, Any] | None,
    mode: str,
    total_wall_s: float,
    output_video: Path | None,
    out_json: Path,
    run_id: str | None = None,
    extra_errors: list[dict[str, Any] | str] | None = None,
    etapa_fallo: str | None = None,
    reporte_previo_referencia: dict[str, Any] | None = None,
    immutable_run_report_path: Path | None = None,
    progreso_resumen: dict[str, Any] | None = None,
) -> dict[str, Any]:
    cache_hits = sum(1 for r in shot_results if r.get("desde_cache"))
    cache_misses = len(shot_results) - cache_hits
    build_total = round(sum(float(r.get("tiempo_construccion_s", 0.0)) for r in shot_results), 3)
    render_total = round(sum(float(r.get("tiempo_render_s", 0.0)) for r in shot_results), 3)
    peak_rss = max((float(r.get("memoria_rss_mb", 0.0)) for r in shot_results), default=0.0)
    frames_rend = sum(int(r.get("frames_renderizados", 0)) for r in shot_results)
    frames_reut = sum(int(r.get("frames_reutilizados", 0)) for r in shot_results)
    cam_recoveries = sum(1 for r in shot_results if (r.get("camara") or {}).get("recuperacion_aplicada"))

    errores: list[str] = []
    for r in shot_results:
        if not r.get("ok"):
            errores.append(
                r.get("error")
                or f"La toma '{r.get('toma_id', 'desconocida')}' fallo sin detalle de error (run_id={run_id})."
            )
    if extra_errors:
        for e in extra_errors:
            if isinstance(e, dict):
                errores.append(str(e.get("mensaje") or e.get("motivo") or e))
            else:
                errores.append(str(e))
    if qc_report and not qc_report["verificacion_automatica"]["ok"]:
        errores.extend([e["mensaje"] for e in qc_report["verificacion_automatica"]["errores"]])

    advertencias = list(guion_compilado.get("advertencias", []))
    if qc_report:
        advertencias.extend(qc_report["verificacion_automatica"].get("advertencias", []))

    ok_final = (
        (len(errores) == 0)
        and (etapa_fallo is None)
        and (len(shot_results) > 0)
        and all(bool(r.get("ok")) for r in shot_results)
    )
    now_local = datetime.now().astimezone()
    now_utc = now_local.astimezone(timezone.utc)

    rep: dict[str, Any] = {
        "version_motor": MOTOR_VERSION,
        "run_id": run_id,
        "fecha_local_iso": now_local.isoformat(timespec="seconds"),
        "fecha_utc": now_utc.isoformat(timespec="seconds").replace("+00:00", "Z"),
        "episodio_id": guion_compilado["episodio_id"],
        "titulo": guion_compilado["titulo"],
        "modo_produccion": mode,
        "estado": "ok" if ok_final else "failed",
        "etapa_fallo": etapa_fallo,
        "ok": ok_final,
        "video_exportado": to_relative_posix(output_video) if (ok_final and output_video and output_video.exists()) else None,
        "metricas_tiempo_y_rendimiento": {
            "tiempo_total_reloj_s": round(total_wall_s, 3),
            "tiempo_construccion_escenas_s": build_total,
            "tiempo_render_blender_s": render_total,
            "memoria_pico_rss_mb": peak_rss,
            "tomas_totales": timeline["total_tomas"],
            "tomas_procesadas": len(shot_results),
            "cache_hits": cache_hits,
            "cache_misses": cache_misses,
            "frames_totales_episodio": timeline["frames_totales"],
            "duracion_final_s": timeline["duracion_total_segundos"],
            "frames_renderizados_ahora": frames_rend,
            "frames_reutilizados_cache": frames_reut,
            "recuperaciones_camara_automaticas": cam_recoveries,
        },
        "recursos_cargados": guion_compilado.get("recursos_usados", {}),
        "continuidad": {
            "tipo": guion_compilado["tipo_continuidad"],
            "canon_modificado": continuidad.get("canon_modificado", False),
            "alertas": continuidad.get("alertas", []),
        },
        "tomas": shot_results,
        "control_calidad": qc_report,
        "errores": errores,
        "advertencias": advertencias,
    }
    if reporte_previo_referencia is not None:
        rep["reporte_previo_referencia"] = reporte_previo_referencia
    if progreso_resumen is not None:
        rep["progreso_local"] = progreso_resumen
    if immutable_run_report_path is not None:
        rep["reporte_inmutable_intento"] = to_relative_posix(immutable_run_report_path)
        _atomic_write_json(immutable_run_report_path, rep)

    _atomic_write_json(out_json, rep)
    return rep

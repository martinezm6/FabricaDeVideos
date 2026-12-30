"""
Generador de Reportes de Produccion y Rendimiento V5.0 para "El Brian".
Consolida tiempos de construccion/render, memoria RSS, aciertos de cache, recursos
cargados, validacion/recuperacion de camaras, control de calidad, errores y advertencias.
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any

from motor_v5.entorno import to_relative_posix, write_json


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
) -> dict[str, Any]:
    cache_hits = sum(1 for r in shot_results if r.get("desde_cache"))
    cache_misses = len(shot_results) - cache_hits
    build_total = round(sum(float(r.get("tiempo_construccion_s", 0.0)) for r in shot_results), 3)
    render_total = round(sum(float(r.get("tiempo_render_s", 0.0)) for r in shot_results), 3)
    peak_rss = max((float(r.get("memoria_rss_mb", 0.0)) for r in shot_results), default=0.0)
    frames_rend = sum(int(r.get("frames_renderizados", 0)) for r in shot_results)
    frames_reut = sum(int(r.get("frames_reutilizados", 0)) for r in shot_results)
    cam_recoveries = sum(1 for r in shot_results if (r.get("camara") or {}).get("recuperacion_aplicada"))
    errores = [r["error"] for r in shot_results if not r.get("ok") and r.get("error")]
    if qc_report and not qc_report["verificacion_automatica"]["ok"]:
        errores.extend([e["mensaje"] for e in qc_report["verificacion_automatica"]["errores"]])

    advertencias = list(guion_compilado.get("advertencias", []))
    if qc_report:
        advertencias.extend(qc_report["verificacion_automatica"].get("advertencias", []))

    rep = {
        "version_motor": "5.0.0",
        "fecha_utc": datetime.utcnow().isoformat(timespec="seconds") + "Z",
        "episodio_id": guion_compilado["episodio_id"],
        "titulo": guion_compilado["titulo"],
        "modo_produccion": mode,
        "ok": len(errores) == 0,
        "video_exportado": to_relative_posix(output_video) if output_video and output_video.exists() else None,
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
    write_json(out_json, rep)
    return rep

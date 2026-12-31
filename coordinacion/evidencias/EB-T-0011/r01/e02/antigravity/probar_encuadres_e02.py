#!/usr/bin/env python3
"""
Pruebas rapidas de fotogramas representativos de variantes temporales de camara
para EB-T-0011/r01/e02 ("Bajito"), SIN modificar guion fuente, motor, actuaciones ni recursos.

Uso desde Blender:
  blender.exe --background --python-exit-code 1 --python probar_encuadres_e02.py -- --fase b06|closeups|b01
"""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

EVID_DIR = Path(__file__).resolve().parent
PRUEBAS_DIR = EVID_DIR / "pruebas_camara"
SRC_SCRIPT = ROOT / "guiones/EB_C_0001_BAJITO.json"


# Candidatos puros de camara (solo campo `camara` del JSON; nada mas cambia).
B06_CANDIDATES: list[tuple[str, dict]] = [
    ("C1_y095_d365_22", {"tipo": "mostrador_dos", "angulo_yaw": 0.95, "distancia": 3.65, "lente": 22.0, "altura_offset": -0.06}),
    ("C2_y105_d355_22", {"tipo": "mostrador_dos", "angulo_yaw": 1.05, "distancia": 3.55, "lente": 22.0, "altura_offset": -0.06}),
    ("C3_y115_d335_22", {"tipo": "mostrador_dos", "angulo_yaw": 1.15, "distancia": 3.35, "lente": 22.0, "altura_offset": -0.06}),
    ("C4_y125_d320_22", {"tipo": "mostrador_dos", "angulo_yaw": 1.25, "distancia": 3.20, "lente": 22.0, "altura_offset": -0.06}),
    # Variante forzada limpia aprovechando pared derecha maxima segura (x=3.02) y mirada ligeramente ajustada a rostros
    ("C5_forz_302_m115_22", {
        "tipo": "mostrador_dos",
        "ubicacion_forzada": [3.02, -1.15, 1.82],
        "objetivo_forzado": [-0.05, 0.56, 1.62],
        "lente": 22.0,
        "fstop": 5.2,
    }),
    ("C6_forz_302_m070_22", {
        "tipo": "mostrador_dos",
        "ubicacion_forzada": [3.02, -0.70, 1.80],
        "objetivo_forzado": [-0.05, 0.56, 1.62],
        "lente": 22.0,
        "fstop": 5.2,
    }),
]

# Frames locales (1-indexed) de B06 (135 frames, global 606..740):
#   f22 -> global 627 (20.90 s, L07 Lety susurro "No te fio" forma G/B)
#   f61 -> global 666 (22.20 s, L08 Brian "¿Mande?" forma C boca abierta!)
#   f91 -> global 696 (23.20 s, L09 Lety "¡Que no te fio!" forma A boca abierta!)
#   f126 -> global 731 (24.37 s, cierre 0.94 s, reaccion confusion de Brian + Lety impasible)
B06_FRAMES = [22, 61, 91, 126]

CLOSEUP_CANDIDATES: list[tuple[str, dict]] = [
    ("P1_y215_l34_d255", {"tipo": "primer_plano", "objetivo": "ElBrian", "angulo_yaw": 2.15, "lente": 34.0, "distancia": 2.55, "altura_offset": -0.04}),
    ("P2_y205_l34_d265", {"tipo": "primer_plano", "objetivo": "ElBrian", "angulo_yaw": 2.05, "lente": 34.0, "distancia": 2.65, "altura_offset": -0.04}),
    ("P3_y195_l32_d265", {"tipo": "primer_plano", "objetivo": "ElBrian", "angulo_yaw": 1.95, "lente": 32.0, "distancia": 2.65, "altura_offset": -0.04}),
    ("P4_y210_l35_d275", {"tipo": "primer_plano", "objetivo": "ElBrian", "angulo_yaw": 2.10, "lente": 35.0, "distancia": 2.75, "altura_offset": -0.02}),
]
# B03: f76 (L03 E) y f112 (L03 H)  |  B05: f16 (L05 intentar_disimular) y f84 (L06 C susurro)
B03_FRAMES = [76, 112]
B05_FRAMES = [16, 84]


def _render_shot_candidates(
    shot_id: str,
    candidates: list[tuple[str, dict]],
    local_frames: list[int],
    out_subdir: Path,
) -> list[dict]:
    import random
    import bpy
    from motor_v5.compilador_guion import compilar_guion
    from motor_v5.constructor_escenas import construir_escena_toma
    from motor_v5.director_actuacion import animar_toma_completa
    from motor_v5.director_fotografia import CameraRecoveryFailedError, crear_y_validar_camara_toma
    from motor_v5.ejecutor_efectos import aplicar_efectos_3d_toma
    from motor_v5.entorno import ensure_paths_on_syspath
    from motor_v5.gestor_continuidad import planificar_continuidad_episodio
    from motor_v5.planificador_timeline import planificar_timeline

    ensure_paths_on_syspath()
    import produccion_larga as pl

    raw_base = json.loads(SRC_SCRIPT.read_text(encoding="utf-8"))
    out_subdir.mkdir(parents=True, exist_ok=True)
    tmp_work = out_subdir / "_work_probe"
    tmp_work.mkdir(parents=True, exist_ok=True)
    results = []

    for label, cam_override in candidates:
        raw = copy.deepcopy(raw_base)
        for t in raw["tomas"]:
            if t["id"] == shot_id:
                t["camara"] = copy.deepcopy(cam_override)
                break

        comp = compilar_guion(raw)
        if not comp["ok"]:
            results.append({"label": label, "shot_id": shot_id, "ok": False, "error": f"compile: {comp['errores']}"})
            continue
        guion_c = comp["guion_compilado"]
        tl, _tl_dlg = planificar_timeline(guion_c)
        cont = planificar_continuidad_episodio(guion_c)
        shot_c = next(t for t in guion_c["tomas"] if t["id"] == shot_id)
        shot_tl = next(t for t in tl["tomas"] if t["id"] == shot_id)
        cont_toma = cont["por_toma"][shot_id]

        print(f"\n=== [{shot_id}] Probando candidato {label} ===", flush=True)
        try:
            random.seed(int(shot_c.get("semilla", 100)))
            ctx = construir_escena_toma(shot_c, cont_toma, mode="preview", work_dir=tmp_work)
            scene = ctx["scene"]
            animar_toma_completa(ctx, shot_tl, cam_obj=None)
            cam_obj, cam_meta = crear_y_validar_camara_toma(ctx, shot_tl, max_attempts=7, allow_auto_recovery=True)
            animar_toma_completa(ctx, shot_tl, cam_obj=cam_obj)
            aplicar_efectos_3d_toma(ctx, shot_tl, mode="preview")
            scene.camera = cam_obj

            rendered = []
            for f in local_frames:
                scene.frame_set(f)
                bpy.context.view_layer.update()
                out_png = out_subdir / f"{shot_id}_{label}_f{f:03d}.png"
                scene.render.filepath = str(out_png)
                bpy.ops.render.render(write_still=True)
                rendered.append(str(out_png.relative_to(ROOT)).replace("\\", "/"))

            results.append({
                "label": label,
                "shot_id": shot_id,
                "camara_json": cam_override,
                "ok": True,
                "cam_meta": cam_meta,
                "frames": local_frames,
                "pngs": rendered,
            })
            print(
                f"  OK intentos={cam_meta['intentos']} recup={cam_meta['recuperacion_aplicada']} "
                f"cam_loc={cam_meta['cam_loc']} lens={cam_meta['lens']} yaw={cam_meta['facing_yaw_resuelto']} "
                f"wfront={cam_meta['wfront_visible']}",
                flush=True,
            )
        except CameraRecoveryFailedError as e:
            results.append({"label": label, "shot_id": shot_id, "camara_json": cam_override, "ok": False, "error": str(e)})
            print(f"  CAM_FAIL: {e}", flush=True)
        except Exception as e:
            results.append({"label": label, "shot_id": shot_id, "camara_json": cam_override, "ok": False, "error": f"{type(e).__name__}: {e}"})
            print(f"  EXC: {type(e).__name__}: {e}", flush=True)
        finally:
            try:
                pl.cleanup_blender_orphans()
            except Exception:
                pass

    return results


def main() -> int:
    argv = sys.argv
    args = argv[argv.index("--") + 1:] if "--" in argv else []
    fase = "all"
    if "--fase" in args:
        fase = args[args.index("--fase") + 1]

    PRUEBAS_DIR.mkdir(parents=True, exist_ok=True)
    summary: dict = {"fase": fase, "resultados": []}

    if fase in ("all", "b06"):
        summary["resultados"].extend(_render_shot_candidates("B06", B06_CANDIDATES, B06_FRAMES, PRUEBAS_DIR / "b06"))
    if fase in ("all", "closeups"):
        summary["resultados"].extend(_render_shot_candidates("B03", CLOSEUP_CANDIDATES, B03_FRAMES, PRUEBAS_DIR / "b03"))
        summary["resultados"].extend(_render_shot_candidates("B05", CLOSEUP_CANDIDATES, B05_FRAMES, PRUEBAS_DIR / "b05"))

    out_json = PRUEBAS_DIR / f"resumen_pruebas_{fase}.json"
    out_json.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nResumen guardado en: {out_json}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

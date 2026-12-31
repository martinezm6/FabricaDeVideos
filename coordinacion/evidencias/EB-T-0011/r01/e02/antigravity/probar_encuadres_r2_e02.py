#!/usr/bin/env python3
"""
Ronda 2 de pruebas de fotogramas representativos para EB-T-0011/r01/e02 ("Bajito"):
  - B06 y B01: margenes laterales limpios + dos rostros en 3/4 + eje Brian izq / Lety der
  - B03 y B05: aire completo para visera de gorra + eje de mirada hacia Lety (derecha)
Sin modificar guion fuente, motor, actuaciones ni recursos.
"""

from __future__ import annotations

import copy
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

EVID_DIR = Path(__file__).resolve().parent
PRUEBAS_DIR = EVID_DIR / "pruebas_camara_r2"
SRC_SCRIPT = ROOT / "guiones/EB_C_0001_BAJITO.json"

TWOSHOT_CANDIDATES: list[tuple[str, dict]] = [
    # Parametrico puro mostrador_dos con lente 21 mm y 22 mm
    ("R1_param_y095_d365_l21", {"tipo": "mostrador_dos", "angulo_yaw": 0.95, "distancia": 3.65, "lente": 21.0, "altura_offset": -0.06}),
    ("R2_param_y102_d360_l21", {"tipo": "mostrador_dos", "angulo_yaw": 1.02, "distancia": 3.60, "lente": 21.0, "altura_offset": -0.06}),
    ("R3_param_y090_d365_l22", {"tipo": "mostrador_dos", "angulo_yaw": 0.90, "distancia": 3.65, "lente": 22.0, "altura_offset": -0.06}),
    # Ubicacion forzada dentro del cuarto (x<=3.12, y>=-2.1) con lente 22 mm (dentro de 22-42 mm de camaras_preset)
    ("R4_forz_305_m195_l22", {
        "tipo": "mostrador_dos",
        "ubicacion_forzada": [3.05, -1.95, 1.85],
        "objetivo_forzado": [-0.07, 0.52, 1.62],
        "lente": 22.0,
        "fstop": 5.2,
    }),
    ("R5_forz_310_m165_l22", {
        "tipo": "mostrador_dos",
        "ubicacion_forzada": [3.10, -1.65, 1.85],
        "objetivo_forzado": [-0.06, 0.54, 1.62],
        "lente": 22.0,
        "fstop": 5.2,
    }),
    ("R6_forz_310_m155_l21", {
        "tipo": "mostrador_dos",
        "ubicacion_forzada": [3.10, -1.55, 1.84],
        "objetivo_forzado": [-0.06, 0.54, 1.62],
        "lente": 21.0,
        "fstop": 5.2,
    }),
]

B06_FRAMES = [22, 61, 91, 126]
B01_FRAMES = [28, 58, 148]

CLOSEUP_R2: list[tuple[str, dict]] = [
    # Look room real hacia Lety (derecha de pantalla) manteniendo wfront_visible=True
    ("Q1_forz_lr12_l34", {
        "tipo": "primer_plano",
        "objetivo": "ElBrian",
        "ubicacion_forzada": [1.84, 0.86, 1.72],
        "objetivo_forzado": [-0.56, -0.48, 1.62],
        "lente": 34.0,
        "fstop": 4.4,
    }),
    ("Q2_forz_lr16_l34", {
        "tipo": "primer_plano",
        "objetivo": "ElBrian",
        "ubicacion_forzada": [1.82, 0.89, 1.72],
        "objetivo_forzado": [-0.58, -0.44, 1.62],
        "lente": 34.0,
        "fstop": 4.4,
    }),
    ("Q3_forz_lr14_l32", {
        "tipo": "primer_plano",
        "objetivo": "ElBrian",
        "ubicacion_forzada": [1.83, 0.87, 1.72],
        "objetivo_forzado": [-0.57, -0.46, 1.62],
        "lente": 32.0,
        "fstop": 4.4,
    }),
    ("Q4_param_y210_l30_d285", {
        "tipo": "primer_plano",
        "objetivo": "ElBrian",
        "angulo_yaw": 2.10,
        "lente": 30.0,
        "distancia": 2.85,
        "altura_offset": -0.04,
    }),
]
B03_FRAMES = [76, 112]
B05_FRAMES = [16, 84]


def _run_batch(shot_id: str, candidates: list[tuple[str, dict]], local_frames: list[int], out_subdir: Path) -> list[dict]:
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
        tl, _ = planificar_timeline(guion_c)
        cont = planificar_continuidad_episodio(guion_c)
        shot_c = next(t for t in guion_c["tomas"] if t["id"] == shot_id)
        shot_tl = next(t for t in tl["tomas"] if t["id"] == shot_id)
        cont_toma = cont["por_toma"][shot_id]

        print(f"\n=== [{shot_id}] R2 {label} ===", flush=True)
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
                f"cam_loc={cam_meta['cam_loc']} lens={cam_meta['lens']} wfront={cam_meta['wfront_visible']}",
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
    PRUEBAS_DIR.mkdir(parents=True, exist_ok=True)
    res = []
    res.extend(_run_batch("B06", TWOSHOT_CANDIDATES, B06_FRAMES, PRUEBAS_DIR / "b06"))
    res.extend(_run_batch("B01", TWOSHOT_CANDIDATES[:5], B01_FRAMES, PRUEBAS_DIR / "b01"))
    res.extend(_run_batch("B03", CLOSEUP_R2, B03_FRAMES, PRUEBAS_DIR / "b03"))
    res.extend(_run_batch("B05", CLOSEUP_R2, B05_FRAMES, PRUEBAS_DIR / "b05"))
    out_json = PRUEBAS_DIR / "resumen_pruebas_r2.json"
    out_json.write_text(json.dumps({"resultados": res}, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nR2 guardado en: {out_json}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""
Ronda 3 (ajuste fino de 15 s) para confirmar margenes finales de B03/B05 (visera + mirada + altura)
y comparativa final de B06/B01 antes del render completo de EB-T-0011/r01/e02.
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
PRUEBAS_DIR = EVID_DIR / "pruebas_camara_r3"
SRC_SCRIPT = ROOT / "guiones/EB_C_0001_BAJITO.json"

CLOSEUP_R3 = [
    ("Q5_lr20_z190_l32", {
        "tipo": "primer_plano",
        "objetivo": "ElBrian",
        "ubicacion_forzada": [1.86, 0.96, 1.90],
        "objetivo_forzado": [-0.60, -0.40, 1.62],
        "lente": 32.0,
        "fstop": 4.4,
    }),
    ("Q6_lr22_z192_l30", {
        "tipo": "primer_plano",
        "objetivo": "ElBrian",
        "ubicacion_forzada": [1.85, 1.00, 1.92],
        "objetivo_forzado": [-0.61, -0.38, 1.60],
        "lente": 30.0,
        "fstop": 4.4,
    }),
]

TWOSHOT_R3 = [
    ("R7_forz_310_m155_l21_ctr", {
        "tipo": "mostrador_dos",
        "ubicacion_forzada": [3.10, -1.55, 1.85],
        "objetivo_forzado": [-0.12, 0.46, 1.60],
        "lente": 21.0,
        "fstop": 5.2,
    }),
    ("R8_forz_312_m172_l22_ctr", {
        "tipo": "mostrador_dos",
        "ubicacion_forzada": [3.12, -1.72, 1.85],
        "objetivo_forzado": [-0.12, 0.46, 1.60],
        "lente": 22.0,
        "fstop": 5.2,
    }),
]


def _run_batch(shot_id, candidates, local_frames, out_subdir):
    import bpy
    from motor_v5.compilador_guion import compilar_guion
    from motor_v5.constructor_escenas import construir_escena_toma
    from motor_v5.director_actuacion import animar_toma_completa
    from motor_v5.director_fotografia import crear_y_validar_camara_toma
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
    out = []
    for label, cam_ov in candidates:
        raw = copy.deepcopy(raw_base)
        for t in raw["tomas"]:
            if t["id"] == shot_id:
                t["camara"] = copy.deepcopy(cam_ov)
                break
        guion_c = compilar_guion(raw)["guion_compilado"]
        tl, _ = planificar_timeline(guion_c)
        cont = planificar_continuidad_episodio(guion_c)
        shot_c = next(t for t in guion_c["tomas"] if t["id"] == shot_id)
        shot_tl = next(t for t in tl["tomas"] if t["id"] == shot_id)
        cont_toma = cont["por_toma"][shot_id]
        random.seed(int(shot_c.get("semilla", 100)))
        ctx = construir_escena_toma(shot_c, cont_toma, mode="preview", work_dir=tmp_work)
        scene = ctx["scene"]
        animar_toma_completa(ctx, shot_tl, cam_obj=None)
        cam_obj, cam_meta = crear_y_validar_camara_toma(ctx, shot_tl, max_attempts=7, allow_auto_recovery=True)
        animar_toma_completa(ctx, shot_tl, cam_obj=cam_obj)
        aplicar_efectos_3d_toma(ctx, shot_tl, mode="preview")
        scene.camera = cam_obj
        pngs = []
        for f in local_frames:
            scene.frame_set(f)
            bpy.context.view_layer.update()
            p = out_subdir / f"{shot_id}_{label}_f{f:03d}.png"
            scene.render.filepath = str(p)
            bpy.ops.render.render(write_still=True)
            pngs.append(str(p.relative_to(ROOT)).replace("\\", "/"))
        print(f"[{shot_id}] {label} OK intentos={cam_meta['intentos']} wfront={cam_meta['wfront_visible']} loc={cam_meta['cam_loc']}", flush=True)
        out.append({"shot_id": shot_id, "label": label, "camara_json": cam_ov, "cam_meta": cam_meta, "pngs": pngs})
        pl.cleanup_blender_orphans()
    return out


def main() -> int:
    PRUEBAS_DIR.mkdir(parents=True, exist_ok=True)
    res = []
    res.extend(_run_batch("B03", CLOSEUP_R3, [76, 112], PRUEBAS_DIR / "b03"))
    res.extend(_run_batch("B05", CLOSEUP_R3, [16, 84], PRUEBAS_DIR / "b05"))
    res.extend(_run_batch("B06", TWOSHOT_R3, [22, 61, 91, 126], PRUEBAS_DIR / "b06"))
    res.extend(_run_batch("B01", TWOSHOT_R3, [28, 148], PRUEBAS_DIR / "b01"))
    (PRUEBAS_DIR / "resumen_pruebas_r3.json").write_text(json.dumps({"resultados": res}, indent=2, ensure_ascii=False), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

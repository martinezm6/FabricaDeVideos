#!/usr/bin/env python3
"""
Reproduccion controlada de los dos hallazgos de EB-A-0010 sobre V5.0.7 (antes de editar):
  1. Fallo de compilacion tras ejecucion exitosa deja progreso_produccion.json en 100 % ok
     de la corrida anterior y `progreso.py --watch` devuelve rc=0.
  2. `_emitir_consola` y `_imprimir_consulta` no muestran `attempt_id` explicito.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from motor_v5 import __version__ as MOTOR_VERSION
from motor_v5.entorno import read_json, write_json

EVID_DIR = Path(__file__).resolve().parent
REPRO_DIR = EVID_DIR / "reproduccion_v507"
E01_ANT = ROOT / "coordinacion/evidencias/EB-T-0005/r02/e01/antigravity"
GUION_BASE = E01_ANT / "guion_eb_t_0005.json"
CACHE_SRC = E01_ANT / "verificacion_v507/caso1_limpia/work/EP_PRUEBA_EB_T_0005"
PY_EXE = sys.executable


def main() -> int:
    if REPRO_DIR.exists():
        shutil.rmtree(REPRO_DIR)
    REPRO_DIR.mkdir(parents=True, exist_ok=True)

    g = read_json(GUION_BASE)
    ep_id = g["episodio_id"]
    w = REPRO_DIR / "work"
    for sub in ("cache", "tomas"):
        shutil.copytree(CACHE_SRC / sub, w / ep_id / sub)

    # 1. Corrida valida (--assemble-only)
    g_ok = REPRO_DIR / "g_valido.json"
    write_json(g_ok, g)
    rep0 = REPRO_DIR / "rep0_ok.json"
    p0 = subprocess.run(
        [
            PY_EXE, "-B", str(ROOT / "producir_episodio.py"),
            str(g_ok), "--preview", "--assemble-only",
            "--work-dir", str(w),
            "--output", str(REPRO_DIR / "out0.mp4"),
            "--report", str(rep0),
        ],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    r0 = read_json(rep0)

    # 2. Corrida invalida (INVALID_CAMERA_YAW) en el mismo work-dir
    g_bad = json.loads(json.dumps(g))
    g_bad["tomas"][0]["camara"] = {"tipo": "plano_medio", "angulo_yaw": "NO_VALIDO"}
    g_bad_p = REPRO_DIR / "g_invalido.json"
    write_json(g_bad_p, g_bad)
    rep1 = REPRO_DIR / "rep1_fail.json"
    p1 = subprocess.run(
        [
            PY_EXE, "-B", str(ROOT / "producir_episodio.py"),
            str(g_bad_p), "--preview", "--assemble-only",
            "--work-dir", str(w),
            "--output", str(REPRO_DIR / "out1.mp4"),
            "--report", str(rep1),
        ],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    r1 = read_json(rep1)

    # 3. Consultar progreso.py --watch tras el fallo de compilacion
    q1 = subprocess.run(
        [PY_EXE, "-B", str(ROOT / "motor_v5/progreso.py"), str(w / ep_id), "--watch"],
        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=6,
    )
    snap_post = read_json(w / ep_id / "progreso_produccion.json")

    # 4. Comprobar ausencia de attempt_id en consola y consulta
    consola_tiene_attempt = "attempt=" in p0.stdout
    consulta_tiene_intento = "Intento:" in q1.stdout

    defecto1_reproducido = (
        p0.returncode == 0
        and p1.returncode != 0
        and r1.get("estado") == "failed"
        and snap_post.get("run_id") == r0.get("run_id")
        and snap_post.get("estado") == "ok"
        and float(snap_post.get("porcentaje_global", 0.0)) == 100.0
        and q1.returncode == 0
    )
    defecto2_reproducido = (not consola_tiene_attempt) and (not consulta_tiene_intento)

    resumen = {
        "version_motor": MOTOR_VERSION,
        "run0_ok_id": r0.get("run_id"),
        "run1_fail_id": r1.get("run_id"),
        "run1_fail_rc": p1.returncode,
        "snap_post_fail_run_id": snap_post.get("run_id"),
        "snap_post_fail_estado": snap_post.get("estado"),
        "snap_post_fail_pct": snap_post.get("porcentaje_global"),
        "watch_post_fail_rc": q1.returncode,
        "consola_tiene_attempt": consola_tiene_attempt,
        "consulta_tiene_intento": consulta_tiene_intento,
        "defecto1_reproducido": defecto1_reproducido,
        "defecto2_reproducido": defecto2_reproducido,
        "todos_reproducidos": defecto1_reproducido and defecto2_reproducido,
    }
    write_json(REPRO_DIR / "resumen_reproduccion_v507.json", resumen)
    print(json.dumps(resumen, indent=2, ensure_ascii=False))
    return 0 if resumen["todos_reproducidos"] else 1


if __name__ == "__main__":
    raise SystemExit(main())

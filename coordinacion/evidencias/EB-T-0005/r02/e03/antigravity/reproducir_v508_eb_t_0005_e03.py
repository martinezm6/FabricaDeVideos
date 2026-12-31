#!/usr/bin/env python3
"""
Reproduccion controlada de EB-A-0011 sobre V5.0.8 (antes de editar):
Demuestra que `camara.altura_offset="NO_VALIDO"` y `fps="NO_VALIDO"` lanzan ValueError
sin actualizar progreso_produccion.json ni crear reporte de fallo, conservando el falso 100 %
y rc=0 de --watch de la corrida exitosa anterior.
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
REPRO_DIR = EVID_DIR / "reproduccion_v508"
E01_ANT = ROOT / "coordinacion/evidencias/EB-T-0005/r02/e01/antigravity"
E02_ANT = ROOT / "coordinacion/evidencias/EB-T-0005/r02/e02/antigravity"
GUION_BASE = E01_ANT / "guion_eb_t_0005.json"
CACHE_SRC = E02_ANT / "verificacion_v508/caso1_limpia/work/EP_PRUEBA_EB_T_0005"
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

    # 1. Exito previo al 100 %
    g_ok_p = REPRO_DIR / "g_ok.json"
    write_json(g_ok_p, g)
    rep_ok_p = REPRO_DIR / "rep_ok.json"
    p_ok = subprocess.run(
        [
            PY_EXE, "-B", str(ROOT / "producir_episodio.py"),
            str(g_ok_p), "--preview", "--assemble-only",
            "--work-dir", str(w),
            "--output", str(REPRO_DIR / "out_ok.mp4"),
            "--report", str(rep_ok_p),
        ],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    run_ok = read_json(rep_ok_p)["run_id"]

    casos = {}
    for nombre, mutador in (
        ("altura_offset_invalido", lambda d: d["tomas"][0].__setitem__("camara", {"tipo": "plano_medio", "altura_offset": "NO_VALIDO"})),
        ("fps_invalido", lambda d: d.__setitem__("fps", "NO_VALIDO")),
    ):
        g_bad = json.loads(json.dumps(g))
        mutador(g_bad)
        gp = REPRO_DIR / f"g_{nombre}.json"
        write_json(gp, g_bad)
        rp = REPRO_DIR / f"rep_{nombre}.json"
        p = subprocess.run(
            [
                PY_EXE, "-B", str(ROOT / "producir_episodio.py"),
                str(gp), "--preview", "--assemble-only",
                "--work-dir", str(w),
                "--output", str(REPRO_DIR / f"out_{nombre}.mp4"),
                "--report", str(rp),
            ],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        q = subprocess.run(
            [PY_EXE, "-B", str(ROOT / "motor_v5/progreso.py"), str(w / ep_id), "--watch"],
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=6,
        )
        snap = read_json(w / ep_id / "progreso_produccion.json")
        reproducido = (
            p.returncode == 1
            and not rp.exists()
            and snap.get("run_id") == run_ok
            and snap.get("estado") == "ok"
            and float(snap.get("porcentaje_global", 0.0)) == 100.0
            and q.returncode == 0
        )
        casos[nombre] = {
            "cli_rc": p.returncode,
            "reporte_creado": rp.exists(),
            "snap_run_id": snap.get("run_id"),
            "snap_estado": snap.get("estado"),
            "snap_pct": snap.get("porcentaje_global"),
            "watch_rc": q.returncode,
            "reproducido": reproducido,
        }

    resumen = {
        "version_motor": MOTOR_VERSION,
        "run_ok_previo": run_ok,
        "ok_previo_rc": p_ok.returncode,
        "casos": casos,
        "todos_reproducidos": all(c["reproducido"] for c in casos.values()),
    }
    write_json(REPRO_DIR / "resumen_reproduccion_v508.json", resumen)
    print(json.dumps(resumen, indent=2, ensure_ascii=False))
    return 0 if resumen["todos_reproducidos"] else 1


if __name__ == "__main__":
    raise SystemExit(main())

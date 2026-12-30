"""
Reproduccion controlada sobre la base V5.0.2 para EB-T-0004 (Ensamblado y reportes obsoletos).

Prueba exclusivamente en salidas aisladas bajo coordinacion/evidencias/EB-T-0004/r01/e01/antigravity/reproduccion_v502/:
  1. C1_repro_assemble_only_obsoleto:
     - Genera un episodio de 2 tomas limpias (A01, A02 en vestuario base).
     - Conserva los clips previos en disco, cambia A02 a 'pijama' en copia y ejecuta `--assemble-only`.
     - Comprueba que V5.0.2 acepta erroneamente el clip obsoleto y publica exito (RC=0, ok=true).
  2. C2_repro_fallo_sin_reporte_hereda_exito:
     - Conserva el reporte previo exitoso (`render_A02_preview.json` y `reporte_c2.json`).
     - Simula un fallo controlado de Blender (script .bat propio que termina con codigo 1 sin escribir reporte nuevo).
     - Comprueba que V5.0.2 hereda `ok=true` y `error=null` del reporte previo sin identificar el intento actual.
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
REPRO_DIR = EVID_DIR / "reproduccion_v502"
PY_EXE = sys.executable
CLI_PY = ROOT / "producir_episodio.py"


def make_ep(a02_outfit: str = "base") -> dict:
    return {
        "episodio_id": "EP_EB0004_TEST",
        "titulo": "Prueba Aislada EB-T-0004",
        "tipo_continuidad": "AUTOCONCLUSIVO",
        "semilla": 4001,
        "tomas": [
            {
                "id": "A01",
                "duracion_segundos": 1.0,
                "escenario": "ESTUDIO_NEUTRO",
                "estilo": "REALIDAD",
                "hora": "tarde",
                "clima": "despejado",
                "camara": "plano_medio",
                "personajes": [{"id": "ElKevin", "pos": "centro", "mirada": "camara"}],
                "vestuario": {"ElKevin": "base"},
                "acciones": [{"personaje": "ElKevin", "accion": "girar_ojos", "inicio_s": 0.0, "fin_s": 1.0}],
                "transicion_entrada": "corte_directo",
                "transicion_salida": "corte_directo",
            },
            {
                "id": "A02",
                "duracion_segundos": 1.0,
                "escenario": "ESTUDIO_NEUTRO",
                "estilo": "REALIDAD",
                "hora": "tarde",
                "clima": "despejado",
                "camara": "plano_medio",
                "personajes": [{"id": "ElBrian", "pos": "centro", "mirada": "camara"}],
                "vestuario": {"ElBrian": a02_outfit},
                "acciones": [{"personaje": "ElBrian", "accion": "celebrar", "inicio_s": 0.0, "fin_s": 1.0}],
                "transicion_entrada": "corte_directo",
                "transicion_salida": "corte_directo",
            },
        ],
    }


def run_cli(script_p: Path, args: list[str], log_file: Path) -> subprocess.CompletedProcess:
    cmd = [PY_EXE, str(CLI_PY), str(script_p), *args]
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=str(ROOT))
    log_file.parent.mkdir(parents=True, exist_ok=True)
    log_file.write_text(f"CMD: {' '.join(cmd)}\nRC: {p.returncode}\n--- STDOUT ---\n{p.stdout}\n--- STDERR ---\n{p.stderr}", encoding="utf-8")
    return p


def main() -> int:
    if REPRO_DIR.exists():
        shutil.rmtree(REPRO_DIR)
    REPRO_DIR.mkdir(parents=True, exist_ok=True)

    work = REPRO_DIR / "work"
    script_v1 = REPRO_DIR / "ep_v1_base.json"
    script_v2 = REPRO_DIR / "ep_v2_pijama.json"
    write_json(script_v1, make_ep("base"))
    write_json(script_v2, make_ep("pijama"))

    # 1. Render base exitoso (v1)
    print("[1/3] Render base limpio v1 (A01 + A02 base)...", flush=True)
    rep_base_p = REPRO_DIR / "reporte_base_v1.json"
    mp4_base_p = REPRO_DIR / "out_v1_base.mp4"
    p1 = run_cli(script_v1, ["--preview", "--no-cache", "--work-dir", str(work), "--output", str(mp4_base_p), "--report", str(rep_base_p)], REPRO_DIR / "log_base_v1.txt")
    assert p1.returncode == 0, f"Fallo render base v1: {p1.stderr}"

    # 2. Repro C1: cambiar A02 a 'pijama' conservando clip previo y probar --assemble-only
    print("[2/3] Reproduciendo C1 (--assemble-only con clip A02 obsoleto)...", flush=True)
    rep_c1_p = REPRO_DIR / "reporte_c1_assemble_obsoleto.json"
    mp4_c1_p = REPRO_DIR / "out_c1_assemble_obsoleto.mp4"
    p_c1 = run_cli(script_v2, ["--preview", "--assemble-only", "--work-dir", str(work), "--output", str(mp4_c1_p), "--report", str(rep_c1_p)], REPRO_DIR / "log_c1_assemble_obsoleto.txt")
    rep_c1 = read_json(rep_c1_p) if rep_c1_p.exists() else None
    c1_bug_reproducido = (p_c1.returncode == 0) and bool(rep_c1 and rep_c1.get("ok") is True) and mp4_c1_p.exists()
    print(f"[REPRO C1] rc={p_c1.returncode} rep_ok={rep_c1.get('ok') if rep_c1 else None} bug_reproducido={c1_bug_reproducido}", flush=True)

    # 3. Repro C2: conservar reporte previo exitoso y simular fallo controlado de Blender sin reporte nuevo
    print("[3/3] Reproduciendo C2 (fallo controlado sin reporte nuevo con reporte previo exitoso)...", flush=True)
    fake_bl = REPRO_DIR / "fake_blender_crash.bat"
    fake_bl.write_text("@echo off\r\necho SIMULATED_BLENDER_CRASH_WITHOUT_REPORT 1>&2\r\nexit /b 1\r\n", encoding="utf-8")

    # Clonar work para C2 preservando render_A02_preview.json y reporte exitoso previo
    work_c2 = REPRO_DIR / "work_c2"
    shutil.copytree(work, work_c2)
    rep_c2_p = REPRO_DIR / "reporte_c2_compartido.json"
    shutil.copy2(rep_base_p, rep_c2_p)  # Reporte previo exitoso conservado en el mismo destino
    prev_shot_rep = read_json(work_c2 / "EP_EB0004_TEST" / "logs" / "render_A02_preview.json")

    p_c2 = run_cli(
        script_v2,
        ["--preview", "--resume", "--blender", str(fake_bl), "--work-dir", str(work_c2), "--report", str(rep_c2_p)],
        REPRO_DIR / "log_c2_fallo_sin_reporte.txt",
    )
    rep_c2_after = read_json(rep_c2_p) if rep_c2_p.exists() else None
    a02_in_rep = next((t for t in (rep_c2_after or {}).get("tomas", []) if t.get("toma_id") == "A02"), {})
    # Bug demostrado: aunque CLI retorno 1, el reporte escrito heredo ok=True de render_A02_preview.json previo (errores=[], rep.ok=True!)
    c2_bug_reproducido = bool(
        rep_c2_after
        and (rep_c2_after.get("ok") is True or a02_in_rep.get("ok") is True)
        and ("run_id" not in rep_c2_after)
    )
    print(
        f"[REPRO C2] rc={p_c2.returncode} rep_ok={rep_c2_after.get('ok') if rep_c2_after else None} "
        f"a02_ok_heredado={a02_in_rep.get('ok')} errores={rep_c2_after.get('errores') if rep_c2_after else None} "
        f"version_en_reporte={rep_c2_after.get('version_motor') if rep_c2_after else None} bug_reproducido={c2_bug_reproducido}",
        flush=True,
    )

    resumen = {
        "version_motor_real": MOTOR_VERSION,
        "c1_repro_assemble_only_obsoleto": {
            "bug_reproducido": c1_bug_reproducido,
            "cli_returncode": p_c1.returncode,
            "reporte_ok": rep_c1.get("ok") if rep_c1 else None,
            "mp4_ensamblado_con_clip_obsoleto": mp4_c1_p.exists(),
            "errores": rep_c1.get("errores") if rep_c1 else None,
        },
        "c2_repro_fallo_sin_reporte": {
            "bug_reproducido": c2_bug_reproducido,
            "cli_returncode": p_c2.returncode,
            "reporte_previo_shot_ok": prev_shot_rep.get("ok"),
            "reporte_post_fallo_ok": rep_c2_after.get("ok") if rep_c2_after else None,
            "a02_ok_en_reporte_post_fallo": a02_in_rep.get("ok"),
            "a02_error_en_reporte_post_fallo": a02_in_rep.get("error"),
            "errores_reporte_post_fallo": rep_c2_after.get("errores") if rep_c2_after else None,
            "tiene_run_id": ("run_id" in (rep_c2_after or {})),
            "version_motor_en_reporte": rep_c2_after.get("version_motor") if rep_c2_after else None,
        },
    }
    write_json(REPRO_DIR / "resumen_reproduccion_v502.json", resumen)
    print("[OK] Reproduccion V5.0.2 para EB-T-0004 completada.", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())

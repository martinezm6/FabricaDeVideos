"""
Reproduccion controlada sobre V5.0.4 del hallazgo de EB-A-0006 (EB-T-0004 C1):
  - Genera o parte de un episodio v1 (A01=ElKevin, A02=ElBrian) en carpeta aislada.
  - Sustituye tomas/A02_preview.mp4 con tomas/A01_preview.mp4 y elimina `meta.mp4_sha256`
    (caso `nosha`) o lo deja vacio `""` (caso `empty_sha`).
  - Comprueba que V5.0.4 acepta erroneamente el clip sustituido, publica ok=True y ensambla
    un MP4 con ElKevin duplicado en los dos segmentos (frames 0..29 == frames 30..59).

Opera exclusivamente en coordinacion/evidencias/EB-T-0004/r01/e02/antigravity/reproduccion_v504/.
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

from PIL import Image
from motor_v5 import __version__ as MOTOR_VERSION
from motor_v5 import entorno as env
from motor_v5.director_automatico import producir_episodio

EVID_DIR = Path(__file__).resolve().parent
REPRO_DIR = EVID_DIR / "reproduccion_v504"


def make_ep_v1() -> dict:
    return {
        "episodio_id": "EP_EB0004_E02_TEST",
        "titulo": "Reproduccion EB-A-0006 V5.0.4",
        "tipo_continuidad": "AUTOCONCLUSIVO",
        "semilla": 4201,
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
                "vestuario": {"ElBrian": "base"},
                "acciones": [{"personaje": "ElBrian", "accion": "celebrar", "inicio_s": 0.0, "fin_s": 1.0}],
                "transicion_entrada": "corte_directo",
                "transicion_salida": "corte_directo",
            },
        ],
    }


def segment_mid_mad(mp4: Path, tmp_dir: Path, ffmpeg_exe: str) -> float:
    if tmp_dir.exists():
        shutil.rmtree(tmp_dir)
    tmp_dir.mkdir(parents=True, exist_ok=True)
    subprocess.run([ffmpeg_exe, "-y", "-v", "error", "-i", str(mp4), "-vsync", "0", str(tmp_dir / "f_%04d.png")], check=True)
    with Image.open(tmp_dir / "f_0015.png") as i1, Image.open(tmp_dir / "f_0045.png") as i2:
        b1 = i1.convert("RGB").tobytes()
        b2 = i2.convert("RGB").tobytes()
    return round(sum(abs(x - y) for x, y in zip(b1, b2)) / max(1, len(b1)), 4)


def main() -> int:
    REPRO_DIR.mkdir(parents=True, exist_ok=True)
    ff_bin = str(env.detect_ffmpeg())

    sc_v1 = REPRO_DIR / "ep_v1.json"
    env.write_json(sc_v1, make_ep_v1())

    # 1. Render base limpio en V5.0.4 (A01=ElKevin, A02=ElBrian)
    work_base = REPRO_DIR / "work_base"
    if not (work_base / "EP_EB0004_E02_TEST" / "tomas" / "A02_preview.mp4").exists():
        if work_base.exists():
            shutil.rmtree(work_base)
        res_base = producir_episodio(
            sc_v1, mode="preview", resume=False, work_base_dir=work_base,
            output_path=REPRO_DIR / "out_base.mp4", report_out=REPRO_DIR / "rep_base.json",
        )
        assert res_base["ok"], f"Render base fallo: {res_base}"
    base_mid_mad = segment_mid_mad(REPRO_DIR / "out_base.mp4", REPRO_DIR / "tmp_mad_base", ff_bin)

    results = {}
    for case in ("nosha", "empty_sha"):
        w = REPRO_DIR / f"work_{case}"
        if w.exists():
            shutil.rmtree(w)
        shutil.copytree(work_base, w)
        ep_d = w / "EP_EB0004_E02_TEST"
        shutil.copyfile(ep_d / "tomas" / "A01_preview.mp4", ep_d / "tomas" / "A02_preview.mp4")
        cidx_p = ep_d / "cache" / "cache_index.json"
        cidx = json.loads(cidx_p.read_text(encoding="utf-8"))
        if case == "nosha":
            cidx["shots"]["A02:preview"]["meta"].pop("mp4_sha256", None)
        else:
            cidx["shots"]["A02:preview"]["meta"]["mp4_sha256"] = ""
        cidx_p.write_text(json.dumps(cidx, indent=2), encoding="utf-8")

        out_p = REPRO_DIR / f"out_{case}.mp4"
        if out_p.exists():
            out_p.unlink()
        rep_p = REPRO_DIR / f"rep_{case}.json"
        ans = producir_episodio(
            sc_v1, mode="preview", assemble_only=True, work_base_dir=w,
            output_path=out_p, report_out=rep_p,
        )
        rep = env.read_json(rep_p)
        tomas = {t["toma_id"]: t for t in rep.get("tomas", [])}
        same_clip_sha = bool(tomas.get("A01", {}).get("clip_sha256")) and (
            tomas["A01"].get("clip_sha256") == tomas.get("A02", {}).get("clip_sha256")
        )
        mad_seg = segment_mid_mad(out_p, REPRO_DIR / f"tmp_mad_{case}", ff_bin) if out_p.exists() else 999.0
        dup_kevin = same_clip_sha and (mad_seg < 1.0)
        results[case] = {
            "bug_reproducido": bool(ans.get("ok") is True and out_p.exists() and dup_kevin),
            "ok": ans.get("ok"),
            "out_mp4_creado": out_p.exists(),
            "a01_y_a02_mismo_clip_sha256": same_clip_sha,
            "mad_frame15_vs_frame45": mad_seg,
            "mad_base_kevin_vs_brian": base_mid_mad,
            "kevin_duplicado_en_ambos_segmentos": dup_kevin,
        }

    resumen = {
        "version_motor": MOTOR_VERSION,
        "reproduccion_eb_a_0006": results,
    }
    env.write_json(REPRO_DIR / "resumen_reproduccion_v504.json", resumen)
    all_repro = all(v["bug_reproducido"] for v in results.values())
    print(f"[REPRO V5.0.4 EB-A-0006] nosha={results['nosha']['bug_reproducido']} (mad={results['nosha']['mad_frame15_vs_frame45']}) empty_sha={results['empty_sha']['bug_reproducido']} (mad={results['empty_sha']['mad_frame15_vs_frame45']}) base_mad={base_mid_mad}", flush=True)
    return 0 if all_repro else 1


if __name__ == "__main__":
    sys.exit(main())

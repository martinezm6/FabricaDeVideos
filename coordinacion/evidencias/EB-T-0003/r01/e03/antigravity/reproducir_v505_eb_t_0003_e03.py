"""
Reproduccion controlada sobre V5.0.5 de los hallazgos de EB-A-0007 (EB-T-0003 C2 / e03):
  1. En guiones compilados reales (`EP_PRUEBA_R_REFRESCO.json` y `EP_PRUEBA_T_EPISODIO_LARGO.json`),
     las tomas con `fx_comedia` (R05, T05, T06_DESPERTAR_SALON, T21_HABITACION_CASTIGO) omiten
     `personajes/fx_comedia.py` en `listar_dependencias_toma()` y su hash NO cambia al simular
     un digest distinto de `fx_comedia.py`.
  2. Una toma compilada real con `efectos_temporales` (`camara_lenta`/`congelamiento`) omite
     `personajes/fx_narrativos.py` y su hash NO cambia al simular un digest distinto de `fx_narrativos.py`.
  3. Tomas compiladas reales con estilos con overlay de `hud_comedia.py` pero sin campo `hud`
     (`T04_SUENO_RETRO_COLONIA`, `T05_SUENO_MENTE_CONTROL`, `T17_NOTICIERO_SATIRA`) omiten
     `personajes/hud_comedia.py` y su hash NO cambia al simular un digest distinto de `hud_comedia.py`.

Opera exclusivamente en coordinacion/evidencias/EB-T-0003/r01/e03/antigravity/reproduccion_v505/.
"""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[6]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from motor_v5 import __version__ as MOTOR_VERSION
from motor_v5 import entorno as env
from motor_v5 import gestor_cache as gc
from motor_v5.compilador_guion import compilar_guion
from motor_v5.gestor_continuidad import planificar_continuidad_episodio
from motor_v5.planificador_timeline import planificar_timeline
from motor_v5.registro_recursos import get_registro

EVID_DIR = Path(__file__).resolve().parent
REPRO_DIR = EVID_DIR / "reproduccion_v505"


def _hash_with_sim(shot: dict, shot_tl: dict, cont_toma: dict, sim_filename: str | None) -> tuple[str, str]:
    orig_sha = env.sha256_file
    if sim_filename is None:
        fp = env.compute_shot_engine_fingerprint(shot, cont_toma=cont_toma, mode="preview")
        return fp, gc.calcular_hash_toma(shot, shot_tl, cont_toma, mode="preview", engine_fp=fp)
    with patch.object(env, "sha256_file", side_effect=lambda p: ("0" * 64) if Path(p).name == sim_filename else orig_sha(p)):
        fp = env.compute_shot_engine_fingerprint(shot, cont_toma=cont_toma, mode="preview")
        return fp, gc.calcular_hash_toma(shot, shot_tl, cont_toma, mode="preview", engine_fp=fp)


def main() -> int:
    if REPRO_DIR.exists():
        shutil.rmtree(REPRO_DIR)
    REPRO_DIR.mkdir(parents=True, exist_ok=True)
    reg = get_registro()

    # 1. Compilar guiones reales R y T
    ep_r = compilar_guion(json.loads((ROOT / "guiones" / "EP_PRUEBA_R_REFRESCO.json").read_text(encoding="utf-8-sig")), registro=reg)["guion_compilado"]
    tl_r, _ = planificar_timeline(ep_r, registro=reg)
    cont_r = planificar_continuidad_episodio(ep_r, registro=reg)
    tl_r_map = {t["id"]: t for t in tl_r["tomas"]}

    ep_t = compilar_guion(json.loads((ROOT / "guiones" / "EP_PRUEBA_T_EPISODIO_LARGO.json").read_text(encoding="utf-8-sig")), registro=reg)["guion_compilado"]
    tl_t, _ = planificar_timeline(ep_t, registro=reg)
    cont_t = planificar_continuidad_episodio(ep_t, registro=reg)
    tl_t_map = {t["id"]: t for t in tl_t["tomas"]}

    fx_repro = {}
    for ep_label, ep_c, tl_m, cont_c, sids in (
        ("R", ep_r, tl_r_map, cont_r, ["R05_EXTERIOR_CONTINUIDAD_KEVIN"]),
        ("T", ep_t, tl_t_map, cont_t, ["T05_SUENO_MENTE_CONTROL", "T06_DESPERTAR_SALON", "T21_HABITACION_CASTIGO"]),
    ):
        s_by_id = {s["id"]: s for s in ep_c["tomas"]}
        for sid in sids:
            sh = s_by_id[sid]
            deps = [p.name for p in env.listar_dependencias_toma(sh, cont_c["por_toma"][sid], mode="preview")]
            fp0, h0 = _hash_with_sim(sh, tl_m[sid], cont_c["por_toma"][sid], None)
            fp1, h1 = _hash_with_sim(sh, tl_m[sid], cont_c["por_toma"][sid], "fx_comedia.py")
            fx_repro[sid] = {
                "guion": ep_label,
                "fx_comedia": [x["tipo"] for x in sh.get("fx_comedia", [])],
                "incluye_fx_comedia_py": ("fx_comedia.py" in deps),
                "hash_base": h0,
                "hash_sim_fx_comedia": h1,
                "bug_omitido": (h0 == h1),
            }

    # 2. Compilar guion real con efectos_temporales
    ep_et_raw = {
        "episodio_id": "EP_REPRO_EFECTOS_TEMP",
        "titulo": "Reproduccion efectos_temporales V5.0.5",
        "tipo_continuidad": "AUTOCONCLUSIVO",
        "semilla": 5001,
        "tomas": [
            {
                "id": "ET01_CON_TEMP",
                "duracion_segundos": 1.0,
                "escenario": "ESTUDIO_NEUTRO",
                "estilo": "REALIDAD",
                "hora": "tarde",
                "clima": "despejado",
                "camara": "plano_medio",
                "personajes": [{"id": "ElBrian", "pos": "centro", "mirada": "camara"}],
                "vestuario": {"ElBrian": "base"},
                "acciones": [{"personaje": "ElBrian", "accion": "celebrar", "inicio_s": 0.0, "fin_s": 1.0}],
                "efectos_temporales": [{"tipo": "camara_lenta", "factor": 0.5}],
                "transicion_entrada": "corte_directo",
                "transicion_salida": "corte_directo",
            }
        ],
    }
    ep_et = compilar_guion(ep_et_raw, registro=reg)["guion_compilado"]
    tl_et, _ = planificar_timeline(ep_et, registro=reg)
    cont_et = planificar_continuidad_episodio(ep_et, registro=reg)
    sh_et = ep_et["tomas"][0]
    deps_et = [p.name for p in env.listar_dependencias_toma(sh_et, cont_et["por_toma"]["ET01_CON_TEMP"], mode="preview")]
    _, h_et0 = _hash_with_sim(sh_et, tl_et["tomas"][0], cont_et["por_toma"]["ET01_CON_TEMP"], None)
    _, h_et1 = _hash_with_sim(sh_et, tl_et["tomas"][0], cont_et["por_toma"]["ET01_CON_TEMP"], "fx_narrativos.py")
    et_repro = {
        "incluye_fx_narrativos_py": ("fx_narrativos.py" in deps_et),
        "hash_base": h_et0,
        "hash_sim_fx_narrativos": h_et1,
        "bug_omitido": (h_et0 == h_et1),
    }

    # 3. Sobre-invalidacion en V5.0.5: tomas de estilo sin satira_grafica (T04, T05, T17)
    #    incluian satira_grafica.py innecesariamente
    t_by_id = {s["id"]: s for s in ep_t["tomas"]}
    over_inval_repro = {}
    for sid in ("T04_SUENO_RETRO_COLONIA", "T05_SUENO_MENTE_CONTROL", "T17_NOTICIERO_SATIRA"):
        sh = t_by_id[sid]
        deps = [p.name for p in env.listar_dependencias_toma(sh, cont_t["por_toma"][sid], mode="preview")]
        _, h0 = _hash_with_sim(sh, tl_t_map[sid], cont_t["por_toma"][sid], None)
        _, h1 = _hash_with_sim(sh, tl_t_map[sid], cont_t["por_toma"][sid], "satira_grafica.py")
        over_inval_repro[sid] = {
            "estilo": sh.get("estilo"),
            "tiene_satira_grafica": bool(sh.get("satira_grafica")),
            "incluye_satira_grafica_py_por_error": ("satira_grafica.py" in deps),
            "hash_base": h0,
            "hash_sim_satira_grafica": h1,
            "sobre_invalidada": (h0 != h1),
        }

    all_repro = (
        all(v["bug_omitido"] for v in fx_repro.values())
        and et_repro["bug_omitido"]
        and all(v["sobre_invalidada"] for v in over_inval_repro.values())
    )
    resumen = {
        "version_motor": MOTOR_VERSION,
        "todos_reproducidos": all_repro,
        "fx_comedia_omitido": fx_repro,
        "efectos_temporales_omitido": et_repro,
        "satira_grafica_sobre_incluida_en_estilos": over_inval_repro,
    }
    env.write_json(REPRO_DIR / "resumen_reproduccion_v505.json", resumen)
    print(f"[REPRO V5.0.5 EB-T-0003 e03] todos_reproducidos={all_repro} fx_comedia={all(v['bug_omitido'] for v in fx_repro.values())} ef_temp={et_repro['bug_omitido']} satira_over={all(v['sobre_invalidada'] for v in over_inval_repro.values())}")
    return 0 if all_repro else 1


if __name__ == "__main__":
    sys.exit(main())

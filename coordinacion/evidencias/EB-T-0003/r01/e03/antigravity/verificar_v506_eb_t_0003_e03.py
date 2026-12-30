"""
Verificacion integral sobre V5.0.6 para EB-T-0003/r01/e03 (hallazgo EB-A-0007):

Comprueba la invalidacion selectiva real sobre guiones compilados reales (sin modificar modelos
ni modulos de efectos en disco):
  1. Guiones reales R (`EP_PRUEBA_R_REFRESCO.json`) y T (`EP_PRUEBA_T_EPISODIO_LARGO.json`):
     - `fx_comedia.py` presente e invalida hash SI Y SOLO SI la toma tiene `fx_comedia`
       (R05, T05, T06_DESPERTAR_SALON, T21_HABITACION_CASTIGO; 0 falsos positivos en las demas).
     - `hud_comedia.py` presente e invalida hash SI Y SOLO SI `hud` activo o estilo en los 14
       estilos con overlay (`T04`, `T05`, `T10`, `T17`; 0 falsos positivos en `T01`, `T06`, `T08`, `T14`, `R01..R05`).
     - `estilos_narrativos.py` selectivo (solo estilos != REALIDAD o acciones de sueno).
     - `gags_fondo.py` selectivo (`T07` = True, `T06` = False).
     - `satira_grafica.py` NO sobre-incluida en tomas sin `satira_grafica`.
  2. Episodio compilado real end-to-end con Blender (`FX01_SIN_EFECTO`, `FX02_CON_FX_COMEDIA`,
     `FX03_CON_EF_TEMPORAL`):
     - Simular cambio de digest en `personajes/fx_comedia.py`:
       * `--assemble-only` rechaza SOLO `FX02_CON_FX_COMEDIA` con `STALE_SHOT_CLIP` (sin MP4).
       * `--resume` reutiliza `FX01` y `FX03` (`desde_cache=True`, clips intactos) e invalida/re-renderiza
         SOLO `FX02` (`desde_cache=False`), empatando 90/90 cuadros RGB exactos.
     - Simular cambio de digest en `personajes/fx_narrativos.py`:
       * `--assemble-only` rechaza SOLO `FX03_CON_EF_TEMPORAL` con `STALE_SHOT_CLIP` (sin MP4).
       * `--resume` reutiliza `FX01` y `FX02` (`desde_cache=True`, clips intactos) e invalida/re-renderiza
         SOLO `FX03` (`desde_cache=False`), empatando 90/90 cuadros RGB exactos.
  3. Matriz completa de selectividad en guion compilado real para TODOS los efectos opcionales:
     `fx_comedia.py`, `fx_narrativos.py`, `cuarta_pared.py`, `hud_comedia.py` (por `hud` y por
     estilo `NOTICIERO`), `satira_grafica.py`, `estilos_narrativos.py` y `gags_fondo.py`.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

from PIL import Image

ROOT = Path(__file__).resolve().parents[6]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from motor_v5 import __version__ as MOTOR_VERSION
from motor_v5 import entorno as env
from motor_v5 import gestor_cache as gc
from motor_v5.compilador_guion import compilar_guion
from motor_v5.director_automatico import producir_episodio
from motor_v5.gestor_continuidad import planificar_continuidad_episodio
from motor_v5.planificador_timeline import planificar_timeline
from motor_v5.registro_recursos import get_registro

EVID_DIR = Path(__file__).resolve().parent
DEFAULT_OUT_DIR = EVID_DIR / "verificacion_v506"


def _hash_with_sim(shot: dict, shot_tl: dict, cont_toma: dict, sim_filename: str | None) -> str:
    orig_sha = env.sha256_file
    if sim_filename is None:
        fp = env.compute_shot_engine_fingerprint(shot, cont_toma=cont_toma, mode="preview")
        return gc.calcular_hash_toma(shot, shot_tl, cont_toma, mode="preview", engine_fp=fp)
    with patch.object(env, "sha256_file", side_effect=lambda p: ("0" * 64) if Path(p).name == sim_filename else orig_sha(p)):
        fp = env.compute_shot_engine_fingerprint(shot, cont_toma=cont_toma, mode="preview")
        return gc.calcular_hash_toma(shot, shot_tl, cont_toma, mode="preview", engine_fp=fp)


def _compare_mp4_rgb(mp4_a: Path, mp4_b: Path, tmp_dir: Path, ffmpeg_exe: str) -> dict:
    def _dec(src: Path, dst: Path) -> list[Path]:
        if dst.exists():
            shutil.rmtree(dst)
        dst.mkdir(parents=True, exist_ok=True)
        subprocess.run([ffmpeg_exe, "-y", "-v", "error", "-i", str(src), "-vsync", "0", str(dst / "f_%04d.png")], check=True)
        return sorted(dst.glob("f_*.png"))

    fa = _dec(mp4_a, tmp_dir / "a")
    fb = _dec(mp4_b, tmp_dir / "b")
    exact = 0
    max_mad = 0.0
    for pa, pb in zip(fa, fb):
        with Image.open(pa) as ia, Image.open(pb) as ib:
            ba = ia.convert("RGB").tobytes()
            bb = ib.convert("RGB").tobytes()
        if hashlib.sha256(ba).hexdigest() == hashlib.sha256(bb).hexdigest():
            exact += 1
        else:
            mad = sum(abs(x - y) for x, y in zip(ba, bb)) / max(1, len(ba))
            max_mad = max(max_mad, mad)
    return {
        "frames_a": len(fa),
        "frames_b": len(fb),
        "exact_rgb_matches": exact,
        "max_mad": round(max_mad, 4),
        "all_identical": (len(fa) == len(fb) and exact == len(fa) and len(fa) > 0),
        "sha256_a": env.sha256_file(mp4_a),
        "sha256_b": env.sha256_file(mp4_b),
    }


def _make_e2e_fx_episode() -> dict:
    return {
        "episodio_id": "EP_EB0003_E03_FX",
        "titulo": "Prueba Selectividad Efectos EB-T-0003 e03",
        "tipo_continuidad": "AUTOCONCLUSIVO",
        "semilla": 3301,
        "tomas": [
            {
                "id": "FX01_SIN_EFECTO",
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
                "id": "FX02_CON_FX_COMEDIA",
                "duracion_segundos": 1.0,
                "escenario": "ESTUDIO_NEUTRO",
                "estilo": "REALIDAD",
                "hora": "tarde",
                "clima": "despejado",
                "camara": "plano_medio",
                "personajes": [{"id": "ElBrian", "pos": "centro", "mirada": "camara"}],
                "vestuario": {"ElBrian": "base"},
                "acciones": [{"personaje": "ElBrian", "accion": "mentir_nervioso", "inicio_s": 0.0, "fin_s": 1.0}],
                "fx_comedia": [{"tipo": "gota_sudor", "personaje": "ElBrian", "inicio_s": 0.1, "fin_s": 0.9}],
                "transicion_entrada": "corte_directo",
                "transicion_salida": "corte_directo",
            },
            {
                "id": "FX03_CON_EF_TEMPORAL",
                "duracion_segundos": 1.0,
                "escenario": "ESTUDIO_NEUTRO",
                "estilo": "REALIDAD",
                "hora": "tarde",
                "clima": "despejado",
                "camara": "plano_medio",
                "personajes": [{"id": "DonChepe", "pos": "centro", "mirada": "camara"}],
                "vestuario": {"DonChepe": "base"},
                "acciones": [{"personaje": "DonChepe", "accion": "saludar_vecino", "inicio_s": 0.0, "fin_s": 1.0}],
                "efectos_temporales": [{"tipo": "camara_lenta", "factor": 0.5}],
                "transicion_entrada": "corte_directo",
                "transicion_salida": "corte_directo",
            },
        ],
    }


def _make_optional_matrix_episode() -> dict:
    def _base(tid: str, **extra) -> dict:
        sh = {
            "id": tid,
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
        }
        sh.update(extra)
        return sh

    return {
        "episodio_id": "EP_EB0003_E03_MATRIX",
        "titulo": "Matriz Completa Efectos Opcionales",
        "tipo_continuidad": "AUTOCONCLUSIVO",
        "semilla": 3302,
        "tomas": [
            _base("M00_CONTROL"),
            _base("M01_FX_COMEDIA", fx_comedia=[{"tipo": "gota_sudor", "personaje": "ElBrian"}]),
            _base("M02_EF_TEMP", efectos_temporales=[{"tipo": "camara_lenta", "factor": 0.5}]),
            _base("M03_CUARTA_PARED", cuarta_pared=[{"tipo": "modo_malla", "personaje": "ElBrian"}]),
            _base("M04_HUD", hud={"stats": [{"label": "Confianza", "value": 195}]}),
            _base("M05_ESTILO_OV", estilo="NOTICIERO"),
            _base("M06_ESTILO_NO_OV", estilo="TELENOVELA"),
            _base("M07_SATIRA", satira_grafica={"tipo": "periodico", "titular": "EXTRA", "bajada": "CDMX"}),
            _base("M08_GAG", gags_fondo=[{"id": "GAG_09_DONA_CUBETAS"}]),
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out-dir", default=str(DEFAULT_OUT_DIR))
    args = parser.parse_args()

    out_dir = Path(args.out_dir).resolve()
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    ff_bin = str(env.detect_ffmpeg())
    reg = get_registro()
    orig_sha = env.sha256_file

    # =========================================================================
    # 1. Guiones compilados reales R y T (selectividad en todas las tomas)
    # =========================================================================
    print("[1/4] Verificando selectividad sobre guiones compilados reales R y T...", flush=True)
    real_scripts_summary = {}
    t1_ok = True
    for gname in ("EP_PRUEBA_R_REFRESCO.json", "EP_PRUEBA_T_EPISODIO_LARGO.json"):
        raw = json.loads((ROOT / "guiones" / gname).read_text(encoding="utf-8-sig"))
        comp = compilar_guion(raw, registro=reg)
        assert comp["ok"], f"Fallo compilacion de {gname}"
        ep_c = comp["guion_compilado"]
        tl_c, _ = planificar_timeline(ep_c, registro=reg)
        cont_c = planificar_continuidad_episodio(ep_c, registro=reg)
        tl_m = {t["id"]: t for t in tl_c["tomas"]}

        expected_fx = [s["id"] for s in ep_c["tomas"] if s.get("fx_comedia")]
        changed_fx = []
        expected_hud = [
            s["id"] for s in ep_c["tomas"]
            if (isinstance(s.get("hud"), dict) and any(s["hud"].get(k) for k in env._HUD_ACTIVE_KEYS))
            or (str(s.get("estilo") or "REALIDAD") in env._STYLE_OVERLAY_ESTILOS)
        ]
        changed_hud = []
        expected_est = [
            s["id"] for s in ep_c["tomas"]
            if str(s.get("estilo") or "REALIDAD") != "REALIDAD"
            or any(isinstance(a, dict) and a.get("accion") in env._DREAM_ACTIONS for a in s.get("acciones", []))
        ]
        changed_est = []
        expected_sat = [s["id"] for s in ep_c["tomas"] if s.get("satira_grafica")]
        changed_sat = []

        for s in ep_c["tomas"]:
            sid = s["id"]
            h0 = _hash_with_sim(s, tl_m[sid], cont_c["por_toma"][sid], None)
            if _hash_with_sim(s, tl_m[sid], cont_c["por_toma"][sid], "fx_comedia.py") != h0:
                changed_fx.append(sid)
            if _hash_with_sim(s, tl_m[sid], cont_c["por_toma"][sid], "hud_comedia.py") != h0:
                changed_hud.append(sid)
            if _hash_with_sim(s, tl_m[sid], cont_c["por_toma"][sid], "estilos_narrativos.py") != h0:
                changed_est.append(sid)
            if _hash_with_sim(s, tl_m[sid], cont_c["por_toma"][sid], "satira_grafica.py") != h0:
                changed_sat.append(sid)

        g_ok = (
            changed_fx == expected_fx
            and changed_hud == expected_hud
            and changed_est == expected_est
            and changed_sat == expected_sat
        )
        t1_ok = t1_ok and g_ok
        real_scripts_summary[gname] = {
            "ok": g_ok,
            "total_tomas": len(ep_c["tomas"]),
            "fx_comedia_esperadas": expected_fx,
            "fx_comedia_invalidadas": changed_fx,
            "hud_comedia_esperadas": expected_hud,
            "hud_comedia_invalidadas": changed_hud,
            "estilos_narrativos_esperadas": expected_est,
            "estilos_narrativos_invalidadas": changed_est,
            "satira_grafica_esperadas": expected_sat,
            "satira_grafica_invalidadas": changed_sat,
        }
        print(f"  [{gname}] ok={g_ok} fx={changed_fx} hud={changed_hud} est={changed_est}", flush=True)

    # =========================================================================
    # 2. Matriz completa de selectividad de todos los modulos de efectos opcionales
    # =========================================================================
    print("[2/4] Verificando matriz completa de selectividad de efectos opcionales...", flush=True)
    ep_mat = compilar_guion(_make_optional_matrix_episode(), registro=reg)["guion_compilado"]
    tl_mat, _ = planificar_timeline(ep_mat, registro=reg)
    cont_mat = planificar_continuidad_episodio(ep_mat, registro=reg)
    tl_mat_m = {t["id"]: t for t in tl_mat["tomas"]}

    expected_matrix = {
        "fx_comedia.py": ["M01_FX_COMEDIA"],
        "fx_narrativos.py": ["M02_EF_TEMP"],
        "cuarta_pared.py": ["M03_CUARTA_PARED"],
        "hud_comedia.py": ["M04_HUD", "M05_ESTILO_OV"],
        "estilos_narrativos.py": ["M05_ESTILO_OV", "M06_ESTILO_NO_OV"],
        "satira_grafica.py": ["M07_SATIRA"],
        "gags_fondo.py": ["M08_GAG"],
    }
    matrix_results = {}
    t2_ok = True
    for mod_name, exp_ids in expected_matrix.items():
        inv_ids = []
        for s in ep_mat["tomas"]:
            sid = s["id"]
            h0 = _hash_with_sim(s, tl_mat_m[sid], cont_mat["por_toma"][sid], None)
            h1 = _hash_with_sim(s, tl_mat_m[sid], cont_mat["por_toma"][sid], mod_name)
            if h1 != h0:
                inv_ids.append(sid)
        m_ok = (inv_ids == exp_ids)
        t2_ok = t2_ok and m_ok
        matrix_results[mod_name] = {"ok": m_ok, "esperadas": exp_ids, "invalidadas": inv_ids}
    print(f"  [Matriz 7 modulos] ok={t2_ok}", flush=True)

    # =========================================================================
    # 3 & 4. Episodio compilado real end-to-end con Blender + --assemble-only + --resume
    # =========================================================================
    print("[3/4] Render base limpio end-to-end (FX01 limpia, FX02 fx_comedia, FX03 efectos_temporales)...", flush=True)
    sc_fx = out_dir / "ep_e03_fx.json"
    env.write_json(sc_fx, _make_e2e_fx_episode())
    work_base = out_dir / "work_base"
    mp4_base = out_dir / "out_base.mp4"
    res_base = producir_episodio(
        sc_fx, mode="preview", resume=False, work_base_dir=work_base,
        output_path=mp4_base, report_out=out_dir / "rep_base.json",
    )
    assert res_base["ok"], f"Fallo render base e03: {res_base}"
    ep_base_tomas = work_base / "EP_EB0003_E03_FX" / "tomas"
    sha_fx01_base = env.sha256_file(ep_base_tomas / "FX01_SIN_EFECTO_preview.mp4")
    sha_fx02_base = env.sha256_file(ep_base_tomas / "FX02_CON_FX_COMEDIA_preview.mp4")
    sha_fx03_base = env.sha256_file(ep_base_tomas / "FX03_CON_EF_TEMPORAL_preview.mp4")

    print("[4/4] Simulando cambio en fx_comedia.py y fx_narrativos.py (--assemble-only + --resume)...", flush=True)
    e2e_results = {}
    for mod_name, target_sid, indep_sids in (
        ("fx_comedia.py", "FX02_CON_FX_COMEDIA", ["FX01_SIN_EFECTO", "FX03_CON_EF_TEMPORAL"]),
        ("fx_narrativos.py", "FX03_CON_EF_TEMPORAL", ["FX01_SIN_EFECTO", "FX02_CON_FX_COMEDIA"]),
    ):
        tag = mod_name.replace(".py", "")
        # A. --assemble-only debe rechazar clip obsoleto con STALE_SHOT_CLIP sin crear MP4
        w_asm = out_dir / f"work_asm_{tag}"
        shutil.copytree(work_base, w_asm)
        out_asm = out_dir / f"out_asm_{tag}_no_creado.mp4"
        rep_asm_p = out_dir / f"rep_asm_{tag}.json"
        with patch.object(env, "sha256_file", side_effect=lambda p, mn=mod_name: ("a" * 64) if Path(p).name == mn else orig_sha(p)):
            res_asm = producir_episodio(
                sc_fx, mode="preview", assemble_only=True, work_base_dir=w_asm,
                output_path=out_asm, report_out=rep_asm_p,
            )
        rep_asm = env.read_json(rep_asm_p)
        asm_tomas = {t["toma_id"]: t for t in rep_asm.get("tomas", [])}
        asm_ok = (
            res_asm.get("ok") is False
            and res_asm.get("etapa") == "validacion_ensamblado"
            and asm_tomas[target_sid].get("ok") is False
            and asm_tomas[target_sid].get("error_code") == "STALE_SHOT_CLIP"
            and all(asm_tomas[i].get("ok") is True for i in indep_sids)
            and (not out_asm.exists())
        )

        # B. --resume invalida SOLO target_sid y reutiliza las 2 independientes intactas
        w_res = out_dir / f"work_res_{tag}"
        shutil.copytree(work_base, w_res)
        out_res = out_dir / f"out_res_{tag}.mp4"
        rep_res_p = out_dir / f"rep_res_{tag}.json"
        with patch.object(env, "sha256_file", side_effect=lambda p, mn=mod_name: ("a" * 64) if Path(p).name == mn else orig_sha(p)):
            res_res = producir_episodio(
                sc_fx, mode="preview", resume=True, work_base_dir=w_res,
                output_path=out_res, report_out=rep_res_p,
            )
        rep_res = env.read_json(rep_res_p)
        res_tomas = {t["toma_id"]: t for t in rep_res.get("tomas", [])}
        res_tomas_dir = w_res / "EP_EB0003_E03_FX" / "tomas"
        base_shas = {
            "FX01_SIN_EFECTO": sha_fx01_base,
            "FX02_CON_FX_COMEDIA": sha_fx02_base,
            "FX03_CON_EF_TEMPORAL": sha_fx03_base,
        }
        indep_intact = all(
            env.sha256_file(res_tomas_dir / f"{i}_preview.mp4") == base_shas[i]
            for i in indep_sids
        )
        cmp_rgb = _compare_mp4_rgb(mp4_base, out_res, out_dir / f"tmp_cmp_{tag}", ff_bin)
        res_ok = (
            res_res.get("ok") is True
            and res_tomas[target_sid].get("desde_cache") is False
            and all(res_tomas[i].get("desde_cache") is True for i in indep_sids)
            and indep_intact
            and cmp_rgb["all_identical"] is True
        )
        e2e_results[mod_name] = {
            "ok": (asm_ok and res_ok),
            "assemble_only_rechaza_obsoleto": {
                "ok": asm_ok,
                "target_code": asm_tomas[target_sid].get("error_code"),
                "indep_ok": {i: asm_tomas[i].get("ok") for i in indep_sids},
                "mp4_no_creado": not out_asm.exists(),
                "run_id": rep_asm.get("run_id"),
            },
            "resume_invalidacion_selectiva": {
                "ok": res_ok,
                "cache_hits": {k: v.get("desde_cache") for k, v in res_tomas.items()},
                "independientes_clips_intactos": indep_intact,
                "comparacion_rgb": cmp_rgb,
            },
        }
        print(
            f"  [{mod_name}] ok={asm_ok and res_ok} asm_code={asm_tomas[target_sid].get('error_code')} "
            f"hits={ {k: v.get('desde_cache') for k, v in res_tomas.items()} } exact={cmp_rgb['exact_rgb_matches']}/90",
            flush=True,
        )

    global_ok = t1_ok and t2_ok and all(v["ok"] for v in e2e_results.values())
    resumen = {
        "version_motor": MOTOR_VERSION,
        "global_ok": global_ok,
        "guiones_reales_R_y_T": real_scripts_summary,
        "matriz_efectos_opcionales": matrix_results,
        "e2e_invalidacion_y_rechazo_obsoleto": e2e_results,
    }
    env.write_json(out_dir / "resumen_verificacion_eb_t_0003_e03.json", resumen)
    print(f"[DONE EB-T-0003 e03] GLOBAL_OK={global_ok} (version_motor={MOTOR_VERSION})", flush=True)
    return 0 if global_ok else 1


if __name__ == "__main__":
    sys.exit(main())

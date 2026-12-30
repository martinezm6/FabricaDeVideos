"""
Verificacion integral sobre V5.0.5 para EB-T-0004/r01/e02 (hallazgo EB-A-0006):

Exige huella `meta.mp4_sha256` registrada, valida (64 hex) y coincidente tanto al reusar cache
como al ensamblar (`--assemble-only`). Ensaya en salidas aisladas:
  1. Ausencia (`nosha`): sin `meta.mp4_sha256` + clip sustituido A01->A02 -> rechazado
     (`MISSING_CLIP_CHECKSUM`, `mp4_sha256_ausente`), sin crear MP4.
  2. Valor vacio (`empty_sha`: "" y `whitespace_sha`: "   ") -> rechazado
     (`MISSING_CLIP_CHECKSUM`, `mp4_sha256_ausente`), sin crear MP4.
  3. Valor malformado (`malformed_sha`: "abc123", "z"*64, 12345) -> rechazado
     (`INVALID_CLIP_CHECKSUM`, `mp4_sha256_invalido`), sin crear MP4.
  4. Discrepancia (`swap_mismatch`): clip sustituido A01->A02 con huella valida previa de A02 ->
     rechazado (`CLIP_CHECKSUM_MISMATCH`, `mp4_sha256_modificado`), sin crear MP4.
  5. Reanudacion segura (`nosha_resume`): con A02 sin huella y sustituida, `--resume` reutiliza
     A01 (`desde_cache=True`), rechaza y re-renderiza A02 (`desde_cache=False`), regenera huella
     valida y empata 60/60 RGB contra referencia limpia (Kevin + Brian).
  6. Control vigente (`valid`): clips originales con huella valida coincidente -> ensamblado
     exitoso (`ok=True`, `60/60` RGB exactos contra referencia limpia, Kevin en 0.5 s y Brian en 1.5 s).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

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

EVID_DIR = Path(__file__).resolve().parent
DEFAULT_OUT_DIR = EVID_DIR / "verificacion_v505"


def make_ep_v1() -> dict:
    return {
        "episodio_id": "EP_EB0004_E02_TEST",
        "titulo": "Verificacion EB-T-0004 e02 V5.0.5",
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


def compare_mp4_rgb(mp4_a: Path, mp4_b: Path, tmp_dir: Path, ffmpeg_exe: str) -> dict:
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
    # Comprobar tambien que frame 15 (0.5 s = Kevin) y frame 45 (1.5 s = Brian) en mp4_a son distintos
    with Image.open(fa[14]) as i15, Image.open(fa[44]) as i45:
        b15 = i15.convert("RGB").tobytes()
        b45 = i45.convert("RGB").tobytes()
    seg_mad = round(sum(abs(x - y) for x, y in zip(b15, b45)) / max(1, len(b15)), 4)
    return {
        "frames_a": len(fa),
        "frames_b": len(fb),
        "exact_rgb_matches": exact,
        "max_mad": round(max_mad, 4),
        "all_identical": (len(fa) == len(fb) and exact == len(fa) and len(fa) > 0),
        "mad_f15_vs_f45_kevin_vs_brian": seg_mad,
        "sha256_a": env.sha256_file(mp4_a),
        "sha256_b": env.sha256_file(mp4_b),
    }


def shot_hash_for(ep_dict: dict, sid: str, mode: str = "preview") -> str:
    comp = compilar_guion(ep_dict)["guion_compilado"]
    tl, _ = planificar_timeline(comp)
    cont = planificar_continuidad_episodio(comp)
    shot = next(s for s in comp["tomas"] if s["id"] == sid)
    shot_tl = next(t for t in tl["tomas"] if t["id"] == sid)
    return gc.calcular_hash_toma(shot, shot_tl, cont["por_toma"][sid], mode=mode)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out-dir", default=str(DEFAULT_OUT_DIR))
    args = parser.parse_args()

    out_dir = Path(args.out_dir).resolve()
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    ff_bin = str(env.detect_ffmpeg())

    ep_dict = make_ep_v1()
    sc_v1 = out_dir / "ep_v1.json"
    env.write_json(sc_v1, ep_dict)
    h_a01 = shot_hash_for(ep_dict, "A01", "preview")
    h_a02 = shot_hash_for(ep_dict, "A02", "preview")

    print("[1/7] Render base limpio v1 (A01=ElKevin, A02=ElBrian)...", flush=True)
    work_base = out_dir / "work_base"
    mp4_base = out_dir / "out_base.mp4"
    rep_base_p = out_dir / "rep_base.json"
    res_base = producir_episodio(
        sc_v1, mode="preview", resume=False, work_base_dir=work_base,
        output_path=mp4_base, report_out=rep_base_p,
    )
    assert res_base["ok"], f"Base render fallo: {res_base}"

    # Casos de rechazo obligatorio en ambos caminos: puede_reutilizar_toma() y --assemble-only
    reject_specs = [
        ("1_nosha_ausente", "pop", None, True, "mp4_sha256_ausente", "MISSING_CLIP_CHECKSUM"),
        ("2a_empty_str", "set", "", True, "mp4_sha256_ausente", "MISSING_CLIP_CHECKSUM"),
        ("2b_whitespace", "set", "   ", True, "mp4_sha256_ausente", "MISSING_CLIP_CHECKSUM"),
        ("3a_malformed_short", "set", "abc123", False, "mp4_sha256_invalido", "INVALID_CLIP_CHECKSUM"),
        ("3b_malformed_nonhex", "set", "z" * 64, False, "mp4_sha256_invalido", "INVALID_CLIP_CHECKSUM"),
        ("3c_malformed_int", "set", 123456, False, "mp4_sha256_invalido", "INVALID_CLIP_CHECKSUM"),
        ("4_swap_mismatch", "keep", None, True, "mp4_sha256_modificado", "CLIP_CHECKSUM_MISMATCH"),
    ]

    case_results = {}
    for idx, (cname, op, val, do_swap, exp_reuse_reason, exp_asm_code) in enumerate(reject_specs, start=2):
        print(f"[{min(idx, 5)}/7] Caso rechazo '{cname}' (esperado: {exp_asm_code})...", flush=True)
        w = out_dir / f"work_{cname}"
        shutil.copytree(work_base, w)
        ep_d = w / "EP_EB0004_E02_TEST"
        if do_swap:
            shutil.copyfile(ep_d / "tomas" / "A01_preview.mp4", ep_d / "tomas" / "A02_preview.mp4")
        cidx_p = ep_d / "cache" / "cache_index.json"
        cidx = json.loads(cidx_p.read_text(encoding="utf-8"))
        if op == "pop":
            cidx["shots"]["A02:preview"]["meta"].pop("mp4_sha256", None)
        elif op == "set":
            cidx["shots"]["A02:preview"]["meta"]["mp4_sha256"] = val
        cidx_p.write_text(json.dumps(cidx, indent=2), encoding="utf-8")

        cache = gc.GestorCache(ep_d, ffmpeg_exe=ff_bin)
        reuse_ok, reuse_reason = cache.puede_reutilizar_toma("A02", h_a02, "preview", expected_frames=30)

        out_p = out_dir / f"out_{cname}_no_creado.mp4"
        rep_p = out_dir / f"rep_{cname}.json"
        ans = producir_episodio(
            sc_v1, mode="preview", assemble_only=True, work_base_dir=w,
            output_path=out_p, report_out=rep_p,
        )
        rep = env.read_json(rep_p)
        t_a01 = next((t for t in rep.get("tomas", []) if t.get("toma_id") == "A01"), {})
        t_a02 = next((t for t in rep.get("tomas", []) if t.get("toma_id") == "A02"), {})
        ok_case = (
            reuse_ok is False
            and reuse_reason == exp_reuse_reason
            and ans.get("ok") is False
            and ans.get("etapa") == "validacion_ensamblado"
            and rep.get("ok") is False
            and rep.get("estado") == "failed"
            and rep.get("version_motor") == MOTOR_VERSION
            and bool(rep.get("run_id"))
            and t_a01.get("ok") is True
            and t_a02.get("ok") is False
            and t_a02.get("error_code") == exp_asm_code
            and (not out_p.exists())
        )
        case_results[cname] = {
            "ok": ok_case,
            "reuse_ok": reuse_ok,
            "reuse_reason": reuse_reason,
            "asm_ok": ans.get("ok"),
            "a02_error_code": t_a02.get("error_code"),
            "mp4_no_creado": not out_p.exists(),
            "run_id": rep.get("run_id"),
        }
        print(f"  [{cname}] ok={ok_case} reuse=({reuse_ok}, {reuse_reason}) asm_code={t_a02.get('error_code')} mp4={out_p.exists()}", flush=True)

    # Caso 5: --resume sobre nosha + swap -> A01 cache HIT, A02 re-renderizada y regenera huella valida
    print("[6/7] Caso 5: --resume con A02 sin huella y sustituida -> rechaza cache A02, re-renderiza y recupera 60/60...", flush=True)
    w_res = out_dir / "work_5_nosha_resume"
    shutil.copytree(work_base, w_res)
    ep_res = w_res / "EP_EB0004_E02_TEST"
    shutil.copyfile(ep_res / "tomas" / "A01_preview.mp4", ep_res / "tomas" / "A02_preview.mp4")
    cidx_r = ep_res / "cache" / "cache_index.json"
    j_r = json.loads(cidx_r.read_text(encoding="utf-8"))
    j_r["shots"]["A02:preview"]["meta"].pop("mp4_sha256", None)
    cidx_r.write_text(json.dumps(j_r, indent=2), encoding="utf-8")

    out_res = out_dir / "out_5_nosha_resume.mp4"
    rep_res_p = out_dir / "rep_5_nosha_resume.json"
    ans_res = producir_episodio(
        sc_v1, mode="preview", resume=True, work_base_dir=w_res,
        output_path=out_res, report_out=rep_res_p,
    )
    rep_res = env.read_json(rep_res_p)
    tr_map = {t["toma_id"]: t for t in rep_res.get("tomas", [])}
    cidx_after = env.read_json(cidx_r)
    new_a02_sha = (cidx_after["shots"]["A02:preview"].get("meta") or {}).get("mp4_sha256")
    cmp_res = compare_mp4_rgb(out_res, mp4_base, out_dir / "tmp_cmp_5", ff_bin)
    case5_ok = (
        ans_res.get("ok") is True
        and tr_map["A01"].get("desde_cache") is True
        and tr_map["A02"].get("desde_cache") is False
        and gc.es_sha256_valido(new_a02_sha)
        and cmp_res["all_identical"] is True
        and cmp_res["mad_f15_vs_f45_kevin_vs_brian"] > 5.0
    )
    print(f"  [5_nosha_resume] ok={case5_ok} A01_hit={tr_map['A01'].get('desde_cache')} A02_hit={tr_map['A02'].get('desde_cache')} exact={cmp_res['exact_rgb_matches']}/60", flush=True)

    # Caso 6: Control vigente (--assemble-only con clips originales y huellas validas coincidentes)
    print("[7/7] Caso 6: Control vigente (--assemble-only con huellas validas coincidentes)...", flush=True)
    w_val = out_dir / "work_6_valid"
    shutil.copytree(work_base, w_val)
    ep_val = w_val / "EP_EB0004_E02_TEST"
    cache_val = gc.GestorCache(ep_val, ffmpeg_exe=ff_bin)
    val_r1 = cache_val.puede_reutilizar_toma("A01", h_a01, "preview", expected_frames=30)
    val_r2 = cache_val.puede_reutilizar_toma("A02", h_a02, "preview", expected_frames=30)
    out_val = out_dir / "out_6_valid.mp4"
    rep_val_p = out_dir / "rep_6_valid.json"
    ans_val = producir_episodio(
        sc_v1, mode="preview", assemble_only=True, work_base_dir=w_val,
        output_path=out_val, report_out=rep_val_p,
    )
    rep_val = env.read_json(rep_val_p)
    cmp_val = compare_mp4_rgb(out_val, mp4_base, out_dir / "tmp_cmp_6", ff_bin)
    case6_ok = (
        val_r1 == (True, "cache_mp4_valida")
        and val_r2 == (True, "cache_mp4_valida")
        and ans_val.get("ok") is True
        and rep_val.get("ok") is True
        and rep_val.get("version_motor") == MOTOR_VERSION
        and cmp_val["all_identical"] is True
        and cmp_val["mad_f15_vs_f45_kevin_vs_brian"] > 5.0
    )
    print(f"  [6_valid] ok={case6_ok} exact={cmp_val['exact_rgb_matches']}/60 mad_kevin_vs_brian={cmp_val['mad_f15_vs_f45_kevin_vs_brian']}", flush=True)

    global_ok = all(v["ok"] for v in case_results.values()) and case5_ok and case6_ok
    resumen = {
        "version_motor": MOTOR_VERSION,
        "global_ok": global_ok,
        "casos_rechazo_huella": case_results,
        "caso_5_nosha_resume_recuperacion": {
            "ok": case5_ok,
            "a01_cache_hit": tr_map["A01"].get("desde_cache"),
            "a02_cache_hit": tr_map["A02"].get("desde_cache"),
            "a02_nueva_huella_valida": gc.es_sha256_valido(new_a02_sha),
            "comparacion_vs_base": cmp_res,
        },
        "caso_6_control_vigente": {
            "ok": case6_ok,
            "reuse_a01": list(val_r1),
            "reuse_a02": list(val_r2),
            "run_id": rep_val.get("run_id"),
            "comparacion_vs_base": cmp_val,
        },
    }
    env.write_json(out_dir / "resumen_verificacion_eb_t_0004_e02.json", resumen)
    print(f"[DONE EB-T-0004 e02] GLOBAL_OK={global_ok} (version_motor={MOTOR_VERSION})", flush=True)
    return 0 if global_ok else 1


if __name__ == "__main__":
    sys.exit(main())

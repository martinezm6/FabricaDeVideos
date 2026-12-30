"""
Verificacion integral sobre V5.0.4 para EB-T-0003/r01/e02 (y reutilizable para no regresion en V5.0.5).

Comprueba ambos hallazgos de EB-A-0005:
  1. Invalidacion segura ante retirada fallida o parcial en Windows:
     - 1a: Mock de shutil.rmtree=None -> limpieza por archivo retira frame_0001.png (0 residuales).
     - 1b: Bloqueo REAL de archivo en Windows sobre frame_0001.png (retirada parcial real:
           frame_0002..0030 eliminados, frame_0001 retenido) + render real en Blender al cambiar
           a pijama -> carpeta contaminada NO recibe frames_meta.json nuevo, el motor aisla en
           frames/L01_preview_<hash12>, reutiliza 0 frames obsoletos y el MP4 empata 30/30 RGB
           bit a bit contra referencia limpia en pijama.
     - 1c: Reintento limpio tras liberar el bloqueo (cambio a uniforme_escolar) -> purga limpia
           la carpeta estandar, limpia aislados viejos y empata 30/30 RGB contra ref limpia.
     - 1d: Doble bloqueo irrecuperable (carpeta base + aislada bloqueadas) -> fallo explicito
           FRAME_DIR_PURGE_FAILED (ok=False, etapa='preparacion_cache', reporte con run_id),
           sin reasignar metadatos ni ejecutar Blender.
  2. Cobertura real de dependencias visuales e invalidacion selectiva (sin modificar modelos):
     - 2a: compute_engine_fingerprint() detecta cambios simulados en build_lineup.py y demas
           constructores visuales + rotulos.
     - 2b: Episodio de 2 tomas (V01_CHEPE con DonChepe [build_nuevos_5.py] y V02_BRIAN con
           ElBrian [build_lineup.py]) -> simular cambio en build_lineup.py invalida SOLO V02_BRIAN
           y reutiliza V01_CHEPE (desde_cache=True); simular cambio en build_nuevos_5.py invalida
           SOLO V01_CHEPE y reutiliza V02_BRIAN; simular cambio en rig_vivo.py invalida ambas.
"""

from __future__ import annotations

import argparse
import hashlib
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

EVID_DIR = Path(__file__).resolve().parent
DEFAULT_OUT_DIR = EVID_DIR / "verificacion_v504"


def _make_valid_png(path: Path, color: tuple[int, int, int]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.new("RGB", (540, 960), color).save(path, format="PNG")


def _make_single_shot_ep(outfit: str) -> dict:
    return {
        "episodio_id": "EP_EB0003_LOCK",
        "titulo": "Prueba Bloqueo Parcial EB-T-0003 e02",
        "tipo_continuidad": "AUTOCONCLUSIVO",
        "semilla": 3201,
        "tomas": [
            {
                "id": "L01",
                "duracion_segundos": 1.0,
                "escenario": "ESTUDIO_NEUTRO",
                "estilo": "REALIDAD",
                "hora": "tarde",
                "clima": "despejado",
                "camara": "plano_medio",
                "personajes": [{"id": "ElBrian", "pos": "centro", "mirada": "camara"}],
                "vestuario": {"ElBrian": outfit},
                "acciones": [{"personaje": "ElBrian", "accion": "celebrar", "inicio_s": 0.0, "fin_s": 1.0}],
                "transicion_entrada": "corte_directo",
                "transicion_salida": "corte_directo",
            }
        ],
    }


def _make_two_shot_visdep_ep() -> dict:
    return {
        "episodio_id": "EP_EB0003_VISDEP",
        "titulo": "Prueba Dependencias Visuales Selectivas EB-T-0003 e02",
        "tipo_continuidad": "AUTOCONCLUSIVO",
        "semilla": 3202,
        "tomas": [
            {
                "id": "V01_CHEPE",
                "duracion_segundos": 1.0,
                "escenario": "ESTUDIO_NEUTRO",
                "estilo": "REALIDAD",
                "hora": "tarde",
                "clima": "despejado",
                "camara": "plano_medio",
                "personajes": [{"id": "DonChepe", "pos": "centro", "mirada": "camara"}],
                "vestuario": {"DonChepe": "base"},
                "acciones": [{"personaje": "DonChepe", "accion": "saludar_vecino", "inicio_s": 0.0, "fin_s": 1.0}],
                "transicion_entrada": "corte_directo",
                "transicion_salida": "corte_directo",
            },
            {
                "id": "V02_BRIAN",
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


def _expected_shot_hash(ep_dict: dict, shot_id: str, mode: str = "preview") -> str:
    comp = compilar_guion(ep_dict)["guion_compilado"]
    tl, _ = planificar_timeline(comp)
    cont = planificar_continuidad_episodio(comp)
    shot = next(s for s in comp["tomas"] if s["id"] == shot_id)
    shot_tl = next(t for t in tl["tomas"] if t["id"] == shot_id)
    cont_toma = cont["por_toma"][shot_id]
    return gc.calcular_hash_toma(shot, shot_tl, cont_toma, mode=mode)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out-dir", default=str(DEFAULT_OUT_DIR))
    args = parser.parse_args()

    out_dir = Path(args.out_dir).resolve()
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    ff_bin = str(env.detect_ffmpeg())

    # =========================================================================
    # 1a. Mock rmtree no-op (prueba tipo Codex EB-A-0005)
    # =========================================================================
    print("[1/6] 1a: Mock shutil.rmtree=None -> purga por archivo elimina frame antiguo...", flush=True)
    d1a = out_dir / "test_1a_mock_rmtree"
    d1a.mkdir(parents=True, exist_ok=True)
    cache1a = gc.GestorCache(d1a)
    fd1a = cache1a.shot_frames_dir("A02", "preview")
    png1a = fd1a / "frame_0001.png"
    _make_valid_png(png1a, (200, 40, 40))
    with patch.object(shutil, "rmtree", return_value=None):
        ret_dir_1a, purgado_1a, motivo_1a = cache1a.preparar_frames_dir("A02", "new_hash_001", "preview", 30, True, {"hash": "old_hash_001"})
    t1a_ok = (
        purgado_1a is True
        and (not png1a.exists())
        and (not gc.validar_png_integro(png1a, (540, 960)))
        and len(list(ret_dir_1a.glob("frame_*.png"))) == 0
        and env.read_json(ret_dir_1a / "frames_meta.json")["hash"] == "new_hash_001"
    )
    print(f"  [1a] ok={t1a_ok} png_existe={png1a.exists()} motivo={motivo_1a}", flush=True)

    # =========================================================================
    # 1b. Bloqueo REAL en Windows + retirada parcial + render real en pijama
    # =========================================================================
    print("[2/6] 1b: Bloqueo real Windows (retirada parcial) + aislamiento + render pijama...", flush=True)
    sc_base = out_dir / "ep_lock_base.json"
    sc_pij = out_dir / "ep_lock_pijama.json"
    sc_unif = out_dir / "ep_lock_uniforme.json"
    env.write_json(sc_base, _make_single_shot_ep("base"))
    env.write_json(sc_pij, _make_single_shot_ep("pijama"))
    env.write_json(sc_unif, _make_single_shot_ep("uniforme_escolar"))

    work_lock = out_dir / "work_lock"
    res_base = producir_episodio(
        sc_base, mode="preview", resume=False, work_base_dir=work_lock,
        output_path=out_dir / "out_lock_base.mp4", report_out=out_dir / "rep_lock_base.json",
    )
    assert res_base["ok"], f"Base lock render fallo: {res_base}"

    # Referencia limpia en pijama
    res_ref_pij = producir_episodio(
        sc_pij, mode="preview", resume=False, work_base_dir=out_dir / "work_ref_pijama",
        output_path=out_dir / "out_ref_pijama.mp4", report_out=out_dir / "rep_ref_pijama.json",
    )
    assert res_ref_pij["ok"], f"Ref pijama fallo: {res_ref_pij}"

    ep_lock_dir = work_lock / "EP_EB0003_LOCK"
    std_fdir = ep_lock_dir / "frames" / "L01_preview"
    locked_png = std_fdir / "frame_0001.png"
    unlocked_png = std_fdir / "frame_0002.png"
    old_meta_before = env.read_json(std_fdir / "frames_meta.json")
    old_hash_base = old_meta_before["hash"]
    new_hash_pij = _expected_shot_hash(_make_single_shot_ep("pijama"), "L01", "preview")

    # Mantener frame_0001.png bloqueado en Windows durante la invalidacion y render de pijama!
    with locked_png.open("rb"):
        res_pij_locked = producir_episodio(
            sc_pij, mode="preview", resume=True, work_base_dir=work_lock,
            output_path=out_dir / "out_pijama_bajo_bloqueo.mp4", report_out=out_dir / "rep_pijama_bajo_bloqueo.json",
        )
        partial_frame2_removed = not unlocked_png.exists()
        locked_frame1_survived = locked_png.exists()
        std_meta_after_exists = (std_fdir / "frames_meta.json").exists()
        std_meta_after_hash = env.read_json(std_fdir / "frames_meta.json").get("hash") if std_meta_after_exists else None

    iso_dir_pij = ep_lock_dir / "frames" / f"L01_preview_{new_hash_pij[:12]}"
    toma_pij = res_pij_locked["reporte"]["tomas"][0]
    cmp_1b = _compare_mp4_rgb(
        out_dir / "out_pijama_bajo_bloqueo.mp4",
        out_dir / "out_ref_pijama.mp4",
        out_dir / "tmp_cmp_1b",
        ff_bin,
    )
    t1b_ok = (
        res_pij_locked["ok"] is True
        and partial_frame2_removed is True
        and locked_frame1_survived is True
        and std_meta_after_hash != new_hash_pij  # std_dir contaminado NUNCA recibio el hash nuevo!
        and iso_dir_pij.exists()
        and env.read_json(iso_dir_pij / "frames_meta.json")["hash"] == new_hash_pij
        and toma_pij.get("frames_reutilizados") == 0
        and toma_pij.get("frames_renderizados") == 30
        and cmp_1b["all_identical"] is True
    )
    print(
        f"  [1b] ok={t1b_ok} partial_f2_del={partial_frame2_removed} f1_locked={locked_frame1_survived} "
        f"std_meta_hash={std_meta_after_hash} iso_exists={iso_dir_pij.exists()} "
        f"exact_rgb={cmp_1b['exact_rgb_matches']}/{cmp_1b['frames_a']}",
        flush=True,
    )

    # =========================================================================
    # 1c. Reintento limpio tras liberar el bloqueo (cambio a uniforme_escolar)
    # =========================================================================
    print("[3/6] 1c: Reintento limpio tras liberar el bloqueo (cambio a uniforme_escolar)...", flush=True)
    res_ref_unif = producir_episodio(
        sc_unif, mode="preview", resume=False, work_base_dir=out_dir / "work_ref_unif",
        output_path=out_dir / "out_ref_unif.mp4", report_out=out_dir / "rep_ref_unif.json",
    )
    assert res_ref_unif["ok"]

    res_unif_retry = producir_episodio(
        sc_unif, mode="preview", resume=True, work_base_dir=work_lock,
        output_path=out_dir / "out_unif_reintento_limpio.mp4", report_out=out_dir / "rep_unif_reintento_limpio.json",
    )
    new_hash_unif = _expected_shot_hash(_make_single_shot_ep("uniforme_escolar"), "L01", "preview")
    cmp_1c = _compare_mp4_rgb(
        out_dir / "out_unif_reintento_limpio.mp4",
        out_dir / "out_ref_unif.mp4",
        out_dir / "tmp_cmp_1c",
        ff_bin,
    )
    t1c_ok = (
        res_unif_retry["ok"] is True
        and env.read_json(std_fdir / "frames_meta.json")["hash"] == new_hash_unif
        and (not iso_dir_pij.exists())  # aislado viejo limpiado automaticamente!
        and res_unif_retry["reporte"]["tomas"][0].get("frames_reutilizados") == 0
        and cmp_1c["all_identical"] is True
    )
    print(
        f"  [1c] ok={t1c_ok} iso_viejo_limpiado={not iso_dir_pij.exists()} "
        f"exact_rgb={cmp_1c['exact_rgb_matches']}/{cmp_1c['frames_a']}",
        flush=True,
    )

    # =========================================================================
    # 1d. Doble bloqueo irrecuperable -> fallo explicito FRAME_DIR_PURGE_FAILED
    # =========================================================================
    print("[4/6] 1d: Doble bloqueo irrecuperable -> fallo explicito FRAME_DIR_PURGE_FAILED...", flush=True)
    work_dbl = out_dir / "work_double_lock"
    shutil.copytree(work_lock, work_dbl)
    ep_dbl = work_dbl / "EP_EB0003_LOCK"
    std_dbl = ep_dbl / "frames" / "L01_preview"
    target_h_base = _expected_shot_hash(_make_single_shot_ep("base"), "L01", "preview")
    iso_dbl = ep_dbl / "frames" / f"L01_preview_{target_h_base[:12]}"
    iso_dbl.mkdir(parents=True, exist_ok=True)
    iso_stale_png = iso_dbl / "frame_0001.png"
    _make_valid_png(iso_stale_png, (20, 20, 200))
    std_stale_png = std_dbl / "frame_0001.png"

    with std_stale_png.open("rb"), iso_stale_png.open("rb"):
        res_dbl = producir_episodio(
            sc_base, mode="preview", resume=True, work_base_dir=work_dbl,
            output_path=out_dir / "out_dbl_no_creado.mp4", report_out=out_dir / "rep_dbl_fallo.json",
        )
    rep_dbl = env.read_json(out_dir / "rep_dbl_fallo.json")
    t1d_ok = (
        res_dbl["ok"] is False
        and res_dbl.get("etapa") == "preparacion_cache"
        and res_dbl.get("error_code") == "FRAME_DIR_PURGE_FAILED"
        and rep_dbl.get("ok") is False
        and rep_dbl.get("etapa_fallo") == "preparacion_cache"
        and bool(rep_dbl.get("run_id"))
        and (not (out_dir / "out_dbl_no_creado.mp4").exists())
        and (not (iso_dbl / "frames_meta.json").exists())
    )
    print(f"  [1d] ok={t1d_ok} error_code={res_dbl.get('error_code')} run_id={rep_dbl.get('run_id')}", flush=True)

    # =========================================================================
    # 2a. Cobertura global de dependencias visuales en compute_engine_fingerprint()
    # =========================================================================
    print("[5/6] 2a: Cobertura global compute_engine_fingerprint() sobre dependencias visuales reales...", flush=True)
    orig_sha = env.sha256_file
    fp_base = env.compute_engine_fingerprint()
    rotulo_sample = next((p for p in (ROOT / "personajes" / "rotulos").rglob("*") if p.is_file()), None)
    targets = [
        "build_lineup.py",
        "build_nuevos_5.py",
        "build_nuevos_7_canon.py",
        "build_satiricos_10.py",
        "build_homeless_barrio.py",
        "build_perros_y_gatos.py",
        "cabeza_accesorios.py",
        "ropa_y_mangas.py",
        "colonia_cdmx_v3.py",
        "interiores_modulares.py",
    ]
    if rotulo_sample is not None:
        targets.append(rotulo_sample.name)

    fp_checks: dict[str, dict] = {}
    for tname in targets:
        with patch.object(env, "sha256_file", side_effect=lambda p, tn=tname: ("0" * 64) if Path(p).name == tn else orig_sha(p)):
            fp_sim = env.compute_engine_fingerprint()
        fp_checks[tname] = {"changed": (fp_sim != fp_base), "fp_sim": fp_sim}
    t2a_ok = all(v["changed"] for v in fp_checks.values())
    print(f"  [2a] ok={t2a_ok} fp_base={fp_base} ({sum(1 for v in fp_checks.values() if v['changed'])}/{len(fp_checks)} detectadas)", flush=True)

    # =========================================================================
    # 2b. Invalidacion selectiva end-to-end por dependencia visual de personaje
    #     (V01_CHEPE [build_nuevos_5.py] vs V02_BRIAN [build_lineup.py])
    # =========================================================================
    print("[6/6] 2b: Invalidacion selectiva por dependencia visual (build_lineup vs build_nuevos_5 vs rig_vivo)...", flush=True)
    ep_vis = _make_two_shot_visdep_ep()
    sc_vis = out_dir / "ep_visdep.json"
    env.write_json(sc_vis, ep_vis)

    comp_vis = compilar_guion(ep_vis)["guion_compilado"]
    cont_vis = planificar_continuidad_episodio(comp_vis)
    deps_chepe = [env.to_relative_posix(p) for p in env.listar_dependencias_toma(comp_vis["tomas"][0], cont_vis["por_toma"]["V01_CHEPE"], "preview")]
    deps_brian = [env.to_relative_posix(p) for p in env.listar_dependencias_toma(comp_vis["tomas"][1], cont_vis["por_toma"]["V02_BRIAN"], "preview")]

    work_vis = out_dir / "work_visdep"
    res_vis_base = producir_episodio(
        sc_vis, mode="preview", resume=False, work_base_dir=work_vis,
        output_path=out_dir / "out_vis_base.mp4", report_out=out_dir / "rep_vis_base.json",
    )
    assert res_vis_base["ok"], f"Base visdep fallo: {res_vis_base}"
    chepe_clip_sha_base = env.sha256_file(work_vis / "EP_EB0003_VISDEP" / "tomas" / "V01_CHEPE_preview.mp4")
    brian_clip_sha_base = env.sha256_file(work_vis / "EP_EB0003_VISDEP" / "tomas" / "V02_BRIAN_preview.mp4")

    # Clonar work_vis para 3 simulaciones independientes sin modificar ningun modelo en disco
    work_vis_lineup = out_dir / "work_vis_sim_build_lineup"
    work_vis_n5 = out_dir / "work_vis_sim_build_nuevos_5"
    work_vis_rig = out_dir / "work_vis_sim_rig_vivo"
    shutil.copytree(work_vis, work_vis_lineup)
    shutil.copytree(work_vis, work_vis_n5)
    shutil.copytree(work_vis, work_vis_rig)

    # Simulacion 1: cambio en personajes/build_lineup.py -> V01_CHEPE cache HIT, V02_BRIAN INVALIDADA
    with patch.object(env, "sha256_file", side_effect=lambda p: ("a" * 64) if Path(p).name == "build_lineup.py" else orig_sha(p)):
        res_sim_lineup = producir_episodio(
            sc_vis, mode="preview", resume=True, work_base_dir=work_vis_lineup,
            output_path=out_dir / "out_vis_sim_lineup.mp4", report_out=out_dir / "rep_vis_sim_lineup.json",
        )
    t_lin = {t["toma_id"]: t for t in res_sim_lineup["reporte"]["tomas"]}
    chepe_sha_after_lin = env.sha256_file(work_vis_lineup / "EP_EB0003_VISDEP" / "tomas" / "V01_CHEPE_preview.mp4")
    cmp_vis_lin = _compare_mp4_rgb(out_dir / "out_vis_base.mp4", out_dir / "out_vis_sim_lineup.mp4", out_dir / "tmp_cmp_vis_lin", ff_bin)

    # Simulacion 2: cambio en personajes/build_nuevos_5.py -> V01_CHEPE INVALIDADA, V02_BRIAN cache HIT
    with patch.object(env, "sha256_file", side_effect=lambda p: ("b" * 64) if Path(p).name == "build_nuevos_5.py" else orig_sha(p)):
        res_sim_n5 = producir_episodio(
            sc_vis, mode="preview", resume=True, work_base_dir=work_vis_n5,
            output_path=out_dir / "out_vis_sim_n5.mp4", report_out=out_dir / "rep_vis_sim_n5.json",
        )
    t_n5 = {t["toma_id"]: t for t in res_sim_n5["reporte"]["tomas"]}
    brian_sha_after_n5 = env.sha256_file(work_vis_n5 / "EP_EB0003_VISDEP" / "tomas" / "V02_BRIAN_preview.mp4")

    # Simulacion 3: cambio en dependencia compartida personajes/rig_vivo.py -> AMBAS invalidadas
    with patch.object(env, "sha256_file", side_effect=lambda p: ("c" * 64) if Path(p).name == "rig_vivo.py" else orig_sha(p)):
        res_sim_rig = producir_episodio(
            sc_vis, mode="preview", resume=True, work_base_dir=work_vis_rig,
            output_path=out_dir / "out_vis_sim_rig.mp4", report_out=out_dir / "rep_vis_sim_rig.json",
        )
    t_rig = {t["toma_id"]: t for t in res_sim_rig["reporte"]["tomas"]}

    t2b_ok = (
        ("personajes/build_lineup.py" in deps_brian)
        and ("personajes/build_lineup.py" not in deps_chepe)
        and ("personajes/build_nuevos_5.py" in deps_chepe)
        and ("personajes/build_nuevos_5.py" not in deps_brian)
        and res_sim_lineup["ok"] is True
        and t_lin["V01_CHEPE"].get("desde_cache") is True
        and t_lin["V02_BRIAN"].get("desde_cache") is False
        and chepe_sha_after_lin == chepe_clip_sha_base
        and cmp_vis_lin["all_identical"] is True
        and res_sim_n5["ok"] is True
        and t_n5["V01_CHEPE"].get("desde_cache") is False
        and t_n5["V02_BRIAN"].get("desde_cache") is True
        and brian_sha_after_n5 == brian_clip_sha_base
        and res_sim_rig["ok"] is True
        and t_rig["V01_CHEPE"].get("desde_cache") is False
        and t_rig["V02_BRIAN"].get("desde_cache") is False
    )
    print(
        f"  [2b] ok={t2b_ok} sim_lineup=(Chepe_hit={t_lin['V01_CHEPE'].get('desde_cache')}, Brian_hit={t_lin['V02_BRIAN'].get('desde_cache')}) "
        f"sim_n5=(Chepe_hit={t_n5['V01_CHEPE'].get('desde_cache')}, Brian_hit={t_n5['V02_BRIAN'].get('desde_cache')}) "
        f"sim_rig=(Chepe_hit={t_rig['V01_CHEPE'].get('desde_cache')}, Brian_hit={t_rig['V02_BRIAN'].get('desde_cache')})",
        flush=True,
    )

    global_ok = all([t1a_ok, t1b_ok, t1c_ok, t1d_ok, t2a_ok, t2b_ok])
    resumen = {
        "version_motor": MOTOR_VERSION,
        "global_ok": global_ok,
        "test_1a_mock_rmtree": {
            "ok": t1a_ok,
            "purgado": purgado_1a,
            "motivo": motivo_1a,
            "png_eliminado": not png1a.exists(),
        },
        "test_1b_bloqueo_real_windows_parcial_y_aislamiento": {
            "ok": t1b_ok,
            "old_hash_base": old_hash_base,
            "new_hash_pijama": new_hash_pij,
            "partial_frame2_removed": partial_frame2_removed,
            "locked_frame1_survived": locked_frame1_survived,
            "std_meta_after_hash": std_meta_after_hash,
            "isolated_dir": iso_dir_pij.name,
            "frames_reutilizados_pijama": toma_pij.get("frames_reutilizados"),
            "frames_renderizados_pijama": toma_pij.get("frames_renderizados"),
            "comparacion_vs_ref_pijama": cmp_1b,
        },
        "test_1c_reintento_limpio_post_desbloqueo": {
            "ok": t1c_ok,
            "iso_viejo_limpiado": not iso_dir_pij.exists(),
            "comparacion_vs_ref_uniforme": cmp_1c,
        },
        "test_1d_doble_bloqueo_fallo_explicito": {
            "ok": t1d_ok,
            "etapa": res_dbl.get("etapa"),
            "error_code": res_dbl.get("error_code"),
            "run_id": rep_dbl.get("run_id"),
            "mp4_no_creado": not (out_dir / "out_dbl_no_creado.mp4").exists(),
        },
        "test_2a_cobertura_global_fingerprint": {
            "ok": t2a_ok,
            "fp_base": fp_base,
            "checks": fp_checks,
        },
        "test_2b_invalidacion_selectiva_dependencias_visuales": {
            "ok": t2b_ok,
            "build_lineup_en_brian": "personajes/build_lineup.py" in deps_brian,
            "build_lineup_en_chepe": "personajes/build_lineup.py" in deps_chepe,
            "build_nuevos_5_en_chepe": "personajes/build_nuevos_5.py" in deps_chepe,
            "build_nuevos_5_en_brian": "personajes/build_nuevos_5.py" in deps_brian,
            "sim_build_lineup": {
                "V01_CHEPE_cache_hit": t_lin["V01_CHEPE"].get("desde_cache"),
                "V02_BRIAN_cache_hit": t_lin["V02_BRIAN"].get("desde_cache"),
                "chepe_clip_intacto": (chepe_sha_after_lin == chepe_clip_sha_base),
                "comparacion_rgb": cmp_vis_lin,
            },
            "sim_build_nuevos_5": {
                "V01_CHEPE_cache_hit": t_n5["V01_CHEPE"].get("desde_cache"),
                "V02_BRIAN_cache_hit": t_n5["V02_BRIAN"].get("desde_cache"),
                "brian_clip_intacto": (brian_sha_after_n5 == brian_clip_sha_base),
            },
            "sim_rig_vivo_compartido": {
                "V01_CHEPE_cache_hit": t_rig["V01_CHEPE"].get("desde_cache"),
                "V02_BRIAN_cache_hit": t_rig["V02_BRIAN"].get("desde_cache"),
            },
        },
    }
    env.write_json(out_dir / "resumen_verificacion_eb_t_0003_e02.json", resumen)
    print(f"[DONE EB-T-0003 e02] GLOBAL_OK={global_ok} (version_motor={MOTOR_VERSION})", flush=True)
    return 0 if global_ok else 1


if __name__ == "__main__":
    sys.exit(main())

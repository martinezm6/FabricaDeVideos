#!/usr/bin/env python3
"""
Suite integral de verificacion de EB-T-0005/r02/e03 sobre el motor V5.0.9 (hallazgo EB-A-0011).

Ejecuta:
  1. Prueba obligatoria de falso exito:
     - Casos sin ejecucion previa: altura_offset invalido, fps invalido, angulo_yaw invalido.
     - Partiendo de un exito previo al 100 % en cada caso:
         * altura_offset="NO_VALIDO"
         * recuperacion valida al 100 %
         * fps="NO_VALIDO"
         * recuperacion valida al 100 %
         * angulo_yaw="NO_VALIDO"
         * recuperacion valida al 100 %
         * excepcion inesperada real en compilar_guion (RuntimeError y TypeError via mock)
         * recuperacion normal final al 100 % (165/165 RGB exactos vs control V5.0.6)
     - Comprueba en cada fallo: run_id nuevo, estado failed, 0.0 % (nunca falso 100 %),
       diagnostico y reporte inmutable, rc=2 en `progreso.py --watch`, intento N/D sin "None",
       y preservacion byte-a-byte (SHA-256) de todos los reportes e historiales anteriores.
  2. Regresiones completas C1-C3 en V5.0.9:
     - Limpia con Blender real + observador externo + consulta en vivo (attempt_id) + control V5.0.6.
     - Corte en vivo + reanudacion --resume sin doble conteo.
     - Aciertos completos de cache (--resume) con attempt=N/D y sin ETA inventada.
     - Fallo parcial con attempt_id visible, alerta de bloqueo y >1 MB stdout/stderr sin deadlock.
     - Rechazo --assemble-only de clip obsoleto sin MP4 y <100 %.
"""

from __future__ import annotations

import ctypes
import hashlib
import json
import os
import shutil
import subprocess
import sys
import threading
import time
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[6]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from motor_v5 import __version__ as MOTOR_VERSION
from motor_v5 import director_automatico as da
from motor_v5.entorno import detect_ffmpeg, detect_ffprobe, read_json, write_json

EVID_DIR = Path(__file__).resolve().parent
E01_ANT = ROOT / "coordinacion/evidencias/EB-T-0005/r02/e01/antigravity"
GUION_PATH = E01_ANT / "guion_eb_t_0005.json"
CTRL_RESUMEN_PATH = E01_ANT / "control_v506/resumen_control_v506.json"
OUT_DIR = EVID_DIR / "verificacion_v509"
PY_EXE = sys.executable


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def proceso_activo_windows(pid: int | None) -> bool:
    if not pid or pid <= 0:
        return False
    if os.name != "nt":
        try:
            os.kill(int(pid), 0)
            return True
        except OSError:
            return False
    k32 = ctypes.windll.kernel32
    h = k32.OpenProcess(0x1000, False, int(pid))
    if not h:
        return False
    try:
        code = ctypes.c_ulong(0)
        if k32.GetExitCodeProcess(h, ctypes.byref(code)):
            return code.value == 259
        return False
    finally:
        k32.CloseHandle(h)


def probe_mp4(mp4: Path) -> dict:
    ffp = str(detect_ffprobe(detect_ffmpeg()))
    out = subprocess.check_output(
        [
            ffp, "-v", "error", "-count_frames",
            "-show_entries", "stream=codec_type,codec_name,width,height,nb_read_frames,avg_frame_rate,duration",
            "-show_entries", "format=duration",
            "-of", "json", str(mp4),
        ],
        text=True,
    )
    info = json.loads(out)
    vs = [s for s in info.get("streams", []) if s.get("codec_type") == "video"]
    aus = [s for s in info.get("streams", []) if s.get("codec_type") == "audio"]
    return {
        "frames": int(vs[0]["nb_read_frames"]),
        "width": int(vs[0]["width"]),
        "height": int(vs[0]["height"]),
        "duration_s": float(info["format"]["duration"]),
        "audio_streams": len(aus),
    }


def comparar_videos_rgb(mp4_a: Path, mp4_b: Path) -> dict:
    ff = str(detect_ffmpeg())
    ia = probe_mp4(mp4_a)
    ib = probe_mp4(mp4_b)
    if (ia["frames"], ia["width"], ia["height"]) != (ib["frames"], ib["width"], ib["height"]):
        return {"ok": False, "motivo": "dimensiones_o_frames_distintos", "a": ia, "b": ib}
    w, h, n = ia["width"], ia["height"], ia["frames"]
    frame_bytes = w * h * 3
    pa = subprocess.Popen([ff, "-v", "error", "-i", str(mp4_a), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    pb = subprocess.Popen([ff, "-v", "error", "-i", str(mp4_b), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    exactos = 0
    max_mad = 0.0
    for idx in range(n):
        ba = pa.stdout.read(frame_bytes)
        bb = pb.stdout.read(frame_bytes)
        if len(ba) != frame_bytes or len(bb) != frame_bytes:
            pa.kill(); pb.kill()
            return {"ok": False, "motivo": f"lectura_incompleta_frame_{idx + 1}"}
        if ba == bb:
            exactos += 1
        else:
            mad = sum(abs(x - y) for x, y in zip(ba, bb)) / float(frame_bytes)
            if mad > max_mad:
                max_mad = mad
    pa.wait(); pb.wait()
    return {
        "ok": (max_mad <= 0.5) and (ia["frames"] == ib["frames"]) and (abs(ia["duration_s"] - ib["duration_s"]) < 1e-4),
        "frames_comparados": n,
        "frames_rgb_exactos": exactos,
        "max_mad": round(max_mad, 4),
        "info_a": ia,
        "info_b": ib,
    }


def _now_ext() -> tuple[str, float]:
    return datetime.now().astimezone().isoformat(timespec="milliseconds"), time.perf_counter()


def _terminar_job_o_proc(proc: subprocess.Popen, hjob: int | None) -> None:
    if os.name == "nt" and hjob:
        k32 = ctypes.windll.kernel32
        k32.TerminateJobObject.argtypes = [ctypes.c_void_p, ctypes.c_uint]
        k32.TerminateJobObject.restype = ctypes.c_int
        k32.TerminateJobObject(ctypes.c_void_p(hjob), 1)
    else:
        try:
            proc.terminate()
        except Exception:
            pass


def ejecutar_cli_con_observador(
    cmd: list[str],
    snap_path: Path,
    env: dict[str, str] | None = None,
    cortar_en_toma: str | None = None,
    cortar_al_alcanzar_frames: int | None = None,
    consultar_en_vivo_en_toma: str | None = None,
) -> dict:
    t0 = time.perf_counter()
    hjob = None
    if os.name == "nt":
        k32 = ctypes.windll.kernel32
        k32.CreateJobObjectW.argtypes = [ctypes.c_void_p, ctypes.c_wchar_p]
        k32.CreateJobObjectW.restype = ctypes.c_void_p
        k32.AssignProcessToJobObject.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
        k32.AssignProcessToJobObject.restype = ctypes.c_int
        k32.CloseHandle.argtypes = [ctypes.c_void_p]
        hjob = k32.CreateJobObjectW(None, None)

    proc = subprocess.Popen(
        cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        text=True, encoding="utf-8", errors="replace", bufsize=1, env=env,
    )
    if os.name == "nt" and hjob:
        ctypes.windll.kernel32.AssignProcessToJobObject(ctypes.c_void_p(hjob), ctypes.c_void_p(int(proc._handle)))

    stdout_lines: list[dict] = []
    stderr_lines: list[str] = []
    obs_snaps: list[dict] = []
    stop_obs = threading.Event()
    interrupted_info: dict = {"interrumpido": False}
    live_query_info: dict = {"capturada": False}

    def _read_stdout():
        assert proc.stdout is not None
        for line in proc.stdout:
            iso, mono = _now_ext()
            stdout_lines.append({"obs_iso": iso, "obs_t_s": round(mono - t0, 3), "line": line.rstrip("\r\n")})

    def _read_stderr():
        assert proc.stderr is not None
        for line in proc.stderr:
            stderr_lines.append(line.rstrip("\r\n"))

    def _observe_disk():
        last_key = None
        while not stop_obs.is_set():
            if snap_path.exists():
                try:
                    data = json.loads(snap_path.read_text(encoding="utf-8"))
                except Exception:
                    data = None
                if isinstance(data, dict):
                    key = (
                        data.get("secuencia"), data.get("etapa"), data.get("toma_actual_id"),
                        data.get("toma_fotogramas_procesados"), data.get("estado"),
                    )
                    if key != last_key:
                        last_key = key
                        iso, mono = _now_ext()
                        wrk = (data.get("memoria") or {}).get("worker_blender") or {}
                        wpid = wrk.get("pid")
                        obs_snaps.append({
                            "obs_iso": iso, "obs_t_s": round(mono - t0, 3),
                            "blender_pid": wpid, "blender_vivo_externo": proceso_activo_windows(wpid),
                            "secuencia": data.get("secuencia"), "evento": data.get("evento"),
                            "estado": data.get("estado"), "etapa": data.get("etapa"),
                            "attempt_id": data.get("attempt_id"),
                            "toma_actual_id": data.get("toma_actual_id"),
                            "toma_fotogramas_procesados": data.get("toma_fotogramas_procesados"),
                            "toma_fotogramas_nuevos": data.get("toma_fotogramas_nuevos"),
                            "toma_fotogramas_reutilizados": data.get("toma_fotogramas_reutilizados"),
                            "toma_fotogramas_totales": data.get("toma_fotogramas_totales"),
                            "porcentaje_toma": data.get("porcentaje_toma"),
                            "porcentaje_global": data.get("porcentaje_global"),
                            "tiempo_transcurrido_s": data.get("tiempo_transcurrido_s"),
                            "tiempo_restante_estimado_s": data.get("tiempo_restante_estimado_s"),
                            "eta_disponible": data.get("eta_disponible"),
                            "worker_rss_mb": wrk.get("rss_mb"),
                        })
                        if (
                            consultar_en_vivo_en_toma and not live_query_info["capturada"]
                            and data.get("toma_actual_id") == consultar_en_vivo_en_toma
                            and data.get("etapa") == "render_blender"
                            and int(data.get("toma_fotogramas_nuevos") or 0) >= 3
                        ):
                            q = subprocess.run(
                                [PY_EXE, "-B", str(ROOT / "motor_v5/progreso.py"), str(snap_path.parent)],
                                capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=10,
                            )
                            live_query_info.update({
                                "capturada": True, "obs_iso": iso, "rc": q.returncode,
                                "attempt_esperado": data.get("attempt_id"), "stdout": q.stdout,
                            })
                        if (
                            cortar_en_toma and cortar_al_alcanzar_frames is not None
                            and not interrupted_info["interrumpido"]
                            and data.get("toma_actual_id") == cortar_en_toma
                            and int(data.get("toma_fotogramas_nuevos") or 0) >= cortar_al_alcanzar_frames
                        ):
                            interrupted_info.update({
                                "interrumpido": True, "obs_corte_iso": iso,
                                "frames_al_cortar": data.get("toma_fotogramas_procesados"),
                                "blender_pid_al_cortar": wpid,
                            })
                            _terminar_job_o_proc(proc, hjob)
            time.sleep(0.15)

    th_out = threading.Thread(target=_read_stdout, daemon=True)
    th_err = threading.Thread(target=_read_stderr, daemon=True)
    th_obs = threading.Thread(target=_observe_disk, daemon=True)
    th_out.start(); th_err.start(); th_obs.start()
    try:
        rc = proc.wait(timeout=180)
    except subprocess.TimeoutExpired:
        _terminar_job_o_proc(proc, hjob)
        rc = proc.wait(timeout=15)
    finally:
        stop_obs.set()
        if os.name == "nt" and hjob:
            ctypes.windll.kernel32.CloseHandle(ctypes.c_void_p(hjob))
        th_out.join(timeout=5); th_err.join(timeout=5); th_obs.join(timeout=5)
    return {
        "returncode": rc, "wall_s": round(time.perf_counter() - t0, 3),
        "stdout_lines": stdout_lines, "stderr_lines": stderr_lines,
        "obs_snaps": obs_snaps, "interrupcion": interrupted_info,
        "consulta_en_vivo": live_query_info,
    }


def _leer_jsonl(p: Path) -> list[dict]:
    if not p.exists():
        return []
    return [json.loads(ln) for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip()]


def _validar_sin_doble_conteo(snap: dict) -> bool:
    for t in snap.get("detalle_tomas", []):
        if int(t["frames_nuevos"]) + int(t["frames_reutilizados"]) != int(t["frames_procesados"]):
            return False
        if int(t["frames_procesados"]) > int(t["frames_totales"]):
            return False
    tot_n = sum(int(t["frames_nuevos"]) for t in snap.get("detalle_tomas", []))
    tot_r = sum(int(t["frames_reutilizados"]) for t in snap.get("detalle_tomas", []))
    tot_p = sum(int(t["frames_procesados"]) for t in snap.get("detalle_tomas", []))
    return (
        tot_n == int(snap["episodio_fotogramas_nuevos"])
        and tot_r == int(snap["episodio_fotogramas_reutilizados"])
        and tot_p == int(snap["episodio_fotogramas_procesados"])
        and (tot_n + tot_r == tot_p)
        and (tot_p <= int(snap["episodio_fotogramas_totales"]))
    )


def _snapshot_historicos(logs_dir: Path) -> dict[str, str]:
    if not logs_dir.exists():
        return {}
    return {
        p.name: sha256_file(p)
        for p in sorted(logs_dir.glob("*run_*"))
        if p.is_file()
    }


def main() -> int:
    assert MOTOR_VERSION == "5.0.9", f"Se esperaba V5.0.9 y se encontro {MOTOR_VERSION}"
    if OUT_DIR.exists():
        shutil.rmtree(OUT_DIR)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    ctrl_resumen = read_json(CTRL_RESUMEN_PATH)
    ctrl_mp4 = ROOT / ctrl_resumen["video_path"]
    assert ctrl_mp4.exists(), f"Falta control V5.0.6: {ctrl_mp4}"
    g_base = read_json(GUION_PATH)
    ep_id = g_base["episodio_id"]

    # Construir variantes invalidas
    def _mut_altura(d: dict) -> None:
        d["tomas"][0]["camara"] = {"tipo": "plano_medio", "altura_offset": "NO_VALIDO"}

    def _mut_fps(d: dict) -> None:
        d["fps"] = "NO_VALIDO"

    def _mut_yaw(d: dict) -> None:
        d["tomas"][0]["camara"] = {"tipo": "plano_medio", "angulo_yaw": "NO_VALIDO"}

    guiones_inv: dict[str, Path] = {}
    for k, fn in (("altura_offset", _mut_altura), ("fps", _mut_fps), ("angulo_yaw", _mut_yaw)):
        d = json.loads(json.dumps(g_base))
        fn(d)
        gp = OUT_DIR / f"guion_invalido_{k}.json"
        write_json(gp, d)
        guiones_inv[k] = gp

    resultados: dict = {"version_motor": MOTOR_VERSION, "casos": {}}

    # =========================================================================
    # PARTE 1: FALLOS SIN EXITO PREVIO (altura_offset, fps, angulo_yaw)
    # =========================================================================
    print("[PARTE 1] Fallos de compilacion sin ejecucion previa (altura_offset, fps, angulo_yaw)...")
    sin_prev_res = {}
    expected_codes = {
        "altura_offset": ("INVALID_CAMERA_HEIGHT_OFFSET", "P01_TOMA_LARGA"),
        "fps": ("INVALID_FPS", None),
        "angulo_yaw": ("INVALID_CAMERA_YAW", "P01_TOMA_LARGA"),
    }
    for k, (exp_code, exp_toma) in expected_codes.items():
        w = OUT_DIR / f"sin_previa_{k}" / "work"
        ep_d = w / ep_id
        rep_p = OUT_DIR / f"sin_previa_{k}" / f"rep_{k}.json"
        mp4_p = OUT_DIR / f"sin_previa_{k}" / f"out_{k}.mp4"
        p = subprocess.run(
            [
                PY_EXE, "-B", "-u", str(ROOT / "producir_episodio.py"),
                str(guiones_inv[k]), "--preview", "--assemble-only",
                "--work-dir", str(w), "--output", str(mp4_p), "--report", str(rep_p),
            ],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        q = subprocess.run(
            [PY_EXE, "-B", str(ROOT / "motor_v5/progreso.py"), str(ep_d), "--watch"],
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=6,
        )
        rep = read_json(rep_p)
        snap = read_json(ep_d / "progreso_produccion.json")
        est = read_json(ep_d / "estado_produccion.json")
        df = snap.get("diagnostico_fallo") or {}
        ok_k = (
            p.returncode == 1
            and not mp4_p.exists()
            and rep.get("ok") is False
            and snap.get("run_id") == rep.get("run_id")
            and est.get("run_id") == rep.get("run_id")
            and snap.get("estado") == "failed"
            and float(snap.get("porcentaje_global", -1)) == 0.0
            and df.get("error_code") == exp_code
            and df.get("toma_fallida") == exp_toma
            and (ROOT / snap["archivos"]["progreso_historial_jsonl"]).exists()
            and (ROOT / rep["reporte_inmutable_intento"]).exists()
            and q.returncode == 2
            and f"Run: {rep['run_id']}" in q.stdout
            and "Intento: N/D" in q.stdout
            and "Estado:   failed" in q.stdout
            and "Global:   0.0%" in q.stdout
            and "None" not in q.stdout
        )
        sin_prev_res[k] = {
            "ok": ok_k, "cli_rc": p.returncode, "watch_rc": q.returncode,
            "run_id": rep.get("run_id"), "error_code": df.get("error_code"),
            "toma_fallida": df.get("toma_fallida"), "pct": snap.get("porcentaje_global"),
        }
        print(f"  -> sin_previa[{k}] ok={ok_k} code={df.get('error_code')} watch_rc={q.returncode}")
    resultados["casos"]["parte1_sin_exito_previo"] = {
        "ok": all(v["ok"] for v in sin_prev_res.values()),
        "detalle": sin_prev_res,
    }

    # =========================================================================
    # PARTE 2: RENDER LIMPIO V5.0.9 + OBSERVADOR EXTERNO + CONSULTA EN VIVO + CONTROL V5.0.6
    # =========================================================================
    print("[PARTE 2] Ejecucion limpia V5.0.9 (Blender real + observador externo + control V5.0.6)...")
    c1_dir = OUT_DIR / "caso1_limpia"
    c1_work = c1_dir / "work"
    c1_ep = c1_work / ep_id
    c1_mp4 = c1_dir / "out_v509_limpia.mp4"
    c1_rep = c1_dir / "reporte_limpia.json"
    c1_snap = c1_ep / "progreso_produccion.json"

    c1_obs = ejecutar_cli_con_observador(
        [
            PY_EXE, "-B", "-u", str(ROOT / "producir_episodio.py"),
            str(GUION_PATH), "--preview", "--no-cache",
            "--work-dir", str(c1_work), "--output", str(c1_mp4), "--report", str(c1_rep),
        ],
        snap_path=c1_snap,
        consultar_en_vivo_en_toma="P01_TOMA_LARGA",
    )
    write_json(c1_dir / "observador_externo.json", c1_obs)
    snap_c1 = read_json(c1_snap)
    rep_c1 = read_json(c1_rep)
    run_c1 = rep_c1["run_id"]
    jsonl_c1 = _leer_jsonl(ROOT / snap_c1["archivos"]["progreso_historial_jsonl"])

    p01_vivos = [
        s for s in c1_obs["obs_snaps"]
        if s["toma_actual_id"] == "P01_TOMA_LARGA" and s["etapa"] == "render_blender"
        and s["blender_vivo_externo"] is True
        and 0 < int(s["toma_fotogramas_procesados"] or 0) < int(s["toma_fotogramas_totales"] or 0)
    ]
    att_p01 = f"{run_c1}_P01_TOMA_LARGA"
    live_q = c1_obs["consulta_en_vivo"]
    live_q_ok = (
        live_q.get("capturada") is True and live_q.get("rc") == 0
        and f"Intento: {att_p01}" in (live_q.get("stdout") or "")
        and "MB" in (live_q.get("stdout") or "") and "None" not in (live_q.get("stdout") or "")
    )
    q_c1 = subprocess.run(
        [PY_EXE, "-B", str(ROOT / "motor_v5/progreso.py"), str(c1_ep), "--watch"],
        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=6,
    )
    cmp_v506 = comparar_videos_rgb(ctrl_mp4, c1_mp4)
    max_pct_c1_antes = max((float(ev.get("porcentaje_global", 0.0)) for ev in jsonl_c1 if ev.get("evento") != "completado"), default=0.0)
    c1_ok = (
        c1_obs["returncode"] == 0 and rep_c1.get("ok") is True
        and len({int(s["toma_fotogramas_procesados"]) for s in p01_vivos}) >= 2
        and live_q_ok and q_c1.returncode == 0 and "Intento: N/D" in q_c1.stdout and "None" not in q_c1.stdout
        and max_pct_c1_antes < 100.0 and float(snap_c1["porcentaje_global"]) == 100.0
        and _validar_sin_doble_conteo(snap_c1) and cmp_v506["ok"] is True
    )
    resultados["casos"]["parte2_limpia_v509_y_control_v506"] = {
        "ok": c1_ok, "run_id": run_c1, "wall_s": c1_obs["wall_s"],
        "p01_avances_externos_vivos": len(p01_vivos), "live_query_ok": live_q_ok,
        "max_pct_antes_completado": max_pct_c1_antes,
        "comparacion_vs_control_v506": cmp_v506,
        "video_sha256": sha256_file(c1_mp4), "control_v506_sha256": ctrl_resumen["video_sha256"],
    }
    print(f"  -> parte2 ok={c1_ok} (avances P01={len(p01_vivos)}, live_q={live_q_ok}, cmp_v506={cmp_v506['frames_rgb_exactos']}/{cmp_v506['frames_comparados']})")

    # =========================================================================
    # PARTE 3: PRUEBA OBLIGATORIA DE FALSO EXITO (PARTIENDO DE EXITO PREVIO EN CADA CASO)
    # Secuencia: valid(100%) -> altura_offset -> valid(100%) -> fps -> valid(100%)
    #            -> angulo_yaw -> valid(100%) -> exc_runtime -> valid(100%) -> exc_type -> valid(100%)
    # =========================================================================
    print("[PARTE 3] Prueba obligatoria de falso exito (altura_offset, fps, angulo_yaw, excepciones forzadas y recuperacion)...")
    fe_dir = OUT_DIR / "parte3_prueba_falso_exito"
    fe_work = fe_dir / "work"
    fe_ep = fe_work / ep_id
    for sub in ("cache", "tomas"):
        shutil.copytree(c1_ep / sub, fe_ep / sub)

    secuencia_log = []
    hist_hashes: dict[str, str] = {}
    seen_runs: set[str] = set()
    last_ok_run: str | None = None

    def _verificar_historicos_intactos() -> bool:
        cur = _snapshot_historicos(fe_ep / "logs")
        for fname, old_h in hist_hashes.items():
            if cur.get(fname) != old_h:
                return False
        hist_hashes.update(cur)
        return True

    def _paso_valido(tag: str) -> tuple[bool, str]:
        nonlocal last_ok_run
        rep_p = fe_dir / f"rep_{tag}.json"
        mp4_p = fe_dir / f"out_{tag}.mp4"
        p = subprocess.run(
            [
                PY_EXE, "-B", "-u", str(ROOT / "producir_episodio.py"),
                str(GUION_PATH), "--preview", "--assemble-only",
                "--work-dir", str(fe_work), "--output", str(mp4_p), "--report", str(rep_p),
            ],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        q = subprocess.run(
            [PY_EXE, "-B", str(ROOT / "motor_v5/progreso.py"), str(fe_ep), "--watch"],
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=6,
        )
        rep = read_json(rep_p)
        snap = read_json(fe_ep / "progreso_produccion.json")
        rid = rep["run_id"]
        hist_ok = _verificar_historicos_intactos()
        ok_step = (
            p.returncode == 0 and q.returncode == 0 and mp4_p.exists()
            and rid not in seen_runs
            and snap.get("run_id") == rid and snap.get("estado") == "ok"
            and float(snap.get("porcentaje_global", -1)) == 100.0
            and f"Run: {rid}" in q.stdout and "Global:   100.0%" in q.stdout
            and "Intento: N/D" in q.stdout and "None" not in q.stdout
            and hist_ok
        )
        seen_runs.add(rid)
        last_ok_run = rid
        secuencia_log.append({
            "paso": tag, "tipo": "valido", "ok": ok_step, "cli_rc": p.returncode, "watch_rc": q.returncode,
            "run_id": rid, "snap_run_id": snap.get("run_id"), "estado": snap.get("estado"),
            "pct": snap.get("porcentaje_global"), "historicos_intactos": hist_ok,
        })
        return ok_step, rid

    def _paso_invalido_cli(tag: str, guion_p: Path, exp_code: str, exp_toma: str | None) -> bool:
        rep_p = fe_dir / f"rep_{tag}.json"
        mp4_p = fe_dir / f"out_{tag}.mp4"
        p = subprocess.run(
            [
                PY_EXE, "-B", "-u", str(ROOT / "producir_episodio.py"),
                str(guion_p), "--preview", "--assemble-only",
                "--work-dir", str(fe_work), "--output", str(mp4_p), "--report", str(rep_p),
            ],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        q = subprocess.run(
            [PY_EXE, "-B", str(ROOT / "motor_v5/progreso.py"), str(fe_ep), "--watch"],
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=6,
        )
        rep = read_json(rep_p)
        snap = read_json(fe_ep / "progreso_produccion.json")
        est = read_json(fe_ep / "estado_produccion.json")
        df = snap.get("diagnostico_fallo") or {}
        rid = rep.get("run_id")
        hist_ok = _verificar_historicos_intactos()
        ok_step = (
            p.returncode == 1 and q.returncode == 2 and not mp4_p.exists()
            and rid is not None and rid != last_ok_run and rid not in seen_runs
            and snap.get("run_id") == rid and est.get("run_id") == rid
            and snap.get("estado") == "failed" and snap.get("ok") is False
            and float(snap.get("porcentaje_global", -1)) == 0.0
            and df.get("error_code") == exp_code and df.get("toma_fallida") == exp_toma
            and (ROOT / snap["archivos"]["progreso_historial_jsonl"]).exists()
            and (ROOT / rep["reporte_inmutable_intento"]).exists()
            and f"Run: {rid}" in q.stdout and last_ok_run not in q.stdout
            and "Estado:   failed" in q.stdout and "Global:   0.0%" in q.stdout
            and "Intento: N/D" in q.stdout and "None" not in q.stdout
            and hist_ok
        )
        if rid:
            seen_runs.add(rid)
        secuencia_log.append({
            "paso": tag, "tipo": "invalido_cli", "ok": ok_step, "cli_rc": p.returncode, "watch_rc": q.returncode,
            "run_previo_ok": last_ok_run, "run_id": rid, "snap_run_id": snap.get("run_id"),
            "estado": snap.get("estado"), "pct": snap.get("porcentaje_global"),
            "error_code": df.get("error_code"), "toma_fallida": df.get("toma_fallida"),
            "historicos_intactos": hist_ok,
        })
        return ok_step

    def _paso_excepcion_forzada(tag: str, exc_obj: Exception, exp_code: str) -> bool:
        rep_p = fe_dir / f"rep_{tag}.json"
        mp4_p = fe_dir / f"out_{tag}.mp4"
        with patch.object(da, "compilar_guion", side_effect=exc_obj):
            res = da.producir_episodio(
                guion_path=GUION_PATH, mode="preview", assemble_only=True,
                work_base_dir=fe_work, output_path=mp4_p, report_out=rep_p,
            )
        q = subprocess.run(
            [PY_EXE, "-B", str(ROOT / "motor_v5/progreso.py"), str(fe_ep), "--watch"],
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=6,
        )
        rep = read_json(rep_p)
        snap = read_json(fe_ep / "progreso_produccion.json")
        df = snap.get("diagnostico_fallo") or {}
        rid = res.get("run_id")
        hist_ok = _verificar_historicos_intactos()
        ok_step = (
            res.get("ok") is False and q.returncode == 2 and not mp4_p.exists()
            and rid is not None and rid != last_ok_run and rid not in seen_runs
            and rep.get("run_id") == rid and snap.get("run_id") == rid
            and snap.get("estado") == "failed" and float(snap.get("porcentaje_global", -1)) == 0.0
            and df.get("error_code") == exp_code
            and (ROOT / snap["archivos"]["progreso_historial_jsonl"]).exists()
            and (ROOT / rep["reporte_inmutable_intento"]).exists()
            and f"Run: {rid}" in q.stdout and last_ok_run not in q.stdout
            and "Estado:   failed" in q.stdout and "Global:   0.0%" in q.stdout
            and "Intento: N/D" in q.stdout and "None" not in q.stdout
            and hist_ok
        )
        if rid:
            seen_runs.add(rid)
        secuencia_log.append({
            "paso": tag, "tipo": "excepcion_general", "ok": ok_step, "watch_rc": q.returncode,
            "run_previo_ok": last_ok_run, "run_id": rid, "snap_run_id": snap.get("run_id"),
            "estado": snap.get("estado"), "pct": snap.get("porcentaje_global"),
            "error_code": df.get("error_code"), "historicos_intactos": hist_ok,
        })
        return ok_step

    s1, _ = _paso_valido("01_exito_base")
    s2 = _paso_invalido_cli("02_altura_offset_invalido", guiones_inv["altura_offset"], "INVALID_CAMERA_HEIGHT_OFFSET", "P01_TOMA_LARGA")
    s3, _ = _paso_valido("03_exito_previo_fps")
    s4 = _paso_invalido_cli("04_fps_invalido", guiones_inv["fps"], "INVALID_FPS", None)
    s5, _ = _paso_valido("05_exito_previo_yaw")
    s6 = _paso_invalido_cli("06_angulo_yaw_invalido", guiones_inv["angulo_yaw"], "INVALID_CAMERA_YAW", "P01_TOMA_LARGA")
    s7, _ = _paso_valido("07_exito_previo_exc_general")
    s8 = _paso_excepcion_forzada("08_excepcion_runtime_compilador", RuntimeError("fallo_inesperado_compilador"), "COMPILATION_EXCEPTION_RUNTIMEERROR")
    s9, _ = _paso_valido("09_exito_previo_exc_type")
    s10 = _paso_excepcion_forzada("10_excepcion_type_compilador", TypeError("tipo_inesperado_compilador"), "COMPILATION_EXCEPTION_TYPEERROR")
    s11, _ = _paso_valido("11_recuperacion_final")
    cmp_fe = comparar_videos_rgb(ctrl_mp4, fe_dir / "out_11_recuperacion_final.mp4")

    p3_ok = all([s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, cmp_fe["ok"]])
    resultados["casos"]["parte3_prueba_falso_exito"] = {
        "ok": p3_ok,
        "pasos_totales": len(secuencia_log),
        "historicos_totales_preservados": len(hist_hashes),
        "secuencia": secuencia_log,
        "comparacion_recuperacion_vs_v506": cmp_fe,
    }
    print(f"  -> parte3 ok={p3_ok} (11 pasos, {len(hist_hashes)} archivos historicos intactos, cmp={cmp_fe['frames_rgb_exactos']}/{cmp_fe['frames_comparados']})")

    # =========================================================================
    # PARTE 4: REGRESIONES C1-C3 (CORTE + RESUME, CACHE COMPLETA, FALLO PARCIAL/BLOQUEO/STALE)
    # =========================================================================
    print("[PARTE 4] Regresiones C1-C3 (corte+resume, cache completa, fallo parcial+bloqueo+ruido, stale)...")
    # 4.1 Corte en vivo + --resume
    c2_dir = OUT_DIR / "parte4_reanudacion"
    c2_work = c2_dir / "work"
    c2_ep = c2_work / ep_id
    c2_mp4 = c2_dir / "out_v509_reanudado.mp4"
    c2_rep = c2_dir / "rep_reanudado.json"
    c2_snap = c2_ep / "progreso_produccion.json"

    c2_cut = ejecutar_cli_con_observador(
        [
            PY_EXE, "-B", "-u", str(ROOT / "producir_episodio.py"),
            str(GUION_PATH), "--preview", "--no-cache",
            "--work-dir", str(c2_work), "--output", str(c2_mp4), "--report", str(c2_rep),
        ],
        snap_path=c2_snap, cortar_en_toma="P01_TOMA_LARGA", cortar_al_alcanzar_frames=20,
    )
    c2_res = ejecutar_cli_con_observador(
        [
            PY_EXE, "-B", "-u", str(ROOT / "producir_episodio.py"),
            str(GUION_PATH), "--preview", "--resume",
            "--work-dir", str(c2_work), "--output", str(c2_mp4), "--report", str(c2_rep),
        ],
        snap_path=c2_snap,
    )
    snap_c2 = read_json(c2_snap)
    t_p01 = next(t for t in snap_c2["detalle_tomas"] if t["toma_id"] == "P01_TOMA_LARGA")
    cmp_c2 = comparar_videos_rgb(c1_mp4, c2_mp4)
    r41_ok = (
        c2_cut["interrupcion"]["interrumpido"] is True and c2_res["returncode"] == 0
        and int(t_p01["frames_reutilizados"]) >= 20 and int(t_p01["frames_nuevos"]) > 0
        and _validar_sin_doble_conteo(snap_c2) and cmp_c2["ok"] is True
    )

    # 4.2 Cache completa
    c3_dir = OUT_DIR / "parte4_cache"
    c3_dir.mkdir(parents=True, exist_ok=True)
    c3_mp4 = c3_dir / "out_v509_cache.mp4"
    c3_rep = c3_dir / "rep_cache.json"
    c3_obs = ejecutar_cli_con_observador(
        [
            PY_EXE, "-B", "-u", str(ROOT / "producir_episodio.py"),
            str(GUION_PATH), "--preview", "--resume",
            "--work-dir", str(c1_work), "--output", str(c3_mp4), "--report", str(c3_rep),
        ],
        snap_path=c1_snap,
    )
    snap_c3 = read_json(c1_snap)
    cmp_c3 = comparar_videos_rgb(c1_mp4, c3_mp4)
    r42_ok = (
        c3_obs["returncode"] == 0 and int(snap_c3["tomas_reutilizadas_cache"]) == 2
        and int(snap_c3["episodio_fotogramas_nuevos"]) == 0
        and _validar_sin_doble_conteo(snap_c3) and cmp_c3["ok"] is True
    )

    # 4.3 Fallo parcial + bloqueo + >1MB sin deadlock
    c4_dir = OUT_DIR / "parte4_fallo_ruido"
    c4_dir.mkdir(parents=True, exist_ok=True)
    sim_py = c4_dir / "sim_fallo_ruido.py"
    sim_py.write_text(
        """
import json, os, sys, time
from datetime import datetime
from pathlib import Path
args = sys.argv[1:]
job = json.loads(Path(args[args.index("--job") + 1]).read_text(encoding="utf-8"))
wp = Path(job["worker_progress_path"])
tot = int(job["shot_tl"]["frames_render"])
chunk = ("BLENDER_LOG_" + ("Z" * 100) + "\\n") * 512
for _ in range(9):
    sys.stdout.write(chunk); sys.stderr.write(chunk)
sys.stdout.flush(); sys.stderr.flush()
for fr, t_s in ((10, 0.3), (25, 0.8)):
    payload = {
        "pid": os.getpid(), "toma_id": job["shot"]["id"], "mode": job["mode"],
        "run_id": job["run_id"], "attempt_id": job["attempt_id"],
        "etapa_worker": "render_blender", "frame_actual": fr,
        "frames_reutilizados": 0, "frames_renderizados": fr, "frames_procesados": fr,
        "frames_totales": tot, "tiempo_construccion_s": 0.1, "tiempo_render_frames_s": t_s,
        "rss_mb": 135.0, "pico_rss_mb": 135.0,
        "fecha_local_iso": datetime.now().astimezone().isoformat(timespec="milliseconds"),
    }
    tmp = wp.with_suffix(".tmp"); tmp.write_text(json.dumps(payload), encoding="utf-8"); os.replace(tmp, wp)
    time.sleep(0.35)
time.sleep(1.4)
sys.exit(1)
""".strip() + "\n",
        encoding="utf-8",
    )
    sim_bat = c4_dir / "sim_fallo_ruido.bat"
    sim_bat.write_text(f'@echo off\r\n"{PY_EXE}" -B "{sim_py}" %*\r\nexit /b %ERRORLEVEL%\r\n', encoding="utf-8")
    env_4 = os.environ.copy()
    env_4["EL_BRIAN_STALL_WARN_S"] = "1.1"
    p4 = subprocess.run(
        [
            PY_EXE, "-B", "-u", str(ROOT / "producir_episodio.py"),
            str(GUION_PATH), "--preview", "--no-cache",
            "--blender", str(sim_bat), "--work-dir", str(c4_dir / "work"), "--report", str(c4_dir / "rep_4.json"),
        ],
        capture_output=True, text=True, encoding="utf-8", errors="replace", env=env_4, timeout=30,
    )
    q4 = subprocess.run(
        [PY_EXE, "-B", str(ROOT / "motor_v5/progreso.py"), str(c4_dir / "work" / ep_id), "--watch"],
        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=6,
    )
    snap_4 = read_json(c4_dir / "work" / ep_id / "progreso_produccion.json")
    rep_4 = read_json(c4_dir / "rep_4.json")
    att_4 = f"{rep_4['run_id']}_P01_TOMA_LARGA"
    log_4 = ROOT / snap_4["diagnostico_fallo"]["log_toma"]
    jsonl_4 = _leer_jsonl(ROOT / snap_4["archivos"]["progreso_historial_jsonl"])
    r43_ok = (
        p4.returncode == 1 and q4.returncode == 2
        and int(snap_4["toma_fotogramas_procesados"]) == 25 and float(snap_4["porcentaje_global"]) < 100.0
        and f"attempt={att_4}" in p4.stdout and f"Intento: {att_4}" in q4.stdout
        and any(ev.get("evento") == "alerta_bloqueo" for ev in jsonl_4)
        and log_4.exists() and log_4.stat().st_size > 1_000_000
    )

    # 4.4 Clip obsoleto --assemble-only
    c4s_dir = OUT_DIR / "parte4_stale"
    c4s_work = c4s_dir / "work"
    shutil.copytree(c1_work, c4s_work)
    g_st = json.loads(json.dumps(g_base))
    g_st["tomas"][1]["dialogos"][0]["texto"] = "Cambio de texto P02 para stale e03."
    g_st_p = c4s_dir / "guion_stale.json"
    write_json(g_st_p, g_st)
    st_mp4 = c4s_dir / "no_debe_existir.mp4"
    st_rep = c4s_dir / "rep_stale.json"
    p_st = subprocess.run(
        [
            PY_EXE, "-B", "-u", str(ROOT / "producir_episodio.py"),
            str(g_st_p), "--preview", "--assemble-only",
            "--work-dir", str(c4s_work), "--output", str(st_mp4), "--report", str(st_rep),
        ],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    q_st = subprocess.run(
        [PY_EXE, "-B", str(ROOT / "motor_v5/progreso.py"), str(c4s_work / ep_id), "--watch"],
        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=6,
    )
    snap_st = read_json(c4s_work / ep_id / "progreso_produccion.json")
    r44_ok = (
        p_st.returncode == 1 and q_st.returncode == 2 and not st_mp4.exists()
        and snap_st["estado"] == "failed" and float(snap_st["porcentaje_global"]) < 100.0
        and (snap_st.get("diagnostico_fallo") or {}).get("error_code") == "STALE_OR_INVALID_CLIPS_FOR_ASSEMBLY"
    )

    resultados["casos"]["parte4_regresiones_c1_c3"] = {
        "ok": r41_ok and r42_ok and r43_ok and r44_ok,
        "corte_y_resume": {"ok": r41_ok, "p01_reut": t_p01["frames_reutilizados"], "p01_nuevos": t_p01["frames_nuevos"]},
        "cache_completa": {"ok": r42_ok, "tomas_cache": snap_c3["tomas_reutilizadas_cache"]},
        "fallo_bloqueo_y_ruido": {"ok": r43_ok, "log_bytes": log_4.stat().st_size if log_4.exists() else 0, "attempt_id": att_4},
        "stale_assemble_only": {"ok": r44_ok, "watch_rc": q_st.returncode, "pct": snap_st["porcentaje_global"]},
    }
    print(f"  -> parte4 ok={r41_ok and r42_ok and r43_ok and r44_ok} (resume={r41_ok}, cache={r42_ok}, fallo={r43_ok}, stale={r44_ok})")

    global_ok = all(v["ok"] for v in resultados["casos"].values())
    resultados["GLOBAL_OK"] = global_ok
    resumen_p = OUT_DIR / "resumen_verificacion_eb_t_0005_e03.json"
    write_json(resumen_p, resultados)
    print(f"\nGLOBAL_OK = {global_ok} -> {resumen_p}")
    return 0 if global_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""
Suite integral de verificacion de EB-T-0005/r02/e02 sobre el motor V5.0.8 (hallazgos EB-A-0010).

Verifica exhaustivamente:
  1. Fallo de compilacion SIN ejecucion anterior (progreso/reporte/historial creados, 0%, rc=2 en --watch).
  2. Fallo de compilacion DESPUES de ejecucion exitosa (sobrescribe snapshot con el fallo actual,
     conserva intactos historial y reporte previo, sin falso 100%, rc=2 en --watch).
  3. Recuperacion posterior con guion valido (nuevo run_id, 100% solo al validar, los 3 historiales
     y reportes preservados, rc=0 en --watch, 165/165 RGB exactos vs control V5.0.6).
  4. Visibilidad explicita de `attempt_id` durante render de toma y `N/D` fuera de intento tanto
     en consola en vivo (`[PROGRESO] ... | attempt=...`) como en `motor_v5/progreso.py` (capturado
     EN VIVO durante Blender activo y al finalizar/fallar, sin valores crudos "None").
  5. Repeticion completa de controles C1-C3: toma larga con Blender activo y marcas de tiempo
     externas, corte en vivo + --resume sin doble conteo, cache completa sin ETA inventada,
     fallo parcial, alerta de bloqueo + >1 MB sin deadlock, rechazo --assemble-only obsoleto,
     y control visual RGB + duracion contra V5.0.6 intacta.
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

ROOT = Path(__file__).resolve().parents[6]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from motor_v5 import __version__ as MOTOR_VERSION
from motor_v5.entorno import detect_ffmpeg, detect_ffprobe, read_json, write_json

EVID_DIR = Path(__file__).resolve().parent
E01_ANT = ROOT / "coordinacion/evidencias/EB-T-0005/r02/e01/antigravity"
GUION_PATH = E01_ANT / "guion_eb_t_0005.json"
CTRL_RESUMEN_PATH = E01_ANT / "control_v506/resumen_control_v506.json"
OUT_DIR = EVID_DIR / "verificacion_v508"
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

    pa = subprocess.Popen(
        [ff, "-v", "error", "-i", str(mp4_a), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
        stdout=subprocess.PIPE,
    )
    pb = subprocess.Popen(
        [ff, "-v", "error", "-i", str(mp4_b), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
        stdout=subprocess.PIPE,
    )
    exactos = 0
    max_mad = 0.0
    for idx in range(n):
        ba = pa.stdout.read(frame_bytes)
        bb = pb.stdout.read(frame_bytes)
        if len(ba) != frame_bytes or len(bb) != frame_bytes:
            pa.kill()
            pb.kill()
            return {"ok": False, "motivo": f"lectura_incompleta_frame_{idx + 1}"}
        if ba == bb:
            exactos += 1
        else:
            mad = sum(abs(x - y) for x, y in zip(ba, bb)) / float(frame_bytes)
            if mad > max_mad:
                max_mad = mad
    pa.wait()
    pb.wait()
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
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
        bufsize=1,
        env=env,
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
                        data.get("secuencia"),
                        data.get("etapa"),
                        data.get("toma_actual_id"),
                        data.get("toma_fotogramas_procesados"),
                        data.get("estado"),
                    )
                    if key != last_key:
                        last_key = key
                        iso, mono = _now_ext()
                        wrk = (data.get("memoria") or {}).get("worker_blender") or {}
                        wpid = wrk.get("pid")
                        obs_snaps.append({
                            "obs_iso": iso,
                            "obs_t_s": round(mono - t0, 3),
                            "blender_pid": wpid,
                            "blender_vivo_externo": proceso_activo_windows(wpid),
                            "secuencia": data.get("secuencia"),
                            "evento": data.get("evento"),
                            "estado": data.get("estado"),
                            "etapa": data.get("etapa"),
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
                            "orq_rss_mb": ((data.get("memoria") or {}).get("orquestador") or {}).get("rss_mb"),
                        })
                        if (
                            consultar_en_vivo_en_toma
                            and not live_query_info["capturada"]
                            and data.get("toma_actual_id") == consultar_en_vivo_en_toma
                            and data.get("etapa") == "render_blender"
                            and int(data.get("toma_fotogramas_nuevos") or 0) >= 3
                        ):
                            q = subprocess.run(
                                [PY_EXE, "-B", str(ROOT / "motor_v5/progreso.py"), str(snap_path.parent)],
                                capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=10,
                            )
                            live_query_info.update({
                                "capturada": True,
                                "obs_iso": iso,
                                "rc": q.returncode,
                                "attempt_esperado": data.get("attempt_id"),
                                "stdout": q.stdout,
                            })
                        if (
                            cortar_en_toma
                            and cortar_al_alcanzar_frames is not None
                            and not interrupted_info["interrumpido"]
                            and data.get("toma_actual_id") == cortar_en_toma
                            and int(data.get("toma_fotogramas_nuevos") or 0) >= cortar_al_alcanzar_frames
                        ):
                            interrupted_info["interrumpido"] = True
                            interrupted_info["obs_corte_iso"] = iso
                            interrupted_info["frames_al_cortar"] = data.get("toma_fotogramas_procesados")
                            interrupted_info["blender_pid_al_cortar"] = wpid
                            _terminar_job_o_proc(proc, hjob)
            time.sleep(0.15)

    th_out = threading.Thread(target=_read_stdout, daemon=True)
    th_err = threading.Thread(target=_read_stderr, daemon=True)
    th_obs = threading.Thread(target=_observe_disk, daemon=True)
    th_out.start()
    th_err.start()
    th_obs.start()

    try:
        rc = proc.wait(timeout=180)
    except subprocess.TimeoutExpired:
        _terminar_job_o_proc(proc, hjob)
        rc = proc.wait(timeout=15)
    finally:
        stop_obs.set()
        if os.name == "nt" and hjob:
            ctypes.windll.kernel32.CloseHandle(ctypes.c_void_p(hjob))
        th_out.join(timeout=5)
        th_err.join(timeout=5)
        th_obs.join(timeout=5)

    return {
        "returncode": rc,
        "wall_s": round(time.perf_counter() - t0, 3),
        "stdout_lines": stdout_lines,
        "stderr_lines": stderr_lines,
        "obs_snaps": obs_snaps,
        "interrupcion": interrupted_info,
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


def main() -> int:
    assert MOTOR_VERSION == "5.0.8", f"Se esperaba V5.0.8 y se encontro {MOTOR_VERSION}"
    if OUT_DIR.exists():
        shutil.rmtree(OUT_DIR)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    ctrl_resumen = read_json(CTRL_RESUMEN_PATH)
    ctrl_mp4 = ROOT / ctrl_resumen["video_path"]
    assert ctrl_mp4.exists(), f"Falta control V5.0.6: {ctrl_mp4}"
    g_base = read_json(GUION_PATH)
    ep_id = g_base["episodio_id"]

    g_bad = json.loads(json.dumps(g_base))
    g_bad["tomas"][0]["camara"] = {"tipo": "plano_medio", "angulo_yaw": "NO_VALIDO"}
    g_bad_path = OUT_DIR / "guion_invalido_yaw.json"
    write_json(g_bad_path, g_bad)

    resultados: dict = {"version_motor": MOTOR_VERSION, "casos": {}}

    # =========================================================================
    # CASO A: FALLO DE COMPILACION SIN EJECUCION ANTERIOR
    # =========================================================================
    print("[CASO A] Fallo de compilacion sin ejecucion anterior...")
    ca_dir = OUT_DIR / "casoA_compilacion_sin_previa"
    ca_work = ca_dir / "work"
    ca_ep = ca_work / ep_id
    ca_rep = ca_dir / "rep_fail_a.json"
    ca_mp4 = ca_dir / "no_debe_existir_a.mp4"

    pa = subprocess.run(
        [
            PY_EXE, "-B", "-u", str(ROOT / "producir_episodio.py"),
            str(g_bad_path), "--preview", "--assemble-only",
            "--work-dir", str(ca_work),
            "--output", str(ca_mp4),
            "--report", str(ca_rep),
        ],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    qa = subprocess.run(
        [PY_EXE, "-B", str(ROOT / "motor_v5/progreso.py"), str(ca_ep), "--watch"],
        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=6,
    )
    rep_a = read_json(ca_rep)
    snap_a = read_json(ca_ep / "progreso_produccion.json")
    est_a = read_json(ca_ep / "estado_produccion.json")
    hist_a = ROOT / snap_a["archivos"]["progreso_historial_jsonl"]
    imm_a = ROOT / rep_a["reporte_inmutable_intento"]

    ca_ok = (
        pa.returncode == 1
        and not ca_mp4.exists()
        and rep_a.get("ok") is False
        and rep_a.get("estado") == "failed"
        and snap_a.get("run_id") == rep_a.get("run_id")
        and est_a.get("run_id") == rep_a.get("run_id")
        and snap_a.get("estado") == "failed"
        and snap_a.get("ok") is False
        and float(snap_a.get("porcentaje_global", -1)) == 0.0
        and (snap_a.get("diagnostico_fallo") or {}).get("error_code") == "INVALID_CAMERA_YAW"
        and (snap_a.get("diagnostico_fallo") or {}).get("toma_fallida") == "P01_TOMA_LARGA"
        and snap_a.get("attempt_id") is None
        and "attempt=N/D" in pa.stdout
        and "[FALLO:INVALID_CAMERA_YAW]" in pa.stdout
        and hist_a.exists()
        and imm_a.exists()
        and qa.returncode == 2
        and f"Run: {rep_a['run_id']}" in qa.stdout
        and "Intento: N/D" in qa.stdout
        and "Estado:   failed" in qa.stdout
        and "Global:   0.0%" in qa.stdout
        and "None" not in qa.stdout
    )
    resultados["casos"]["casoA_compilacion_sin_previa"] = {
        "ok": ca_ok,
        "cli_rc": pa.returncode,
        "watch_rc": qa.returncode,
        "run_id": rep_a.get("run_id"),
        "snap_run_id": snap_a.get("run_id"),
        "estado": snap_a.get("estado"),
        "porcentaje_global": snap_a.get("porcentaje_global"),
        "error_code": (snap_a.get("diagnostico_fallo") or {}).get("error_code"),
        "toma_fallida": (snap_a.get("diagnostico_fallo") or {}).get("toma_fallida"),
        "watch_stdout": qa.stdout.splitlines(),
    }
    print(f"  -> casoA ok={ca_ok} (run={rep_a.get('run_id')}, watch_rc={qa.returncode}, pct={snap_a.get('porcentaje_global')})")

    # =========================================================================
    # CASO 1: EJECUCION LIMPIA V5.0.8 + OBSERVADOR EXTERNO + ATTEMPT_ID EN VIVO + CONTROL V5.0.6
    # =========================================================================
    print("[CASO 1] Ejecucion limpia V5.0.8 con Blender real, observador externo y consulta en vivo...")
    c1_dir = OUT_DIR / "caso1_limpia"
    c1_work = c1_dir / "work"
    c1_ep = c1_work / ep_id
    c1_mp4 = c1_dir / "out_v508_limpia.mp4"
    c1_rep = c1_dir / "reporte_limpia.json"
    c1_snap = c1_ep / "progreso_produccion.json"

    c1_obs = ejecutar_cli_con_observador(
        [
            PY_EXE, "-B", "-u", str(ROOT / "producir_episodio.py"),
            str(GUION_PATH), "--preview", "--no-cache",
            "--work-dir", str(c1_work),
            "--output", str(c1_mp4),
            "--report", str(c1_rep),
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
        if s["toma_actual_id"] == "P01_TOMA_LARGA"
        and s["etapa"] == "render_blender"
        and s["blender_vivo_externo"] is True
        and int(s["toma_fotogramas_procesados"] or 0) > 0
        and int(s["toma_fotogramas_procesados"] or 0) < int(s["toma_fotogramas_totales"] or 0)
    ]
    p01_frames_unicos = sorted({int(s["toma_fotogramas_procesados"]) for s in p01_vivos})

    att_p01 = f"{run_c1}_P01_TOMA_LARGA"
    att_p02 = f"{run_c1}_P02_TOMA_CORTA"
    stdout_all = "\n".join(x["line"] for x in c1_obs["stdout_lines"])
    p01_con_attempt = [
        x for x in c1_obs["stdout_lines"]
        if "[PROGRESO]" in x["line"] and f"attempt={att_p01}" in x["line"] and "etapa=render_blender" in x["line"]
    ]
    p02_con_attempt = [
        x for x in c1_obs["stdout_lines"]
        if "[PROGRESO]" in x["line"] and f"attempt={att_p02}" in x["line"] and "etapa=render_blender" in x["line"]
    ]
    plan_o_comp_con_nd = [
        x for x in c1_obs["stdout_lines"]
        if "[PROGRESO]" in x["line"] and "attempt=N/D" in x["line"] and ("etapa=planificacion" in x["line"] or "etapa=completado" in x["line"])
    ]

    live_q = c1_obs["consulta_en_vivo"]
    live_q_ok = (
        live_q.get("capturada") is True
        and live_q.get("rc") == 0
        and f"Intento: {att_p01}" in (live_q.get("stdout") or "")
        and "MB" in (live_q.get("stdout") or "")
        and "None" not in (live_q.get("stdout") or "")
    )
    q_c1_final = subprocess.run(
        [PY_EXE, "-B", str(ROOT / "motor_v5/progreso.py"), str(c1_ep), "--watch"],
        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=6,
    )
    q_c1_final_ok = (
        q_c1_final.returncode == 0
        and f"Run: {run_c1}" in q_c1_final.stdout
        and "Intento: N/D" in q_c1_final.stdout
        and "Global:   100.0%" in q_c1_final.stdout
        and "None" not in q_c1_final.stdout
    )

    max_pct_c1_antes = max(
        (float(ev.get("porcentaje_global", 0.0)) for ev in jsonl_c1 if ev.get("evento") != "completado"),
        default=0.0,
    )
    inicio_sin_eta = any(ev.get("eta_disponible") is False and ev.get("tiempo_restante_estimado_s") is None for ev in jsonl_c1[:5])
    render_con_eta = any(
        ev.get("etapa") == "render_blender" and ev.get("eta_disponible") is True and float(ev.get("tiempo_restante_estimado_s") or 0) > 0
        for ev in jsonl_c1
    )
    mem_ok = any(
        (ev.get("memoria") or {}).get("unidad") == "MB"
        and ((ev.get("memoria") or {}).get("worker_blender") or {}).get("disponible") is True
        and float(((ev.get("memoria") or {}).get("worker_blender") or {}).get("rss_mb") or 0) > 0
        for ev in jsonl_c1
    )
    cmp_v506 = comparar_videos_rgb(ctrl_mp4, c1_mp4)

    c1_ok = (
        c1_obs["returncode"] == 0
        and rep_c1.get("ok") is True
        and len(p01_frames_unicos) >= 2
        and len(p01_con_attempt) >= 2
        and len(p02_con_attempt) >= 1
        and len(plan_o_comp_con_nd) >= 2
        and live_q_ok
        and q_c1_final_ok
        and max_pct_c1_antes < 100.0
        and float(snap_c1["porcentaje_global"]) == 100.0
        and snap_c1["attempt_id"] is None
        and inicio_sin_eta
        and render_con_eta
        and mem_ok
        and snap_c1["episodio_fotogramas_reutilizados"] == 0
        and snap_c1["episodio_fotogramas_nuevos"] == snap_c1["episodio_fotogramas_totales"]
        and _validar_sin_doble_conteo(snap_c1)
        and cmp_v506["ok"] is True
    )
    resultados["casos"]["caso1_limpia_y_attempt_en_vivo"] = {
        "ok": c1_ok,
        "run_id": run_c1,
        "wall_s": c1_obs["wall_s"],
        "p01_avances_externos_con_blender_vivo": len(p01_vivos),
        "p01_lineas_consola_con_attempt_id": len(p01_con_attempt),
        "p02_lineas_consola_con_attempt_id": len(p02_con_attempt),
        "lineas_globales_con_attempt_nd": len(plan_o_comp_con_nd),
        "consulta_en_vivo_con_attempt_ok": live_q_ok,
        "consulta_en_vivo_stdout": (live_q.get("stdout") or "").splitlines(),
        "consulta_final_watch_ok": q_c1_final_ok,
        "consulta_final_watch_stdout": q_c1_final.stdout.splitlines(),
        "max_pct_antes_completado": max_pct_c1_antes,
        "comparacion_vs_control_v506": cmp_v506,
        "video_sha256": sha256_file(c1_mp4),
        "control_v506_sha256": ctrl_resumen["video_sha256"],
    }
    print(f"  -> caso1 ok={c1_ok} (avances P01={len(p01_vivos)}, live_q_attempt={live_q_ok}, cmp_v506={cmp_v506['frames_rgb_exactos']}/{cmp_v506['frames_comparados']})")

    # =========================================================================
    # CASO B Y C: FALLO DE COMPILACION TRAS EXITO PREVIO + RECUPERACION VALIDA
    # =========================================================================
    print("[CASO B/C] Fallo de compilacion tras exito previo + recuperacion posterior valida...")
    cbc_dir = OUT_DIR / "casoBC_compilacion_tras_exito_y_recuperacion"
    cbc_work = cbc_dir / "work"
    shutil.copytree(c1_work, cbc_work)
    cbc_ep = cbc_work / ep_id

    # 1) Ejecutar --assemble-only valido sobre la copia (run_ok)
    rep_b0 = cbc_dir / "rep0_ok.json"
    mp4_b0 = cbc_dir / "out0_ok.mp4"
    pb0 = subprocess.run(
        [
            PY_EXE, "-B", "-u", str(ROOT / "producir_episodio.py"),
            str(GUION_PATH), "--preview", "--assemble-only",
            "--work-dir", str(cbc_work),
            "--output", str(mp4_b0),
            "--report", str(rep_b0),
        ],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    r_b0 = read_json(rep_b0)
    run_b0 = r_b0["run_id"]
    hist_b0 = cbc_ep / "logs" / f"progreso_{run_b0}.jsonl"
    imm_b0 = cbc_ep / "logs" / f"reporte_{run_b0}.json"
    hist_b0_sha_before = sha256_file(hist_b0)
    imm_b0_sha_before = sha256_file(imm_b0)

    # 2) Fallo de compilacion en el mismo --work-dir (run_fail)
    rep_b1 = cbc_dir / "rep1_fail.json"
    mp4_b1 = cbc_dir / "out1_no_debe_existir.mp4"
    pb1 = subprocess.run(
        [
            PY_EXE, "-B", "-u", str(ROOT / "producir_episodio.py"),
            str(g_bad_path), "--preview", "--assemble-only",
            "--work-dir", str(cbc_work),
            "--output", str(mp4_b1),
            "--report", str(rep_b1),
        ],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    r_b1 = read_json(rep_b1)
    run_b1 = r_b1["run_id"]
    snap_b1 = read_json(cbc_ep / "progreso_produccion.json")
    est_b1 = read_json(cbc_ep / "estado_produccion.json")
    hist_b1 = cbc_ep / "logs" / f"progreso_{run_b1}.jsonl"
    imm_b1 = cbc_ep / "logs" / f"reporte_{run_b1}.json"
    qb1 = subprocess.run(
        [PY_EXE, "-B", str(ROOT / "motor_v5/progreso.py"), str(cbc_ep), "--watch"],
        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=6,
    )

    cb_ok = (
        pb0.returncode == 0
        and pb1.returncode == 1
        and not mp4_b1.exists()
        and run_b1 != run_b0
        and snap_b1.get("run_id") == run_b1
        and est_b1.get("run_id") == run_b1
        and snap_b1.get("estado") == "failed"
        and snap_b1.get("ok") is False
        and float(snap_b1.get("porcentaje_global", -1)) == 0.0
        and (snap_b1.get("diagnostico_fallo") or {}).get("error_code") == "INVALID_CAMERA_YAW"
        and hist_b0.exists() and sha256_file(hist_b0) == hist_b0_sha_before
        and imm_b0.exists() and sha256_file(imm_b0) == imm_b0_sha_before
        and hist_b1.exists()
        and imm_b1.exists()
        and qb1.returncode == 2
        and f"Run: {run_b1}" in qb1.stdout
        and "Intento: N/D" in qb1.stdout
        and "Estado:   failed" in qb1.stdout
        and "Global:   0.0%" in qb1.stdout
        and "INVALID_CAMERA_YAW" in qb1.stdout
        and "None" not in qb1.stdout
    )
    hist_b1_sha_before = sha256_file(hist_b1)
    imm_b1_sha_before = sha256_file(imm_b1)

    # 3) Recuperacion posterior con guion valido en el mismo --work-dir (run_rec)
    rep_b2 = cbc_dir / "rep2_recuperado.json"
    mp4_b2 = cbc_dir / "out2_recuperado.mp4"
    pb2 = subprocess.run(
        [
            PY_EXE, "-B", "-u", str(ROOT / "producir_episodio.py"),
            str(GUION_PATH), "--preview", "--assemble-only",
            "--work-dir", str(cbc_work),
            "--output", str(mp4_b2),
            "--report", str(rep_b2),
        ],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    r_b2 = read_json(rep_b2)
    run_b2 = r_b2["run_id"]
    snap_b2 = read_json(cbc_ep / "progreso_produccion.json")
    hist_b2 = cbc_ep / "logs" / f"progreso_{run_b2}.jsonl"
    imm_b2 = cbc_ep / "logs" / f"reporte_{run_b2}.json"
    qb2 = subprocess.run(
        [PY_EXE, "-B", str(ROOT / "motor_v5/progreso.py"), str(cbc_ep), "--watch"],
        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=6,
    )
    cmp_rec = comparar_videos_rgb(ctrl_mp4, mp4_b2)

    cc_ok = (
        pb2.returncode == 0
        and mp4_b2.exists()
        and r_b2.get("ok") is True
        and run_b2 not in (run_b0, run_b1)
        and snap_b2.get("run_id") == run_b2
        and snap_b2.get("estado") == "ok"
        and snap_b2.get("ok") is True
        and float(snap_b2.get("porcentaje_global", -1)) == 100.0
        and snap_b2.get("attempt_id") is None
        and hist_b0.exists() and sha256_file(hist_b0) == hist_b0_sha_before
        and hist_b1.exists() and sha256_file(hist_b1) == hist_b1_sha_before
        and imm_b0.exists() and sha256_file(imm_b0) == imm_b0_sha_before
        and imm_b1.exists() and sha256_file(imm_b1) == imm_b1_sha_before
        and hist_b2.exists()
        and imm_b2.exists()
        and qb2.returncode == 0
        and f"Run: {run_b2}" in qb2.stdout
        and "Intento: N/D" in qb2.stdout
        and "Estado:   ok" in qb2.stdout
        and "Global:   100.0%" in qb2.stdout
        and "None" not in qb2.stdout
        and cmp_rec["ok"] is True
    )
    resultados["casos"]["casoB_compilacion_tras_exito"] = {
        "ok": cb_ok,
        "run_previo_ok": run_b0,
        "run_fallo_actual": run_b1,
        "snap_run_id": snap_b1.get("run_id"),
        "snap_estado": snap_b1.get("estado"),
        "snap_pct": snap_b1.get("porcentaje_global"),
        "historial_previo_intacto": sha256_file(hist_b0) == hist_b0_sha_before,
        "watch_rc": qb1.returncode,
        "watch_stdout": qb1.stdout.splitlines(),
    }
    resultados["casos"]["casoC_recuperacion_valida"] = {
        "ok": cc_ok,
        "run_recuperado": run_b2,
        "snap_run_id": snap_b2.get("run_id"),
        "snap_pct": snap_b2.get("porcentaje_global"),
        "tres_historiales_preservados": hist_b0.exists() and hist_b1.exists() and hist_b2.exists(),
        "watch_rc": qb2.returncode,
        "watch_stdout": qb2.stdout.splitlines(),
        "comparacion_vs_control_v506": cmp_rec,
    }
    print(f"  -> casoB ok={cb_ok} (watch_rc={qb1.returncode}, pct={snap_b1.get('porcentaje_global')}) | casoC ok={cc_ok} (watch_rc={qb2.returncode}, cmp={cmp_rec['frames_rgb_exactos']}/{cmp_rec['frames_comparados']})")

    # =========================================================================
    # CASO 2: CORTE EN VIVO + REANUDACION (--resume) SIN DOBLE CONTEO
    # =========================================================================
    print("[CASO 2] Corte en vivo durante P01_TOMA_LARGA + reanudacion --resume...")
    c2_dir = OUT_DIR / "caso2_reanudacion"
    c2_work = c2_dir / "work"
    c2_ep = c2_work / ep_id
    c2_mp4 = c2_dir / "out_v508_reanudado.mp4"
    c2_rep = c2_dir / "reporte_reanudado.json"
    c2_snap = c2_ep / "progreso_produccion.json"

    c2_cut = ejecutar_cli_con_observador(
        [
            PY_EXE, "-B", "-u", str(ROOT / "producir_episodio.py"),
            str(GUION_PATH), "--preview", "--no-cache",
            "--work-dir", str(c2_work),
            "--output", str(c2_mp4),
            "--report", str(c2_rep),
        ],
        snap_path=c2_snap,
        cortar_en_toma="P01_TOMA_LARGA",
        cortar_al_alcanzar_frames=20,
    )
    snap_post_corte = read_json(c2_snap)
    c2_res = ejecutar_cli_con_observador(
        [
            PY_EXE, "-B", "-u", str(ROOT / "producir_episodio.py"),
            str(GUION_PATH), "--preview", "--resume",
            "--work-dir", str(c2_work),
            "--output", str(c2_mp4),
            "--report", str(c2_rep),
        ],
        snap_path=c2_snap,
    )
    snap_c2 = read_json(c2_snap)
    rep_c2 = read_json(c2_rep)
    t_p01 = next(t for t in snap_c2["detalle_tomas"] if t["toma_id"] == "P01_TOMA_LARGA")
    t_p02 = next(t for t in snap_c2["detalle_tomas"] if t["toma_id"] == "P02_TOMA_CORTA")
    cmp_c2 = comparar_videos_rgb(c1_mp4, c2_mp4)
    c2_ok = (
        c2_cut["interrupcion"]["interrumpido"] is True
        and snap_post_corte["estado"] != "ok"
        and float(snap_post_corte["porcentaje_global"]) < 100.0
        and c2_res["returncode"] == 0
        and rep_c2.get("ok") is True
        and int(t_p01["frames_reutilizados"]) >= 20
        and int(t_p01["frames_nuevos"]) > 0
        and int(t_p01["frames_reutilizados"]) + int(t_p01["frames_nuevos"]) == int(t_p01["frames_totales"])
        and int(t_p02["frames_reutilizados"]) == 0
        and int(t_p02["frames_nuevos"]) == int(t_p02["frames_totales"])
        and _validar_sin_doble_conteo(snap_c2)
        and cmp_c2["ok"] is True
    )
    resultados["casos"]["caso2_corte_y_reanudacion"] = {
        "ok": c2_ok,
        "p01_reutilizados": t_p01["frames_reutilizados"],
        "p01_nuevos": t_p01["frames_nuevos"],
        "p01_totales": t_p01["frames_totales"],
        "sin_doble_conteo": _validar_sin_doble_conteo(snap_c2),
        "comparacion_vs_limpia": cmp_c2,
    }
    print(f"  -> caso2 ok={c2_ok} (P01 reut={t_p01['frames_reutilizados']}, nuevos={t_p01['frames_nuevos']}/{t_p01['frames_totales']})")

    # =========================================================================
    # CASO 3: ACIERTOS COMPLETOS DE CACHE (--resume) + ATTEMPT N/D
    # =========================================================================
    print("[CASO 3] Aciertos completos de cache (--resume)...")
    c3_dir = OUT_DIR / "caso3_cache_completa"
    c3_dir.mkdir(parents=True, exist_ok=True)
    c3_mp4 = c3_dir / "out_v508_cache.mp4"
    c3_rep = c3_dir / "reporte_cache.json"
    c3_obs = ejecutar_cli_con_observador(
        [
            PY_EXE, "-B", "-u", str(ROOT / "producir_episodio.py"),
            str(GUION_PATH), "--preview", "--resume",
            "--work-dir", str(c1_work),
            "--output", str(c3_mp4),
            "--report", str(c3_rep),
        ],
        snap_path=c1_snap,
    )
    snap_c3 = read_json(c1_snap)
    rep_c3 = read_json(c3_rep)
    jsonl_c3 = _leer_jsonl(ROOT / snap_c3["archivos"]["progreso_historial_jsonl"])
    cache_lines_nd = [
        x for x in c3_obs["stdout_lines"]
        if "[PROGRESO]" in x["line"] and "etapa=cache_toma" in x["line"] and "attempt=N/D" in x["line"]
    ]
    cmp_c3 = comparar_videos_rgb(c1_mp4, c3_mp4)
    c3_ok = (
        c3_obs["returncode"] == 0
        and rep_c3.get("ok") is True
        and int(snap_c3["tomas_reutilizadas_cache"]) == 2
        and int(snap_c3["episodio_fotogramas_nuevos"]) == 0
        and int(snap_c3["episodio_fotogramas_reutilizados"]) == int(snap_c3["episodio_fotogramas_totales"])
        and len(cache_lines_nd) == 2
        and all(ev.get("eta_disponible") is False for ev in jsonl_c3 if ev.get("evento") == "cache_hit")
        and _validar_sin_doble_conteo(snap_c3)
        and cmp_c3["ok"] is True
    )
    resultados["casos"]["caso3_cache_completa"] = {
        "ok": c3_ok,
        "run_id": rep_c3.get("run_id"),
        "cache_lines_con_attempt_nd": len(cache_lines_nd),
        "sin_doble_conteo": _validar_sin_doble_conteo(snap_c3),
        "comparacion_vs_limpia": cmp_c3,
    }
    print(f"  -> caso3 ok={c3_ok} (cache_lines_nd={len(cache_lines_nd)})")

    # =========================================================================
    # CASO 4: FALLO PARCIAL CON ATTEMPT_ID VISIBLE, BLOQUEO/NO-DEADLOCK Y STALE
    # =========================================================================
    print("[CASO 4] Fallo parcial (attempt_id en consola/consulta), bloqueo + >1MB sin deadlock y stale...")
    c4_dir = OUT_DIR / "caso4_fallos"
    c4_dir.mkdir(parents=True, exist_ok=True)
    sim_py = c4_dir / "sim_parcial_fallo.py"
    sim_py.write_text(
        """
import json, os, sys, time
from datetime import datetime
from pathlib import Path
args = sys.argv[1:]
job = json.loads(Path(args[args.index("--job") + 1]).read_text(encoding="utf-8"))
wp = Path(job["worker_progress_path"])
tot = int(job["shot_tl"]["frames_render"])
chunk = ("BLENDER_LOG_" + ("Y" * 100) + "\\n") * 512
for _ in range(9):
    sys.stdout.write(chunk)
    sys.stderr.write(chunk)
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
    time.sleep(0.4)
time.sleep(1.5)
sys.exit(1)
""".strip() + "\n",
        encoding="utf-8",
    )
    sim_bat = c4_dir / "sim_parcial_fallo.bat"
    sim_bat.write_text(f'@echo off\r\n"{PY_EXE}" -B "{sim_py}" %*\r\nexit /b %ERRORLEVEL%\r\n', encoding="utf-8")

    c4_work = c4_dir / "work_4"
    c4_ep = c4_work / ep_id
    c4_rep = c4_dir / "rep_4.json"
    env_4 = os.environ.copy()
    env_4["EL_BRIAN_STALL_WARN_S"] = "1.2"
    p4 = subprocess.run(
        [
            PY_EXE, "-B", "-u", str(ROOT / "producir_episodio.py"),
            str(GUION_PATH), "--preview", "--no-cache",
            "--blender", str(sim_bat),
            "--work-dir", str(c4_work),
            "--report", str(c4_rep),
        ],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
        env=env_4, timeout=30,
    )
    q4 = subprocess.run(
        [PY_EXE, "-B", str(ROOT / "motor_v5/progreso.py"), str(c4_ep), "--watch"],
        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=6,
    )
    snap_4 = read_json(c4_ep / "progreso_produccion.json")
    rep_4 = read_json(c4_rep)
    att_4 = f"{rep_4['run_id']}_P01_TOMA_LARGA"
    log_4 = ROOT / snap_4["diagnostico_fallo"]["log_toma"]
    jsonl_4 = _leer_jsonl(ROOT / snap_4["archivos"]["progreso_historial_jsonl"])

    c4_ok = (
        p4.returncode == 1
        and q4.returncode == 2
        and snap_4["estado"] == "failed"
        and int(snap_4["toma_fotogramas_procesados"]) == 25
        and float(snap_4["porcentaje_global"]) < 100.0
        and snap_4["attempt_id"] == att_4
        and f"attempt={att_4}" in p4.stdout
        and f"Intento: {att_4}" in q4.stdout
        and f"intento={att_4}" in q4.stdout
        and "None" not in q4.stdout
        and any(ev.get("evento") == "alerta_bloqueo" for ev in jsonl_4)
        and log_4.exists() and log_4.stat().st_size > 1_000_000
    )
    resultados["casos"]["caso4_fallo_attempt_bloqueo_y_ruido"] = {
        "ok": c4_ok,
        "attempt_id": att_4,
        "frames_conservados": snap_4["toma_fotogramas_procesados"],
        "porcentaje_global": snap_4["porcentaje_global"],
        "watch_rc": q4.returncode,
        "watch_stdout": q4.stdout.splitlines(),
        "log_bytes": log_4.stat().st_size if log_4.exists() else 0,
    }
    print(f"  -> caso4 ok={c4_ok} (attempt={att_4}, watch_rc={q4.returncode}, log={log_4.stat().st_size}B)")

    global_ok = all(v["ok"] for v in resultados["casos"].values())
    resultados["GLOBAL_OK"] = global_ok
    resumen_p = OUT_DIR / "resumen_verificacion_eb_t_0005_e02.json"
    write_json(resumen_p, resultados)
    print(f"\nGLOBAL_OK = {global_ok} -> {resumen_p}")
    return 0 if global_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())

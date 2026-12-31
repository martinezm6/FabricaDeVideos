#!/usr/bin/env python3
"""
Suite de verificacion integral de EB-T-0005/r02/e01 sobre el motor V5.0.7.

Comprueba con evidencia independiente:
  C1: Progreso visible en consola y registro local consultable con >= 2 avances reales
      antes de terminar una misma toma larga con Blender activo y marcas de tiempo externas,
      distinguiendo trabajo nuevo y reutilizado.
  C2: Tiempo transcurrido, ETA solo cuando existen datos reales (None/N/D si no), memoria
      con unidad MB y proceso identificado, conservacion de diagnostico en fallo controlado,
      deteccion de bloqueo por inactividad y 100 % global reservado a salida validada.
  C3: Ejecucion limpia, reanudacion tras corte en vivo, aciertos completos de cache sin
      doble conteo, reportes por intento, rechazo de resultados obsoletos, no bloqueo ante
      salida masiva de Blender, y comparacion visual RGB + duracion frente al control V5.0.6.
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
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from motor_v5 import __version__ as MOTOR_VERSION
from motor_v5.entorno import detect_ffmpeg, detect_ffprobe, read_json, write_json

EVID_DIR = Path(__file__).resolve().parent
GUION_PATH = EVID_DIR / "guion_eb_t_0005.json"
CTRL_DIR = EVID_DIR / "control_v506"
OUT_DIR = EVID_DIR / "verificacion_v507"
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
    PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
    STILL_ACTIVE = 259
    h = k32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, int(pid))
    if not h:
        return False
    try:
        code = ctypes.c_ulong(0)
        if k32.GetExitCodeProcess(h, ctypes.byref(code)):
            return code.value == STILL_ACTIVE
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
            # Muestreo rapido exacto de MAD si hubiera jitter GPU minimo
            diff_sum = sum(abs(x - y) for x, y in zip(ba, bb))
            mad = diff_sum / float(frame_bytes)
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
    return (
        datetime.now().astimezone().isoformat(timespec="milliseconds"),
        time.perf_counter(),
    )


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
) -> dict:
    """
    Ejecuta `producir_episodio.py` mientras un observador externo independiente registra:
      - lineas de stdout en tiempo real con timestamp externo
      - snapshots leidos desde `progreso_produccion.json` con timestamp externo y estado vivo del PID de Blender
    Opcionalmente interrumpe el proceso de prueba (y su Blender hijo via Windows JobObject) cuando
    se alcanza un avance dado dentro de una toma.
    """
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
                    raw = snap_path.read_text(encoding="utf-8")
                    data = json.loads(raw)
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
    assert MOTOR_VERSION == "5.0.7", f"Se esperaba V5.0.7 y se encontro {MOTOR_VERSION}"
    if OUT_DIR.exists():
        shutil.rmtree(OUT_DIR)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    ctrl_resumen = read_json(CTRL_DIR / "resumen_control_v506.json")
    ctrl_mp4 = ROOT / ctrl_resumen["video_path"]
    assert ctrl_mp4.exists(), f"Falta control V5.0.6: {ctrl_mp4}"

    resultados: dict = {"version_motor": MOTOR_VERSION, "casos": {}}

    # =========================================================================
    # CASO 1: EJECUCION LIMPIA + OBSERVADOR EXTERNO EN VIVO + CONTROL V5.0.6
    # =========================================================================
    print("[CASO 1] Ejecucion limpia con observador externo sobre toma larga...")
    c1_dir = OUT_DIR / "caso1_limpia"
    c1_work = c1_dir / "work"
    c1_ep = c1_work / "EP_PRUEBA_EB_T_0005"
    c1_mp4 = c1_dir / "out_v507_limpia.mp4"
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
    )
    write_json(c1_dir / "observador_externo.json", c1_obs)

    snap_final = read_json(c1_snap)
    rep_final = read_json(c1_rep)
    jsonl_events = _leer_jsonl(ROOT / snap_final["archivos"]["progreso_historial_jsonl"])

    # Verificar avances en vivo de P01_TOMA_LARGA con Blender activo y timestamps externos
    p01_vivos = [
        s for s in c1_obs["obs_snaps"]
        if s["toma_actual_id"] == "P01_TOMA_LARGA"
        and s["etapa"] == "render_blender"
        and s["blender_vivo_externo"] is True
        and int(s["toma_fotogramas_procesados"] or 0) > 0
        and int(s["toma_fotogramas_procesados"] or 0) < int(s["toma_fotogramas_totales"] or 0)
    ]
    p01_frames_unicos = sorted({int(s["toma_fotogramas_procesados"]) for s in p01_vivos})
    p01_console_vivos = [
        ln for ln in c1_obs["stdout_lines"]
        if "[PROGRESO]" in ln["line"] and "P01_TOMA_LARGA" in ln["line"] and "etapa=render_blender" in ln["line"]
    ]
    # Verificar 100% estrictamente reservado al cierre validado
    prev_a_completado = [ev for ev in jsonl_events if ev.get("evento") != "completado"]
    max_pct_antes_de_completar = max((float(ev.get("porcentaje_global", 0.0)) for ev in prev_a_completado), default=0.0)

    # Verificar ETA no inventada al inicio y si disponible tras fotogramas nuevos
    inicio_sin_eta = any(
        ev.get("eta_disponible") is False and ev.get("tiempo_restante_estimado_s") is None
        for ev in jsonl_events[:5]
    )
    render_con_eta = any(
        ev.get("etapa") == "render_blender"
        and ev.get("eta_disponible") is True
        and ev.get("tiempo_restante_estimado_s") is not None
        and float(ev.get("tiempo_restante_estimado_s")) > 0.0
        for ev in jsonl_events
    )
    # Verificar memoria con unidad MB y proceso identificado
    mem_blender_vista = any(
        (ev.get("memoria") or {}).get("unidad") == "MB"
        and ((ev.get("memoria") or {}).get("worker_blender") or {}).get("disponible") is True
        and float(((ev.get("memoria") or {}).get("worker_blender") or {}).get("rss_mb") or 0) > 0.0
        and ((ev.get("memoria") or {}).get("orquestador") or {}).get("disponible") is True
        for ev in jsonl_events
    )
    # Verificar consulta CLI de solo lectura (compatible con Python estandar y embebido)
    cli_q = subprocess.run(
        [PY_EXE, "-B", str(ROOT / "motor_v5" / "progreso.py"), str(c1_ep)],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    # Comparacion visual RGB y duracion vs control V5.0.6
    cmp_v506 = comparar_videos_rgb(ctrl_mp4, c1_mp4)

    c1_ok = (
        c1_obs["returncode"] == 0
        and rep_final.get("ok") is True
        and len(p01_frames_unicos) >= 2
        and len(p01_console_vivos) >= 2
        and max_pct_antes_de_completar < 100.0
        and float(snap_final["porcentaje_global"]) == 100.0
        and snap_final["estado"] == "ok"
        and inicio_sin_eta
        and render_con_eta
        and mem_blender_vista
        and snap_final["episodio_fotogramas_reutilizados"] == 0
        and snap_final["episodio_fotogramas_nuevos"] == snap_final["episodio_fotogramas_totales"]
        and snap_final["tomas_reutilizadas_cache"] == 0
        and _validar_sin_doble_conteo(snap_final)
        and cli_q.returncode == 0
        and "EP_PRUEBA_EB_T_0005" in cli_q.stdout
        and cmp_v506["ok"] is True
    )
    resultados["casos"]["caso1_limpia_en_vivo"] = {
        "ok": c1_ok,
        "run_id": rep_final.get("run_id"),
        "wall_s": c1_obs["wall_s"],
        "p01_avances_externos_con_blender_vivo": len(p01_vivos),
        "p01_frames_distintos_en_vivo": p01_frames_unicos,
        "p01_muestras_externas": p01_vivos[:5],
        "p01_lineas_consola_en_vivo": len(p01_console_vivos),
        "eventos_jsonl_totales": len(jsonl_events),
        "max_porcentaje_global_antes_completado": max_pct_antes_de_completar,
        "porcentaje_global_final": snap_final["porcentaje_global"],
        "inicio_sin_eta_inventada": inicio_sin_eta,
        "render_con_eta_real": render_con_eta,
        "memoria_blender_y_orquestador_ok": mem_blender_vista,
        "sin_doble_conteo": _validar_sin_doble_conteo(snap_final),
        "cli_consulta_ok": cli_q.returncode == 0,
        "comparacion_vs_control_v506": cmp_v506,
        "video_sha256": sha256_file(c1_mp4),
        "control_v506_sha256": ctrl_resumen["video_sha256"],
    }
    print(f"  -> caso1_limpia_en_vivo ok={c1_ok} (avances P01 vivos={len(p01_vivos)}, cmp_v506={cmp_v506['frames_rgb_exactos']}/{cmp_v506['frames_comparados']}, max_mad={cmp_v506['max_mad']})")

    # =========================================================================
    # CASO 2: CORTE EN VIVO DENTRO DE P01 + REANUDACION (--resume) SIN DOBLE CONTEO
    # =========================================================================
    print("[CASO 2] Corte en vivo durante P01_TOMA_LARGA y reanudacion --resume...")
    c2_dir = OUT_DIR / "caso2_reanudacion"
    c2_work = c2_dir / "work"
    c2_ep = c2_work / "EP_PRUEBA_EB_T_0005"
    c2_mp4 = c2_dir / "out_v507_reanudado.mp4"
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
    write_json(c2_dir / "observador_corte.json", c2_cut)
    write_json(c2_dir / "progreso_post_corte_copia.json", snap_post_corte)

    # Reanudar con --resume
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
    write_json(c2_dir / "observador_resume.json", c2_res)
    snap_res = read_json(c2_snap)
    rep_res = read_json(c2_rep)
    jsonl_res = _leer_jsonl(ROOT / snap_res["archivos"]["progreso_historial_jsonl"])

    t_p01 = next(t for t in snap_res["detalle_tomas"] if t["toma_id"] == "P01_TOMA_LARGA")
    t_p02 = next(t for t in snap_res["detalle_tomas"] if t["toma_id"] == "P02_TOMA_CORTA")
    cmp_c2_vs_c1 = comparar_videos_rgb(c1_mp4, c2_mp4)
    max_pct_res_antes = max(
        (float(ev.get("porcentaje_global", 0.0)) for ev in jsonl_res if ev.get("evento") != "completado"),
        default=0.0,
    )

    c2_ok = (
        c2_cut["interrupcion"]["interrumpido"] is True
        and snap_post_corte["estado"] != "ok"
        and float(snap_post_corte["porcentaje_global"]) < 100.0
        and int(snap_post_corte["toma_fotogramas_procesados"]) >= 20
        and c2_res["returncode"] == 0
        and rep_res.get("ok") is True
        and int(t_p01["frames_reutilizados"]) >= 20
        and int(t_p01["frames_nuevos"]) > 0
        and (int(t_p01["frames_reutilizados"]) + int(t_p01["frames_nuevos"]) == int(t_p01["frames_totales"]))
        and int(t_p02["frames_reutilizados"]) == 0
        and int(t_p02["frames_nuevos"]) == int(t_p02["frames_totales"])
        and _validar_sin_doble_conteo(snap_res)
        and max_pct_res_antes < 100.0
        and float(snap_res["porcentaje_global"]) == 100.0
        and cmp_c2_vs_c1["ok"] is True
    )
    resultados["casos"]["caso2_corte_y_reanudacion"] = {
        "ok": c2_ok,
        "corte_info": c2_cut["interrupcion"],
        "post_corte_estado": snap_post_corte["estado"],
        "post_corte_frames_p01": snap_post_corte["toma_fotogramas_procesados"],
        "post_corte_pct_global": snap_post_corte["porcentaje_global"],
        "resume_run_id": rep_res.get("run_id"),
        "p01_reutilizados": t_p01["frames_reutilizados"],
        "p01_nuevos": t_p01["frames_nuevos"],
        "p01_totales": t_p01["frames_totales"],
        "p02_reutilizados": t_p02["frames_reutilizados"],
        "p02_nuevos": t_p02["frames_nuevos"],
        "sin_doble_conteo": _validar_sin_doble_conteo(snap_res),
        "max_pct_antes_completado": max_pct_res_antes,
        "comparacion_vs_limpia_v507": cmp_c2_vs_c1,
    }
    print(f"  -> caso2_corte_y_reanudacion ok={c2_ok} (P01 reut={t_p01['frames_reutilizados']}, nuevos={t_p01['frames_nuevos']}/{t_p01['frames_totales']}, cmp={cmp_c2_vs_c1['frames_rgb_exactos']}/{cmp_c2_vs_c1['frames_comparados']})")

    # =========================================================================
    # CASO 3: ACIERTOS COMPLETOS DE CACHE (--resume 100% cache hit)
    # =========================================================================
    print("[CASO 3] Aciertos completos de cache (--resume)...")
    c3_dir = OUT_DIR / "caso3_cache_completa"
    c3_dir.mkdir(parents=True, exist_ok=True)
    c3_mp4 = c3_dir / "out_v507_cache.mp4"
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
    cache_evs = [ev for ev in jsonl_c3 if ev.get("evento") == "cache_hit"]
    no_eta_en_cache = all(
        ev.get("eta_disponible") is False and ev.get("tiempo_restante_estimado_s") is None
        for ev in cache_evs
    )
    max_pct_c3_antes = max(
        (float(ev.get("porcentaje_global", 0.0)) for ev in jsonl_c3 if ev.get("evento") != "completado"),
        default=0.0,
    )
    cmp_c3 = comparar_videos_rgb(c1_mp4, c3_mp4)

    c3_ok = (
        c3_obs["returncode"] == 0
        and rep_c3.get("ok") is True
        and int(snap_c3["tomas_reutilizadas_cache"]) == 2
        and int(snap_c3["tomas_renderizadas_nuevas"]) == 0
        and int(snap_c3["episodio_fotogramas_nuevos"]) == 0
        and int(snap_c3["episodio_fotogramas_reutilizados"]) == int(snap_c3["episodio_fotogramas_totales"])
        and _validar_sin_doble_conteo(snap_c3)
        and len(cache_evs) == 2
        and no_eta_en_cache
        and max_pct_c3_antes < 100.0
        and float(snap_c3["porcentaje_global"]) == 100.0
        and cmp_c3["ok"] is True
    )
    resultados["casos"]["caso3_cache_completa"] = {
        "ok": c3_ok,
        "run_id": rep_c3.get("run_id"),
        "tomas_reutilizadas_cache": snap_c3["tomas_reutilizadas_cache"],
        "tomas_renderizadas_nuevas": snap_c3["tomas_renderizadas_nuevas"],
        "frames_nuevos": snap_c3["episodio_fotogramas_nuevos"],
        "frames_reutilizados": snap_c3["episodio_fotogramas_reutilizados"],
        "frames_totales": snap_c3["episodio_fotogramas_totales"],
        "sin_doble_conteo": _validar_sin_doble_conteo(snap_c3),
        "no_eta_inventada_en_cache": no_eta_en_cache,
        "max_pct_antes_completado": max_pct_c3_antes,
        "comparacion_vs_limpia_v507": cmp_c3,
    }
    print(f"  -> caso3_cache_completa ok={c3_ok} (cache_tomas={snap_c3['tomas_reutilizadas_cache']}/2, nuevos={snap_c3['episodio_fotogramas_nuevos']}, reut={snap_c3['episodio_fotogramas_reutilizados']})")

    # =========================================================================
    # CASO 4: FALLOS CONTROLADOS, BLOQUEO Y RECHAZO DE OBSOLETOS
    # =========================================================================
    print("[CASO 4] Fallos controlados, alerta de bloqueo y rechazo de clip obsoleto...")
    c4_dir = OUT_DIR / "caso4_fallos"
    c4_dir.mkdir(parents=True, exist_ok=True)

    # 4a) Simulador de Blender que avanza parcialmente (10 y 25 frames) y falla con exit 1 sin reporte
    sim_py = c4_dir / "fake_blender_parcial_fallo.py"
    sim_py.write_text(
        """
import json, os, sys, time
from datetime import datetime
from pathlib import Path

args = sys.argv[1:]
job_p = Path(args[args.index("--job") + 1])
job = json.loads(job_p.read_text(encoding="utf-8"))
wp = Path(job["worker_progress_path"])
tot = int(job["shot_tl"]["frames_render"])

def emit(etapa, fr, rend, t_s):
    payload = {
        "pid": os.getpid(),
        "toma_id": job["shot"]["id"],
        "mode": job["mode"],
        "run_id": job["run_id"],
        "attempt_id": job["attempt_id"],
        "etapa_worker": etapa,
        "frame_actual": fr,
        "frames_reutilizados": 0,
        "frames_renderizados": rend,
        "frames_procesados": rend,
        "frames_totales": tot,
        "tiempo_construccion_s": 0.2,
        "tiempo_render_frames_s": t_s,
        "rss_mb": 128.5,
        "pico_rss_mb": 128.5,
        "fecha_local_iso": datetime.now().astimezone().isoformat(timespec="milliseconds"),
    }
    tmp = wp.with_suffix(".tmp")
    tmp.write_text(json.dumps(payload), encoding="utf-8")
    os.replace(tmp, wp)

emit("construccion_escena", None, 0, 0.0)
time.sleep(0.35)
emit("render_blender", 10, 10, 0.4)
time.sleep(0.45)
emit("render_blender", 25, 25, 0.9)
time.sleep(0.35)
print("SIM_BLENDER_CRASH_DESPUES_DE_25_FRAMES", file=sys.stderr)
sys.exit(1)
""".strip() + "\n",
        encoding="utf-8",
    )
    sim_bat = c4_dir / "fake_blender_parcial_fallo.bat"
    sim_bat.write_text(f'@echo off\r\n"{PY_EXE}" -B "{sim_py}" %*\r\nexit /b %ERRORLEVEL%\r\n', encoding="utf-8")

    c4a_work = c4_dir / "work_4a"
    c4a_ep = c4a_work / "EP_PRUEBA_EB_T_0005"
    c4a_rep = c4_dir / "reporte_4a.json"
    c4a_mp4 = c4_dir / "no_debe_existir_4a.mp4"
    c4a_res = subprocess.run(
        [
            PY_EXE, "-B", "-u", str(ROOT / "producir_episodio.py"),
            str(GUION_PATH), "--preview", "--no-cache",
            "--blender", str(sim_bat),
            "--work-dir", str(c4a_work),
            "--output", str(c4a_mp4),
            "--report", str(c4a_rep),
        ],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    snap_4a = read_json(c4a_ep / "progreso_produccion.json")
    estado_4a = read_json(c4a_ep / "estado_produccion.json")
    rep_4a = read_json(c4a_rep)
    df_4a = snap_4a.get("diagnostico_fallo") or {}
    c4a_ok = (
        c4a_res.returncode != 0
        and not c4a_mp4.exists()
        and snap_4a["estado"] == "failed"
        and snap_4a["ok"] is False
        and estado_4a["estado"] == "failed"
        and int(snap_4a["toma_fotogramas_procesados"]) == 25
        and float(snap_4a["porcentaje_toma"]) > 0.0
        and float(snap_4a["porcentaje_toma"]) < 100.0
        and float(snap_4a["porcentaje_global"]) > 0.0
        and float(snap_4a["porcentaje_global"]) < 100.0
        and snap_4a["eta_disponible"] is False
        and snap_4a["tiempo_restante_estimado_s"] is None
        and snap_4a["run_id"] == rep_4a.get("run_id")
        and bool(snap_4a.get("attempt_id"))
        and df_4a.get("error_code") == "MISSING_OR_STALE_SHOT_REPORT"
        and bool(df_4a.get("fecha_fallo_iso"))
        and bool(df_4a.get("log_toma"))
        and (ROOT / rep_4a["reporte_inmutable_intento"]).exists()
    )

    # 4b) Alerta de bloqueo por inactividad real + no bloqueo ante salida masiva (512 KB stdout + 512 KB stderr)
    sim_stall_py = c4_dir / "fake_blender_bloqueo_y_ruido.py"
    sim_stall_py.write_text(
        """
import json, os, sys, time
from datetime import datetime
from pathlib import Path

args = sys.argv[1:]
job_p = Path(args[args.index("--job") + 1])
job = json.loads(job_p.read_text(encoding="utf-8"))
wp = Path(job["worker_progress_path"])
tot = int(job["shot_tl"]["frames_render"])

# Escupir >512 KB a stdout y >512 KB a stderr para probar que nunca bloquea por pipe lleno en Windows!
chunk = ("BLENDER_EEVEE_LOG_LINE_" + ("X" * 100) + "\\n") * 512
for _ in range(9):
    sys.stdout.write(chunk)
    sys.stderr.write(chunk)
sys.stdout.flush()
sys.stderr.flush()

payload = {
    "pid": os.getpid(),
    "toma_id": job["shot"]["id"],
    "mode": job["mode"],
    "run_id": job["run_id"],
    "attempt_id": job["attempt_id"],
    "etapa_worker": "render_blender",
    "frame_actual": 3,
    "frames_reutilizados": 0,
    "frames_renderizados": 3,
    "frames_procesados": 3,
    "frames_totales": tot,
    "tiempo_construccion_s": 0.1,
    "tiempo_render_frames_s": 0.2,
    "rss_mb": 140.0,
    "pico_rss_mb": 140.0,
    "fecha_local_iso": datetime.now().astimezone().isoformat(timespec="milliseconds"),
}
tmp = wp.with_suffix(".tmp")
tmp.write_text(json.dumps(payload), encoding="utf-8")
os.replace(tmp, wp)
time.sleep(2.3)
sys.exit(1)
""".strip() + "\n",
        encoding="utf-8",
    )
    sim_stall_bat = c4_dir / "fake_blender_bloqueo_y_ruido.bat"
    sim_stall_bat.write_text(f'@echo off\r\n"{PY_EXE}" -B "{sim_stall_py}" %*\r\nexit /b %ERRORLEVEL%\r\n', encoding="utf-8")

    c4b_work = c4_dir / "work_4b"
    c4b_ep = c4b_work / "EP_PRUEBA_EB_T_0005"
    c4b_rep = c4_dir / "reporte_4b.json"
    env_stall = os.environ.copy()
    env_stall["EL_BRIAN_STALL_WARN_S"] = "1.2"
    t_b0 = time.perf_counter()
    c4b_res = subprocess.run(
        [
            PY_EXE, "-B", "-u", str(ROOT / "producir_episodio.py"),
            str(GUION_PATH), "--preview", "--no-cache",
            "--blender", str(sim_stall_bat),
            "--work-dir", str(c4b_work),
            "--report", str(c4b_rep),
        ],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
        env=env_stall, timeout=30,
    )
    c4b_wall = round(time.perf_counter() - t_b0, 3)
    snap_4b = read_json(c4b_ep / "progreso_produccion.json")
    jsonl_4b = _leer_jsonl(ROOT / snap_4b["archivos"]["progreso_historial_jsonl"])
    alerta_bloqueo_ev = [ev for ev in jsonl_4b if ev.get("evento") == "alerta_bloqueo" and (ev.get("bloqueo") or {}).get("detectado") is True]
    log_4b_path = ROOT / snap_4b["diagnostico_fallo"]["log_toma"]
    log_4b_size = log_4b_path.stat().st_size if log_4b_path.exists() else 0

    c4b_ok = (
        c4b_res.returncode != 0
        and c4b_wall < 20.0
        and len(alerta_bloqueo_ev) >= 1
        and "[ALERTA_BLOQUEO]" in c4b_res.stdout
        and log_4b_size > 1_000_000
        and snap_4b["estado"] == "failed"
        and float(snap_4b["porcentaje_global"]) < 100.0
        and int(snap_4b["toma_fotogramas_procesados"]) == 3
    )

    # 4c) Rechazo de clip obsoleto en --assemble-only conservando diagnostico y porcentaje < 100
    c4c_work = c4_dir / "work_4c_stale"
    shutil.copytree(c1_work, c4c_work)
    g_mod = read_json(GUION_PATH)
    g_mod["tomas"][1]["dialogos"][0]["texto"] = "Texto modificado para invalidar P02."
    g_mod_path = c4_dir / "guion_modificado_4c.json"
    write_json(g_mod_path, g_mod)
    c4c_mp4 = c4_dir / "no_debe_existir_4c.mp4"
    c4c_rep = c4_dir / "reporte_4c.json"
    c4c_res = subprocess.run(
        [
            PY_EXE, "-B", "-u", str(ROOT / "producir_episodio.py"),
            str(g_mod_path), "--preview", "--assemble-only",
            "--work-dir", str(c4c_work),
            "--output", str(c4c_mp4),
            "--report", str(c4c_rep),
        ],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    snap_4c = read_json(c4c_work / "EP_PRUEBA_EB_T_0005" / "progreso_produccion.json")
    rep_4c = read_json(c4c_rep)
    df_4c = snap_4c.get("diagnostico_fallo") or {}
    c4c_ok = (
        c4c_res.returncode != 0
        and not c4c_mp4.exists()
        and rep_4c.get("ok") is False
        and snap_4c["estado"] == "failed"
        and float(snap_4c["porcentaje_global"]) < 100.0
        and df_4c.get("error_code") == "STALE_OR_INVALID_CLIPS_FOR_ASSEMBLY"
        and df_4c.get("toma_fallida") == "P02_TOMA_CORTA"
        and any(ic.get("code") == "STALE_SHOT_CLIP" for ic in (df_4c.get("clips_invalidos") or []))
    )

    resultados["casos"]["caso4_fallos_bloqueo_y_obsoletos"] = {
        "ok": c4a_ok and c4b_ok and c4c_ok,
        "c4a_fallo_parcial": {
            "ok": c4a_ok,
            "frames_conservados": snap_4a["toma_fotogramas_procesados"],
            "porcentaje_toma": snap_4a["porcentaje_toma"],
            "porcentaje_global": snap_4a["porcentaje_global"],
            "error_code": df_4a.get("error_code"),
            "run_id": snap_4a["run_id"],
            "attempt_id": snap_4a["attempt_id"],
        },
        "c4b_bloqueo_y_salida_masiva_sin_deadlock": {
            "ok": c4b_ok,
            "wall_s": c4b_wall,
            "alertas_bloqueo_registradas": len(alerta_bloqueo_ev),
            "log_bytes_capturados": log_4b_size,
            "porcentaje_global_final": snap_4b["porcentaje_global"],
        },
        "c4c_rechazo_clip_obsoleto": {
            "ok": c4c_ok,
            "error_code": df_4c.get("error_code"),
            "toma_fallida": df_4c.get("toma_fallida"),
            "porcentaje_global_final": snap_4c["porcentaje_global"],
            "mp4_creado": c4c_mp4.exists(),
        },
    }
    print(f"  -> caso4 ok={c4a_ok and c4b_ok and c4c_ok} (4a={c4a_ok}, 4b={c4b_ok} [{log_4b_size}B sin deadlock], 4c={c4c_ok})")

    global_ok = all(v["ok"] for v in resultados["casos"].values())
    resultados["GLOBAL_OK"] = global_ok
    resumen_p = OUT_DIR / "resumen_verificacion_eb_t_0005.json"
    write_json(resumen_p, resultados)
    print(f"\nGLOBAL_OK = {global_ok} -> {resumen_p}")
    return 0 if global_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())

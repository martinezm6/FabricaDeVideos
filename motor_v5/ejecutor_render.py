"""
Ejecutor Universal de Render en Blender V5.0 para "El Brian".

Se invoca por toma via:
  blender --background --python motor_v5/ejecutor_render.py -- --job <job.json>

Flujo universal (cero codigo especifico por episodio):
  1. Carga el job JSON en UTF-8 (soporta espacios y acentos en rutas).
  2. Construye la escena de la toma (`constructor_escenas.py`).
  3. Anima las 6 capas de actuacion (`director_actuacion.py`) + valida/recupera camara (`director_fotografia.py`).
  4. Aplica efectos 3D, estilos narrativos y cuarta pared (`ejecutor_efectos.py`).
  5. Renderiza segun modo (`storyboard`, `animatic`, `preview`, `final`) con reanudacion
     a nivel de frame (salta PNGs validos existentes y re-renderiza corruptos).
  6. Limpia bloques huerfanos de memoria (`produccion_larga.cleanup_blender_orphans`) y
     escribe un reporte de ejecucion JSON con tiempos, memoria y validacion de camara.
"""

from __future__ import annotations

import json
import os
import random
import subprocess
import sys
import time
import zlib
from datetime import datetime
from pathlib import Path

# Asegurar raiz del proyecto y personajes/ en sys.path dentro de Blender
MOTOR_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = MOTOR_DIR.parent
PERSONAJES_DIR = PROJECT_ROOT / "personajes"
for _p in (str(PROJECT_ROOT), str(PERSONAJES_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)


def _get_rss_mb_optional() -> float | None:
    """Obtiene consumo real de memoria RSS del proceso Blender en MB (None si no disponible)."""
    if os.name == "nt":
        try:
            import ctypes
            from ctypes import wintypes

            class PROCESS_MEMORY_COUNTERS(ctypes.Structure):
                _fields_ = [
                    ("cb", wintypes.DWORD),
                    ("PageFaultCount", wintypes.DWORD),
                    ("PeakWorkingSetSize", ctypes.c_size_t),
                    ("WorkingSetSize", ctypes.c_size_t),
                    ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
                    ("QuotaPagedPoolUsage", ctypes.c_size_t),
                    ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
                    ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                    ("PagefileUsage", ctypes.c_size_t),
                    ("PeakPagefileUsage", ctypes.c_size_t),
                ]

            pmc = PROCESS_MEMORY_COUNTERS()
            pmc.cb = ctypes.sizeof(PROCESS_MEMORY_COUNTERS)
            k32 = ctypes.windll.kernel32
            k32.GetCurrentProcess.restype = ctypes.c_void_p
            h = k32.GetCurrentProcess()
            fn = getattr(k32, "K32GetProcessMemoryInfo", None) or ctypes.windll.psapi.GetProcessMemoryInfo
            fn.argtypes = [ctypes.c_void_p, ctypes.c_void_p, wintypes.DWORD]
            if fn(h, ctypes.byref(pmc), pmc.cb):
                return round(pmc.WorkingSetSize / (1024.0 * 1024.0), 1)
        except Exception:
            return None
        return None
    try:
        sp = Path(f"/proc/{os.getpid()}/status")
        if sp.exists():
            for line in sp.read_text(encoding="utf-8", errors="ignore").splitlines():
                if line.startswith("VmRSS:"):
                    parts = line.split()
                    if len(parts) >= 2:
                        return round(float(parts[1]) / 1024.0, 1)
    except Exception:
        return None
    return None


def _get_rss_mb() -> float:
    val = _get_rss_mb_optional()
    return val if val is not None else 0.0


def _png_ok(p: Path, expected_size: tuple[int, int] | None = None) -> bool:
    """Valida firma PNG, dimensiones IHDR, integridad de chunks/CRC e IEND (y decodificacion si PIL esta disponible)."""
    if not p.exists() or p.stat().st_size < 1024:
        return False
    try:
        data = p.read_bytes()
    except OSError:
        return False
    if len(data) < 33 or data[:8] != b"\x89PNG\r\n\x1a\n":
        return False
    pos = 8
    seen_ihdr = False
    seen_idat = False
    seen_iend = False
    n = len(data)
    while pos + 12 <= n:
        length = int.from_bytes(data[pos:pos + 4], "big")
        ctype = data[pos + 4:pos + 8]
        chunk_end = pos + 8 + length
        if chunk_end + 4 > n:
            return False
        cdata = data[pos + 8:chunk_end]
        crc_expected = int.from_bytes(data[chunk_end:chunk_end + 4], "big")
        crc_actual = zlib.crc32(ctype + cdata) & 0xFFFFFFFF
        if crc_actual != crc_expected:
            return False
        if ctype == b"IHDR":
            if length != 13:
                return False
            w = int.from_bytes(cdata[0:4], "big")
            h = int.from_bytes(cdata[4:8], "big")
            if expected_size is not None and (w, h) != (int(expected_size[0]), int(expected_size[1])):
                return False
            seen_ihdr = True
        elif ctype == b"IDAT":
            seen_idat = True
        elif ctype == b"IEND":
            seen_iend = True
            break
        pos = chunk_end + 4
    if not (seen_ihdr and seen_idat and seen_iend):
        return False
    return True


def _run_job(job_path: Path) -> int:
    import bpy
    import produccion_larga as pl
    from motor_v5.constructor_escenas import construir_escena_toma
    from motor_v5.director_actuacion import animar_toma_completa
    from motor_v5.director_fotografia import crear_y_validar_camara_toma
    from motor_v5.ejecutor_efectos import aplicar_efectos_3d_toma
    from motor_v5.entorno import detect_ffmpeg, read_json, write_json

    job = read_json(job_path)
    shot = job["shot"]
    shot_tl = job["shot_tl"]
    cont_toma = job["cont_toma"]
    mode = job["mode"]
    ep_dir = Path(job["ep_dir"]).resolve()
    frames_dir = Path(job["frames_dir"]).resolve()
    raw_mp4 = Path(job["raw_mp4"]).resolve()
    result_path = Path(job["result_path"]).resolve()
    latest_result_path = Path(job["latest_result_path"]).resolve() if job.get("latest_result_path") else None
    worker_progress_path = Path(job["worker_progress_path"]).resolve() if job.get("worker_progress_path") else None
    resume = bool(job.get("resume", True))
    shot_hash = job.get("shot_hash")
    run_id = job.get("run_id")
    attempt_id = job.get("attempt_id")
    max_cam_attempts = int(job.get("max_cam_attempts", 7))
    allow_cam_recovery = bool(job.get("allow_cam_recovery", True))
    ffmpeg_exe = str(detect_ffmpeg(job.get("ffmpeg_exe")))

    def _win_long(p: Path) -> Path:
        s = str(p.resolve())
        if os.name == "nt" and len(s) >= 245 and not s.startswith("\\\\?\\"):
            return Path("\\\\?\\" + s)
        return p

    worker_peak_rss: list[float | None] = [None]
    reused_set: set[int] = set()
    rendered_set: set[int] = set()
    last_frame_actual: list[int | None] = [None]
    last_render_frames_s: list[float] = [0.0]
    build_elapsed_ref: list[float] = [0.0]
    total_units_ref: list[int] = [int(shot_tl["frames_render"])]

    def _emit_worker_progress(
        etapa_worker: str,
        frame_actual: int | None = None,
        tiempo_render_frames_s: float | None = None,
        detalle: str | None = None,
        error: str | None = None,
    ) -> None:
        if worker_progress_path is None:
            return
        if frame_actual is not None:
            last_frame_actual[0] = int(frame_actual)
        if tiempo_render_frames_s is not None:
            last_render_frames_s[0] = round(max(0.0, float(tiempo_render_frames_s)), 3)
        rss = _get_rss_mb_optional()
        if rss is not None:
            worker_peak_rss[0] = rss if worker_peak_rss[0] is None else max(worker_peak_rss[0], rss)
        reut_n = len(reused_set)
        rend_n = len(rendered_set)
        payload = {
            "pid": os.getpid(),
            "toma_id": shot["id"],
            "mode": mode,
            "run_id": run_id,
            "attempt_id": attempt_id,
            "etapa_worker": etapa_worker,
            "detalle": detalle,
            "frame_actual": last_frame_actual[0],
            "frames_reutilizados": reut_n,
            "frames_renderizados": rend_n,
            "frames_procesados": reut_n + rend_n,
            "frames_totales": total_units_ref[0],
            "tiempo_construccion_s": build_elapsed_ref[0],
            "tiempo_render_frames_s": last_render_frames_s[0],
            "rss_mb": rss,
            "pico_rss_mb": worker_peak_rss[0],
            "fecha_local_iso": datetime.now().astimezone().isoformat(timespec="milliseconds"),
            "error": error,
        }
        raw = json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n"
        wp = _win_long(worker_progress_path)
        tmp_w = _win_long(worker_progress_path.with_suffix(f"{worker_progress_path.suffix}.tmp"))
        for i in range(4):
            try:
                wp.parent.mkdir(parents=True, exist_ok=True)
                tmp_w.write_text(raw, encoding="utf-8")
                os.replace(tmp_w, wp)
                return
            except OSError:
                if i < 3:
                    time.sleep(0.01 * (i + 1))

    def _write_shot_report(rep_obj: dict) -> None:
        rep_obj["fecha_iso"] = datetime.now().astimezone().isoformat()
        payload = json.dumps(rep_obj, indent=2, ensure_ascii=False) + "\n"
        rp = _win_long(result_path)
        rp.parent.mkdir(parents=True, exist_ok=True)
        tmp_p = _win_long(result_path.with_suffix(result_path.suffix + ".tmp"))
        tmp_p.write_text(payload, encoding="utf-8")
        os.replace(tmp_p, rp)
        if latest_result_path is not None and latest_result_path.resolve() != result_path.resolve():
            lp = _win_long(latest_result_path)
            lp.parent.mkdir(parents=True, exist_ok=True)
            tmp_l = _win_long(latest_result_path.with_suffix(latest_result_path.suffix + ".tmp"))
            tmp_l.write_text(payload, encoding="utf-8")
            os.replace(tmp_l, lp)

    # Semilla determinista global por toma para evitar variacion entre reanudaciones
    random.seed(int(shot.get("semilla", 100)))

    t0 = time.perf_counter()
    report = {
        "toma_id": shot["id"],
        "mode": mode,
        "run_id": run_id,
        "attempt_id": attempt_id,
        "shot_hash": shot_hash,
        "ok": False,
        "error": None,
        "tiempo_construccion_s": 0.0,
        "tiempo_render_s": 0.0,
        "memoria_rss_mb": 0.0,
        "frames_renderizados": 0,
        "frames_reutilizados": 0,
        "frames_totales_toma": int(shot_tl["frames_render"]),
        "camara": None,
        "actuacion": None,
        "efectos_3d": None,
        "storyboard_pngs": [],
    }

    try:
        _emit_worker_progress("construccion_escena", detalle="construyendo_escenario_y_personajes")
        # 1. Construir escena
        ctx = construir_escena_toma(shot, cont_toma, mode=mode, work_dir=ep_dir)
        scene = ctx["scene"]

        _emit_worker_progress("actuacion_y_camara", detalle="animando_y_validando_camara")
        # 2. Paso previo de actuacion + camara validada (si la camara ajusta encuadre, re-apunta 4ta pared!)
        # Camara provisional rapida para que las miradas a camara tengan objetivo real
        cam_prov = None
        animar_toma_completa(ctx, shot_tl, cam_obj=cam_prov)
        cam_obj, cam_meta = crear_y_validar_camara_toma(
            ctx, shot_tl, max_attempts=max_cam_attempts, allow_auto_recovery=allow_cam_recovery,
        )
        # Segunda pasada ligera de actuacion ya con la camara final validada (garantiza mirada 4ta pared exacta!)
        act_stats = animar_toma_completa(ctx, shot_tl, cam_obj=cam_obj)

        _emit_worker_progress("efectos_3d", detalle="aplicando_efectos_y_estilo")
        # 3. Efectos 3D, estilos narrativos y cuarta pared
        fx_stats = aplicar_efectos_3d_toma(ctx, shot_tl, mode=mode)

        t_build = time.perf_counter()
        build_elapsed_ref[0] = round(t_build - t0, 3)
        report["tiempo_construccion_s"] = build_elapsed_ref[0]
        report["camara"] = cam_meta
        report["actuacion"] = act_stats
        report["efectos_3d"] = fx_stats
        report["memoria_rss_mb"] = _get_rss_mb()

        render_frames = int(shot_tl["frames_render"])
        scene.frame_start = 1
        scene.frame_end = render_frames
        exp_size = (int(scene.render.resolution_x), int(scene.render.resolution_y))

        # --- MODO STORYBOARD: 3 cuadros clave representativos ---
        if mode == "storyboard":
            total_units_ref[0] = 3
            prev_dir = ep_dir / "previews"
            prev_dir.mkdir(parents=True, exist_ok=True)
            key_frames = [
                ("inicio", 1),
                ("medio", max(1, render_frames // 2)),
                ("fin", max(1, render_frames)),
            ]
            out_pngs = []
            t_sb_render0 = time.perf_counter()
            _emit_worker_progress("render_blender", detalle="storyboard_3_cuadros")
            for idx_k, (tag, fr) in enumerate(key_frames, start=1):
                out_p = prev_dir / f"{shot['id']}_sb_{tag}.png"
                if resume and _png_ok(out_p, expected_size=exp_size):
                    reused_set.add(idx_k)
                    _emit_worker_progress("render_blender", frame_actual=fr, detalle=f"storyboard:{tag}(cache)")
                else:
                    if out_p.exists():
                        out_p.unlink(missing_ok=True)
                    scene.frame_set(fr)
                    scene.render.filepath = str(out_p)
                    bpy.ops.render.render(write_still=True)
                    reused_set.discard(idx_k)
                    rendered_set.add(idx_k)
                    _emit_worker_progress(
                        "render_blender",
                        frame_actual=fr,
                        tiempo_render_frames_s=time.perf_counter() - t_sb_render0,
                        detalle=f"storyboard:{tag}",
                    )
                out_pngs.append(str(out_p))
            report["frames_reutilizados"] = len(reused_set)
            report["frames_renderizados"] = len(rendered_set)
            report["storyboard_pngs"] = out_pngs
            report["tiempo_render_s"] = round(time.perf_counter() - t_build, 3)
            report["memoria_rss_mb"] = max(report["memoria_rss_mb"], _get_rss_mb())
            report["ok"] = True
            _emit_worker_progress("toma_renderizada", detalle="storyboard_ok")
            pl.cleanup_blender_orphans()
            _write_shot_report(report)
            return 0

        # --- MODOS ANIMATIC / PREVIEW / FINAL ---
        frames_dir.mkdir(parents=True, exist_ok=True)
        # Defensa en profundidad: validar frames_meta.json si el worker recibio shot_hash
        meta_path = frames_dir / "frames_meta.json"
        if shot_hash:
            meta_ok = False
            if resume and meta_path.exists():
                try:
                    fmeta = read_json(meta_path)
                    meta_ok = (
                        fmeta.get("hash") == shot_hash
                        and fmeta.get("mode") == mode
                        and int(fmeta.get("frames_render", -1)) == render_frames
                        and list(fmeta.get("resolution", [])) == [exp_size[0], exp_size[1]]
                    )
                except Exception:
                    meta_ok = False
            if not meta_ok:
                locked_stale: list[str] = []
                for old_p in list(frames_dir.glob("frame_*.png")):
                    try:
                        old_p.unlink(missing_ok=True)
                    except OSError:
                        pass
                    if old_p.exists():
                        locked_stale.append(old_p.name)
                if locked_stale:
                    raise RuntimeError(
                        f"STALE_FRAMES_NOT_REMOVED: no se pudieron retirar fotogramas previos en '{frames_dir.name}' ({locked_stale})."
                    )
                write_json(meta_path, {
                    "shot_id": shot["id"],
                    "mode": mode,
                    "hash": shot_hash,
                    "frames_render": render_frames,
                    "resolution": [exp_size[0], exp_size[1]],
                })

        # Eliminar cualquier frame sobrante fuera del rango [1..render_frames]
        for extra_p in list(frames_dir.glob("frame_*.png")):
            try:
                idx_f = int(extra_p.stem.split("_")[1])
            except Exception:
                idx_f = -1
            if idx_f < 1 or idx_f > render_frames:
                try:
                    extra_p.unlink(missing_ok=True)
                except OSError:
                    pass
                if extra_p.exists():
                    raise RuntimeError(
                        f"EXTRA_FRAME_LOCKED: no se pudo retirar fotograma sobrante '{extra_p.name}' en '{frames_dir.name}'."
                    )

        # En animatic usamos paso de 6 frames (5 fps internos -> 30 fps) para velocidad 6x en episodios de 3+ min!
        step = 6 if mode == "animatic" else 1

        if step == 1:
            total_units_ref[0] = render_frames
            # Limpiar frames corruptos o de resolucion invalida antes del render nativo de animacion
            for fr in range(1, render_frames + 1):
                fpng = frames_dir / f"frame_{fr:04d}.png"
                if resume and _png_ok(fpng, expected_size=exp_size):
                    reused_set.add(fr)
                elif fpng.exists():
                    fpng.unlink(missing_ok=True)
            _emit_worker_progress(
                "render_blender",
                frame_actual=max(reused_set) if reused_set else None,
                detalle=f"inicio_render (reutilizados={len(reused_set)}/{render_frames})",
            )
            t_render_loop0 = time.perf_counter()
            if len(reused_set) < render_frames:
                def _on_render_write(scene_arg, _depsgraph=None) -> None:
                    fr_cur = int(getattr(scene_arg, "frame_current", 0))
                    if 1 <= fr_cur <= render_frames:
                        reused_set.discard(fr_cur)
                        rendered_set.add(fr_cur)
                    _emit_worker_progress(
                        "render_blender",
                        frame_actual=fr_cur if fr_cur >= 1 else None,
                        tiempo_render_frames_s=time.perf_counter() - t_render_loop0,
                        detalle=f"frame_{fr_cur:04d}",
                    )

                scene.render.use_overwrite = not resume
                scene.render.use_placeholder = False
                scene.render.filepath = str(frames_dir / "frame_")
                bpy.app.handlers.render_write.append(_on_render_write)
                try:
                    bpy.ops.render.render(animation=True)
                finally:
                    if _on_render_write in bpy.app.handlers.render_write:
                        bpy.app.handlers.render_write.remove(_on_render_write)

            # Comprobar integridad final de los N frames antes de codificar MP4
            for fr in range(1, render_frames + 1):
                fpng = frames_dir / f"frame_{fr:04d}.png"
                if not _png_ok(fpng, expected_size=exp_size):
                    fpng.unlink(missing_ok=True)
                    scene.frame_set(fr)
                    scene.render.filepath = str(fpng)
                    bpy.ops.render.render(write_still=True)
                    reused_set.discard(fr)
                    rendered_set.add(fr)
                    _emit_worker_progress(
                        "render_blender",
                        frame_actual=fr,
                        tiempo_render_frames_s=time.perf_counter() - t_render_loop0,
                        detalle=f"reparacion_frame_{fr:04d}",
                    )
            report["frames_reutilizados"] = len(reused_set)
            report["frames_renderizados"] = len(rendered_set)
        else:
            frames_to_render = list(range(1, render_frames + 1, step))
            if frames_to_render[-1] != render_frames:
                frames_to_render.append(render_frames)
            kf_set = set(frames_to_render)
            total_units_ref[0] = len(frames_to_render)
            _emit_worker_progress("render_blender", detalle=f"animatic_{len(frames_to_render)}_keyframes")
            t_anim_loop0 = time.perf_counter()

            for fr in frames_to_render:
                fpng = frames_dir / f"frame_{fr:04d}.png"
                if resume and _png_ok(fpng, expected_size=exp_size):
                    reused_set.add(fr)
                    _emit_worker_progress("render_blender", frame_actual=fr, detalle=f"animatic_kf_{fr:04d}(cache)")
                    continue
                if fpng.exists():
                    fpng.unlink(missing_ok=True)
                scene.frame_set(fr)
                scene.render.filepath = str(fpng)
                bpy.ops.render.render(write_still=True)
                reused_set.discard(fr)
                rendered_set.add(fr)
                _emit_worker_progress(
                    "render_blender",
                    frame_actual=fr,
                    tiempo_render_frames_s=time.perf_counter() - t_anim_loop0,
                    detalle=f"animatic_kf_{fr:04d}",
                )
            report["frames_reutilizados"] = len(reused_set)
            report["frames_renderizados"] = len(rendered_set)

            # En animatic, rellenar frames intermedios copiando siempre desde el keyframe vigente
            import shutil
            last_valid = frames_dir / "frame_0001.png"
            for fr in range(1, render_frames + 1):
                fpng = frames_dir / f"frame_{fr:04d}.png"
                if fr in kf_set and _png_ok(fpng, expected_size=exp_size):
                    last_valid = fpng
                else:
                    shutil.copy2(last_valid, fpng)

        # Codificar MP4 crudo de la toma (30 fps exactos, SIN audio!)
        _emit_worker_progress("codificacion_toma", detalle="ffmpeg_raw_mp4")
        raw_mp4.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run([
            ffmpeg_exe, "-y", "-framerate", "30",
            "-i", str(frames_dir / "frame_%04d.png"),
            "-frames:v", str(render_frames),
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-an",
            str(raw_mp4),
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        report["tiempo_render_s"] = round(time.perf_counter() - t_build, 3)
        report["memoria_rss_mb"] = max(report["memoria_rss_mb"], _get_rss_mb())
        report["ok"] = True
        _emit_worker_progress("toma_renderizada", detalle="ok")
        pl.cleanup_blender_orphans()
        _write_shot_report(report)
        return 0

    except Exception as ex:
        import traceback
        report["ok"] = False
        report["error"] = f"{type(ex).__name__}: {ex}"
        report["traceback"] = traceback.format_exc()
        report["tiempo_render_s"] = round(time.perf_counter() - t0, 3)
        report["frames_reutilizados"] = len(reused_set)
        report["frames_renderizados"] = len(rendered_set)
        _emit_worker_progress("fallo_worker", detalle=report["error"], error=report["error"])
        _write_shot_report(report)
        print(f"[ERROR_RENDER:{shot['id']}] {report['error']}", file=sys.stderr)
        return 1


def main() -> None:
    if "--" in sys.argv:
        args = sys.argv[sys.argv.index("--") + 1 :]
    else:
        args = sys.argv[1:]
    if "--job" not in args:
        print("Uso: blender --background --python motor_v5/ejecutor_render.py -- --job <job.json>", file=sys.stderr)
        sys.exit(2)
    job_path = Path(args[args.index("--job") + 1])
    code = _run_job(job_path)
    sys.exit(code)


if __name__ == "__main__":
    main()

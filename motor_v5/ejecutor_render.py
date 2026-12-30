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
import subprocess
import sys
import time
from pathlib import Path

# Asegurar raiz del proyecto y personajes/ en sys.path dentro de Blender
MOTOR_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = MOTOR_DIR.parent
PERSONAJES_DIR = PROJECT_ROOT / "personajes"
for _p in (str(PROJECT_ROOT), str(PERSONAJES_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)


def _get_rss_mb() -> float:
    """Obtiene consumo aproximado de memoria RSS del proceso Blender en MB (Windows/POSIX)."""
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
            return round(pmc.WorkingSetSize / (1024 * 1024), 1)
    except Exception:
        pass
    return 0.0


def _png_ok(p: Path) -> bool:
    if not p.exists() or p.stat().st_size < 1024:
        return False
    try:
        with p.open("rb") as fh:
            if fh.read(8) != b"\x89PNG\r\n\x1a\n":
                return False
            fh.seek(max(0, p.stat().st_size - 12))
            return b"IEND" in fh.read(12)
    except OSError:
        return False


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
    ep_dir = Path(job["ep_dir"])
    frames_dir = Path(job["frames_dir"])
    raw_mp4 = Path(job["raw_mp4"])
    result_path = Path(job["result_path"])
    resume = bool(job.get("resume", True))
    max_cam_attempts = int(job.get("max_cam_attempts", 7))
    allow_cam_recovery = bool(job.get("allow_cam_recovery", True))
    ffmpeg_exe = str(detect_ffmpeg(job.get("ffmpeg_exe")))

    t0 = time.perf_counter()
    report = {
        "toma_id": shot["id"],
        "mode": mode,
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
        # 1. Construir escena
        ctx = construir_escena_toma(shot, cont_toma, mode=mode, work_dir=ep_dir)
        scene = ctx["scene"]

        # 2. Paso previo de actuacion + camara validada (si la camara ajusta encuadre, re-apunta 4ta pared!)
        # Camara provisional rapida para que las miradas a camara tengan objetivo real
        cam_prov = None
        animar_toma_completa(ctx, shot_tl, cam_obj=cam_prov)
        cam_obj, cam_meta = crear_y_validar_camara_toma(
            ctx, shot_tl, max_attempts=max_cam_attempts, allow_auto_recovery=allow_cam_recovery,
        )
        # Segunda pasada ligera de actuacion ya con la camara final validada (garantiza mirada 4ta pared exacta!)
        act_stats = animar_toma_completa(ctx, shot_tl, cam_obj=cam_obj)

        # 3. Efectos 3D, estilos narrativos y cuarta pared
        fx_stats = aplicar_efectos_3d_toma(ctx, shot_tl, mode=mode)

        t_build = time.perf_counter()
        report["tiempo_construccion_s"] = round(t_build - t0, 3)
        report["camara"] = cam_meta
        report["actuacion"] = act_stats
        report["efectos_3d"] = fx_stats
        report["memoria_rss_mb"] = _get_rss_mb()

        render_frames = int(shot_tl["frames_render"])
        scene.frame_start = 1
        scene.frame_end = render_frames

        # --- MODO STORYBOARD: 3 cuadros clave representativos ---
        if mode == "storyboard":
            prev_dir = ep_dir / "previews"
            prev_dir.mkdir(parents=True, exist_ok=True)
            key_frames = [
                ("inicio", 1),
                ("medio", max(1, render_frames // 2)),
                ("fin", max(1, render_frames)),
            ]
            out_pngs = []
            for tag, fr in key_frames:
                out_p = prev_dir / f"{shot['id']}_sb_{tag}.png"
                if resume and _png_ok(out_p):
                    report["frames_reutilizados"] += 1
                else:
                    scene.frame_set(fr)
                    scene.render.filepath = str(out_p)
                    bpy.ops.render.render(write_still=True)
                    report["frames_renderizados"] += 1
                out_pngs.append(str(out_p))
            report["storyboard_pngs"] = out_pngs
            report["tiempo_render_s"] = round(time.perf_counter() - t_build, 3)
            report["ok"] = True
            pl.cleanup_blender_orphans()
            write_json(result_path, report)
            return 0

        # --- MODOS ANIMATIC / PREVIEW / FINAL ---
        frames_dir.mkdir(parents=True, exist_ok=True)
        # En animatic usamos paso de 6 frames (5 fps internos -> 30 fps) para velocidad 6x en episodios de 3+ min!
        step = 6 if mode == "animatic" else 1

        if step == 1:
            # Limpiar frames corruptos antes de usar render nativo de animacion (mas rapido en EEVEE Next!)
            reused = 0
            for fr in range(1, render_frames + 1):
                fpng = frames_dir / f"frame_{fr:04d}.png"
                if resume and _png_ok(fpng):
                    reused += 1
                elif fpng.exists():
                    fpng.unlink(missing_ok=True)
            report["frames_reutilizados"] = reused
            report["frames_renderizados"] = render_frames - reused
            if reused < render_frames:
                scene.render.use_overwrite = not resume
                scene.render.use_placeholder = False
                scene.render.filepath = str(frames_dir / "frame_")
                bpy.ops.render.render(animation=True)
        else:
            frames_to_render = list(range(1, render_frames + 1, step))
            if frames_to_render[-1] != render_frames:
                frames_to_render.append(render_frames)

            for fr in frames_to_render:
                fpng = frames_dir / f"frame_{fr:04d}.png"
                if resume and _png_ok(fpng):
                    report["frames_reutilizados"] += 1
                    continue
                scene.frame_set(fr)
                scene.render.filepath = str(fpng)
                bpy.ops.render.render(write_still=True)
                report["frames_renderizados"] += 1

            # En animatic, rellenar frames intermedios copiando el keyframe anterior para secuencia 1..N
            last_valid = frames_dir / "frame_0001.png"
            for fr in range(1, render_frames + 1):
                fpng = frames_dir / f"frame_{fr:04d}.png"
                if _png_ok(fpng):
                    last_valid = fpng
                else:
                    import shutil
                    shutil.copy2(last_valid, fpng)

        # Codificar MP4 crudo de la toma (30 fps exactos, SIN audio!)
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
        pl.cleanup_blender_orphans()
        write_json(result_path, report)
        return 0

    except Exception as ex:
        import traceback
        report["ok"] = False
        report["error"] = f"{type(ex).__name__}: {ex}"
        report["traceback"] = traceback.format_exc()
        report["tiempo_render_s"] = round(time.perf_counter() - t0, 3)
        write_json(result_path, report)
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

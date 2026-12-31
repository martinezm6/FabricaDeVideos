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

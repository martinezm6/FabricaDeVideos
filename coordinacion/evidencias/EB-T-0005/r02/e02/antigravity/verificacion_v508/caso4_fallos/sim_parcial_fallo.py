import json, os, sys, time
from datetime import datetime
from pathlib import Path
args = sys.argv[1:]
job = json.loads(Path(args[args.index("--job") + 1]).read_text(encoding="utf-8"))
wp = Path(job["worker_progress_path"])
tot = int(job["shot_tl"]["frames_render"])
chunk = ("BLENDER_LOG_" + ("Y" * 100) + "\n") * 512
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

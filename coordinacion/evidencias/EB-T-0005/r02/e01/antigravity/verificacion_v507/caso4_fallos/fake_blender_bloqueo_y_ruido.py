import json, os, sys, time
from datetime import datetime
from pathlib import Path

args = sys.argv[1:]
job_p = Path(args[args.index("--job") + 1])
job = json.loads(job_p.read_text(encoding="utf-8"))
wp = Path(job["worker_progress_path"])
tot = int(job["shot_tl"]["frames_render"])

# Escupir >512 KB a stdout y >512 KB a stderr para probar que nunca bloquea por pipe lleno en Windows!
chunk = ("BLENDER_EEVEE_LOG_LINE_" + ("X" * 100) + "\n") * 512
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

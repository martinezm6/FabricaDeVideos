"""
Fase B de verificacion aislada para EB-T-0002/r01/e01:
  - Ejecuta render aislado en modo `preview` (540x960 @ 30fps, paso=1, 100% frames reales, sin cache previa)
    exclusivamente sobre las tomas T06_DESPERTAR_SALON (240 frames) y T09_CANCHA_RETA (277 frames)
    del guion original sin modificar (`guiones/EP_PRUEBA_T_EPISODIO_LARGO.json`).
  - Verifica con ffprobe ambos clips MP4 (resolucion, fps, frames exactos, 0 pistas de audio).
  - Genera hojas de contacto de 6 cuadros a lo largo de toda la duracion de T06 y de T09
    para inspeccion visual de rostro, mirada, eje de 180 grados y ausencia de obstruccion/colision.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from PIL import Image, ImageDraw, ImageFont
from motor_v5 import __version__ as MOTOR_VERSION
from motor_v5.director_automatico import producir_episodio
from motor_v5.entorno import detect_ffmpeg, detect_ffprobe, write_json

EVID_DIR = Path(__file__).resolve().parent
WORK_B = EVID_DIR / "tomas_completas_aisladas"
OUT_B = EVID_DIR / "revision_tomas_completas"
WORK_B.mkdir(parents=True, exist_ok=True)
OUT_B.mkdir(parents=True, exist_ok=True)


def probe_mp4(mp4_path: Path) -> dict:
    ffp = str(detect_ffprobe())
    raw = subprocess.check_output(
        [
            ffp, "-v", "error", "-count_frames",
            "-show_entries", "stream=codec_type,codec_name,width,height,r_frame_rate,nb_read_frames",
            "-show_entries", "format=duration,size",
            "-of", "json", str(mp4_path),
        ],
        text=True,
    )
    info = json.loads(raw)
    streams = info.get("streams", [])
    v_streams = [s for s in streams if s.get("codec_type") == "video"]
    a_streams = [s for s in streams if s.get("codec_type") == "audio"]
    v0 = v_streams[0] if v_streams else {}
    return {
        "archivo": mp4_path.name,
        "video_streams": len(v_streams),
        "audio_streams": len(a_streams),
        "codec": v0.get("codec_name"),
        "width": v0.get("width"),
        "height": v0.get("height"),
        "r_frame_rate": v0.get("r_frame_rate"),
        "nb_read_frames": int(v0.get("nb_read_frames", 0)),
        "duration_s": round(float(info.get("format", {}).get("duration", 0.0)), 3),
        "size_bytes": int(info.get("format", {}).get("size", 0)),
    }


def make_shot_strip(frames_dir: Path, total_frames: int, title: str, out_png: Path, fps: int = 30) -> list[int]:
    pcts = [0.0, 0.16, 0.36, 0.56, 0.78, 1.0]
    chosen = [max(1, min(total_frames, int(round(1 + p * (total_frames - 1))))) for p in pcts]
    pw, ph = 360, 640
    header_h = 36
    pad = 12
    cols = 3
    rows = 2
    cw = cols * pw + (cols + 1) * pad
    ch = rows * (ph + header_h) + (rows + 1) * pad + 54
    canvas = Image.new("RGB", (cw, ch), (22, 24, 30))
    draw = ImageDraw.Draw(canvas)
    try:
        f_title = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 21)
        f_lbl = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 14)
    except Exception:
        f_title = ImageFont.load_default()
        f_lbl = ImageFont.load_default()

    draw.text((pad, 14), f"{title} (Motor V{MOTOR_VERSION} — {total_frames} frames @ {fps}fps)", fill=(255, 214, 51), font=f_title)
    for idx, fr in enumerate(chosen):
        r, c = divmod(idx, cols)
        x = pad + c * (pw + pad)
        y = 54 + pad + r * (ph + header_h + pad)
        fp = frames_dir / f"frame_{fr:04d}.png"
        im = Image.open(fp).convert("RGB").resize((pw, ph), Image.Resampling.LANCZOS)
        canvas.paste(im, (x, y))
        t_s = (fr - 1) / float(fps)
        draw.rectangle([x, y + ph, x + pw, y + ph + header_h], fill=(38, 42, 52))
        draw.text((x + 8, y + ph + 9), f"Frame {fr:04d}/{total_frames}  (t = {t_s:.2f} s)", fill=(240, 244, 250), font=f_lbl)
    canvas.save(out_png)
    print(f"[OK] Hoja de toma completa guardada: {out_png} (frames={chosen})")
    return chosen


def main() -> int:
    orig_t = ROOT / "guiones/EP_PRUEBA_T_EPISODIO_LARGO.json"
    res = producir_episodio(
        guion_path=orig_t,
        mode="preview",
        resume=False,
        only_shots=["T06_DESPERTAR_SALON", "T09_CANCHA_RETA"],
        work_base_dir=WORK_B,
        report_out=OUT_B / "reporte_t06_t09_preview_aislado.json",
    )
    assert res["ok"], f"Fallo produccion aislada T06/T09: {res}"

    ep_dir = Path(res["ep_dir"])
    tomas_meta = {t["toma_id"]: t for t in res["reporte"]["tomas"]}

    summary = {"version_motor": MOTOR_VERSION, "tomas": {}}
    for sid, label in [
        ("T06_DESPERTAR_SALON", "EB-T-0002 Fase B — T06_DESPERTAR_SALON completa"),
        ("T09_CANCHA_RETA", "EB-T-0002 Fase B — T09_CANCHA_RETA completa"),
    ]:
        tinfo = tomas_meta[sid]
        mp4_p = ep_dir / "tomas" / f"{sid}_preview.mp4"
        frames_d = ep_dir / "frames" / f"{sid}_preview"
        total_f = int(tinfo["frames_totales_toma"])
        probe = probe_mp4(mp4_p)
        assert probe["audio_streams"] == 0, f"Audio inesperado en {sid}: {probe}"
        assert probe["nb_read_frames"] == total_f, f"Frames inconsistentes en {sid}: {probe}"
        sheet_p = OUT_B / f"hoja_toma_completa_{sid}.png"
        sampled = make_shot_strip(frames_d, total_f, label, sheet_p)
        summary["tomas"][sid] = {
            "mp4": str(mp4_p.relative_to(ROOT).as_posix()),
            "hoja_contacto": str(sheet_p.relative_to(ROOT).as_posix()),
            "frames_muestreados": sampled,
            "ffprobe": probe,
            "camara": tinfo.get("camara"),
            "tiempo_construccion_s": tinfo.get("tiempo_construccion_s"),
            "tiempo_render_s": tinfo.get("tiempo_render_s"),
            "memoria_rss_mb": tinfo.get("memoria_rss_mb"),
        }

    write_json(OUT_B / "resumen_fase_b_t06_t09.json", summary)
    print("[OK] Fase B completada exitosamente.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

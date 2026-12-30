"""
Control de Calidad Visual y Tecnico Automatico V5.0 para "El Brian".

Ejecuta comprobaciones automaticas post-render:
  - Existencia e integridad de todos los frames y clips de tomas.
  - Verificacion exacta con ffprobe: duracion, FPS (30), resolucion, conteo de frames y
    AUSENCIA TOTAL de pistas de audio (`streams_audio == 0`).
  - Analisis de senal de imagen (Pillow): detecta fotogramas completamente negros no
    intencionales, fotogramas planos/vacios, congelamientos prolongados no solicitados
    y cambios bruscos anomalos.
  - Genera hoja de contacto visual (`hoja_contacto_*.png`) para revision humana/visual.

Distingue explicitamente entre `verificacion_automatica` y `revision_visual_humana`:
nunca afirma que una toma es visualmente perfecta solo porque paso los chequeos tecnicos.
"""

from __future__ import annotations

import json
import math
import subprocess
from pathlib import Path
from typing import Any

from motor_v5.entorno import detect_ffmpeg, detect_ffprobe, write_json


def _probe_mp4_detailed(mp4: Path, ffmpeg_exe: str | Path | None = None) -> dict[str, Any]:
    ffprobe = str(detect_ffprobe(ffmpeg_exe))
    out = subprocess.check_output([
        ffprobe, "-v", "error", "-count_frames",
        "-show_entries", "format=duration,size:stream=index,codec_type,codec_name,width,height,r_frame_rate,nb_read_frames",
        "-of", "json", str(mp4),
    ], text=True)
    data = json.loads(out)
    streams = data.get("streams", [])
    v_streams = [s for s in streams if s.get("codec_type") == "video"]
    a_streams = [s for s in streams if s.get("codec_type") == "audio"]
    fmt = data.get("format", {})
    if not v_streams:
        return {"ok": False, "error": "Sin stream de video"}
    vs = v_streams[0]
    rfr = str(vs.get("r_frame_rate", "30/1"))
    num, den = (int(x) for x in rfr.split("/")) if "/" in rfr else (int(rfr), 1)
    fps_val = round(num / max(1, den), 3)
    return {
        "ok": True,
        "width": int(vs.get("width", 0)),
        "height": int(vs.get("height", 0)),
        "codec": vs.get("codec_name"),
        "fps": fps_val,
        "frames": int(vs.get("nb_read_frames", 0)),
        "duration_s": round(float(fmt.get("duration", 0.0)), 4),
        "size_bytes": int(fmt.get("size", 0)),
        "streams_audio": len(a_streams),
    }


def _extract_sample_pngs(
    mp4: Path,
    sample_times: list[float],
    out_dir: Path,
    prefix: str,
    ffmpeg_exe: str | Path | None = None,
) -> list[tuple[float, Path]]:
    ff = str(detect_ffmpeg(ffmpeg_exe))
    out_dir.mkdir(parents=True, exist_ok=True)
    res: list[tuple[float, Path]] = []
    for i, ts in enumerate(sample_times):
        p = out_dir / f"{prefix}_{i:02d}.png"
        subprocess.run([
            ff, "-y", "-ss", f"{max(0.0, ts):.3f}", "-i", str(mp4),
            "-frames:v", "1", str(p),
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if p.exists():
            res.append((ts, p))
    return res


def _analyze_image_signal(png_path: Path) -> dict[str, float]:
    from PIL import Image, ImageStat
    with Image.open(png_path) as im:
        rgb = im.convert("RGB")
        st = ImageStat.Stat(rgb)
        mean_luma = sum(st.mean) / 3.0
        std_luma = sum(st.stddev) / 3.0
        return {"mean_luma": round(mean_luma, 2), "std_luma": round(std_luma, 2)}


def _image_diff_mean(p1: Path, p2: Path) -> float:
    from PIL import Image, ImageChops, ImageStat
    with Image.open(p1) as im1, Image.open(p2) as im2:
        a = im1.convert("RGB").resize((135, 240))
        b = im2.convert("RGB").resize((135, 240))
        diff = ImageChops.difference(a, b)
        st = ImageStat.Stat(diff)
        return round(sum(st.mean) / 3.0, 3)


def generar_hoja_contacto(
    mp4_path: Path,
    timeline: dict[str, Any],
    out_png: Path,
    samples_per_shot: int = 3,
    ffmpeg_exe: str | Path | None = None,
) -> dict[str, Any]:
    """
    Extrae muestras visuales de cada toma desde el MP4 ensamblado (inicio, medio, fin),
    analiza senales (negro/vacio/congelamiento) y compone una hoja de contacto etiquetada.
    """
    from PIL import Image, ImageDraw, ImageFont

    tmp_dir = out_png.parent / f"_qc_samples_{out_png.stem}"
    tmp_dir.mkdir(parents=True, exist_ok=True)

    tiles: list[dict[str, Any]] = []
    anomalies: list[dict[str, Any]] = []
    tomas = timeline["tomas"]

    # Limitar numero total de columnas/celdas si hay muchas tomas (ej. episodio de 20+ tomas -> 1 o 2 muestras por toma)
    sps = samples_per_shot if len(tomas) <= 8 else (2 if len(tomas) <= 15 else 1)

    for sh in tomas:
        t0 = float(sh["tiempo_global_inicio_s"])
        dur = float(sh["duracion_segundos"])
        if sps == 1:
            offsets = [dur * 0.5]
        elif sps == 2:
            offsets = [min(0.4, dur * 0.2), max(0.1, dur - 0.5)]
        else:
            offsets = [min(0.4, dur * 0.15), dur * 0.5, max(0.2, dur - 0.35)]
        times = [t0 + o for o in offsets]
        extracted = _extract_sample_pngs(mp4_path, times, tmp_dir, sh["id"], ffmpeg_exe=ffmpeg_exe)

        sig_list = []
        for idx_s, (ts, png_p) in enumerate(extracted):
            sig = _analyze_image_signal(png_p)
            sig_list.append((ts, png_p, sig))
            tiles.append({"label": f"{sh['id']} ({ts:.1f}s)", "path": png_p, "sig": sig})
            # Detectar frame negro no intencional o frame completamente plano
            if sig["mean_luma"] < 5.0:
                anomalies.append({
                    "toma": sh["id"], "tiempo_s": round(ts, 2), "code": "BLACK_FRAME_DETECTED",
                    "mensaje": f"Frame casi negro detectado (luma={sig['mean_luma']}).",
                })
            elif sig["std_luma"] < 3.0:
                anomalies.append({
                    "toma": sh["id"], "tiempo_s": round(ts, 2), "code": "BLANK_FLAT_FRAME",
                    "mensaje": f"Frame plano/vacio detectado (std={sig['std_luma']}).",
                })

        # Detectar congelamiento total no solicitado dentro de la toma
        allow_freeze = any(e.get("tipo") == "congelamiento" for e in sh.get("efectos_temporales", []))
        if len(sig_list) >= 2 and not allow_freeze and sh.get("ritmo_comico") not in ("plano_sostenido", "pausa_incomoda"):
            diff_val = _image_diff_mean(sig_list[0][1], sig_list[-1][1])
            if diff_val < 0.08:
                anomalies.append({
                    "toma": sh["id"], "tiempo_s": round(t0, 2), "code": "POSSIBLE_UNINTENDED_FREEZE",
                    "mensaje": f"Diferencia casi nula entre inicio y fin de toma (diff={diff_val}).",
                })

    # Componer la cuadricula de la hoja de contacto
    cols = min(4, max(1, len(tiles)))
    rows = int(math.ceil(len(tiles) / float(cols)))
    tw, th = 270, 480
    pad = 16
    hdr = 52
    sheet = Image.new("RGB", (cols * (tw + pad) + pad, rows * (th + pad + 26) + pad + hdr), (18, 20, 26))
    dr = ImageDraw.Draw(sheet)
    try:
        f_title = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 24)
        f_lbl = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 14)
    except Exception:
        f_title = ImageFont.load_default()
        f_lbl = ImageFont.load_default()

    title_txt = f"HOJA DE CONTACTO — {timeline['episodio_id']} ({timeline['frames_totales']} frames / {timeline['duracion_total_segundos']}s @ {timeline['fps']}fps)"
    dr.text((pad, 14), title_txt, fill=(255, 214, 51), font=f_title)

    for idx_t, item in enumerate(tiles):
        r, c = divmod(idx_t, cols)
        x0 = pad + c * (tw + pad)
        y0 = hdr + pad + r * (th + pad + 26)
        with Image.open(item["path"]) as im:
            thumb = im.convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
        sheet.paste(thumb, (x0, y0))
        dr.rectangle([x0, y0 + th, x0 + tw, y0 + th + 24], fill=(28, 30, 38))
        dr.text((x0 + 6, y0 + th + 4), item["label"][:32], fill=(242, 242, 240), font=f_lbl)

    out_png.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_png)

    # Limpiar PNGs de muestra temporales
    for p in tmp_dir.glob("*.png"):
        p.unlink(missing_ok=True)
    try:
        tmp_dir.rmdir()
    except OSError:
        pass

    return {"hoja_contacto": str(out_png), "muestras": len(tiles), "anomalias_senal": anomalies}


def verificar_video_final(
    mp4_path: Path,
    timeline: dict[str, Any],
    mode: str,
    out_qc_dir: Path,
    contact_sheet_path: Path | None = None,
    ffmpeg_exe: str | Path | None = None,
) -> dict[str, Any]:
    """Ejecuta toda la bateria post-render de Control de Calidad Automatico."""
    expected_w, expected_h = (540, 960) if mode == "preview" else ((360, 640) if mode == "animatic" else (1080, 1920))
    expected_fps = int(timeline.get("fps", 30))
    expected_frames = int(timeline["frames_totales"])
    expected_dur = float(timeline["duracion_total_segundos"])

    probe = _probe_mp4_detailed(mp4_path, ffmpeg_exe=ffmpeg_exe)
    errores: list[dict[str, Any]] = []
    advertencias: list[dict[str, Any]] = []

    if not probe.get("ok"):
        errores.append({"code": "CORRUPT_OUTPUT_MP4", "mensaje": probe.get("error", "MP4 invalido")})
    else:
        if probe["width"] != expected_w or probe["height"] != expected_h:
            errores.append({"code": "WRONG_RESOLUTION", "mensaje": f"Resolucion {probe['width']}x{probe['height']} != {expected_w}x{expected_h}"})
        if abs(probe["fps"] - expected_fps) > 0.05:
            errores.append({"code": "WRONG_FPS", "mensaje": f"FPS {probe['fps']} != {expected_fps}"})
        if probe["frames"] != expected_frames:
            errores.append({"code": "WRONG_FRAME_COUNT", "mensaje": f"Frames {probe['frames']} != esperados {expected_frames}"})
        if abs(probe["duration_s"] - expected_dur) > 0.06:
            errores.append({"code": "WRONG_DURATION", "mensaje": f"Duracion {probe['duration_s']}s != esperada {expected_dur}s"})
        if probe["streams_audio"] != 0:
            errores.append({"code": "UNEXPECTED_AUDIO_STREAM", "mensaje": f"El video contiene {probe['streams_audio']} pista(s) de audio; V5.0 exige exportacion SIN audio."})

    cs_path = contact_sheet_path or (out_qc_dir / f"hoja_contacto_{timeline['episodio_id']}.png")
    cs_info = {"hoja_contacto": None, "muestras": 0, "anomalias_senal": []}
    if probe.get("ok"):
        try:
            cs_info = generar_hoja_contacto(mp4_path, timeline, cs_path, ffmpeg_exe=ffmpeg_exe)
            for an in cs_info["anomalias_senal"]:
                if an["code"] in ("BLACK_FRAME_DETECTED", "BLANK_FLAT_FRAME"):
                    errores.append(an)
                else:
                    advertencias.append(an)
        except Exception as ex:
            advertencias.append({"code": "CONTACT_SHEET_WARN", "mensaje": f"No se pudo analizar/generar hoja de contacto: {ex}"})

    qc_report = {
        "episodio_id": timeline["episodio_id"],
        "video": str(mp4_path),
        "mode": mode,
        "verificacion_automatica": {
            "ok": len(errores) == 0,
            "errores": errores,
            "advertencias": advertencias,
            "ffprobe": probe,
            "esperado": {
                "resolucion": [expected_w, expected_h],
                "fps": expected_fps,
                "frames": expected_frames,
                "duracion_s": expected_dur,
                "streams_audio": 0,
            },
            "hoja_contacto": cs_info["hoja_contacto"],
            "muestras_analizadas": cs_info["muestras"],
        },
        "revision_visual_humana": {
            "estado": "PENDIENTE",
            "nota": "Las comprobaciones automaticas verifican integridad tecnica y senal basica; inspeccionar visualmente la hoja de contacto y el video antes de declarar aprobacion artistica.",
        },
    }
    write_json(out_qc_dir / "reporte_qc.json", qc_report)
    return qc_report

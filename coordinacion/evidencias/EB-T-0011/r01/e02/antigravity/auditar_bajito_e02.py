#!/usr/bin/env python3
"""
Auditoria tecnica, audiovisual y comparativa visual e01 vs e02 para EB-T-0011/r01/e02 ("Bajito").

Genera en coordinacion/evidencias/EB-T-0011/r01/e02/antigravity/revision_visual/:
  - auditoria_bajito_e02.json (metricas exactas C1/C2/C3 + stream hash + SHA-256)
  - mosaico_c2_bocas_L01_L04.png
  - mosaico_c2_bocas_L05_L09.png (con zooms de AMBAS bocas en B06: L07, L08, L09 y cierre)
  - mosaico_c3_actuacion_y_remate.png
  - comparativa_e01_vs_e02.png (lado a lado en 8 momentos clave de B01, B03, B05 y B06)
  - comparativa_zoom_bocas_e01_vs_e02.png (zoom de rostros/bocas en B01 y B06: e01 vs e02)
"""

from __future__ import annotations

import array
import hashlib
import json
import math
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[6]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from motor_v5.entorno import detect_ffmpeg, detect_ffprobe, read_json, write_json

EVID_DIR = Path(__file__).resolve().parent
REV_DIR = EVID_DIR / "revision_visual"
FRAMES_E02 = REV_DIR / "_frames_e02"
FRAMES_E01 = ROOT / "coordinacion/evidencias/EB-T-0011/r01/e01/antigravity/revision_visual/_frames_mp4"
MP4_E01_VOCES = ROOT / "coordinacion/evidencias/EB-T-0011/r01/e01/antigravity/Bajito_preview_voces.mp4"

MP4_MUDO = EVID_DIR / "Bajito_preview_mudo.mp4"
MP4_VOCES = EVID_DIR / "Bajito_preview_voces.mp4"
WAV_SRC = ROOT / "coordinacion/evidencias/EB-C-0001/r01/e01/codex/Bajito.wav"
TL_CODEX = ROOT / "coordinacion/evidencias/EB-C-0001/r01/e01/codex/timeline_dialogos.json"
TL_GEN = EVID_DIR / "work/EB_C_0001_BAJITO/timeline_dialogos.json"


def _sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest().upper()


def _video_stream_sha256(mp4: Path) -> str:
    ff = str(detect_ffmpeg())
    out = subprocess.check_output(
        [ff, "-v", "error", "-i", str(mp4), "-map", "0:v:0", "-c", "copy", "-f", "hash", "-hash", "sha256", "-"],
        text=True,
    ).strip()
    return out


def _probe(path: Path) -> dict:
    ffp = str(detect_ffprobe(detect_ffmpeg()))
    out = subprocess.check_output(
        [
            ffp, "-v", "error", "-count_frames",
            "-show_entries", "format=duration,size",
            "-show_entries", "stream=index,codec_type,codec_name,width,height,r_frame_rate,avg_frame_rate,nb_read_frames,duration,sample_rate,channels",
            "-of", "json", str(path),
        ],
        text=True,
    )
    return json.loads(out)


def _decode_pcm_mono_24k(media_path: Path) -> list[int]:
    ff = str(detect_ffmpeg())
    raw = subprocess.check_output(
        [ff, "-v", "error", "-i", str(media_path), "-vn", "-ac", "1", "-ar", "24000", "-f", "s16le", "-"],
    )
    arr = array.array("h")
    arr.frombytes(raw)
    return list(arr)


def _rms_dbfs(samples: list[int]) -> float:
    if not samples:
        return -120.0
    s2 = sum(x * x for x in samples) / float(len(samples))
    if s2 <= 0.0:
        return -120.0
    return round(20.0 * math.log10(math.sqrt(s2) / 32768.0), 2)


def _peak_dbfs(samples: list[int]) -> float:
    if not samples:
        return -120.0
    pk = max(abs(x) for x in samples)
    if pk <= 0:
        return -120.0
    return round(20.0 * math.log10(pk / 32768.0), 2)


def _active_bounds(samples: list[int], start_s: float, end_s: float, sr: int = 24000, thresh_db: float = -52.0) -> tuple[float | None, float | None]:
    step = int(sr * 0.01)
    i0 = max(0, int(round(start_s * sr)))
    i1 = min(len(samples), int(round(end_s * sr)))
    first_t = None
    last_t = None
    pos = i0
    while pos + step <= i1:
        db = _rms_dbfs(samples[pos:pos + step])
        if db >= thresh_db:
            t_cur = pos / float(sr)
            if first_t is None:
                first_t = t_cur
            last_t = (pos + step) / float(sr)
        pos += step
    return (round(first_t, 3) if first_t is not None else None, round(last_t, 3) if last_t is not None else None)


def _forma_en_tiempo(dlg: dict, t_global_s: float) -> str:
    t0 = float(dlg["tiempo_global_inicio_s"])
    t1 = float(dlg["tiempo_global_fin_s"])
    if t_global_s < t0 or t_global_s >= t1:
        return "X(sil)"
    rel = t_global_s - t0
    for ph in dlg.get("fonemas_externos", []):
        if float(ph["t_inicio_s"]) <= rel < float(ph["t_fin_s"]):
            return str(ph["forma"])
    return "X"


def _make_grid(tiles: list[tuple[Image.Image, str]], cols: int, tile_w: int, tile_h: int, title: str, out_path: Path) -> None:
    rows = max(1, (len(tiles) + cols - 1) // cols)
    pad = 10
    hdr_h = 36
    lbl_h = 36
    cw = cols * (tile_w + pad) + pad
    ch = hdr_h + rows * (tile_h + lbl_h + pad) + pad
    canvas = Image.new("RGB", (cw, ch), (20, 22, 26))
    draw = ImageDraw.Draw(canvas)
    try:
        font_hdr = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 16)
        font_lbl = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 13)
    except OSError:
        font_hdr = ImageFont.load_default()
        font_lbl = ImageFont.load_default()
    draw.text((12, 9), title, fill=(255, 220, 90), font=font_hdr)
    for idx, (im, label) in enumerate(tiles):
        r, c = divmod(idx, cols)
        x = pad + c * (tile_w + pad)
        y = hdr_h + r * (tile_h + lbl_h + pad)
        im_r = im.resize((tile_w, tile_h), Image.Resampling.LANCZOS)
        canvas.paste(im_r, (x, y))
        draw.rectangle([x, y + tile_h, x + tile_w, y + tile_h + lbl_h], fill=(32, 35, 42))
        lines = label.split("\n")
        for li, ln in enumerate(lines[:2]):
            draw.text((x + 6, y + tile_h + 3 + li * 16), ln, fill=(235, 240, 245), font=font_lbl)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_path)


def _load_frame(folder: Path, frame_idx_0: int) -> Image.Image:
    p = folder / f"f_{frame_idx_0 + 1:04d}.png"
    return Image.open(p).convert("RGB")


def _crop_norm(im: Image.Image, box_norm: tuple[float, float, float, float]) -> Image.Image:
    w, h = im.size
    x0, y0, x1, y1 = box_norm
    return im.crop((int(w * x0), int(h * y0), int(w * x1), int(h * y1)))


def _roi_diff_mad(im_a: Image.Image, im_b: Image.Image, box_norm: tuple[float, float, float, float]) -> float:
    ca = _crop_norm(im_a, box_norm).tobytes()
    cb = _crop_norm(im_b, box_norm).tobytes()
    if not ca or len(ca) != len(cb):
        return 0.0
    return round(sum(abs(x - y) for x, y in zip(ca, cb)) / float(len(ca)), 3)


def main() -> int:
    REV_DIR.mkdir(parents=True, exist_ok=True)
    ff = str(detect_ffmpeg())

    # Extraer los 741 cuadros de e02
    FRAMES_E02.mkdir(parents=True, exist_ok=True)
    if len(list(FRAMES_E02.glob("f_*.png"))) != 741:
        subprocess.run(
            [ff, "-y", "-v", "error", "-i", str(MP4_VOCES), str(FRAMES_E02 / "f_%04d.png")],
            check=True,
        )

    # Asegurar frames de e01 (sin modificar e01; si no existieran, decodificar en temp dentro de e02)
    e01_frames_dir = FRAMES_E01
    if not e01_frames_dir.exists() or len(list(e01_frames_dir.glob("f_*.png"))) != 741:
        e01_frames_dir = REV_DIR / "_frames_e01_ref"
        e01_frames_dir.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            [ff, "-y", "-v", "error", "-i", str(MP4_E01_VOCES), str(e01_frames_dir / "f_%04d.png")],
            check=True,
        )

    tl_ref = read_json(TL_CODEX)
    tl_gen = read_json(TL_GEN)
    probe_mudo = _probe(MP4_MUDO)
    probe_voces = _probe(MP4_VOCES)
    vhash_mudo = _video_stream_sha256(MP4_MUDO)
    vhash_voces = _video_stream_sha256(MP4_VOCES)

    # 1. Cotejar timeline_dialogos generado vs referencia Codex
    dlgs_ref = tl_ref["dialogos"]
    dlgs_gen = tl_gen["dialogos"]
    tl_diffs = []
    for dr, dg in zip(dlgs_ref, dlgs_gen):
        for k in ("dialogo_id", "toma_id", "personaje", "frame_inicial", "frame_final", "tiempo_global_inicio_s", "tiempo_global_fin_s"):
            if dr.get(k) != dg.get(k):
                tl_diffs.append({"id": dr["dialogo_id"], "campo": k, "ref": dr.get(k), "gen": dg.get(k)})
        if len(dr.get("fonemas_externos", [])) != len(dg.get("fonemas_externos", [])):
            tl_diffs.append({"id": dr["dialogo_id"], "campo": "fonemas_len", "ref": len(dr.get("fonemas_externos", [])), "gen": len(dg.get("fonemas_externos", []))})

    # 2. Analisis de audio en Bajito_preview_voces.mp4 vs Bajito.wav
    pcm_mp4 = _decode_pcm_mono_24k(MP4_VOCES)
    pcm_wav = _decode_pcm_mono_24k(WAV_SRC)
    sr = 24000

    lineas_audio = []
    for idx, d in enumerate(dlgs_ref):
        t0 = float(d["tiempo_global_inicio_s"])
        t1 = float(d["tiempo_global_fin_s"])
        prev_end = float(dlgs_ref[idx - 1]["tiempo_global_fin_s"]) if idx > 0 else 0.0
        next_start = float(dlgs_ref[idx + 1]["tiempo_global_inicio_s"]) if idx + 1 < len(dlgs_ref) else 24.7
        win_s = max(prev_end + 0.05, t0 - 0.15)
        win_e = min(next_start - 0.05, t1 + 0.15)

        i0_mp4, i1_mp4 = int(t0 * sr), min(len(pcm_mp4), int(t1 * sr))
        i0_wav, i1_wav = int(t0 * sr), min(len(pcm_wav), int(t1 * sr))
        rms_mp4 = _rms_dbfs(pcm_mp4[i0_mp4:i1_mp4])
        pk_mp4 = _peak_dbfs(pcm_mp4[i0_mp4:i1_mp4])
        rms_wav = _rms_dbfs(pcm_wav[i0_wav:i1_wav])

        thr = -60.0 if d["modo_interpretacion"] == "susurro" else -50.0
        det_s_mp4, det_e_mp4 = _active_bounds(pcm_mp4, win_s, win_e, sr=sr, thresh_db=thr)
        det_s_wav, det_e_wav = _active_bounds(pcm_wav, win_s, win_e, sr=sr, thresh_db=thr)

        lineas_audio.append({
            "dialogo_id": d["dialogo_id"],
            "toma_id": d["toma_id"],
            "personaje": d["personaje"],
            "modo": d["modo_interpretacion"],
            "tl_inicio_s": t0,
            "tl_fin_s": t1,
            "tl_frame_ini": d["frame_inicial"],
            "tl_frame_fin": d["frame_final"],
            "mp4_det_ini_s": det_s_mp4,
            "mp4_det_fin_s": det_e_mp4,
            "wav_det_ini_s": det_s_wav,
            "wav_det_fin_s": det_e_wav,
            "delta_mp4_vs_wav_ini_ms": round((det_s_mp4 - det_s_wav) * 1000.0, 1) if (det_s_mp4 is not None and det_s_wav is not None) else None,
            "delta_mp4_vs_wav_fin_ms": round((det_e_mp4 - det_e_wav) * 1000.0, 1) if (det_e_mp4 is not None and det_e_wav is not None) else None,
            "mp4_rms_dbfs": rms_mp4,
            "mp4_peak_dbfs": pk_mp4,
            "wav_rms_dbfs": rms_wav,
            "delta_rms_mp4_vs_wav_db": round(rms_mp4 - rms_wav, 2),
        })

    rms_inicio = _rms_dbfs(pcm_mp4[0:int(0.38 * sr)])
    rms_pausa_l04 = _rms_dbfs(pcm_mp4[int(14.60 * sr):int(15.85 * sr)])
    rms_cierre = _rms_dbfs(pcm_mp4[int(23.80 * sr):len(pcm_mp4)])
    rms_normales = [x["mp4_rms_dbfs"] for x in lineas_audio if x["modo"] != "susurro"]
    rms_susurros = [x["mp4_rms_dbfs"] for x in lineas_audio if x["modo"] == "susurro"]
    avg_normal = round(sum(rms_normales) / len(rms_normales), 2)
    avg_susurro = round(sum(rms_susurros) / len(rms_susurros), 2)

    d_by_id = {d["dialogo_id"]: d for d in dlgs_ref}

    # Crops calibrados para encuadre e02:
    # B01/B06 (R7): Brian rostro=(0.00, 0.28, 0.44, 0.50), Lety rostro=(0.62, 0.28, 1.00, 0.50), ambos=(0.00, 0.27, 1.00, 0.60)
    # B03/B05 (Q5): Brian rostro=(0.04, 0.14, 0.88, 0.50)
    # B02/B04 (orig): Lety rostro=(0.05, 0.05, 0.95, 0.55)
    CROP_DOS_AMBOS = (0.00, 0.27, 1.00, 0.60)
    CROP_DOS_BRIAN = (0.00, 0.30, 0.44, 0.52)
    CROP_DOS_LETY = (0.60, 0.28, 1.00, 0.50)
    CROP_PP_BRIAN = (0.02, 0.12, 0.88, 0.50)
    CROP_PP_LETY = (0.05, 0.05, 0.95, 0.55)

    # 3A. Mosaico C2 parte 1 (L01-L04)
    tiles_c2_a: list[tuple[Image.Image, str]] = []
    for fidx, tag in [
        (5, "B01 f005 (0.17s) SILENCIO\nAmbos en reposo X"),
        (28, f"B01 f028 (0.93s) L01 Brian={_forma_en_tiempo(d_by_id['L01'], 28/30)}\nLety oyente reposo X"),
        (156, f"B01 f156 (5.20s) L01 Brian={_forma_en_tiempo(d_by_id['L01'], 156/30)}\nLety oyente reposo X"),
        (175, "B01 f175 (5.83s) SILENCIO\nAmbos en reposo X"),
    ]:
        tiles_c2_a.append((_crop_norm(_load_frame(FRAMES_E02, fidx), CROP_DOS_AMBOS), tag))
    for fidx, tag in [
        (185, "B02 f185 (6.17s) Lety SILENCIO"),
        (213, f"B02 f213 (7.10s) L02 Lety={_forma_en_tiempo(d_by_id['L02'], 213/30)}"),
        (225, f"B02 f225 (7.50s) L02 Lety={_forma_en_tiempo(d_by_id['L02'], 225/30)}"),
        (240, "B02 f240 (8.00s) Lety SILENCIO"),
    ]:
        tiles_c2_a.append((_crop_norm(_load_frame(FRAMES_E02, fidx), CROP_PP_LETY), tag))
    for fidx, tag in [
        (248, "B03 f248 (8.27s) Brian SILENCIO"),
        (272, f"B03 f272 (9.07s) L03 Brian={_forma_en_tiempo(d_by_id['L03'], 272/30)}"),
        (357, f"B03 f357 (11.90s) L03 Brian={_forma_en_tiempo(d_by_id['L03'], 357/30)}"),
        (375, "B03 f375 (12.50s) Brian SILENCIO"),
    ]:
        tiles_c2_a.append((_crop_norm(_load_frame(FRAMES_E02, fidx), CROP_PP_BRIAN), tag))
    for fidx, tag in [
        (383, "B04 f383 (12.77s) Lety SILENCIO"),
        (393, f"B04 f393 (13.10s) L04 Lety={_forma_en_tiempo(d_by_id['L04'], 393/30)}"),
        (428, f"B04 f428 (14.27s) L04 Lety={_forma_en_tiempo(d_by_id['L04'], 428/30)}"),
        (458, "B04 f458 (15.27s) PAUSA 1.34s"),
    ]:
        tiles_c2_a.append((_crop_norm(_load_frame(FRAMES_E02, fidx), CROP_PP_LETY), tag))

    _make_grid(
        tiles_c2_a, cols=4, tile_w=270, tile_h=240,
        title="EB-T-0011/e02 C2: Bocas hablante vs silencio/oyente (B01-B04 / L01-L04)",
        out_path=REV_DIR / "mosaico_c2_bocas_L01_L04.png",
    )

    # 3B. Mosaico C2 parte 2 (L05-L09 + zooms de AMBAS bocas en B06!)
    tiles_c2_b: list[tuple[Image.Image, str]] = []
    for fidx, tag in [
        (473, "B05 f473 (15.77s) SILENCIO pre-L05"),
        (484, f"B05 f484 (16.13s) L05 Brian={_forma_en_tiempo(d_by_id['L05'], 484/30)}"),
        (527, f"B05 f527 (17.57s) L06 susurro={_forma_en_tiempo(d_by_id['L06'], 527/30)}"),
        (554, f"B05 f554 (18.47s) L06 susurro={_forma_en_tiempo(d_by_id['L06'], 554/30)}"),
    ]:
        tiles_c2_b.append((_crop_norm(_load_frame(FRAMES_E02, fidx), CROP_PP_BRIAN), tag))

    # B06 L07 (Lety habla, Brian oyente)
    for fidx, tag, crop in [
        (610, "B06 f610 (20.33s) SILENCIO\nLety reposo X", CROP_DOS_LETY),
        (627, f"B06 f627 (20.90s) L07 Lety={_forma_en_tiempo(d_by_id['L07'], 627/30)}\nZoom Lety susurro", CROP_DOS_LETY),
        (634, f"B06 f634 (21.13s) L07 Lety={_forma_en_tiempo(d_by_id['L07'], 634/30)}\nZoom Lety susurro", CROP_DOS_LETY),
        (627, "B06 f627 (20.90s) L07 Brian OYENTE\nZoom Brian reposo X", CROP_DOS_BRIAN),
    ]:
        tiles_c2_b.append((_crop_norm(_load_frame(FRAMES_E02, fidx), crop), tag))

    # B06 L08 (Brian habla "¿Mande?", Lety oyente) — AHORA 100% VISIBLE!
    for fidx, tag, crop in [
        (652, "B06 f652 (21.73s) SILENCIO pre-L08\nZoom Brian reposo X", CROP_DOS_BRIAN),
        (666, f"B06 f666 (22.20s) L08 Brian={_forma_en_tiempo(d_by_id['L08'], 666/30)}\nZoom Brian '¿Mande?'", CROP_DOS_BRIAN),
        (673, f"B06 f673 (22.43s) L08 Brian={_forma_en_tiempo(d_by_id['L08'], 673/30)}\nZoom Brian '¿Mande?'", CROP_DOS_BRIAN),
        (666, "B06 f666 (22.20s) L08 Lety OYENTE\nZoom Lety reposo X", CROP_DOS_LETY),
    ]:
        tiles_c2_b.append((_crop_norm(_load_frame(FRAMES_E02, fidx), crop), tag))

    # B06 L09 (Lety habla "¡Que no te fio!", Brian oyente) + Cierre 0.94s (ambos X)
    for fidx, tag, crop in [
        (696, f"B06 f696 (23.20s) L09 Lety={_forma_en_tiempo(d_by_id['L09'], 696/30)}\nZoom Lety remate", CROP_DOS_LETY),
        (702, f"B06 f702 (23.40s) L09 Lety={_forma_en_tiempo(d_by_id['L09'], 702/30)}\nZoom Lety remate", CROP_DOS_LETY),
        (696, "B06 f696 (23.20s) L09 Brian OYENTE\nZoom Brian reposo X + confusion", CROP_DOS_BRIAN),
        (731, "B06 f731 (24.37s) CIERRE 0.94s\nAmbos en reposo X + reaccion", CROP_DOS_AMBOS),
    ]:
        tiles_c2_b.append((_crop_norm(_load_frame(FRAMES_E02, fidx), crop), tag))

    _make_grid(
        tiles_c2_b, cols=4, tile_w=270, tile_h=240,
        title="EB-T-0011/e02 C2: Foco L05-L09 y aislamiento completo de AMBAS bocas en B06",
        out_path=REV_DIR / "mosaico_c2_bocas_L05_L09.png",
    )

    # 3C. Mosaico C3: actuacion completa y progresion de remate B06 sin corte
    tiles_c3: list[tuple[Image.Image, str]] = []
    for fidx, tag in [
        (28, "B01 f028 (0.9s) Dos 3/4 / L01"),
        (156, "B01 f156 (5.2s) Dos 3/4 / fin L01"),
        (210, "B02 f210 (7.0s) Lety / sospecha"),
        (310, "B03 f310 (10.3s) Brian / explicar"),
        (405, "B04 f405 (13.5s) Lety / brazos_cruz."),
        (462, "B04 f462 (15.4s) Lety / pausa 1.34s"),
        (485, "B05 f485 (16.2s) Brian / L05 disimular"),
        (554, "B05 f554 (18.5s) Brian / L06 susurro"),
        (610, "B06 f610 (20.3s) Dos / inicio B06"),
        (627, "B06 f627 (20.9s) Dos / L07 susurro Lety"),
        (666, "B06 f666 (22.2s) Dos / L08 Brian Mande"),
        (673, "B06 f673 (22.4s) Dos / L08 fin Mande"),
        (696, "B06 f696 (23.2s) Dos / L09 Lety remate"),
        (718, "B06 f718 (23.9s) Dos / cierre inicio"),
        (731, "B06 f731 (24.4s) Dos / cierre confusion"),
        (740, "B06 f740 (24.7s) Dos / ultimo cuadro"),
    ]:
        tiles_c3.append((_load_frame(FRAMES_E02, fidx), tag))

    _make_grid(
        tiles_c3, cols=4, tile_w=240, tile_h=426,
        title="EB-T-0011/e02 C3: Eje, visera, dos rostros en 3/4 y remate completo B06 sin corte",
        out_path=REV_DIR / "mosaico_c3_actuacion_y_remate.png",
    )

    # 3D. Comparativa visual directa e01 vs e02 (8 pares lado a lado: 4 columnas = 2 pares por fila!)
    comp_moments = [
        (28, "B01 f028 (0.93s) L01 Brian habla"),
        (310, "B03 f310 (10.33s) Primer plano Brian"),
        (485, "B05 f485 (16.17s) L05 intentar_disim."),
        (554, "B05 f554 (18.47s) L06 susurro + visera"),
        (627, "B06 f627 (20.90s) L07 Lety susurro"),
        (666, "B06 f666 (22.20s) L08 Brian '¿Mande?'"),
        (696, "B06 f696 (23.20s) L09 Lety remate"),
        (731, "B06 f731 (24.37s) Cierre 0.94s reaccion"),
    ]
    tiles_comp: list[tuple[Image.Image, str]] = []
    for fidx, desc in comp_moments:
        tiles_comp.append((_load_frame(e01_frames_dir, fidx), f"e01 | {desc}"))
        tiles_comp.append((_load_frame(FRAMES_E02, fidx), f"e02 | {desc}"))

    _make_grid(
        tiles_comp, cols=4, tile_w=240, tile_h=426,
        title="Comparativa Visual Directa EB-T-0011/r01: e01 (izq) vs e02 (der) en 8 momentos clave",
        out_path=REV_DIR / "comparativa_e01_vs_e02.png",
    )

    # 3E. Zoom comparativo de rostros/bocas e01 vs e02 en planos de dos (B01 y B06)
    tiles_zcomp: list[tuple[Image.Image, str]] = []
    for fidx, desc in [
        (28, "B01 f028 L01 Brian (C)"),
        (627, "B06 f627 L07 Lety susurro"),
        (666, "B06 f666 L08 Brian '¿Mande?' (C)"),
        (731, "B06 f731 Cierre 0.94s confusion"),
    ]:
        tiles_zcomp.append((_crop_norm(_load_frame(e01_frames_dir, fidx), (0.00, 0.25, 1.00, 0.62)), f"e01 | {desc}"))
        tiles_zcomp.append((_crop_norm(_load_frame(FRAMES_E02, fidx), CROP_DOS_AMBOS), f"e02 | {desc}"))

    _make_grid(
        tiles_zcomp, cols=2, tile_w=460, tile_h=280,
        title="Comparativa Zoom Rostros/Bocas en Planos de Dos (B01 y B06): e01 vs e02",
        out_path=REV_DIR / "comparativa_zoom_bocas_e01_vs_e02.png",
    )

    # 4. Medicion cuantitativa de movimiento de boca (hablante vs oyente) en ROI calibrados para e02
    roi_brian_boca_dos = (0.20, 0.40, 0.34, 0.46)
    roi_lety_boca_dos = (0.67, 0.38, 0.80, 0.44)
    roi_brian_boca_pp = (0.32, 0.33, 0.56, 0.42)
    roi_lety_boca_pp = (0.22, 0.30, 0.52, 0.40)

    med_bocas = {
        "B01_brian_L01_silencio_vs_C_f005_vs_f028": _roi_diff_mad(_load_frame(FRAMES_E02, 5), _load_frame(FRAMES_E02, 28), roi_brian_boca_dos),
        "B01_lety_oyente_durante_L01_f005_vs_f028": _roi_diff_mad(_load_frame(FRAMES_E02, 5), _load_frame(FRAMES_E02, 28), roi_lety_boca_dos),
        "B06_lety_L07_silencio_vs_G_f610_vs_f634": _roi_diff_mad(_load_frame(FRAMES_E02, 610), _load_frame(FRAMES_E02, 634), roi_lety_boca_dos),
        "B06_brian_oyente_durante_L07_f610_vs_f627": _roi_diff_mad(_load_frame(FRAMES_E02, 610), _load_frame(FRAMES_E02, 627), roi_brian_boca_dos),
        "B06_brian_L08_silencio_vs_C_f652_vs_f666": _roi_diff_mad(_load_frame(FRAMES_E02, 652), _load_frame(FRAMES_E02, 666), roi_brian_boca_dos),
        "B06_lety_oyente_durante_L08_f652_vs_f666": _roi_diff_mad(_load_frame(FRAMES_E02, 652), _load_frame(FRAMES_E02, 666), roi_lety_boca_dos),
        "B06_lety_L09_silencio_vs_A_f652_vs_f696": _roi_diff_mad(_load_frame(FRAMES_E02, 652), _load_frame(FRAMES_E02, 696), roi_lety_boca_dos),
        "B06_brian_oyente_durante_L09_f684_vs_f696": _roi_diff_mad(_load_frame(FRAMES_E02, 684), _load_frame(FRAMES_E02, 696), roi_brian_boca_dos),
        "B04_lety_L04_silencio_vs_D_f383_vs_f393": _roi_diff_mad(_load_frame(FRAMES_E02, 383), _load_frame(FRAMES_E02, 393), roi_lety_boca_pp),
        "B05_brian_L05_silencio_vs_B_f473_vs_f484": _roi_diff_mad(_load_frame(FRAMES_E02, 473), _load_frame(FRAMES_E02, 484), roi_brian_boca_pp),
        "B05_brian_L06_silencio_vs_C_f516_vs_f554": _roi_diff_mad(_load_frame(FRAMES_E02, 516), _load_frame(FRAMES_E02, 554), roi_brian_boca_pp),
    }

    resumen = {
        "c1_ffprobe_mudo": probe_mudo,
        "c1_ffprobe_voces": probe_voces,
        "c1_video_stream_hash_mudo": vhash_mudo,
        "c1_video_stream_hash_voces": vhash_voces,
        "c1_video_stream_copy_identico": (vhash_mudo == vhash_voces),
        "c1_timeline_diferencias_vs_codex": tl_diffs,
        "c1_timeline_sha256_identico": (_sha256_file(TL_GEN) == _sha256_file(TL_CODEX)),
        "c1_lineas_audio": lineas_audio,
        "c1_silencios_y_susurros": {
            "inicio_0_a_038s_rms_dbfs": rms_inicio,
            "pausa_tras_L04_1460_a_1585s_rms_dbfs": rms_pausa_l04,
            "pausa_tras_L04_duracion_timeline_s": round(15.9 - 14.559, 3),
            "cierre_2380_a_2470s_rms_dbfs": rms_cierre,
            "cierre_duracion_timeline_s": round(24.7 - 23.76, 3),
            "avg_normales_rms_dbfs": avg_normal,
            "avg_susurros_L06_L07_rms_dbfs": avg_susurro,
            "diferencia_susurro_vs_normal_db": round(avg_susurro - avg_normal, 2),
        },
        "c2_medicion_roi_bocas_mad": med_bocas,
        "mosaicos": [
            "coordinacion/evidencias/EB-T-0011/r01/e02/antigravity/revision_visual/mosaico_c2_bocas_L01_L04.png",
            "coordinacion/evidencias/EB-T-0011/r01/e02/antigravity/revision_visual/mosaico_c2_bocas_L05_L09.png",
            "coordinacion/evidencias/EB-T-0011/r01/e02/antigravity/revision_visual/mosaico_c3_actuacion_y_remate.png",
            "coordinacion/evidencias/EB-T-0011/r01/e02/antigravity/revision_visual/comparativa_e01_vs_e02.png",
            "coordinacion/evidencias/EB-T-0011/r01/e02/antigravity/revision_visual/comparativa_zoom_bocas_e01_vs_e02.png",
        ],
    }
    write_json(REV_DIR / "auditoria_bajito_e02.json", resumen)
    print(json.dumps({
        "video_stream_copy_identico": resumen["c1_video_stream_copy_identico"],
        "timeline_sha256_identico": resumen["c1_timeline_sha256_identico"],
        "tl_diffs": len(tl_diffs),
        "silencios_y_susurros": resumen["c1_silencios_y_susurros"],
        "med_bocas": med_bocas,
        "lineas_resumen": [
            (x["dialogo_id"], x["modo"], x["delta_mp4_vs_wav_ini_ms"], x["delta_mp4_vs_wav_fin_ms"], x["mp4_rms_dbfs"], x["delta_rms_mp4_vs_wav_db"])
            for x in lineas_audio
        ],
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

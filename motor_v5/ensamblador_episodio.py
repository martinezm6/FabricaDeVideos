"""
Ensamblador Universal de Episodios V5.0 para "El Brian".

Une las tomas renderizadas aplicando las transiciones de frontera deduplicadas de
`timeline.json` con CONTENCION EXACTA DE DURACION:
  - Cada toma con xfade ya incluye sus `handle_in_frames` / `handle_out_frames`, de modo
    que al solaparse `dur_frames` en FFmpeg `xfade`, el total de frames resultante coincide
    EXACTAMENTE con `timeline["frames_totales"]` (ej. 840 frames = 28.000 s en Prueba Q).
  - Las transiciones `flash_cut` y `tv_static` recortan simetricamente los bordes para
    insertarse dentro de la duracion exacta sin alargar el video.
  - Exporta SIEMPRE sin pista de audio (`-an`), a 30 fps constantes (`-r 30`).
"""

from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Any, Callable

from motor_v5.entorno import detect_ffmpeg, detect_ffprobe, ensure_paths_on_syspath

ensure_paths_on_syspath()

_XFADE_MAP = {
    "fundido_negro":           "fadeblack",
    "fundido_blanco":          "fadewhite",
    "disolucion":              "fade",
    "barrido_lateral":         "wipeleft",
    "barrido_vertical":        "wipeup",
    "barrido_rapido_camara":   "slideleft",
    "objeto_wipe":             "wiperight",
    "puerta":                  "vertopen",
    "ventana":                 "rectcrop",
    "cerrar_ojos":             "horzclose",
    "parpadeo":                "horzclose",
    "entrada_pensamiento":     "circleopen",
    "salida_pensamiento":      "circleclose",
    "entrada_sueno":           "radial",
    "entrada_pesadilla":       "dissolve",
    "entrada_flashback":       "fadewhite",
    "salida_flashback":        "fadewhite",
    "entrada_dibujo":          "diagtl",
    "salida_dibujo":           "diagbr",
    "videojuego":              "pixelize",
    "pagina_comic":            "slidedown",
    "rebobinado":              "hlslice",
    "pantalla_dividida":       "horzopen",
    "cambio_version_historia": "smoothleft",
}


def _run_ff(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def _probe_video_info(mp4: Path, ffmpeg_exe: str | Path | None = None) -> dict[str, Any]:
    import json
    ffprobe = str(detect_ffprobe(ffmpeg_exe))
    out = subprocess.check_output([
        ffprobe, "-v", "error", "-count_frames",
        "-select_streams", "v:0",
        "-show_entries", "stream=nb_read_frames,width,height",
        "-of", "json", str(mp4),
    ], text=True)
    st = json.loads(out)["streams"][0]
    return {"frames": int(st["nb_read_frames"]), "w": int(st["width"]), "h": int(st["height"])}


def _concat_exact(ff: str, clips: list[Path], out_mp4: Path, expected_frames: int, fps: int = 30) -> Path:
    """Concatena clips via filtro concat (mas preciso que demuxer concat cuando hubo xfade previo)."""
    inputs: list[str] = []
    vlabels = []
    for i, c in enumerate(clips):
        inputs += ["-i", str(c)]
        vlabels.append(f"[{i}:v]")
    fc = "".join(vlabels) + f"concat=n={len(clips)}:v=1:a=0,fps={fps},format=yuv420p[v]"
    _run_ff([
        ff, "-y", *inputs,
        "-filter_complex", fc, "-map", "[v]",
        "-r", str(fps), "-frames:v", str(expected_frames),
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-an",
        str(out_mp4),
    ])
    return out_mp4


def ensamblar_episodio(
    clip_paths: list[Path],
    timeline: dict[str, Any],
    out_mp4: Path,
    ffmpeg_exe: str | Path | None = None,
    progress_cb: Callable[[int, int, str], None] | None = None,
) -> Path:
    """
    Ensambla todos los clips del episodio respetando exactamente:
      - `timeline["frames_totales"]` frames
      - `timeline["transiciones_frontera"]` deduplicadas y contenidas
      - Cero pistas de audio (`-an`)
    """
    if not clip_paths:
        raise ValueError("No hay clips de tomas para ensamblar.")
    ff = str(detect_ffmpeg(ffmpeg_exe))
    fps = int(timeline.get("fps", 30))
    tomas_tl = timeline["tomas"]
    fronteras = timeline.get("transiciones_frontera", [])
    out_mp4.parent.mkdir(parents=True, exist_ok=True)

    if len(clip_paths) == 1:
        if progress_cb is not None:
            progress_cb(0, 1, "ensamblando toma unica")
        exp_f = int(tomas_tl[0]["frames_nominales"])
        _run_ff([
            ff, "-y", "-i", str(clip_paths[0]),
            "-r", str(fps), "-frames:v", str(exp_f),
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-an",
            str(out_mp4),
        ])
        if progress_cb is not None:
            progress_cb(1, 1, "toma unica ensamblada")
        return out_mp4

    # Detectar resolucion real de los clips (1080x1920 en final, 540x960 en preview, 360x640 en animatic)
    vinfo0 = _probe_video_info(clip_paths[0], ffmpeg_exe)
    vw, vh = vinfo0["w"], vinfo0["h"]

    # Ensamblaje progresivo con conteo exacto de frames acumulados (cero deriva!)
    cur = clip_paths[0]
    cur_frames = int(tomas_tl[0]["frames_render"])
    temps: list[Path] = []
    total_steps = len(clip_paths) - 1
    if progress_cb is not None:
        progress_cb(0, total_steps, f"iniciando ensamblado de {len(clip_paths)} clips")

    for i in range(1, len(clip_paths)):
        nxt_clip = clip_paths[i]
        nxt_frames = int(tomas_tl[i]["frames_render"])
        tr = fronteras[i - 1] if (i - 1) < len(fronteras) else {"tipo": "corte_directo", "kind": "cut", "dur_frames": 0}
        kind = tr.get("kind", "cut")
        tipo = tr.get("tipo", "corte_directo")
        df = int(tr.get("dur_frames", 0))
        is_last = (i == len(clip_paths) - 1)
        step_out = out_mp4 if is_last else out_mp4.with_name(f"_ens_step_{i}.mp4")
        if not is_last:
            temps.append(step_out)

        if kind == "cut" or df <= 0:
            merged_frames = cur_frames + nxt_frames
            _concat_exact(ff, [cur, nxt_clip], step_out, expected_frames=merged_frames, fps=fps)
            cur = step_out
            cur_frames = merged_frames
            if progress_cb is not None:
                progress_cb(i, total_steps, f"corte directo {i}/{total_steps}")
            continue

        if kind in ("xfade", "eyelids_close_open"):
            xf_name = _XFADE_MAP.get(tipo, "fade")
            offset_frames = max(1, cur_frames - df)
            offset_s = offset_frames / float(fps)
            dur_s = df / float(fps)
            merged_frames = cur_frames + nxt_frames - df
            _run_ff([
                ff, "-y", "-i", str(cur), "-i", str(nxt_clip),
                "-filter_complex",
                f"[0:v]fps={fps},format=yuv420p,settb=1/{fps}[a];"
                f"[1:v]fps={fps},format=yuv420p,settb=1/{fps}[b];"
                f"[a][b]xfade=transition={xf_name}:duration={dur_s:.6f}:offset={offset_s:.6f},fps={fps},format=yuv420p[v]",
                "-map", "[v]", "-r", str(fps), "-frames:v", str(merged_frames),
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-an",
                str(step_out),
            ])
            cur = step_out
            cur_frames = merged_frames
            if progress_cb is not None:
                progress_cb(i, total_steps, f"transicion {tipo} {i}/{total_steps}")
            continue

        # flash_cut / tv_static: recortar trim_out_a y trim_in_b e insertar df frames exactos en medio
        t_out = int(tr.get("trim_out_a", df // 2))
        t_in = int(tr.get("trim_in_b", df - t_out))
        mid = out_mp4.with_name(f"_ens_mid_{i}.mp4")
        temps.append(mid)
        dur_s = df / float(fps)
        if kind == "tv_static":
            _run_ff([
                ff, "-y", "-f", "lavfi", "-i", f"nullsrc=s={vw}x{vh}:r={fps}:d={dur_s:.6f}",
                "-vf", "geq=random(1)*255:128:128",
                "-frames:v", str(df), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-an", str(mid),
            ])
        else:
            col = "black" if "pesadilla" in tipo else "white"
            _run_ff([
                ff, "-y", "-f", "lavfi", "-i", f"color=c={col}:s={vw}x{vh}:r={fps}:d={dur_s:.6f}",
                "-frames:v", str(df), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-an", str(mid),
            ])
        keep_a = max(1, cur_frames - t_out)
        keep_b = max(1, nxt_frames - t_in)
        merged_frames = keep_a + df + keep_b
        fc = (
            f"[0:v]trim=start_frame=0:end_frame={keep_a},setpts=PTS-STARTPTS,fps={fps},format=yuv420p[a];"
            f"[1:v]fps={fps},format=yuv420p[m];"
            f"[2:v]trim=start_frame={t_in}:end_frame={nxt_frames},setpts=PTS-STARTPTS,fps={fps},format=yuv420p[b];"
            f"[a][m][b]concat=n=3:v=1:a=0,fps={fps},format=yuv420p[v]"
        )
        _run_ff([
            ff, "-y", "-i", str(cur), "-i", str(mid), "-i", str(nxt_clip),
            "-filter_complex", fc, "-map", "[v]",
            "-r", str(fps), "-frames:v", str(merged_frames),
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-an",
            str(step_out),
        ])
        cur = step_out
        cur_frames = merged_frames
        if progress_cb is not None:
            progress_cb(i, total_steps, f"transicion {tipo} {i}/{total_steps}")

    for tp in temps:
        tp.unlink(missing_ok=True)
    return out_mp4

"""
Sistema de 29 Transiciones Narrativas v3.0 para "El Brian" (Sección 8).

Une dos clips MP4 1080x1920 @ 30 fps con duración configurable en segundos o frames,
conservando fluidez y relación lógica entre planos (párpados cerrándose para entrar a
un sueño retro, despertar repentino, rebobinado, página de cómic, estática de cambio
de canal, videojuego pixel-wipe, pantalla dividida, etc.).
"""

import subprocess
from pathlib import Path


# Catálogo oficial de las 29 transiciones narrativas y su mapeo FFmpeg/custom
TRANSICIONES_CATALOGO = {
    "corte_directo":             {"kind": "cut"},
    "corte_abrupto_comico":      {"kind": "cut"},
    "fundido_negro":             {"kind": "xfade", "xf": "fadeblack",  "dur": 0.45},
    "fundido_blanco":            {"kind": "xfade", "xf": "fadewhite",  "dur": 0.45},
    "disolucion":                {"kind": "xfade", "xf": "fade",       "dur": 0.55},
    "barrido_lateral":           {"kind": "xfade", "xf": "wipeleft",   "dur": 0.35},
    "barrido_vertical":          {"kind": "xfade", "xf": "wipeup",     "dur": 0.35},
    "barrido_rapido_camara":     {"kind": "xfade", "xf": "slideleft",  "dur": 0.18},
    "objeto_wipe":               {"kind": "xfade", "xf": "wiperight",  "dur": 0.32},
    "puerta":                    {"kind": "xfade", "xf": "vertopen",   "dur": 0.45},
    "ventana":                   {"kind": "xfade", "xf": "rectcrop",   "dur": 0.45},
    "cerrar_ojos":               {"kind": "eyelids_close_open",        "dur": 0.70},
    "parpadeo":                  {"kind": "eyelids_close_open",        "dur": 0.28},
    "entrada_pensamiento":       {"kind": "xfade", "xf": "circleopen", "dur": 0.50},
    "salida_pensamiento":        {"kind": "xfade", "xf": "circleclose","dur": 0.45},
    "entrada_sueno":             {"kind": "xfade", "xf": "radial",     "dur": 0.65},
    "despertar_repentino":       {"kind": "flash_cut", "color": "white","dur": 0.14},
    "entrada_pesadilla":         {"kind": "xfade", "xf": "dissolve",   "dur": 0.55},
    "despertar_pesadilla":       {"kind": "flash_cut", "color": "black","dur": 0.14},
    "entrada_flashback":         {"kind": "xfade", "xf": "fadewhite",  "dur": 0.55},
    "salida_flashback":          {"kind": "xfade", "xf": "fadewhite",  "dur": 0.45},
    "entrada_dibujo":            {"kind": "xfade", "xf": "diagtl",     "dur": 0.45},
    "salida_dibujo":             {"kind": "xfade", "xf": "diagbr",     "dur": 0.40},
    "videojuego":                {"kind": "xfade", "xf": "pixelize",   "dur": 0.48},
    "pagina_comic":              {"kind": "xfade", "xf": "slidedown",  "dur": 0.36},
    "rebobinado":                {"kind": "xfade", "xf": "hlslice",    "dur": 0.35},
    "cambio_canal":              {"kind": "tv_static",                 "dur": 0.26},
    "pantalla_dividida":         {"kind": "xfade", "xf": "horzopen",   "dur": 0.40},
    "cambio_version_historia":   {"kind": "xfade", "xf": "smoothleft", "dur": 0.38},
}


def _probe_duration(mp4: Path) -> float:
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(mp4),
    ], text=True).strip()
    return max(0.1, float(out))


def _run_ff(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def _concat_simple(clips: list[Path], out_mp4: Path):
    txt = out_mp4.with_suffix(".trc.txt")
    txt.write_text("\n".join(f"file '{str(p).replace(chr(92), '/')}'" for p in clips) + "\n", encoding="utf-8")
    _run_ff([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(txt),
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", str(out_mp4),
    ])
    txt.unlink(missing_ok=True)


def unir_con_transicion(
    clip_a: Path,
    clip_b: Path,
    out_mp4: Path,
    tipo: str = "corte_directo",
    dur_s: float | None = None,
    dur_frames: int | None = None,
) -> Path:
    """
    Une `clip_a` y `clip_b` usando una de las 29 transiciones narrativas oficiales.
    Soporta duración en segundos (`dur_s`) o en frames (`dur_frames` @ 30 fps).
    """
    if tipo not in TRANSICIONES_CATALOGO:
        raise ValueError(f"Transición desconocida: '{tipo}'. Disponibles ({len(TRANSICIONES_CATALOGO)}): {list(TRANSICIONES_CATALOGO)}")
    cfg = TRANSICIONES_CATALOGO[tipo]
    kind = cfg["kind"]

    if kind == "cut":
        _concat_simple([clip_a, clip_b], out_mp4)
        return out_mp4

    d = (dur_frames / 30.0) if dur_frames is not None else (dur_s if dur_s is not None else cfg.get("dur", 0.4))
    dur_a = _probe_duration(clip_a)
    d = min(d, max(0.08, dur_a * 0.45))

    if kind == "xfade":
        offset = max(0.05, dur_a - d)
        _run_ff([
            "ffmpeg", "-y", "-i", str(clip_a), "-i", str(clip_b),
            "-filter_complex", f"[0:v]fps=30,format=yuv420p[a];[1:v]fps=30,format=yuv420p[b];[a][b]xfade=transition={cfg['xf']}:duration={d:.3f}:offset={offset:.3f}[v]",
            "-map", "[v]", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", str(out_mp4),
        ])
        return out_mp4

    if kind == "eyelids_close_open":
        # Párpados cerrándose verticalmente al final de clip_a y abriéndose al inicio de clip_b!
        offset = max(0.05, dur_a - d * 0.5)
        _run_ff([
            "ffmpeg", "-y", "-i", str(clip_a), "-i", str(clip_b),
            "-filter_complex", f"[0:v]fps=30,format=yuv420p[a];[1:v]fps=30,format=yuv420p[b];[a][b]xfade=transition=horzclose:duration={d:.3f}:offset={offset:.3f}[v]",
            "-map", "[v]", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", str(out_mp4),
        ])
        return out_mp4

    if kind == "flash_cut":
        mid = out_mp4.with_suffix(".flsh.mp4")
        col = cfg.get("color", "white")
        _run_ff([
            "ffmpeg", "-y", "-f", "lavfi", "-i", f"color=c={col}:s=1080x1920:r=30:d={d:.3f}",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", str(mid),
        ])
        _concat_simple([clip_a, mid, clip_b], out_mp4)
        mid.unlink(missing_ok=True)
        return out_mp4

    if kind == "tv_static":
        mid = out_mp4.with_suffix(".stat.mp4")
        _run_ff([
            "ffmpeg", "-y", "-f", "lavfi", "-i", f"nullsrc=s=1080x1920:r=30:d={d:.3f}",
            "-vf", "geq=random(1)*255:128:128",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", str(mid),
        ])
        _concat_simple([clip_a, mid, clip_b], out_mp4)
        mid.unlink(missing_ok=True)
        return out_mp4

    _concat_simple([clip_a, clip_b], out_mp4)
    return out_mp4


def ensamblar_secuencia_con_transiciones(clips: list[Path], transiciones: list[str], out_mp4: Path) -> Path:
    """Ensambla una lista completa de clips aplicando una transición específica entre cada par consecutivo."""
    if not clips:
        raise ValueError("Lista de clips vacía")
    if len(clips) == 1:
        _concat_simple(clips, out_mp4)
        return out_mp4

    cur = clips[0]
    temps = []
    for i in range(1, len(clips)):
        tr = transiciones[i - 1] if (i - 1) < len(transiciones) else "corte_directo"
        nxt = out_mp4 if i == len(clips) - 1 else out_mp4.with_name(f"_tr_step_{i}.mp4")
        unir_con_transicion(cur, clips[i], nxt, tipo=tr)
        if nxt != out_mp4:
            temps.append(nxt)
        cur = nxt
    for t in temps:
        t.unlink(missing_ok=True)
    return out_mp4

"""
Sistema de Ritmo Comico Programable (`ritmo_comico.py`) v4.0 para "El Brian".
Permite controlar silencios, pausas, reacciones tardias, interrupciones y remates
por segundos o frames exactos, sin saturar automaticamente de efectos cada chiste.
"""

from pathlib import Path
import subprocess

FPS_DEFAULT = 30

BEATS_COMICOS = {
    "pausa_incomoda":       {"duracion_s": 1.4, "frames": 42, "desc": "Silencio sostenido con mirada fija y un solo parpadeo lento."},
    "pausa_pre_insulto":    {"duracion_s": 0.45,"frames": 14, "desc": "Respiro breve justo antes de soltar el insulto/remate."},
    "silencio_post_remate": {"duracion_s": 1.0, "frames": 30, "desc": "Plano sostenido tras el remate sin anadir dialogo extra."},
    "reaccion_tardia":      {"duracion_s": 0.85,"frames": 26, "desc": "Retraso deliberado antes de que el personaje procese lo que paso."},
    "corte_post_palabra":   {"duracion_s": 0.07,"frames": 2,  "desc": "Corte seco 2 frames despues de la palabra clave para remate abrupto."},
    "aceleracion_discusion":{"factor_vel": 1.25,"frames": 0,  "desc": "Reduce pausas entre cortes y acelera ritmo en pleitos."},
    "desaceleracion_drama": {"factor_vel": 0.50,"frames": 0,  "desc": "Camara lenta controlada en revelacion absurda."},
    "plano_sostenido":      {"duracion_s": 2.2, "frames": 66, "desc": "Mantiene la camara quieta dejando que la expresion haga todo el chiste."},
    "remate_fuera_cuadro":  {"duracion_s": 1.2, "frames": 36, "desc": "El personaje sale de cuadro pero su reaccion/dialogo sigue."},
    "remate_post_creditos": {"duracion_s": 3.5, "frames": 105,"desc": "Escena breve tras una tarjeta negra de creditos."},
}


def seg_a_frames(segundos: float, fps: int = FPS_DEFAULT) -> int:
    return max(1, int(round(float(segundos) * fps)))


def frames_a_seg(frames: int, fps: int = FPS_DEFAULT) -> float:
    return round(float(frames) / float(fps), 3)


def construir_linea_tiempo_comica(eventos: list[dict], fps: int = FPS_DEFAULT) -> list[dict]:
    """
    Convierte una lista declarativa de beats (dialogo, pausa_incomoda, reaccion_tardia, corte_post_palabra)
    en rangos exactos de frames [f_ini, f_fin] listos para animar en Blender.
    """
    f_cur = 1
    out = []
    for ev in eventos:
        tipo = ev.get("tipo", "accion")
        dur_f = ev.get("frames")
        if dur_f is None:
            dur_s = ev.get("duracion_s", BEATS_COMICOS.get(tipo, {}).get("duracion_s", 1.0))
            dur_f = seg_a_frames(dur_s, fps)
        f_fin = f_cur + dur_f - 1
        out.append({**ev, "f_ini": f_cur, "f_fin": f_fin, "dur_frames": dur_f, "t_ini": frames_a_seg(f_cur - 1, fps)})
        f_cur = f_fin + 1
    return out


def sostener_ultimo_frame(in_mp4: Path, out_mp4: Path, extra_s: float = 1.0):
    """Extiende un plano sosteniendo el ultimo frame (ideal para silencio_post_remate o pausa_incomoda)."""
    cmd = [
        "ffmpeg", "-y", "-i", str(in_mp4),
        "-vf", f"tpad=stop_mode=clone:stop_duration={extra_s:.2f}",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-an", str(out_mp4),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return Path(out_mp4)


def corte_abrupto_en(in_mp4: Path, out_mp4: Path, cut_s: float):
    """Corta en seco un clip exactamente en `cut_s` (remate estilo corte_post_palabra)."""
    cmd = [
        "ffmpeg", "-y", "-i", str(in_mp4), "-t", f"{cut_s:.3f}",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-an", str(out_mp4),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return Path(out_mp4)

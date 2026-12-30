"""
Biblioteca de Efectos Temporales y Narrativos v3.0 para "El Brian" (Sección 4).

Opera sobre clips MP4 1080x1920 @ 30 fps vía FFmpeg + Pillow (100% compatible con español,
acentos, signos ¿¡ y el pipeline de producción larga).

Efectos temporales:
  - congelamiento_imagen, camara_lenta, camara_rapida, rebobinado, repeticion_instantanea,
    repeticion_otro_angulo, pausa_antes_remate, aceleracion_progresiva, montaje_intentos,
    salto_temporal_tarjeta.
Efectos narrativos:
  - pantalla_dividida (expectativa vs realidad / antes y después / 2 versiones simultáneas),
    etiqueta_version_narrativa (Versión de Brian / Versión de Kevin / Lo que realmente pasó),
    presentacion_personaje_congelado, tarjeta_texto_narrativo.
"""

import json
import subprocess
import sys
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont
    HAS_PIL = True
except ImportError:
    Image = ImageDraw = ImageFont = None
    HAS_PIL = False

PYTHON_PIL = r"C:\Users\jaque\.gemini\antigravity\scratch\ComfyUI_windows_portable\python_embeded\python.exe"


def _pil_call(op: str, **kwargs):
    if HAS_PIL:
        _exec_pil_op(op, kwargs)
    else:
        payload = json.dumps({"op": op, "kw": kwargs}, ensure_ascii=False)
        subprocess.run([PYTHON_PIL, str(Path(__file__)), "--pil-op", payload], check=True)


def _exec_pil_op(op: str, kw: dict):
    if op == "freeze_label":
        im = Image.open(kw["path"]).convert("RGBA")
        dr = ImageDraw.Draw(im)
        W, H = im.size
        dr.rectangle([0, H // 2 + 260, W, H // 2 + 370], fill=(16, 16, 20, 215))
        fnt = _font(44, True)
        bb = dr.textbbox((0, 0), kw["label"], font=fnt)
        dr.text(((W - (bb[2] - bb[0])) // 2, H // 2 + 288), kw["label"], fill=(255, 214, 51, 255), font=fnt)
        im.convert("RGB").save(kw["path"])
    elif op == "rew_ov":
        im = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
        dr = ImageDraw.Draw(im)
        for y in range(0, 1920, 18):
            dr.line([(0, y), (1080, y)], fill=(255, 255, 255, 28), width=3)
        dr.rounded_rectangle([68, 270, 440, 355], radius=12, fill=(14, 14, 18, 215))
        dr.text((92, 288), "<< REBOBINANDO", fill=(255, 214, 51, 255), font=_font(34, True))
        im.save(kw["path"])
    elif op == "rep_ov":
        im = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
        dr = ImageDraw.Draw(im)
        dr.rounded_rectangle([64, 270, 660, 345], radius=10, fill=(195, 26, 30, 230))
        dr.ellipse([86, 296, 110, 320], fill=(255, 255, 255, 255))
        dr.text((124, 288), kw["label"], fill=(255, 255, 255, 255), font=_font(34, True))
        im.save(kw["path"])
    elif op == "card":
        im = Image.new("RGB", (1080, 1920), tuple(kw["bg_col"]))
        dr = ImageDraw.Draw(im)
        dr.rectangle([48, 260, 1032, 1520], outline=(255, 214, 51), width=6)
        f1, f2 = _font(62, True), _font(34, False)
        bb1 = dr.textbbox((0, 0), kw["titulo"], font=f1)
        dr.text(((1080 - (bb1[2] - bb1[0])) // 2, 820), kw["titulo"], fill=(255, 214, 51), font=f1)
        if kw.get("subtitulo"):
            bb2 = dr.textbbox((0, 0), kw["subtitulo"], font=f2)
            dr.text(((1080 - (bb2[2] - bb2[0])) // 2, 920), kw["subtitulo"], fill=(242, 240, 236), font=f2)
        im.save(kw["path"])
    elif op == "split_ov":
        im = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
        dr = ImageDraw.Draw(im)
        dr.rectangle([0, 954, 1080, 966], fill=(255, 214, 51, 255))
        f = _font(32, True)
        # Ubicar etiquetas sin tapar los rostros (arriba en borde superior seguro y abajo junto a la línea divisoria)
        dr.rounded_rectangle([44, 62, 820, 128], radius=10, fill=(20, 20, 24, 224))
        dr.text((66, 76), kw["label_top"], fill=(255, 214, 51, 255), font=f)
        dr.rounded_rectangle([44, 1786, 820, 1852], radius=10, fill=(20, 20, 24, 224))
        dr.text((66, 1800), kw["label_bot"], fill=(255, 255, 255, 255), font=f)
        im.save(kw["path"])
    elif op == "narr_lbl":
        im = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
        dr = ImageDraw.Draw(im)
        hx = kw["color_hex"]
        r, g, b = int(hx[1:3], 16), int(hx[3:5], 16), int(hx[5:7], 16)
        sub = kw.get("subtitulo", "")
        h_box = 122 if sub else 82
        dr.rounded_rectangle([54, 265, 1026, 265 + h_box], radius=14, fill=(18, 18, 22, 220), outline=(r, g, b, 255), width=4)
        dr.text((84, 282), kw["titulo"], fill=(r, g, b, 255), font=_font(38, True))
        if sub:
            dr.text((84, 336), sub, fill=(248, 246, 242, 255), font=_font(26, False))
        im.save(kw["path"])


def _font(size: int, bold: bool = True):
    p = r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf"
    try:
        return ImageFont.truetype(p, size)
    except Exception:
        return ImageFont.load_default()


def _run_ff(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


# -------------------- EFECTOS TEMPORALES --------------------

def congelamiento_imagen(in_mp4: Path, out_mp4: Path, freeze_at_s: float = 1.0, freeze_dur_s: float = 1.6, label: str | None = None) -> Path:
    """Congela el video exactamente en `freeze_at_s` durante `freeze_dur_s` segundos (con texto opcional)."""
    tmp_frame = out_mp4.with_suffix(".frz.png")
    _run_ff(["ffmpeg", "-y", "-ss", f"{freeze_at_s:.3f}", "-i", str(in_mp4), "-frames:v", "1", str(tmp_frame)])
    if label:
        _pil_call("freeze_label", path=str(tmp_frame), label=label)
    _run_ff([
        "ffmpeg", "-y", "-loop", "1", "-t", f"{freeze_dur_s:.3f}", "-i", str(tmp_frame),
        "-vf", "fps=30,scale=1080:1920", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", str(out_mp4),
    ])
    tmp_frame.unlink(missing_ok=True)
    return out_mp4


def camara_lenta(in_mp4: Path, out_mp4: Path, factor: float = 0.45) -> Path:
    """Aplica cámara lenta manteniendo salida limpia a 30 fps."""
    pts = 1.0 / max(0.15, factor)
    _run_ff([
        "ffmpeg", "-y", "-i", str(in_mp4),
        "-vf", f"setpts={pts:.3f}*PTS,fps=30",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", str(out_mp4),
    ])
    return out_mp4


def camara_rapida(in_mp4: Path, out_mp4: Path, factor: float = 2.4) -> Path:
    """Acelera la acción (`factor > 1.0`) para comedia física o montajes."""
    pts = 1.0 / max(1.1, factor)
    _run_ff([
        "ffmpeg", "-y", "-i", str(in_mp4),
        "-vf", f"setpts={pts:.3f}*PTS,fps=30",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", str(out_mp4),
    ])
    return out_mp4


def rebobinado(in_mp4: Path, out_mp4: Path, speed: float = 2.2) -> Path:
    """Invierte el clip a alta velocidad con líneas VHS e indicador '<< REW'."""
    ov = out_mp4.with_suffix(".rew.png")
    _pil_call("rew_ov", path=str(ov))
    pts = 1.0 / max(1.0, speed)
    _run_ff([
        "ffmpeg", "-y", "-i", str(in_mp4), "-i", str(ov),
        "-filter_complex", f"[0:v]reverse,setpts={pts:.3f}*PTS,fps=30,noise=alls=14:allf=t+u[r];[r][1:v]overlay=0:0[v]",
        "-map", "[v]", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", str(out_mp4),
    ])
    ov.unlink(missing_ok=True)
    return out_mp4


def repeticion_instantanea(in_mp4: Path, out_mp4: Path, slow_factor: float = 0.55, label: str = "REPETICIÓN INSTANTÁNEA") -> Path:
    """Repetición deportiva/cómica en cámara lenta con rótulo 'REPETICIÓN'."""
    ov = out_mp4.with_suffix(".rep.png")
    _pil_call("rep_ov", path=str(ov), label=label)
    pts = 1.0 / max(0.2, slow_factor)
    _run_ff([
        "ffmpeg", "-y", "-i", str(in_mp4), "-i", str(ov),
        "-filter_complex", f"[0:v]setpts={pts:.3f}*PTS,fps=30[s];[s][1:v]overlay=0:0[v]",
        "-map", "[v]", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", str(out_mp4),
    ])
    ov.unlink(missing_ok=True)
    return out_mp4


def tarjeta_narrativa(out_mp4: Path, titulo: str, subtitulo: str = "", dur_s: float = 1.4, bg_col=(20, 22, 30)) -> Path:
    """Genera una tarjeta narrativa de salto temporal o capítulo ('3 HORAS DESPUÉS...', 'EXPECTATIVA', 'REALIDAD')."""
    png = out_mp4.with_suffix(".card.png")
    _pil_call("card", path=str(png), titulo=titulo, subtitulo=subtitulo, bg_col=list(bg_col))
    _run_ff([
        "ffmpeg", "-y", "-loop", "1", "-t", f"{dur_s:.3f}", "-i", str(png),
        "-vf", "fps=30", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", str(out_mp4),
    ])
    png.unlink(missing_ok=True)
    return out_mp4


# -------------------- EFECTOS NARRATIVOS --------------------

def pantalla_dividida(
    clip_top: Path,
    clip_bot: Path,
    out_mp4: Path,
    label_top: str = "EXPECTATIVA",
    label_bot: str = "REALIDAD",
) -> Path:
    """Pantalla dividida vertical (arriba vs abajo) ideal para Expectativa vs Realidad o 2 versiones."""
    ov = out_mp4.with_suffix(".split.png")
    _pil_call("split_ov", path=str(ov), label_top=label_top, label_bot=label_bot)
    fc = (
        "[0:v]scale=1080:1920,crop=1080:960:0:320[t];"
        "[1:v]scale=1080:1920,crop=1080:960:0:320[b];"
        "[t][b]vstack=inputs=2[st];"
        "[st][2:v]overlay=0:0[v]"
    )
    _run_ff([
        "ffmpeg", "-y", "-i", str(clip_top), "-i", str(clip_bot), "-i", str(ov),
        "-filter_complex", fc, "-map", "[v]", "-shortest",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", str(out_mp4),
    ])
    ov.unlink(missing_ok=True)
    return out_mp4


def estampar_etiqueta_narrativa(in_mp4: Path, out_mp4: Path, titulo: str, subtitulo: str = "", color_hex="#FFD633") -> Path:
    """Estampa una placa narrativa limpia ('VERSIÓN DE BRIAN', 'LO QUE REALMENTE PASÓ', 'MENTIRA #3')."""
    ov = out_mp4.with_suffix(".lbl.png")
    _pil_call("narr_lbl", path=str(ov), titulo=titulo, subtitulo=subtitulo, color_hex=color_hex)
    _run_ff([
        "ffmpeg", "-y", "-i", str(in_mp4), "-i", str(ov),
        "-filter_complex", "[0:v][1:v]overlay=0:0[v]",
        "-map", "[v]", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", str(out_mp4),
    ])
    ov.unlink(missing_ok=True)
    return out_mp4


if __name__ == "__main__":
    if "--pil-op" in sys.argv:
        data = json.loads(sys.argv[sys.argv.index("--pil-op") + 1])
        _exec_pil_op(data["op"], data["kw"])

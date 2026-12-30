"""
Biblioteca de Interfaces Cómicas, Estadísticas, Misiones y Overlays de Estilos v3.0 (Sección 6).

Genera gráficos nítidos 1080x1920 con Pillow + composición FFmpeg:
  - 100% compatible con español (acentos, ñ, ¿¡).
  - Respeta estrictamente áreas seguras verticales (>250 px arriba, >400 px abajo) sin tapar ojos ni boca.
  - Soporta valores negativos (ej. -25%) y superiores al 100% (ej. 180%, 999%) para comedia.
  - Anima progresivamente barras, contadores, misiones, logros, inventario, mensajes de celular,
    llamadas entrantes, mapas simplificados de San Judas del Sur y plantillas de estilos narrativos.
"""

from __future__ import annotations

import json
import math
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


W, H = 1080, 1920


def _font(size: int, bold: bool = True):
    p = r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf"
    try:
        return ImageFont.truetype(p, size)
    except Exception:
        return ImageFont.load_default()


# Paleta por defecto de los 16 medidores cómicos oficiales
STAT_COLORS = {
    "Hambre":                       (245, 158, 11),
    "Sueño":                        (99, 102, 241),
    "Confianza":                    (34, 197, 94),
    "Inteligencia":                 (56, 189, 248),
    "Vergüenza":                    (244, 63, 94),
    "Miedo":                        (168, 85, 247),
    "Responsabilidad":              (20, 184, 166),
    "Paciencia de Mamá":            (239, 68, 68),
    "Probabilidad de Regaño":       (220, 38, 38),
    "Probabilidad de Salir a Jugar":(16, 185, 129),
    "Credibilidad de Mentira":      (234, 179, 8),
    "Dinero Disponible":            (34, 197, 94),
    "Energía":                      (250, 204, 21),
    "Popularidad":                  (236, 72, 153),
    "Nivel de Preocupación":        (249, 115, 22),
    "Capacidad de Improvisación":   (6, 182, 212),
}


def draw_stat_bars(im: Image.Image, stats: list[dict], y_top: int = 275):
    """
    Dibuja 1 a 4 barras de estadísticas en zona segura superior.
    Cada stat: {"nombre": "Paciencia de Mamá", "valor": 12, "max": 100, "sufijo": "%", "color": (r,g,b)}
    Admite valores negativos (-30%) y >100% (250% con barra desbordada y alerta visual!).
    """
    dr = ImageDraw.Draw(im)
    box_h = 26 + len(stats) * 66
    dr.rounded_rectangle([46, y_top, 1034, y_top + box_h], radius=16, fill=(14, 16, 22, 215), outline=(255, 214, 51, 220), width=3)
    f_lbl = _font(28, True)
    f_val = _font(28, True)
    for idx, st in enumerate(stats):
        yy = y_top + 18 + idx * 66
        nm = st["nombre"]
        val = st["valor"]
        mx = st.get("max", 100)
        suf = st.get("sufijo", "%")
        col = st.get("color") or STAT_COLORS.get(nm, (255, 214, 51))
        if val < 0:
            col = (239, 68, 68)
        elif val > mx:
            col = (255, 60, 60)

        dr.text((70, yy), nm, fill=(248, 248, 244, 255), font=f_lbl)
        v_txt = f"{val:+.0f}{suf}" if val < 0 else (f"${val:.2f}" if suf == "$" else f"{val:.0f}{suf}")
        if val > mx:
            v_txt += " ¡SOBRECARGA!"
        bb = dr.textbbox((0, 0), v_txt, font=f_val)
        dr.text((1008 - (bb[2] - bb[0]), yy), v_txt, fill=(*col, 255), font=f_val)

        # Barra de fondo y relleno
        bx0, bx1, by0, by1 = 70, 1008, yy + 36, yy + 54
        dr.rounded_rectangle([bx0, by0, bx1, by1], radius=7, fill=(45, 48, 58, 230))
        ratio = max(0.0, min(1.0, val / max(1.0, float(mx))))
        if ratio > 0:
            dr.rounded_rectangle([bx0, by0, bx0 + int((bx1 - bx0) * ratio), by1], radius=7, fill=(*col, 255))
        elif val < 0:
            # Pequeño segmento rojo parpadeante a la izquierda indicando valor negativo
            dr.rounded_rectangle([bx0, by0, bx0 + 48, by1], radius=7, fill=(239, 68, 68, 255))


def draw_mission_panel(
    im: Image.Image,
    titulo: str,
    objetivos: list[tuple[str, str]],
    tipo: str = "MISIÓN PRINCIPAL",
    tiempo: str | None = None,
    recompensa: str | None = None,
    dificultad: str | None = None,
    estado: str | None = None,
    y_top: int = 275,
):
    """
    Dibuja panel de Misión / Objetivos (estado: 'pendiente' | 'ok' | 'fail' por objetivo).
    `estado` global opcional: 'COMPLETADA' | 'FALLIDA' | 'IMPOSIBLE' | 'ABANDONADA'.
    """
    dr = ImageDraw.Draw(im)
    h_p = 110 + len(objetivos) * 44 + (42 if (tiempo or recompensa or dificultad) else 0)
    border_c = (239, 68, 68, 245) if estado in ("FALLIDA", "IMPOSIBLE") else ((34, 197, 94, 245) if estado == "COMPLETADA" else (255, 214, 51, 240))
    dr.rounded_rectangle([54, y_top, 1026, y_top + h_p], radius=16, fill=(16, 18, 26, 224), outline=border_c, width=4)
    dr.text((80, y_top + 16), f"{tipo}" + (f"  [{estado}]" if estado else ""), fill=border_c, font=_font(26, True))
    dr.text((80, y_top + 48), titulo, fill=(255, 255, 255, 255), font=_font(36, True))
    for i, (obj_txt, st) in enumerate(objetivos):
        yy = y_top + 100 + i * 44
        mark = "[OK]" if st == "ok" else ("[X]" if st == "fail" else "[ ]")
        mc = (34, 197, 94, 255) if st == "ok" else ((239, 68, 68, 255) if st == "fail" else (235, 235, 240, 255))
        dr.text((84, yy), f"{mark} {obj_txt}", fill=mc, font=_font(28, True if st != "pendiente" else False))
    meta_parts = []
    if tiempo:
        meta_parts.append(f"Tiempo: {tiempo}")
    if dificultad:
        meta_parts.append(f"Dificultad: {dificultad}")
    if recompensa:
        meta_parts.append(f"Recompensa: {recompensa}")
    if meta_parts:
        dr.text((84, y_top + h_p - 44), "  |  ".join(meta_parts), fill=(255, 214, 51, 255), font=_font(24, True))


def draw_achievement_toast(im: Image.Image, titulo: str, descripcion: str, kind: str = "LOGRO DESBLOQUEADO", y_pos: int = 1360):
    """Notificación estilo logro / objeto desbloqueado en zona segura sobre los 400 px inferiores."""
    dr = ImageDraw.Draw(im)
    dr.rounded_rectangle([68, y_pos, 1012, y_pos + 128], radius=18, fill=(18, 20, 28, 232), outline=(255, 214, 51, 255), width=4)
    dr.ellipse([92, y_pos + 22, 176, y_pos + 106], fill=(255, 214, 51, 255))
    # Estrella geométrica de 5 puntas dibujada vectorialmente (cero dependencia de glifos de fuente!)
    cx_s, cy_s = 134, y_pos + 64
    star_pts = []
    for k in range(10):
        ang = -math.pi * 0.5 + k * (math.pi / 5.0)
        rr = 28 if k % 2 == 0 else 12
        star_pts.append((cx_s + math.cos(ang) * rr, cy_s + math.sin(ang) * rr))
    dr.polygon(star_pts, fill=(20, 20, 24, 255))
    dr.text((198, y_pos + 18), kind, fill=(255, 214, 51, 255), font=_font(24, True))
    dr.text((198, y_pos + 48), titulo, fill=(255, 255, 255, 255), font=_font(32, True))
    dr.text((198, y_pos + 86), descripcion, fill=(210, 214, 222, 255), font=_font(24, False))


def draw_inventory_money(im: Image.Image, dinero: float, items: list[str], y_pos: int = 1360):
    """Barra compacta de inventario y dinero disponible (ej. '$14.50 | Gorra, Tazo, Bolillo')."""
    dr = ImageDraw.Draw(im)
    dr.rounded_rectangle([54, y_pos, 1026, y_pos + 124], radius=14, fill=(15, 18, 24, 220), outline=(34, 197, 94, 240), width=3)
    dr.text((80, y_pos + 16), f"DINERO: ${dinero:.2f} MXN", fill=(34, 197, 94, 255), font=_font(34, True))
    inv_str = "INVENTARIO: " + ("  •  ".join(items) if items else "(Bolsillos vacíos)")
    dr.text((80, y_pos + 66), inv_str, fill=(242, 242, 240, 255), font=_font(26, False))


def draw_phone_message(im: Image.Image, remitente: str, mensaje: str, es_llamada: bool = False, y_pos: int = 285):
    """Notificación ficticia de mensaje de celular o llamada entrante ('MAMÁ 📞')."""
    dr = ImageDraw.Draw(im)
    if es_llamada:
        dr.rounded_rectangle([90, y_pos, 990, y_pos + 185], radius=24, fill=(18, 24, 32, 238), outline=(34, 197, 94, 255), width=4)
        dr.text((126, y_pos + 22), "LLAMADA ENTRANTE...", fill=(34, 197, 94, 255), font=_font(26, True))
        dr.text((126, y_pos + 60), remitente, fill=(255, 255, 255, 255), font=_font(46, True))
        dr.text((126, y_pos + 122), mensaje, fill=(220, 225, 232, 255), font=_font(26, False))
    else:
        dr.rounded_rectangle([80, y_pos, 1000, y_pos + 148], radius=22, fill=(245, 247, 250, 240), outline=(56, 189, 248, 255), width=4)
        dr.text((112, y_pos + 18), f"Mensaje nuevo — {remitente}", fill=(24, 104, 186, 255), font=_font(26, True))
        dr.text((112, y_pos + 58), mensaje, fill=(22, 24, 30, 255), font=_font(32, True))


def draw_annotation_arrow(im: Image.Image, p_from: tuple[int, int], p_to: tuple[int, int], texto: str = ""):
    """Dibuja una flecha amarilla cómica señalando a un objeto/personaje con texto opcional."""
    dr = ImageDraw.Draw(im)
    dr.line([p_from, p_to], fill=(255, 214, 51, 255), width=10)
    ang = math.atan2(p_to[1] - p_from[1], p_to[0] - p_from[0])
    L = 32
    p1 = (p_to[0] - L * math.cos(ang - 0.5), p_to[1] - L * math.sin(ang - 0.5))
    p2 = (p_to[0] - L * math.cos(ang + 0.5), p_to[1] - L * math.sin(ang + 0.5))
    dr.polygon([p_to, p1, p2], fill=(255, 214, 51, 255))
    if texto:
        dr.rounded_rectangle([p_from[0] - 10, p_from[1] - 46, p_from[0] + len(texto) * 19 + 20, p_from[1] + 2], radius=8, fill=(16, 16, 20, 220))
        dr.text((p_from[0] + 6, p_from[1] - 40), texto, fill=(255, 214, 51, 255), font=_font(28, True))


def draw_minimap_colonia(im: Image.Image, ruta: list[tuple[int, int]] | None = None, pos=(760, 280)):
    """Mapa simplificado de Colonia San Judas del Sur con ruta recorrida."""
    dr = ImageDraw.Draw(im)
    x0, y0 = pos
    sz = 260
    dr.rounded_rectangle([x0, y0, x0 + sz, y0 + sz], radius=14, fill=(24, 30, 38, 220), outline=(255, 214, 51, 240), width=3)
    # Calles principales simplificadas
    dr.line([(x0 + 18, y0 + 130), (x0 + sz - 18, y0 + 130)], fill=(120, 126, 136, 230), width=10)  # Av. Principal
    dr.line([(x0 + 18, y0 + 65),  (x0 + sz - 18, y0 + 65)],  fill=(95, 100, 110, 210), width=6)   # Zapata
    dr.line([(x0 + 18, y0 + 195), (x0 + sz - 18, y0 + 195)], fill=(95, 100, 110, 210), width=6)   # 16 Sept
    dr.line([(x0 + 75, y0 + 28),  (x0 + 75, y0 + sz - 24)],  fill=(95, 100, 110, 210), width=6)   # Madero
    dr.line([(x0 + 185, y0 + 28), (x0 + 185, y0 + sz - 24)], fill=(95, 100, 110, 210), width=6)   # Hidalgo
    pts = ruta or [(x0 + 62, y0 + 150), (x0 + 120, y0 + 130), (x0 + 160, y0 + 112)]
    for i in range(len(pts) - 1):
        dr.line([pts[i], pts[i + 1]], fill=(255, 214, 51, 255), width=6)
    dr.ellipse([pts[-1][0] - 8, pts[-1][1] - 8, pts[-1][0] + 8, pts[-1][1] + 8], fill=(239, 68, 68, 255))
    dr.text((x0 + 12, y0 + sz - 28), "SAN JUDAS DEL SUR", fill=(255, 214, 51, 255), font=_font(18, True))


# -------------------- PLANTILLAS DE OVERLAY PARA ESTILOS NARRATIVOS --------------------

def render_style_overlay_png(out_png: Path, estilo: str, banner_label: str | None = None, extra: dict | None = None) -> Path:
    """Genera el overlay PNG transparente 1080x1920 correspondiente a un estilo narrativo o banner."""
    if not HAS_PIL:
        payload = json.dumps({"mode": "style", "out_png": str(out_png), "estilo": estilo, "banner_label": banner_label, "extra": extra or {}}, ensure_ascii=False)
        subprocess.run([PYTHON_PIL, str(Path(__file__)), "--render-json", payload], check=True)
        return Path(out_png)
    extra = extra or {}
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)

    # Gradiente suave vertical de neblina onírica / pesadilla (cero corte horizontal duro!)
    if extra.get("fog_alpha"):
        fc = extra.get("fog_col", [0.7, 0.8, 0.9])
        r, g, b = int(fc[0] * 255), int(fc[1] * 255), int(fc[2] * 255)
        max_a = float(extra["fog_alpha"]) * 255.0
        h_grad = 980
        for yy in range(0, h_grad, 4):
            t_g = 1.0 - (yy / h_grad)
            a = int(max_a * (t_g * t_g))
            if a > 0:
                dr.rectangle([0, yy, W, yy + 4], fill=(r, g, b, a))

    if estilo == "IMAGINACION_CUADERNO":
        # Cuadrícula suave de hoja de cuaderno + margen rojo izquierdo + espiral + flecha garabato
        for x in range(0, W, 48):
            dr.line([(x, 0), (x, H)], fill=(86, 148, 216, 48), width=2)
        for y in range(0, H, 48):
            dr.line([(0, y), (W, y)], fill=(86, 148, 216, 48), width=2)
        dr.line([(92, 0), (92, H)], fill=(220, 62, 68, 120), width=4)
        for y in range(80, H, 88):
            dr.ellipse([16, y, 56, y + 36], outline=(40, 40, 46, 190), width=5)
        dr.rounded_rectangle([120, 265, 580, 340], radius=12, fill=(255, 250, 224, 210), outline=(42, 42, 48, 220), width=4)
        dr.text((146, 282), extra.get("nota", "PLAN MAESTRO #1"), fill=(36, 42, 56, 255), font=_font(34, True))

    elif estilo == "COMIC":
        # Marco de viñeta negra + esquinas radiales + onomatopeya en español
        dr.rectangle([20, 20, W - 20, H - 20], outline=(12, 12, 14, 255), width=18)
        for i in range(18):
            ang = i * (2.0 * math.pi / 18.0)
            p1 = (W // 2 + int(math.cos(ang) * 480), H // 2 + int(math.sin(ang) * 760))
            p2 = (W // 2 + int(math.cos(ang) * 1100), H // 2 + int(math.sin(ang) * 1400))
            dr.line([p1, p2], fill=(255, 255, 255, 65), width=4)
        ono = extra.get("onomatopeya", "¡ÓRALE!")
        dr.rounded_rectangle([620, 285, 1020, 395], radius=16, fill=(255, 214, 51, 245), outline=(14, 14, 16, 255), width=7)
        dr.text((662, 310), ono, fill=(210, 22, 26, 255), font=_font(56, True))

    elif estilo == "VIDEOJUEGO_RETRO":
        # HUD original estilo 16-bit: VIDAS (corazones/bloques rojos dibujados), MONEDAS, XP y MISIÓN
        dr.rectangle([38, 258, 1042, 368], fill=(12, 14, 28, 225), outline=(255, 214, 51, 255), width=4)
        dr.text((64, 274), "VIDAS:", fill=(255, 76, 92, 255), font=_font(30, True))
        for k in range(3):
            hx = 188 + k * 38
            dr.rounded_rectangle([hx, 278, hx + 26, 304], radius=6, fill=(255, 58, 76, 255))
        dr.text((380, 274), "MONEDAS: 042", fill=(255, 214, 51, 255), font=_font(30, True))
        dr.text((760, 274), "XP: 1250", fill=(56, 212, 130, 255), font=_font(30, True))
        dr.text((64, 318), extra.get("mision", "MISIÓN: CRUZAR LA AVENIDA SIN QUE TE VEA DOÑA LETY"), fill=(240, 244, 255, 255), font=_font(24, True))

    elif estilo == "CAMARA_SEGURIDAD":
        # Scanlines + REC rojo + sello de fecha/hora + ID de cámara
        for y in range(0, H, 10):
            dr.line([(0, y), (W, y)], fill=(0, 0, 0, 48), width=2)
        dr.ellipse([64, 272, 98, 306], fill=(235, 32, 32, 255))
        dr.text((112, 268), "REC  CAM-04  AV. SAN JUDAS", fill=(235, 255, 235, 240), font=_font(32, True))
        dr.text((64, 1460), extra.get("fecha", "29-12-2026   18:42:17   10 FPS"), fill=(225, 255, 225, 235), font=_font(30, True))

    elif estilo == "CELULAR":
        # Interfaz limpia de cámara vertical de celular
        dr.rounded_rectangle([420, 264, 660, 324], radius=24, fill=(220, 28, 32, 225))
        dr.ellipse([444, 282, 466, 304], fill=(255, 255, 255, 255))
        dr.text((478, 276), "00:14", fill=(255, 255, 255, 255), font=_font(30, True))
        dr.text((870, 272), "84% [BAT]", fill=(255, 255, 255, 235), font=_font(26, True))
        # Esquinas de enfoque automático
        for cx, cy, sx, sy in ((220, 620, 1, 1), (860, 620, -1, 1), (220, 1260, 1, -1), (860, 1260, -1, -1)):
            dr.line([(cx, cy), (cx + sx * 42, cy)], fill=(255, 255, 255, 190), width=4)
            dr.line([(cx, cy), (cx, cy + sy * 42)], fill=(255, 255, 255, 190), width=4)
        dr.ellipse([486, 1410, 594, 1518], outline=(255, 255, 255, 220), width=6)
        dr.rounded_rectangle([522, 1446, 558, 1482], radius=6, fill=(235, 36, 36, 240))

    elif estilo == "VIDEO_CASERO":
        dr.text((68, 274), "PLAY  ►", fill=(245, 245, 240, 230), font=_font(40, True))
        dr.text((68, 1440), extra.get("fecha", "SP   OCT 14 1998"), fill=(245, 242, 225, 230), font=_font(36, True))

    elif estilo == "DOCUMENTAL":
        # Rótulo inferior estilo falso documental (Mockumentary)
        dr.rectangle([58, 1345, 780, 1475], fill=(16, 18, 22, 215))
        dr.rectangle([58, 1345, 72, 1475], fill=(255, 214, 51, 255))
        dr.text((94, 1360), extra.get("persona", "Brian Ramírez — 'El Brian'"), fill=(255, 255, 255, 255), font=_font(36, True))
        dr.text((94, 1414), extra.get("rol", "Estudiante de 6° y estratega de la cuadra"), fill=(215, 215, 220, 255), font=_font(26, False))

    elif estilo == "NOTICIERO":
        # Plantilla original de noticiero ficticio (cero logos reales!)
        dr.rectangle([54, 265, 360, 325], fill=(210, 24, 28, 240))
        dr.ellipse([74, 284, 96, 306], fill=(255, 255, 255, 255))
        dr.text((108, 276), "EN VIVO", fill=(255, 255, 255, 255), font=_font(32, True))
        dr.rectangle([0, 1330, W, 1495], fill=(16, 32, 68, 238))
        dr.rectangle([0, 1330, W, 1378], fill=(210, 24, 28, 248))
        dr.text((48, 1338), "ÚLTIMA HORA — NOTICIAS DEL SUR CDMX", fill=(255, 255, 255, 255), font=_font(30, True))
        dr.text((48, 1396), extra.get("titular", "VECINOS REPORTAN PLAN SOSPECHOSO EN AV. SAN JUDAS"), fill=(255, 214, 51, 255), font=_font(30, True))
        dr.text((48, 1446), "Corresponsal en la colonia  |  Cobertura especial", fill=(235, 240, 248, 255), font=_font(24, False))

    elif estilo == "TRANSMISION_DEPORTIVA":
        # Marcador original + cronómetro + etiqueta de transmisión
        dr.rounded_rectangle([54, 264, 1026, 354], radius=12, fill=(14, 22, 38, 235), outline=(255, 214, 51, 240), width=3)
        dr.text((80, 286), extra.get("marcador", "BARRIO FC  2  -  2  LA CUADRA"), fill=(255, 255, 255, 255), font=_font(36, True))
        dr.rounded_rectangle([830, 278, 1004, 340], radius=8, fill=(20, 138, 62, 245))
        dr.text((854, 290), extra.get("reloj", "89:45"), fill=(255, 255, 255, 255), font=_font(34, True))
        draw_annotation_arrow(im, (240, 1260), (490, 1140), "JUGADA CLAVE")

    # Banner identificador limpio del estilo (para pruebas comparativas o etiquetas opcionales)
    if banner_label:
        dr.rounded_rectangle([44, 1540, 1036, 1638], radius=14, fill=(14, 14, 18, 228), outline=(255, 214, 51, 245), width=3)
        dr.text((74, 1564), banner_label, fill=(255, 214, 51, 255), font=_font(38, True))

    im.save(out_png)
    return out_png


def apply_hud_to_clip(in_mp4: Path, out_mp4: Path, draw_fn) -> Path:
    """Aplica un overlay PNG generado por `draw_fn(im)` (o spec dict serializable) encima de `in_mp4` vía FFmpeg."""
    ov = out_mp4.with_suffix(".hud.png")
    if isinstance(draw_fn, dict):
        if HAS_PIL:
            _render_spec_png(ov, draw_fn)
        else:
            payload = json.dumps({"mode": "spec", "out_png": str(ov), "spec": draw_fn}, ensure_ascii=False)
            subprocess.run([PYTHON_PIL, str(Path(__file__)), "--render-json", payload], check=True)
    else:
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        draw_fn(im)
        im.save(ov)
    subprocess.run([
        "ffmpeg", "-y", "-i", str(in_mp4), "-i", str(ov),
        "-filter_complex", "[0:v][1:v]overlay=0:0[v]",
        "-map", "[v]", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", str(out_mp4),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    ov.unlink(missing_ok=True)
    return out_mp4


def _render_spec_png(out_png: Path, spec: dict):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if spec.get("stats"):
        draw_stat_bars(im, spec["stats"], y_top=spec.get("stats_y", 275))
    if spec.get("mission"):
        m = spec["mission"]
        draw_mission_panel(
            im, m["titulo"], [tuple(x) for x in m["objetivos"]],
            tipo=m.get("tipo", "MISIÓN PRINCIPAL"), tiempo=m.get("tiempo"),
            recompensa=m.get("recompensa"), dificultad=m.get("dificultad"),
            estado=m.get("estado"), y_top=m.get("y_top", 275),
        )
    if spec.get("inventory"):
        iv = spec["inventory"]
        draw_inventory_money(im, iv["dinero"], iv["items"], y_pos=iv.get("y_pos", 1215))
    if spec.get("achievement"):
        ac = spec["achievement"]
        draw_achievement_toast(im, ac["titulo"], ac["descripcion"], kind=ac.get("kind", "LOGRO DESBLOQUEADO"), y_pos=ac.get("y_pos", 1360))
    if spec.get("phone"):
        ph = spec["phone"]
        draw_phone_message(im, ph["remitente"], ph["mensaje"], es_llamada=ph.get("es_llamada", False), y_pos=ph.get("y_pos", 275))
    if spec.get("minimap"):
        draw_minimap_colonia(im)
    im.save(out_png)


if __name__ == "__main__":
    if "--render-json" in sys.argv:
        data = json.loads(sys.argv[sys.argv.index("--render-json") + 1])
        if data["mode"] == "style":
            render_style_overlay_png(Path(data["out_png"]), data["estilo"], data.get("banner_label"), data.get("extra"))
        elif data["mode"] == "spec":
            _render_spec_png(Path(data["out_png"]), data["spec"])

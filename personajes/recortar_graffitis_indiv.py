"""
Recorta CADA graffiti individual de las imagenes subidas por el usuario y elimina el fondo
blanco/crema generando PNGs con canal alpha limpio en personajes/rotulos/graffitis_indiv/.
Asi cada graffiti se pinta suelto directamente sobre muros de block, tabique o fachada
(sin pegar la hoja completa ni marcos rectangulares).
"""

from pathlib import Path
import numpy as np
from PIL import Image

UP = Path(r"C:\Users\jaque\.gemini\antigravity\brain\15030e40-accf-428c-b785-6d169637f849\.user_uploaded")
OUT = Path(__file__).parent / "rotulos" / "graffitis_indiv"
OUT.mkdir(parents=True, exist_ok=True)


def remove_paper_bg(im: Image.Image, thresh: int = 232, soft: int = 24) -> Image.Image:
    """Convierte el fondo blanco/crema en transparente manteniendo trazos oscuros y colores vivos."""
    rgba = im.convert("RGBA")
    arr = np.array(rgba, dtype=np.float32)
    r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]
    # Luminancia y saturacion: el papel es muy brillante y poco saturado
    luma = 0.299 * r + 0.587 * g + 0.114 * b
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    sat = mx - mn
    # Mascara suave: transparente solo si es claro Y desaturado
    bg_score = (luma - (thresh - soft)) / float(soft)
    sat_keep = np.clip((sat - 22.0) / 36.0, 0.0, 1.0)
    alpha = np.clip(1.0 - bg_score * (1.0 - sat_keep), 0.0, 1.0)
    arr[..., 3] = np.clip(alpha * 255.0, 0, 255)
    # Recortar margenes transparentes sobrantes
    out = Image.fromarray(arr.astype(np.uint8), "RGBA")
    bbox = out.getbbox()
    if bbox:
        out = out.crop(bbox)
    return out


def main():
    # 1. Piezas individuales completas (con fondo transparente)
    singles = [
        ("graf_cara.png",     UP / "media_1798443261762_4ab07beb.jpg", True),
        ("graf_throwup.png",  UP / "media_1798443271130_81b6ee6c.png", True),
        ("graf_tags.png",     UP / "media_1798443278467_b072dedc.png", True),
        ("graf_spidey.png",   UP / "media_1798443308860_70941684.jpg", False),  # mural real a color
    ]
    for fname, path, strip_bg in singles:
        im = Image.open(path)
        res = remove_paper_bg(im, thresh=234, soft=26) if strip_bg else im.convert("RGBA")
        res.save(OUT / fname)
        print(f"  OK {fname:22s} {res.size}")

    # 2. Recortar CADA pieza suelta de la lamina (864x1152)
    sheet = Image.open(UP / "media_1798443326938_b41206bb.jpg")
    # Cajas (x1, y1, x2, y2) en pixeles sobre 864x1152
    crops = [
        ("graf_el_punto.png",  (15,   18, 435,  310)),
        ("graf_cdmx.png",      (438,  45, 845,  290)),
        ("graf_nino_spray.png",(55,  315, 360,  615)),
        ("graf_barrio.png",    (355, 330, 845,  605)),
        ("graf_zona_sur.png",  (30,  615, 435,  885)),
        ("graf_perro_spray.png",(465,600, 825,  890)),
        ("graf_tepito.png",    (15,  895, 465, 1130)),
        ("graf_calle.png",     (470, 895, 845, 1130)),
    ]
    for fname, box in crops:
        sub = sheet.crop(box)
        res = remove_paper_bg(sub, thresh=232, soft=24)
        res.save(OUT / fname)
        print(f"  OK {fname:22s} {res.size}")

    print(f"\nListo! 12 graffitis individuales en: {OUT}")


if __name__ == "__main__":
    main()

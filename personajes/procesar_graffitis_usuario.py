"""
Procesa las 5 imagenes de graffitis proporcionadas por el usuario y genera texturas
compuestas realistas sobre concreto y cortina metalica (sin fondos blancos planos)
en personajes/rotulos/.
"""
from pathlib import Path
import random
from PIL import Image, ImageDraw, ImageFilter

OUT = Path(__file__).parent / "rotulos"
OUT.mkdir(exist_ok=True)

UPL = Path(r"C:\Users\jaque\.gemini\antigravity\brain\15030e40-accf-428c-b785-6d169637f849\.user_uploaded")
IMG_CHAR_THROW = UPL / "media_1798443261762_4ab07beb.jpg"
IMG_BOMBA_13   = UPL / "media_1798443271130_81b6ee6c.png"
IMG_TAGS_BLK   = UPL / "media_1798443278467_b072dedc.png"
IMG_MURAL_HERO = UPL / "media_1798443308860_70941684.jpg"
IMG_SHEET_COL  = UPL / "media_1798443326938_b41206bb.jpg"


def remove_white_bg(img, thresh=232, soft=35):
    """Convierte fondo claro/blanco en transparente preservando trazos y color."""
    rgba = img.convert("RGBA")
    px = rgba.load()
    w, h = rgba.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            lum = int(0.299 * r + 0.587 * g + 0.114 * b)
            sat = max(r, g, b) - min(r, g, b)
            # Solo vuelve transparente pixeles muy claros Y poco saturados (fondo blanco/crema)
            if lum > thresh and sat < 28:
                px[x, y] = (r, g, b, 0)
            elif lum > (thresh - soft) and sat < 35:
                alpha = int(255 * (thresh - lum) / float(soft))
                px[x, y] = (r, g, b, max(0, min(255, alpha)))
    return rgba


def make_concrete_wall(w, h, base=(128, 124, 118), seed=11):
    """Genera textura de barda de concreto gris desgastado con humedad abajo."""
    rng = random.Random(seed)
    img = Image.new("RGBA", (w, h), (*base, 255))
    d = ImageDraw.Draw(img)
    # Grano y manchas sutiles
    for _ in range(900):
        x0 = rng.randint(0, w)
        y0 = rng.randint(0, h)
        r = rng.randint(6, 38)
        delta = rng.randint(-16, 14)
        c = tuple(max(40, min(210, ch + delta)) for ch in base)
        d.ellipse([x0 - r, y0 - r, x0 + r, y0 + r], fill=(*c, 55))
    # Humedad en la parte baja de la barda
    for y in range(int(h * 0.72), h):
        f = (y - h * 0.72) / (h * 0.28)
        dark = int(42 * f)
        d.line([(0, y), (w, y)], fill=(max(30, base[0] - dark), max(30, base[1] - dark), max(30, base[2] - dark), int(150 * f)))
    return img.filter(ImageFilter.GaussianBlur(radius=1.2))


def make_metal_shutter(w, h):
    """Genera textura de cortina metalica enrollable acanalada."""
    img = Image.new("RGBA", (w, h), (154, 160, 166, 255))
    d = ImageDraw.Draw(img)
    for y in range(0, h, 26):
        d.rectangle([0, y, w, y + 6], fill=(108, 114, 120, 255))
        d.rectangle([0, y + 6, w, y + 10], fill=(182, 188, 194, 255))
    return img


def paste_fit(base, overlay, box):
    """Redimensiona manteniendo proporcion y pega centrado dentro de box=(x,y,w,h)."""
    bx, by, bw, bh = box
    ow, oh = overlay.size
    scale = min(bw / ow, bh / oh)
    nw, nh = max(1, int(ow * scale)), max(1, int(oh * scale))
    ov = overlay.resize((nw, nh), Image.Resampling.LANCZOS)
    px = bx + (bw - nw) // 2
    py = by + (bh - nh) // 2
    base.alpha_composite(ov, (px, py))


def main():
    im_throw = remove_white_bg(Image.open(IMG_CHAR_THROW), thresh=230, soft=32)
    im_bomba = remove_white_bg(Image.open(IMG_BOMBA_13), thresh=225, soft=40)
    im_tags  = remove_white_bg(Image.open(IMG_TAGS_BLK), thresh=225, soft=40)
    im_sheet = Image.open(IMG_SHEET_COL)
    sw, sh = im_sheet.size

    # Recortes limpios de la hoja de color (IMG_SHEET_COL)
    c_elpunto = remove_white_bg(im_sheet.crop((0, 0, int(sw * 0.50), int(sh * 0.28))), thresh=232)
    c_cdmx    = remove_white_bg(im_sheet.crop((int(sw * 0.50), 0, sw, int(sh * 0.28))), thresh=232)
    c_chaka   = remove_white_bg(im_sheet.crop((0, int(sh * 0.27), int(sw * 0.43), int(sh * 0.55))), thresh=232)
    c_barrio  = remove_white_bg(im_sheet.crop((int(sw * 0.41), int(sh * 0.26), sw, int(sh * 0.52))), thresh=232)
    c_zonasur = remove_white_bg(im_sheet.crop((0, int(sh * 0.53), int(sw * 0.53), int(sh * 0.80))), thresh=232)
    c_perro   = remove_white_bg(im_sheet.crop((int(sw * 0.50), int(sh * 0.50), sw, int(sh * 0.78))), thresh=232)
    c_tepito  = remove_white_bg(im_sheet.crop((0, int(sh * 0.79), int(sw * 0.52), sh)), thresh=232)
    c_calle   = remove_white_bg(im_sheet.crop((int(sw * 0.52), int(sh * 0.78), sw, sh)), thresh=232)

    # 1. BARDA PRINCIPAL DE LA ESQUINA DE ADICTOS / EL PUNTO (graffiti_esquina.png)
    w_esq = make_concrete_wall(1280, 560, base=(134, 130, 122), seed=1)
    paste_fit(w_esq, c_elpunto, (20, 20, 440, 260))
    paste_fit(w_esq, c_chaka,   (30, 275, 290, 260))
    paste_fit(w_esq, im_bomba,  (440, 15, 520, 220))
    paste_fit(w_esq, c_barrio,  (380, 235, 520, 290))
    paste_fit(w_esq, c_cdmx,    (920, 25, 340, 240))
    paste_fit(w_esq, im_tags,   (910, 265, 350, 270))
    w_esq.convert("RGB").save(OUT / "graffiti_esquina.png")

    # 2. CORTINA METALICA DEL DEPOSITO EL BARRIL (graffiti_cortina.png)
    w_cort = make_metal_shutter(768, 768)
    paste_fit(w_cort, im_throw, (20, 70, 728, 420))
    paste_fit(w_cort, im_bomba, (40, 460, 688, 250))
    w_cort.convert("RGB").save(OUT / "graffiti_cortina.png")

    # 3. BARDA DE LA ZONA HUMILDE / KEVIN / LATERAL DE EL PUNTO (graffiti_tags.png)
    w_tags = make_concrete_wall(1280, 560, base=(138, 134, 126), seed=7)
    paste_fit(w_tags, c_zonasur, (20, 20, 430, 280))
    paste_fit(w_tags, c_perro,   (450, 20, 410, 320))
    paste_fit(w_tags, c_tepito,  (20, 310, 440, 220))
    paste_fit(w_tags, c_calle,   (470, 330, 400, 210))
    paste_fit(w_tags, im_throw,  (880, 30, 380, 250))
    paste_fit(w_tags, im_tags,   (880, 290, 380, 250))
    w_tags.convert("RGB").save(OUT / "graffiti_tags.png")

    # 4. MURAL DE BARDA DE BARRIO (imagen 4 recortada al muro)
    im_mural = Image.open(IMG_MURAL_HERO).convert("RGB")
    mw, mh = im_mural.size
    # Recorta el cielo de arriba y la banqueta de abajo para dejar solo el muro pintado
    mural_crop = im_mural.crop((0, int(mh * 0.08), mw, int(mh * 0.78))).resize((1024, 512), Image.Resampling.LANCZOS)
    mural_crop.save(OUT / "graffiti_mural_barrio.png")

    print("OK! 4 texturas de graffiti con las imagenes del usuario guardadas en", OUT)


if __name__ == "__main__":
    main()

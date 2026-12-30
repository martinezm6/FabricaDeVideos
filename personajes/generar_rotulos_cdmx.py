"""
Genera el pack completo de texturas PNG para la Colonia San Judas del Sur (CDMX):
  - Placas oficiales de Avenida y 4 Calles con nombre
  - 17 rotulos pintados a mano de negocios y servicios de barrio CDMX
  - Mural de cancha, graffiti de esquina/El Punto, poster sonidero, C5 y No Estacionarse
Salida: personajes/rotulos/*.png
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).parent / "rotulos"
OUT.mkdir(exist_ok=True)


def get_font(size, bold=True):
    candidates = [
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/impact.ttf",
        "C:/Windows/Fonts/verdanab.ttf",
    ]
    for c in candidates:
        if Path(c).exists():
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()


def draw_centered(draw, text, y, w, font, fill, stroke_fill=None, stroke_w=0):
    bbox = draw.textbbox((0, 0), text, font=font, stroke_width=stroke_w)
    tw = bbox[2] - bbox[0]
    x = (w - tw) // 2
    draw.text((x, y), text, font=font, fill=fill, stroke_width=stroke_w, stroke_fill=stroke_fill)


def make_rotulo(filename, size, bg, border, lines):
    w, h = size
    img = Image.new("RGB", (w, h), bg)
    draw = ImageDraw.Draw(img)
    if border:
        bcol, bw = border
        draw.rectangle([bw // 2, bw // 2, w - bw // 2, h - bw // 2], outline=bcol, width=bw)
    for text, y, fsize, fill, sfill, sw in lines:
        draw_centered(draw, text, y, w, get_font(fsize, True), fill, sfill, sw)
    img.save(OUT / filename)


def make_placa_calle(filename, tipo, nombre, is_avenida=False):
    # Placa verde institucional CDMX (o azul/verde para avenida principal)
    bg = (14, 92, 54) if not is_avenida else (16, 72, 138)
    make_rotulo(
        filename, (640, 224), bg, ((248, 248, 248), 10),
        [
            (tipo, 22, 34, (242, 246, 242), None, 0),
            (nombre, 74, 48 if len(nombre) < 19 else 40, (255, 255, 255), None, 0),
            ("COL. SAN JUDAS DEL SUR  •  CDMX", 156, 26, (232, 244, 232), None, 0),
        ],
    )


def main():
    # =========================================================================
    # 1. PLACAS DE AVENIDA Y 4 CALLES CON NOMBRE
    # =========================================================================
    make_placa_calle("av_insurgentes.png", "AVENIDA", "INSURGENTES DEL SUR", is_avenida=True)
    make_placa_calle("calle_zapata.png", "CALLE", "EMILIANO ZAPATA")
    make_placa_calle("calle_16sep.png", "CALLE", "16 DE SEPTIEMBRE")
    make_placa_calle("calle_madero.png", "CALLE", "FRANCISCO I. MADERO")
    make_placa_calle("callejon_aguacate.png", "CALLEJÓN", "DEL AGUACATE")

    # =========================================================================
    # 2. NEGOCIOS Y SERVICIOS DE BARRIO CDMX (17 LOCALES)
    # =========================================================================
    make_rotulo(
        "abarrotes.png", (1024, 256), (250, 240, 212), ((210, 32, 36), 14),
        [
            ("ABARROTES Y CREMERIA", 24, 44, (24, 88, 175), None, 0),
            ('"LA GUADALUPANA"', 84, 86, (215, 28, 34), (255, 224, 48), 5),
            ("REFRESCOS FRIOS  •  PAN  •  HIELO  •  RECARGAS", 192, 30, (20, 128, 62), None, 0),
        ],
    )
    make_rotulo(
        "tortilleria.png", (1024, 256), (245, 248, 240), ((18, 132, 62), 14),
        [
            ("TORTILLERIA", 22, 76, (18, 132, 62), (255, 214, 38), 4),
            ('"SAN JUDITAS"', 108, 64, (212, 36, 36), None, 0),
            ("SE VENDE MASA, TOTOPOS Y SALSA", 188, 32, (32, 32, 36), None, 0),
        ],
    )
    make_rotulo(
        "estetica.png", (1024, 256), (255, 228, 240), ((215, 36, 124), 14),
        [
            ("ESTETICA UNISEX", 28, 52, (168, 24, 118), None, 0),
            ('"KAREN"', 92, 88, (230, 30, 112), (255, 255, 255), 5),
            ("CORTES  •  TINTES  •  UÑAS  •  PESTAÑAS", 194, 32, (62, 32, 92), None, 0),
        ],
    )
    make_rotulo(
        "farmacia.png", (1024, 256), (246, 250, 255), ((22, 108, 206), 14),
        [
            ("+ FARMACIA GENERICA +", 22, 54, (22, 108, 206), None, 0),
            ('"LA SALUD"', 86, 86, (214, 28, 36), (255, 255, 255), 4),
            ("CONSULTORIO MEDICO ANEXO  •  CONSULTA $50", 192, 30, (18, 118, 66), None, 0),
        ],
    )
    make_rotulo(
        "tlapaleria.png", (1024, 256), (250, 212, 32), ((32, 34, 42), 14),
        [
            ("TLAPALERIA Y FERRETERIA", 24, 50, (24, 24, 28), None, 0),
            ('"EL TORNILLO"', 88, 86, (206, 34, 24), (255, 255, 255), 5),
            ("CLAVOS  •  PINTURA  •  PLOMERIA  •  ELECTRICIDAD", 192, 28, (24, 24, 28), None, 0),
        ],
    )
    make_rotulo(
        "tacos.png", (1024, 256), (252, 212, 24), ((212, 28, 24), 14),
        [
            ("TACOS Y QUESADILLAS", 24, 52, (212, 28, 24), None, 0),
            ('"EL GÜERO"', 88, 90, (212, 28, 24), (255, 255, 255), 6),
            ("PASTOR • SUADERO • TRIPA • AGUAS FRESCAS", 192, 30, (22, 112, 46), None, 0),
        ],
    )
    make_rotulo(
        "vulca.png", (1024, 256), (24, 46, 118), ((250, 214, 28), 14),
        [
            ("VULCANIZADORA", 26, 72, (250, 214, 28), (18, 18, 22), 4),
            ('"EL RAPIDO" 24 HRS', 110, 62, (255, 255, 255), None, 0),
            ("PARCHES  •  AIRE  •  LLANTAS  •  TALACHA", 188, 32, (245, 72, 42), None, 0),
        ],
    )
    make_rotulo(
        "deposito.png", (1024, 256), (186, 22, 26), ((252, 208, 28), 14),
        [
            ("DEPOSITO DE CERVEZA", 24, 56, (255, 255, 255), None, 0),
            ('"EL BARRIL"', 92, 86, (252, 214, 34), (20, 20, 24), 5),
            ("CAGUAMAS FRIAS  •  BOTANAS  •  HIELO", 192, 32, (255, 246, 224), None, 0),
        ],
    )
    make_rotulo(
        "cerrajeria.png", (1024, 256), (244, 244, 236), ((24, 86, 168), 14),
        [
            ("CERRAJERIA", 24, 66, (24, 86, 168), None, 0),
            ('"EL LLAVIN"', 96, 80, (218, 108, 16), (24, 24, 28), 4),
            ("DUPLICADOS  •  CHAPAS  •  SERVICIO 24 HRS", 192, 30, (32, 34, 38), None, 0),
        ],
    )
    make_rotulo(
        "purificadora.png", (1024, 256), (226, 246, 255), ((14, 134, 212), 14),
        [
            ("AGUA PURIFICADA", 24, 54, (14, 102, 188), None, 0),
            ('"CRISTALINA"', 86, 86, (10, 152, 226), (255, 255, 255), 5),
            ("LLENADO DE GARRAFON $15  •  SERVICIO A DOMICILIO", 192, 28, (18, 72, 128), None, 0),
        ],
    )
    make_rotulo(
        "panaderia.png", (1024, 256), (252, 236, 198), ((156, 78, 22), 14),
        [
            ("PANADERIA Y PASTELERIA", 24, 48, (146, 68, 18), None, 0),
            ('"LA ESPIGA DE ORO"', 86, 78, (192, 82, 16), (255, 246, 214), 5),
            ("BOLILLO CALIENTITO  •  CONCHAS  •  PASTELES", 192, 30, (92, 46, 18), None, 0),
        ],
    )
    make_rotulo(
        "papeleria.png", (1024, 256), (248, 244, 255), ((126, 38, 182), 14),
        [
            ("PAPELERIA Y CIBER", 24, 54, (126, 38, 182), None, 0),
            ('"EL LAPIZ"', 88, 86, (232, 74, 24), (255, 228, 36), 5),
            ("COPIAS  •  IMPRESIONES  •  INTERNET  •  TAREAS", 192, 28, (24, 96, 178), None, 0),
        ],
    )
    make_rotulo(
        "polleria.png", (1024, 256), (255, 244, 206), ((226, 126, 16), 14),
        [
            ("POLLERIA", 24, 62, (214, 34, 24), None, 0),
            ('"EL POLLO FELIZ"', 90, 82, (226, 118, 12), (255, 255, 255), 5),
            ("POLLO FRESCO  •  PECHUGA  •  ALITAS  •  MILANESA", 192, 28, (32, 32, 36), None, 0),
        ],
    )
    make_rotulo(
        "lavanderia.png", (1024, 256), (232, 252, 252), ((18, 168, 166), 14),
        [
            ("LAVANDERIA Y PLANCHADURIA", 24, 46, (16, 118, 148), None, 0),
            ('"BURBUJAS"', 86, 86, (24, 152, 218), (255, 255, 255), 5),
            ("LAVADO POR KILO  •  EDREDONES  •  ENTREGA MISMO DIA", 192, 26, (28, 66, 92), None, 0),
        ],
    )
    make_rotulo(
        "carniceria.png", (1024, 256), (255, 238, 238), ((186, 22, 28), 14),
        [
            ("CARNICERIA Y OBRADOR", 24, 50, (176, 20, 26), None, 0),
            ('"LA SELECTA"', 86, 86, (198, 24, 28), (255, 226, 56), 5),
            ("BISTEC  •  CHORIZO  •  CARNITAS  •  CHICHARRON", 192, 28, (36, 24, 24), None, 0),
        ],
    )
    make_rotulo(
        "taller.png", (1024, 256), (42, 46, 54), ((242, 138, 22), 14),
        [
            ("TALLER MECANICO AUTOMOTRIZ", 24, 46, (246, 246, 246), None, 0),
            ('"EL MAESTRO"', 86, 86, (246, 162, 24), (16, 16, 18), 5),
            ("AFINACIONES  •  FRENOS  •  SUSPENSION  •  CLUTCH", 192, 28, (226, 230, 236), None, 0),
        ],
    )
    make_rotulo(
        "fonda.png", (1024, 256), (254, 242, 218), ((208, 68, 28), 14),
        [
            ("COCINA ECONOMICA / FONDA", 24, 46, (24, 128, 56), None, 0),
            ('"DOÑA MARY"', 86, 86, (208, 48, 24), (255, 224, 48), 5),
            ("COMIDA CORRIDA $75  •  SOPA, ARROZ Y GUISADO", 192, 28, (48, 32, 20), None, 0),
        ],
    )

    # =========================================================================
    # 3. SENALETICA, MURALES, GRAFFITI Y POSTERS
    # =========================================================================
    img = Image.new("RGB", (256, 256), (248, 248, 248))
    d = ImageDraw.Draw(img)
    d.ellipse([18, 18, 238, 238], outline=(218, 24, 28), width=22)
    draw_centered(d, "E", 48, 256, get_font(138, True), (22, 22, 24))
    d.line([48, 48, 208, 208], fill=(218, 24, 28), width=20)
    img.save(OUT / "no_estacionarse.png")

    make_rotulo(
        "poster_sonidero.png", (384, 512), (255, 228, 24), ((224, 20, 128), 14),
        [
            ("GRAN BAILE", 30, 48, (224, 20, 128), None, 0),
            ("SONIDERO", 92, 62, (20, 38, 178), (255, 255, 255), 4),
            ("LA CONGA", 174, 62, (218, 24, 28), (255, 255, 255), 4),
            ("SABADO 9 PM", 272, 42, (22, 22, 26), None, 0),
            ("CANCHA DEL", 342, 42, (16, 128, 58), None, 0),
            ("BARRIO", 396, 54, (224, 20, 128), None, 0),
        ],
    )

    # Mural cancha barrio
    img = Image.new("RGB", (1024, 384), (242, 168, 38))
    d = ImageDraw.Draw(img)
    d.polygon([(0, 384), (260, 110), (540, 384)], fill=(218, 42, 108))
    d.polygon([(420, 384), (720, 80), (1024, 384)], fill=(22, 148, 134))
    d.ellipse([80, 40, 210, 170], fill=(252, 226, 48))
    draw_centered(d, "BARRIO SAN JUDAS", 136, 1024, get_font(92, True), (255, 255, 255), (24, 24, 32), 8)
    draw_centered(d, "CDMX", 252, 1024, get_font(68, True), (255, 224, 36), (24, 24, 32), 6)
    img.save(OUT / "mural_cancha.png")

    # Graffiti de la esquina caliente / El Punto (barda gris desgastada + tags de spray)
    img = Image.new("RGB", (1024, 384), (112, 108, 102))
    d = ImageDraw.Draw(img)
    # Manchas de humedad y spray
    d.rectangle([0, 290, 1024, 384], fill=(82, 78, 72))
    d.polygon([(40, 260), (220, 80), (390, 260)], fill=(38, 164, 72))
    d.ellipse([660, 50, 940, 290], fill=(168, 34, 152))
    d.text((70, 95), "SUR 13", font=get_font(112, True), fill=(242, 214, 32), stroke_width=8, stroke_fill=(18, 18, 22))
    d.text((510, 120), "EL PUNTO", font=get_font(96, True), fill=(238, 46, 36), stroke_width=8, stroke_fill=(18, 18, 22))
    d.text((220, 258), "AGUAS  •  ZONA DE BARRIO", font=get_font(44, True), fill=(240, 240, 240), stroke_width=4, stroke_fill=(18, 18, 20))
    img.save(OUT / "graffiti_esquina.png")

    # Letrero Poste C5 CDMX
    make_rotulo(
        "c5_alerta.png", (384, 512), (244, 198, 24), ((22, 22, 26), 14),
        [
            ("CDMX", 28, 56, (164, 24, 68), None, 0),
            ("C5", 104, 124, (18, 18, 22), None, 0),
            ("BOTON DE", 268, 48, (18, 18, 22), None, 0),
            ("AUXILIO", 328, 56, (212, 24, 28), None, 0),
            ("911", 408, 66, (18, 18, 22), None, 0),
        ],
    )

    # Graffiti tags callejeros para bardas y paredes de zonas humildes
    img = Image.new("RGB", (1024, 384), (118, 114, 108))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 300, 1024, 384], fill=(84, 80, 74))
    d.line([(40, 290), (260, 110), (420, 260), (680, 70), (960, 250)], fill=(24, 24, 28), width=14)
    d.text((55, 65), "LA KLICA", font=get_font(96, True), fill=(36, 196, 224), stroke_width=7, stroke_fill=(16, 16, 20))
    d.text((540, 140), "R13  IZT", font=get_font(88, True), fill=(242, 72, 28), stroke_width=7, stroke_fill=(16, 16, 20))
    d.text((190, 235), "X  BARRIO  •  NO COPS", font=get_font(48, True), fill=(248, 224, 42), stroke_width=4, stroke_fill=(18, 18, 20))
    img.save(OUT / "graffiti_tags.png")

    # Cortina metalica rayada con tags (zona pobre / deposito)
    img = Image.new("RGB", (512, 512), (146, 152, 158))
    d = ImageDraw.Draw(img)
    for gy in range(0, 512, 32):
        d.line([(0, gy), (512, gy)], fill=(104, 108, 114), width=5)
    d.text((48, 140), "SUR", font=get_font(120, True), fill=(26, 26, 32), stroke_width=6, stroke_fill=(232, 212, 40))
    d.text((140, 290), "X3", font=get_font(128, True), fill=(214, 28, 36), stroke_width=6, stroke_fill=(20, 20, 24))
    img.save(OUT / "graffiti_cortina.png")

    print(f"OK! {len(list(OUT.glob('*.png')))} rotulos y placas generados en {OUT}")


if __name__ == "__main__":
    main()

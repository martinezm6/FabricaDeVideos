"""
Post-procesador Pillow para:
  1. Armar láminas de contacto individuales (`lamina_<id>.png`) para los 24 personajes del catálogo.
  2. Armar 4 hojas resumen de auditoría visual (`auditoria_grupo_1..4.png`) para inspección rápida 360°.
  3. Estampar títulos y etiquetas limpias de nombre debajo de cada personaje en los 9 lineups oficiales.
"""

import json
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).parent
PROJ = HERE.parent
CAT_DIR = PROJ / "catalogo_personajes"

FONT_BOLD = r"C:\Windows\Fonts\arialbd.ttf"
FONT_REG  = r"C:\Windows\Fonts\arial.ttf"


def _font(size, bold=True):
    try:
        return ImageFont.truetype(FONT_BOLD if bold else FONT_REG, size)
    except Exception:
        return ImageFont.load_default()


def build_contact_sheets():
    """Genera lamina_<id>.png por personaje y 4 hojas resumen de auditoría por grupo."""
    audit_path = CAT_DIR / "auditoria_rig_cabeza.json"
    audit = json.loads(audit_path.read_text(encoding="utf-8")) if audit_path.exists() else {}

    subdirs = sorted([p for p in CAT_DIR.iterdir() if p.is_dir() and p.name[:2].isdigit()])
    view_order = [
        ("01_frontal.png", "Frontal"),
        ("02_lateral_der.png", "Lateral Der."),
        ("03_posterior.png", "Posterior"),
        ("04_lateral_izq.png", "Lateral Izq."),
        ("05_tres_cuartos_front.png", "3/4 Frontal"),
        ("06_tres_cuartos_post.png", "3/4 Posterior"),
        ("07_superior.png", "Superior"),
        ("08_primer_plano_facial.png", "Primer Plano Facial"),
        ("09_primer_plano_cabello.png", "Cabello / Accesorio"),
        ("10_sin_gorra.png", "Sin Gorra / Sombrero"),
    ]

    for pdir in subdirs:
        cid = pdir.name[3:]
        apodo = audit.get(cid, {}).get("apodo", cid)
        avail = [(pdir / fn, lbl) for fn, lbl in view_order if (pdir / fn).exists()]
        if not avail:
            continue
        cols = 5
        rows = 2
        tw, th = 360, 450
        hdr = 74
        sheet = Image.new("RGB", (cols * tw, hdr + rows * th), (242, 239, 233))
        dr = ImageDraw.Draw(sheet)
        dr.rectangle([0, 0, sheet.width, hdr], fill=(38, 36, 34))
        dr.text((24, 18), f"{apodo}  ({cid}) — Catálogo Oficial 360°", fill=(255, 214, 51), font=_font(30, True))

        for idx, (fp, lbl) in enumerate(avail[:10]):
            r, c = divmod(idx, cols)
            im = Image.open(fp).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
            sheet.paste(im, (c * tw, hdr + r * th))
            dr.rectangle([c * tw, hdr + (r + 1) * th - 34, (c + 1) * tw, hdr + (r + 1) * th], fill=(28, 28, 30))
            dr.text((c * tw + 12, hdr + (r + 1) * th - 27), lbl, fill=(245, 245, 242), font=_font(18, True))

        sheet.save(pdir / f"lamina_{cid}.png", optimize=True)

    # 4 hojas resumen de auditoría (6 personajes por hoja: Frontal, Posterior, Cabello, Sin Gorra / 3/4 Post)
    for gi in range(4):
        chunk = subdirs[gi * 6 : (gi + 1) * 6]
        if not chunk:
            continue
        tw, th = 300, 375
        hdr = 64
        board = Image.new("RGB", (4 * tw, hdr + len(chunk) * th), (240, 237, 232))
        dr = ImageDraw.Draw(board)
        dr.rectangle([0, 0, board.width, hdr], fill=(34, 34, 36))
        dr.text((20, 16), f"AUDITORÍA VISUAL GRUPO {gi + 1} (Frontal | Posterior | Cabello | Sin Gorra / 3/4 Post)", fill=(255, 214, 51), font=_font(24, True))
        for ri, pdir in enumerate(chunk):
            cid = pdir.name[3:]
            apodo = audit.get(cid, {}).get("apodo", cid)
            picks = [
                pdir / "01_frontal.png",
                pdir / "03_posterior.png",
                pdir / "09_primer_plano_cabello.png",
                (pdir / "10_sin_gorra.png") if (pdir / "10_sin_gorra.png").exists() else (pdir / "06_tres_cuartos_post.png"),
            ]
            for ci, fp in enumerate(picks):
                if fp.exists():
                    im = Image.open(fp).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
                    board.paste(im, (ci * tw, hdr + ri * th))
            dr.rectangle([0, hdr + ri * th, 290, hdr + ri * th + 32], fill=(24, 24, 26))
            dr.text((10, hdr + ri * th + 6), f"{pdir.name[:2]}. {apodo}", fill=(255, 214, 51), font=_font(18, True))
        out_b = CAT_DIR / f"auditoria_grupo_{gi + 1}.png"
        board.save(out_b, optimize=True)
        print(f"OK Hoja auditoría: {out_b}")


def stamp_lineup_labels():
    """Estampa título y etiquetas de nombre limpias debajo de cada personaje en los lineups oficiales."""
    meta_path = CAT_DIR / "_lineups_labels.json"
    if not meta_path.exists():
        return
    data = json.loads(meta_path.read_text(encoding="utf-8"))
    for fname, info in data.items():
        img_p = PROJ / fname
        if not img_p.exists():
            continue
        im = Image.open(img_p).convert("RGB")
        dr = ImageDraw.Draw(im)
        W, H = im.size
        two_rows = info.get("two_rows", False)

        # Barra superior discreta con título
        bar_h = 68 if W >= 2400 else 56
        dr.rectangle([0, 0, W, bar_h], fill=(32, 30, 28))
        dr.text((28, 14), info["title"], fill=(255, 214, 51), font=_font(30 if W >= 2400 else 24, True))

        f_lbl = _font(20 if W >= 2400 else 20, True)
        for idx_i, item in enumerate(info["labels"]):
            lbl = item["label"]
            px, py = item["px"], item["py"]
            row = item.get("row", 0)
            bbox = dr.textbbox((0, 0), lbl, font=f_lbl)
            tw = bbox[2] - bbox[0]
            th = bbox[3] - bbox[1]
            # Alternar leve altura en filas densas de 12 para cero superposición de cajas de texto!
            stagger = (idx_i % 2) * (th + 16) if two_rows else 0
            if two_rows and row == 1:
                y_txt = max(bar_h + 10, py - th - 18 - stagger)
                # Rayita guía discreta de la etiqueta a la coronilla
                dr.line([(px, y_txt + th + 6), (px, py - 2)], fill=(90, 88, 84), width=2)
            else:
                y_txt = min(H - th - 14, py + 16 + stagger)
                if stagger > 0:
                    dr.line([(px, py + 4), (px, y_txt - 4)], fill=(90, 88, 84), width=2)
            x0 = max(6, min(W - tw - 18, px - tw // 2 - 8))
            dr.rounded_rectangle([x0, y_txt - 4, x0 + tw + 16, y_txt + th + 8], radius=6, fill=(28, 28, 30))
            dr.text((x0 + 8, y_txt), lbl, fill=(250, 248, 242), font=f_lbl)

        im.save(img_p, optimize=True)
        print(f"OK Etiquetado: {img_p}")


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    if mode in ("all", "sheets"):
        build_contact_sheets()
    if mode in ("all", "lineups"):
        stamp_lineup_labels()

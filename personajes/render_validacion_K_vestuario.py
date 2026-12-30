"""
PRUEBA K — PASARELA COMPLETA DE VESTUARIO 360° + 8 HOJAS DE CONTACTO (v4.0)
Genera:
  - validacion_K_vestuario_360.mp4 (1920x1080 @ 30 fps, 24 outfits)
  - catalogo_vestuario/hoja_{personaje}.png (8 hojas de contacto: frontal, lateral, posterior, cabeza superior, tenis)

Por cada uno de los 24 outfits:
  1. Entrada caminando (0.0-1.0s)
  2. Frontal + Giro completo 360° sobre plataforma (1.0-3.5s) -> cubre frontal, lateral, posterior
  3. Primer plano rostro + vista superior inclinada cabeza/gorra (3.5-4.7s)
  4. Plano detalle tenis y accesorios (4.7-5.5s)
  5. Pose caracteristica + salida caminando (5.5-6.5s)

Reanudable por outfit en _tmp_val_K/.
"""

import json
import math
import subprocess
import sys
from pathlib import Path
import bpy
import mathutils

HERE = Path(__file__).parent
PROJ = HERE.parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import estudio_showcase as est
import vestuario_v4 as v4
import variantes_ropa as vr
import rig_vivo
import biblioteca_actuacion as act
import fx_narrativos as fxn

TMP = PROJ / "_tmp_val_K"
CAT_DIR = PROJ / "catalogo_vestuario"
PYTHON_PIL = r"C:\Users\jaque\.gemini\antigravity\scratch\ComfyUI_windows_portable\python_embeded\python.exe"

CHAR_POSE = {
    "ElBrian":   ("presumir",                "ElBrian"),
    "ElKevin":   ("desprecio_absoluto",      "ElKevin"),
    "LaValeria": ("acomodar_cabello_selfie", "LaValeria"),
    "LaYuli":    ("saludar_vecino",          "LaYuli"),
    "ElMike":    ("celebrar",                "ElMike"),
    "ElGuero":   ("reparar_con_cinta",       "ElGuero"),
    "Ximena":    ("revisar_libreta",         "Ximena"),
    "LaChayo":   ("organizar_cooperacion",   "LaChayo"),
}


def _aim_cam(cam, loc, target, lens=42.0):
    cam.location = loc
    cam.data.lens = lens
    d = mathutils.Vector(target) - mathutils.Vector(loc)
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def _make_contact_sheet(char_id: str, outfit_rows: list[tuple[str, list[Path]]], out_png: Path):
    """Compone hoja de contacto horizontal limpia por personaje usando Pillow (via ComfyUI Python)."""
    spec = {
        "char_id": char_id,
        "rows": [{"label": lbl, "imgs": [str(p) for p in paths]} for lbl, paths in outfit_rows],
        "out": str(out_png),
    }
    code = r'''
import json, sys
from PIL import Image, ImageDraw, ImageFont
sp = json.loads(sys.argv[1])
rows = sp["rows"]
tw, th = 420, 420
pad = 14
header = 64
cols = 5
W = pad + cols * (tw + pad)
H = header + len(rows) * (th + 34 + pad) + pad
im = Image.new("RGB", (W, H), (28, 30, 36))
dr = ImageDraw.Draw(im)
try:
    f_big = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 34)
    f_sm  = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 20)
except Exception:
    f_big = f_sm = ImageFont.load_default()
dr.text((22, 14), f"HOJA DE CONTACTO VESTUARIO v4.0 — {sp['char_id']} ({len(rows)} OUTFITS)", fill=(255, 214, 51), font=f_big)
sub_titles = ["FRONTAL", "LATERAL", "POSTERIOR", "CABEZA / GORRA", "TENIS / ACCESORIOS"]
y = header
for r in rows:
    dr.text((20, y), r["label"], fill=(240, 244, 248), font=f_sm)
    y += 30
    x = pad
    for idx, p in enumerate(r["imgs"][:cols]):
        tile = Image.open(p).convert("RGB")
        # crop central cuadrado preservando personaje completo
        iw, ih = tile.size
        s = min(iw, ih)
        cx, cy = iw // 2, ih // 2
        tile = tile.crop((cx - s // 2, cy - s // 2, cx + s // 2, cy + s // 2)).resize((tw, th), Image.Resampling.LANCZOS)
        im.paste(tile, (x, y))
        dr.rectangle([x, y + th - 28, x + tw, y + th], fill=(15, 17, 22))
        dr.text((x + 10, y + th - 24), sub_titles[idx], fill=(220, 225, 232), font=f_sm)
        x += tw + pad
    y += th + pad
im.save(sp["out"])
'''
    subprocess.run([PYTHON_PIL, "-c", code, json.dumps(spec)], check=True)


def render_outfit_clip(outfit_id: str, spec: dict):
    char_id = spec["personaje"]
    out_mp4 = TMP / f"{outfit_id}.mp4"
    stills_dir = TMP / f"stills_{outfit_id}"
    stills_dir.mkdir(parents=True, exist_ok=True)
    still_paths = [stills_dir / f"{k}.png" for k in ("front", "side", "back", "head", "shoes")]

    if out_mp4.exists() and all(p.exists() for p in still_paths):
        print(f"  [RESUME] {outfit_id}")
        return out_mp4, still_paths

    scene, turntable = est.setup_neutral_studio(rx=1920, ry=1080, samples=14, with_turntable=True)
    rig = est.build_character(char_id, loc=(0.0, 0.0, 0.0), do_rig=True)
    v4.aplicar_outfit(rig["root"], outfit_id)

    h = est.char_height(rig["root"])
    mid_z = h * 0.50
    head_z = h * 0.85
    dist_full = max(3.6, h * 2.25)

    cam_d = bpy.data.cameras.new(f"Cam_{outfit_id}")
    cam = bpy.data.objects.new(f"Cam_{outfit_id}", cam_d)
    bpy.context.collection.objects.link(cam)
    cam_d.clip_start = 0.12
    cam_d.clip_end = 150.0
    scene.camera = cam

    # 1) Renderizar las 5 tomas fijas nitidas para la hoja de contacto!
    act.apply_acting(rig, 1, (0, 0, 0), 0.0, emocion="reposo", breath_t=0.0, perfil=CHAR_POSE[char_id][1])
    scene.frame_set(1)
    shots_still = [
        (still_paths[0], (0.0, -dist_full, mid_z + 0.05),        (0.0, 0.0, mid_z),        48.0),
        (still_paths[1], (dist_full, 0.0, mid_z + 0.05),         (0.0, 0.0, mid_z),        48.0),
        (still_paths[2], (0.0, dist_full, mid_z + 0.05),         (0.0, 0.0, mid_z),        48.0),
        (still_paths[3], (0.38, -dist_full * 0.44, head_z + 0.42),(0.0, 0.0, head_z),      56.0),
        (still_paths[4], (0.30, -dist_full * 0.54, h * 0.22),     (0.0, 0.0, h * 0.14),    54.0),
    ]
    for spath, cloc, ctgt, clens in shots_still:
        if not spath.exists():
            _aim_cam(cam, cloc, ctgt, clens)
            scene.render.filepath = str(spath)
            bpy.ops.render.render(write_still=True)

    # 2) Renderizar secuencia animada de 195 frames (6.5s @ 30 fps)
    #   f 1..30   : entrada caminando desde X=-2.2 -> 0.0
    #   f 31..105 : giro completo 360° sobre plataforma giratoria
    #   f 106..141: primer plano rostro + vista superior inclinada cabeza/gorra
    #   f 142..165: plano detalle tenis y accesorios
    #   f 166..195: pose caracteristica + salida caminando hacia X=+2.2
    if not out_mp4.exists():
        emo, perf = CHAR_POSE[char_id]
        nf = 195
        rig["root"].parent = turntable
        for f in range(1, nf + 1):
            t = (f - 1) / 30.0
            if f <= 30:
                u = (f - 1) / 29.0
                x = -2.2 * (1.0 - u)
                turntable.rotation_euler = (0.0, 0.0, 0.0)
                turntable.keyframe_insert("rotation_euler", frame=f)
                rig_vivo.pose_char(rig, f, (x, 0.0, 0.0), math.pi * 0.5, walk_phase=t * 7.5, walk_amp=1.0, breath_t=t)
                _aim_cam(cam, (0.0, -dist_full, mid_z + 0.06), (0.0, 0.0, mid_z), 46.0)
            elif f <= 105:
                u = (f - 31) / 74.0
                turntable.rotation_euler = (0.0, 0.0, u * 2.0 * math.pi)
                turntable.keyframe_insert("rotation_euler", frame=f)
                act.apply_acting(rig, f, (0.0, 0.0, 0.0), 0.0, emocion="reposo", breath_t=t, perfil=perf, idle_intensity=0.35)
                _aim_cam(cam, (0.0, -dist_full, mid_z + 0.06), (0.0, 0.0, mid_z), 46.0)
            elif f <= 141:
                u = (f - 106) / 35.0
                ang = (u - 0.5) * 0.9
                turntable.rotation_euler = (0.0, 0.0, ang)
                turntable.keyframe_insert("rotation_euler", frame=f)
                act.apply_acting(rig, f, (0.0, 0.0, 0.0), 0.0, emocion="reposo", breath_t=t, perfil=perf, idle_intensity=0.25)
                cam_z = head_z + 0.06 + 0.42 * u  # sube a angulo superior inclinado para validar gorra/cabello!
                _aim_cam(cam, (0.0, -dist_full * 0.44, cam_z), (0.0, 0.0, head_z), 56.0)
            elif f <= 165:
                u = (f - 142) / 23.0
                turntable.rotation_euler = (0.0, 0.0, -0.45 + 0.9 * u)
                turntable.keyframe_insert("rotation_euler", frame=f)
                act.apply_acting(rig, f, (0.0, 0.0, 0.0), 0.0, emocion="reposo", breath_t=t, perfil=perf, idle_intensity=0.20)
                _aim_cam(cam, (0.0, -dist_full * 0.52, h * 0.24), (0.0, 0.0, h * 0.16), 54.0)
            else:
                turntable.rotation_euler = (0.0, 0.0, 0.0)
                turntable.keyframe_insert("rotation_euler", frame=f)
                if f <= 180:
                    act.apply_acting(rig, f, (0.0, 0.0, 0.0), 0.0, emocion=emo, breath_t=t, perfil=perf)
                else:
                    u = (f - 180) / 15.0
                    rig_vivo.pose_char(rig, f, (2.2 * u, 0.0, 0.0), math.pi * 0.5, walk_phase=t * 7.5, walk_amp=1.0, breath_t=t)
                _aim_cam(cam, (0.0, -dist_full, mid_z + 0.06), (0.0, 0.0, mid_z), 46.0)
            cam.keyframe_insert("location", frame=f)
            cam.keyframe_insert("rotation_euler", frame=f)
            cam.data.keyframe_insert("lens", frame=f)

        fdir = TMP / f"frames_{outfit_id}"
        fdir.mkdir(parents=True, exist_ok=True)
        scene.frame_start = 1
        scene.frame_end = nf
        scene.render.image_settings.file_format = "PNG"
        scene.render.filepath = str(fdir / "frame_")
        bpy.ops.render.render(animation=True)

        raw = TMP / f"raw_{outfit_id}.mp4"
        subprocess.run([
            "ffmpeg", "-y", "-framerate", "30", "-i", str(fdir / "frame_%04d.png"),
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-an", str(raw),
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for png in fdir.glob("*.png"):
            png.unlink(missing_ok=True)
        fdir.rmdir()

        # Estampar rotulo limpio identificando personaje y outfit!
        lbl_top = f"{char_id}  |  {outfit_id.upper()}  —  {spec['nombre']}"
        lbl_sub = f"Categoria: {spec['categoria']}  |  Calzado: {spec['calzado']}"
        _stamp_16x9(raw, out_mp4, lbl_top, lbl_sub)
        raw.unlink(missing_ok=True)

    print(f"OK Outfit K: {outfit_id}")
    return out_mp4, still_paths


def _stamp_16x9(in_mp4: Path, out_mp4: Path, title: str, sub: str):
    ov = TMP / f"ov_{out_mp4.stem}.png"
    code = r'''
import sys
from PIL import Image, ImageDraw, ImageFont
title, sub, outp = sys.argv[1], sys.argv[2], sys.argv[3]
im = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
dr = ImageDraw.Draw(im)
try:
    fb = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 34)
    fs = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 24)
except Exception:
    fb = fs = ImageFont.load_default()
dr.rounded_rectangle([42, 948, 1460, 1046], radius=16, fill=(14, 18, 26, 215), outline=(255, 214, 51, 255), width=3)
dr.text((66, 960), title, fill=(255, 214, 51, 255), font=fb)
dr.text((66, 1004), sub, fill=(236, 240, 245, 255), font=fs)
im.save(outp)
'''
    subprocess.run([PYTHON_PIL, "-c", code, title, sub, str(ov)], check=True)
    subprocess.run([
        "ffmpeg", "-y", "-i", str(in_mp4), "-i", str(ov),
        "-filter_complex", "[0:v][1:v]overlay=0:0:format=auto[v]",
        "-map", "[v]", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-an", str(out_mp4),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    ov.unlink(missing_ok=True)


def run_prueba_k():
    TMP.mkdir(parents=True, exist_ok=True)
    CAT_DIR.mkdir(parents=True, exist_ok=True)
    clips = []
    by_char = {}

    for oid, spec in v4.OUTFITS_24.items():
        mp4, stills = render_outfit_clip(oid, spec)
        clips.append(mp4)
        by_char.setdefault(spec["personaje"], []).append((f"{oid.upper()} — {spec['nombre']}", stills))

    # Generar las 8 hojas de contacto independientes por personaje
    for cid, rows in by_char.items():
        hoja = CAT_DIR / f"hoja_{cid}.png"
        _make_contact_sheet(cid, rows, hoja)
        print(f"OK Hoja de contacto: {hoja}")

    # Concatenar pasarela completa de los 24 outfits
    lst = TMP / "concat_k.txt"
    lst.write_text("\n".join(f"file '{c.as_posix()}'" for c in clips), encoding="utf-8")
    out_final = PROJ / "validacion_K_vestuario_360.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-an", str(out_final),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"OK! PRUEBA K LISTA: {out_final} ({len(clips)} outfits + {len(by_char)} hojas)")


if __name__ == "__main__":
    run_prueba_k()

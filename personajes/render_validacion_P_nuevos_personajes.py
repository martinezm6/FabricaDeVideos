"""
PRUEBA P — PRESENTACION 360° DE LOS 10 NUEVOS PERSONAJES SATIRICOS + COMPARATIVAS (v4.0)
Genera:
  - validacion_P_nuevos_personajes.mp4 (1920x1080 @ 30 fps)
  - comparativa_satiricos_10.png (los 10 nuevos juntos a escala real)
  - comparativa_satiricos_vs_elenco.png (nuevos junto al elenco original para comprobar coherencia)

Por cada uno de los 10 personajes:
  - Entrada caminando
  - Nombre y ocupacion visibles
  - Giro completo 360°
  - Primer plano del rostro
  - Manipulacion de objeto caracteristico + actuacion de su personalidad
  - Interaccion breve con un personaje canonico
"""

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
import build_satiricos_10 as bs10
import props_v4
import rig_vivo
import biblioteca_actuacion as act

TMP = PROJ / "_tmp_val_P"
PYTHON_PIL = r"C:\Users\jaque\.gemini\antigravity\scratch\ComfyUI_windows_portable\python_embeded\python.exe"


def _aim_cam(cam, loc, target, lens=44.0):
    cam.location = loc
    cam.data.lens = lens
    d = mathutils.Vector(target) - mathutils.Vector(loc)
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def _stamp_16x9(in_mp4: Path, out_mp4: Path, title: str, sub: str):
    ov = TMP / f"ov_{out_mp4.stem}.png"
    code = r'''
import sys
from PIL import Image, ImageDraw, ImageFont
title, sub, outp = sys.argv[1], sys.argv[2], sys.argv[3]
im = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
dr = ImageDraw.Draw(im)
try:
    fb = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 36)
    fs = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 26)
except Exception:
    fb = fs = ImageFont.load_default()
dr.rounded_rectangle([42, 944, 1360, 1046], radius=16, fill=(14, 18, 26, 215), outline=(255, 214, 51, 255), width=3)
dr.text((66, 956), title, fill=(255, 214, 51, 255), font=fb)
dr.text((66, 1002), sub, fill=(236, 240, 245, 255), font=fs)
im.save(outp)
'''
    subprocess.run([PYTHON_PIL, "-c", code, title, sub, str(ov)], check=True)
    subprocess.run([
        "ffmpeg", "-y", "-i", str(in_mp4), "-i", str(ov),
        "-filter_complex", "[0:v][1:v]overlay=0:0:format=auto[v]",
        "-map", "[v]", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-an", str(out_mp4),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    ov.unlink(missing_ok=True)


def render_lineups():
    # 1. Comparativa de los 10 nuevos juntos
    p1 = PROJ / "comparativa_satiricos_10.png"
    if not p1.exists():
        scene, _ = est.setup_neutral_studio(rx=2400, ry=1080, samples=20, with_turntable=False, backdrop_scale=2.2)
        ids = [c["id"] for c in bs10.CAST_SATIRICOS_10]
        sp = 1.52
        x0 = -sp * (len(ids) - 1) * 0.5
        for i, cid in enumerate(ids):
            rig = est.build_character(cid, loc=(x0 + i * sp, 0.0, 0.0), do_rig=True)
            act.apply_acting(rig, 1, (x0 + i * sp, 0.0, 0.0), 0.0, emocion="reposo", perfil=cid)
        cam_d = bpy.data.cameras.new("Cam_L10")
        cam = bpy.data.objects.new("Cam_L10", cam_d)
        bpy.context.collection.objects.link(cam)
        scene.camera = cam
        _aim_cam(cam, (0.0, -14.2, 1.85), (0.0, 0.0, 1.45), 34.0)
        scene.frame_set(1)
        scene.render.filepath = str(p1)
        bpy.ops.render.render(write_still=True)
        print(f"OK Lineup 10 satiricos: {p1}")

    # 2. Comparativa nuevos junto al elenco original (coherencia estetica y de escalas)
    p2 = PROJ / "comparativa_satiricos_vs_elenco.png"
    if not p2.exists():
        scene, _ = est.setup_neutral_studio(rx=2400, ry=1080, samples=20, with_turntable=False, backdrop_scale=2.2)
        mix = [
            "ElBrian", "LicTrujillo", "ElKevin", "ElMaster", "DonaLety",
            "DonaConchita", "DonRicardo", "OficialRamirez", "LaValeria",
            "BrandonFitness", "DonaCubetas", "ElNomadaDigital",
        ]
        sp = 1.42
        x0 = -sp * (len(mix) - 1) * 0.5
        for i, cid in enumerate(mix):
            rig = est.build_character(cid, loc=(x0 + i * sp, 0.0, 0.0), do_rig=True)
            act.apply_acting(rig, 1, (x0 + i * sp, 0.0, 0.0), 0.0, emocion="reposo", perfil=cid)
        cam_d = bpy.data.cameras.new("Cam_LMix")
        cam = bpy.data.objects.new("Cam_LMix", cam_d)
        bpy.context.collection.objects.link(cam)
        scene.camera = cam
        _aim_cam(cam, (0.0, -15.8, 1.85), (0.0, 0.0, 1.42), 34.0)
        scene.frame_set(1)
        scene.render.filepath = str(p2)
        bpy.ops.render.render(write_still=True)
        print(f"OK Comparativa elenco mixto: {p2}")


def render_satirico_clip(item: dict):
    cid = item["id"]
    out_mp4 = TMP / f"P_{item['idx']:02d}_{cid}.mp4"
    if out_mp4.exists():
        print(f"  [RESUME] {cid}")
        return out_mp4

    scene, turntable = est.setup_neutral_studio(rx=1920, ry=1080, samples=14, with_turntable=True)
    rig = est.build_character(cid, loc=(0.0, 0.0, 0.0), do_rig=True)
    partner = est.build_character(item["partner"], loc=(1.35, 0.25, 0.0), do_rig=True)
    prop_ob = props_v4.attach_prop_v4(rig, item["prop"], name=f"{cid}_prop")

    h = est.char_height(rig["root"])
    mid_z = h * 0.50
    head_z = h * 0.84
    dist_full = max(4.1, h * 2.35)

    cam_d = bpy.data.cameras.new(f"Cam_{cid}")
    cam = bpy.data.objects.new(f"Cam_{cid}", cam_d)
    bpy.context.collection.objects.link(cam)
    cam_d.clip_start = 0.12
    cam_d.clip_end = 150.0
    scene.camera = cam

    # 210 frames (7.0s @ 30 fps):
    #  1..30  : entrada caminando (partner oculto)
    # 31..100 : giro 360° sobre plataforma
    # 101..130: primer plano rostro
    # 131..165: actuacion caracteristica con prop
    # 166..210: interaccion breve con personaje canonico
    nf = 210
    rig["root"].parent = turntable
    partner_objs = [partner["root"]] + list(partner["root"].children_recursive)

    for f in range(1, nf + 1):
        t = (f - 1) / 30.0
        show_partner = (f >= 166)
        for po in partner_objs:
            po.hide_viewport = not show_partner
            po.hide_render = not show_partner
            po.keyframe_insert("hide_render", frame=f)

        if f <= 30:
            u = (f - 1) / 29.0
            turntable.rotation_euler = (0, 0, 0)
            turntable.keyframe_insert("rotation_euler", frame=f)
            rig_vivo.pose_char(rig, f, (-2.3 * (1.0 - u), 0.0, 0.0), math.pi * 0.5, walk_phase=t * 7.2, walk_amp=1.0, breath_t=t)
            _aim_cam(cam, (0.0, -dist_full, mid_z + 0.05), (0.0, 0.0, mid_z), 46.0)
        elif f <= 100:
            u = (f - 31) / 69.0
            turntable.rotation_euler = (0.0, 0.0, u * 2.0 * math.pi)
            turntable.keyframe_insert("rotation_euler", frame=f)
            act.apply_acting(rig, f, (0, 0, 0), 0.0, emocion="reposo", breath_t=t, perfil=cid, idle_intensity=0.30)
            _aim_cam(cam, (0.0, -dist_full, mid_z + 0.05), (0.0, 0.0, mid_z), 46.0)
        elif f <= 130:
            u = (f - 101) / 29.0
            turntable.rotation_euler = (0.0, 0.0, (u - 0.5) * 0.65)
            turntable.keyframe_insert("rotation_euler", frame=f)
            act.apply_acting(rig, f, (0, 0, 0), 0.0, emocion="reposo", breath_t=t, perfil=cid, idle_intensity=0.25)
            _aim_cam(cam, (0.0, -dist_full * 0.42, head_z + 0.12), (0.0, 0.0, head_z), 56.0)
        elif f <= 165:
            turntable.rotation_euler = (0, 0, 0)
            turntable.keyframe_insert("rotation_euler", frame=f)
            act.apply_acting(rig, f, (0, 0, 0), 0.0, emocion=item["act"], breath_t=t, perfil=cid)
            _aim_cam(cam, (0.0, -dist_full * 0.88, mid_z + 0.12), (0.0, 0.0, mid_z + 0.10), 48.0)
        else:
            turntable.rotation_euler = (0, 0, 0)
            turntable.keyframe_insert("rotation_euler", frame=f)
            act.apply_acting(rig, f, (-0.55, 0.0, 0.0), 0.35, emocion=item["act"], breath_t=t, perfil=cid, look_target=partner["root"])
            act.apply_acting(partner, f, (0.85, 0.10, 0.0), -0.40, emocion="incredulidad", breath_t=t, perfil=item["partner"], look_target=rig["root"])
            _aim_cam(cam, (0.15, -dist_full * 1.08, mid_z + 0.10), (0.15, 0.05, mid_z), 44.0)

        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
        cam.data.keyframe_insert("lens", frame=f)

    fdir = TMP / f"frames_{cid}"
    fdir.mkdir(parents=True, exist_ok=True)
    scene.frame_start = 1
    scene.frame_end = nf
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = str(fdir / "frame_")
    bpy.ops.render.render(animation=True)

    raw = TMP / f"raw_{cid}.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-framerate", "30", "-i", str(fdir / "frame_%04d.png"),
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-an", str(raw),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for png in fdir.glob("*.png"):
        png.unlink(missing_ok=True)
    fdir.rmdir()

    _stamp_16x9(raw, out_mp4, f"{item['idx']:02d}. {item['apodo']} ({cid})", f"Ocupacion: {item['ocupacion']}  |  Prop: {item['prop']}")
    raw.unlink(missing_ok=True)
    print(f"OK Satirico P: {cid}")
    return out_mp4


def run_prueba_p():
    TMP.mkdir(parents=True, exist_ok=True)
    render_lineups()
    clips = [render_satirico_clip(it) for it in bs10.CAST_SATIRICOS_10]
    lst = TMP / "concat_p.txt"
    lst.write_text("\n".join(f"file '{c.as_posix()}'" for c in clips), encoding="utf-8")
    out_final = PROJ / "validacion_P_nuevos_personajes.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-an", str(out_final),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"OK! PRUEBA P LISTA: {out_final}")


if __name__ == "__main__":
    run_prueba_p()

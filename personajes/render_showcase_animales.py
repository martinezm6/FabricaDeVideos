"""
FASE 4 (Secciones 27 y 28): Renderiza `showcase_animales_360.mp4` (1920x1080 @ 30 fps, sin audio).
Presenta individualmente en pasarela 360° a los 6 animales oficiales con sus escalas originales:
  1. El Tyson (Tyson_Pitbull)
  2. La Princesa (Princesa_Chihuahua)
  3. El Micho (ElMicho)
  4. La Manchitas (LaManchitas)
  5. El Solovino (ElSolovino)
  6. El Prieto (ElPrieto)
  + Toma grupal final de los 6 animales juntos.
"""

import math
import shutil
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
import rig_animal
import escena_produccion as esc
import produccion_larga as prodl
import validar_camaras as vcam


def _overlay_label_mp4(in_mp4: Path, out_mp4: Path, title: str, subtitle: str):
    t_esc = title.replace(":", "\\:").replace("'", "")
    s_esc = subtitle.replace(":", "\\:").replace("'", "")
    vf = (
        "drawbox=x=44:y=926:w=780:h=108:color=black@0.68:t=fill,"
        f"drawtext=fontfile='C\\:/Windows/Fonts/arialbd.ttf':text='{t_esc}':x=68:y=942:fontsize=34:fontcolor=#FFD633,"
        f"drawtext=fontfile='C\\:/Windows/Fonts/arial.ttf':text='{s_esc}':x=68:y=986:fontsize=24:fontcolor=white"
    )
    subprocess.run([
        "ffmpeg", "-y", "-i", str(in_mp4),
        "-vf", vf, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", str(out_mp4),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def run_showcase_animales(only_group_splice: bool = False):
    tmp_dir = HERE / "_tmp_show_anim"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    clips = []
    out_final = PROJ / "showcase_animales_360.mp4"

    if only_group_splice and out_final.exists():
        head_mp4 = tmp_dir / "00_six_animals.mp4"
        subprocess.run([
            "ffmpeg", "-y", "-i", str(out_final), "-t", "54.0",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", str(head_mp4),
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        clips.append(head_mp4)
    else:
      for meta in est.ANIMALS_6:
        aid = meta["id"]
        sid = f"{meta['idx']:02d}_{aid}"
        out_mp4 = tmp_dir / f"{sid}.mp4"
        if out_mp4.exists() and out_mp4.stat().st_size > 15000:
            print(f"  [RESUME] {out_mp4.name}")
            clips.append(out_mp4)
            continue

        scene, turntable = est.setup_neutral_studio(rx=1920, ry=1080, samples=12, with_turntable=True)
        rig = est.build_single_animal(aid, loc=(0, 0, 0), do_rig=True)
        esc.auditar_materiales_y_grafitis(scene)
        bpy.context.view_layer.update()

        h = est.char_height(rig["root"])
        mid_z = max(0.28, h * 0.50)
        dist = max(2.2, h * 2.95)
        dist_head = max(1.15, h * 1.45)

        cd = bpy.data.cameras.new("AnimCam")
        cd.lens = 42.0
        cd.clip_start = 0.15
        cam = bpy.data.objects.new("AnimCam", cd)
        bpy.context.collection.objects.link(cam)
        scene.camera = cam

        # 270 frames = 9.0 s por animal:
        #   0..50   (0–1.7s): entrada caminando desde la izquierda (-2.2 -> 0)
        #   51..155 (1.7–5.2s): giro completo 360° en plataforma con movimiento de cola
        #   156..200(5.2–6.7s): primer plano de cabeza (acercamiento suave)
        #   201..240(6.7–8.0s): actuación compatible (sentarse / inclinar cabeza / olfatear / estirarse)
        #   241..270(8.0–9.0s): salida caminando hacia la derecha (0 -> +2.4)
        n_frames = 270
        scene.frame_start = 1
        scene.frame_end = n_frames
        act_name = meta["act"]

        for f in range(1, n_frames + 1):
            t = (f - 1) / 30.0
            # Cámara fija durante cuerpo completo y acercamiento suave en primer plano de cabeza
            if 156 <= f <= 200:
                cam_loc = mathutils.Vector((dist_head * 0.45, -dist_head * 0.90, mid_z + h * 0.35))
                cam_tgt = mathutils.Vector((0.0, -h * 0.25, mid_z + h * 0.15))
            else:
                cam_loc = mathutils.Vector((0.0, -dist, mid_z + h * 0.42))
                cam_tgt = mathutils.Vector((0.0, 0.0, mid_z))
            cam.location = cam_loc
            cam.rotation_euler = (cam_tgt - cam_loc).to_track_quat("-Z", "Y").to_euler()
            cam.keyframe_insert(data_path="location", frame=f)
            cam.keyframe_insert(data_path="rotation_euler", frame=f)

            if f <= 50:
                u = (f - 1) / 49.0
                x = -2.2 * (1.0 - u)
                yaw = math.pi * 0.5 * (1.0 - max(0.0, (u - 0.78) / 0.22))
                turntable.rotation_euler = (0, 0, 0)
                rig_animal.apply_animal_action(rig, f, (x, 0.0, 0.0), yaw=yaw, action="caminar", phase=t * 7.5)
            elif f <= 155:
                u = (f - 51) / 104.0
                turntable.rotation_euler = (0, 0, u * 2.0 * math.pi)
                # El animal gira solidario con la plataforma (cero patinaje!)
                rig_animal.apply_animal_action(rig, f, (0.0, 0.0, 0.0), yaw=u * 2.0 * math.pi, action="mover_cola", phase=t * 2.5)
            elif f <= 200:
                turntable.rotation_euler = (0, 0, 0)
                rig_animal.apply_animal_action(rig, f, (0.0, 0.0, 0.0), yaw=0.0, action="inclinar_cabeza", phase=t * 2.0)
            elif f <= 240:
                turntable.rotation_euler = (0, 0, 0)
                rig_animal.apply_animal_action(rig, f, (0.0, 0.0, 0.0), yaw=0.0, action=act_name, phase=t * 2.4)
            else:
                u = (f - 241) / 29.0
                x = 2.4 * u
                turntable.rotation_euler = (0, 0, 0)
                rig_animal.apply_animal_action(rig, f, (x, 0.0, 0.0), yaw=math.pi * 0.5, action="caminar", phase=t * 7.5)
            turntable.keyframe_insert(data_path="rotation_euler", frame=f)

        vcam.validar_camara_toma(scene, cam, frames=[35, 50, 100, 175, 220], subject_objs=[rig], shot_name=sid, strict=True)

        sdir = tmp_dir / sid
        sdir.mkdir(exist_ok=True)
        scene.render.filepath = str(sdir / "frame_")
        bpy.ops.render.render(animation=True)

        raw_mp4 = tmp_dir / f"{sid}_raw.mp4"
        subprocess.run([
            "ffmpeg", "-y", "-framerate", "30",
            "-i", str(sdir / "frame_%04d.png"),
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", str(raw_mp4),
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        _overlay_label_mp4(raw_mp4, out_mp4, f"{meta['idx']}. {meta['apodo']}  ({aid})", meta["especie"])
        raw_mp4.unlink(missing_ok=True)
        shutil.rmtree(sdir, ignore_errors=True)
        clips.append(out_mp4)

    # Toma grupal final de los 6 animales juntos en escalas reales (3.0 s = 90 frames)
    grp_mp4 = tmp_dir / "99_grupo_animales.mp4"
    if not (grp_mp4.exists() and grp_mp4.stat().st_size > 15000):
        scene, _ = est.setup_neutral_studio(rx=1920, ry=1080, samples=14, with_turntable=False, backdrop_scale=1.6)
        rigs = []
        sp = 1.42
        for i, m in enumerate(est.ANIMALS_6):
            x = (i - 2.5) * sp
            rigs.append((m, est.build_single_animal(m["id"], loc=(x, 0.0, 0.0), do_rig=True), x))
        esc.auditar_materiales_y_grafitis(scene)
        cd = bpy.data.cameras.new("GrpAnimCam")
        cd.lens = 38.0
        cd.clip_start = 0.2
        cam = bpy.data.objects.new("GrpAnimCam", cd)
        bpy.context.collection.objects.link(cam)
        cam.location = (0.0, -10.2, 1.45)
        cam.rotation_euler = (mathutils.Vector((0.0, 0.0, 0.45)) - cam.location).to_track_quat("-Z", "Y").to_euler()
        scene.camera = cam
        scene.frame_start = 1
        scene.frame_end = 90
        for f in range(1, 91):
            t = (f - 1) / 30.0
            for idx, (m, rg, x) in enumerate(rigs):
                a = m["act"] if (idx % 2 == 0 and f > 35) else "mover_cola"
                rig_animal.apply_animal_action(rg, f, (x, 0.0, 0.0), yaw=0.0, action=a, phase=t * 2.2 + idx)
        sdir = tmp_dir / "99_grp"
        sdir.mkdir(exist_ok=True)
        scene.render.filepath = str(sdir / "frame_")
        bpy.ops.render.render(animation=True)
        raw_mp4 = tmp_dir / "99_grp_raw.mp4"
        subprocess.run([
            "ffmpeg", "-y", "-framerate", "30",
            "-i", str(sdir / "frame_%04d.png"),
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", str(raw_mp4),
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        _overlay_label_mp4(raw_mp4, grp_mp4, "Mascotas y Perros Comunitarios (Escalas Originales)", "El Tyson | La Princesa | El Micho | La Manchitas | El Solovino | El Prieto")
        raw_mp4.unlink(missing_ok=True)
        shutil.rmtree(sdir, ignore_errors=True)
    clips.append(grp_mp4)

    out_final = PROJ / "showcase_animales_360.mp4"
    tmp_out = tmp_dir / "showcase_animales_new.mp4"
    prodl.stitch_episode(clips, tmp_out)
    shutil.move(str(tmp_out), str(out_final))
    shutil.rmtree(tmp_dir, ignore_errors=True)
    print(f"OK! Video animales listo: {out_final}")


if __name__ == "__main__":
    run_showcase_animales(only_group_splice="--only-group-splice" in sys.argv)

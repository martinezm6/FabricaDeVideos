"""
FASE 2 y FASE 3 (Secciones 13–26):
Renderiza el video oficial `showcase_personajes_360.mp4` (1920x1080 @ 30 fps, sin audio).
Pipeline 100% REANUDABLE por personaje (`_tmp_show_24/01_ElBrian.mp4` .. `24_ElGuicho.mp4` + `25_grupal_final.mp4`).

Uso:
  blender --background --python render_showcase_personajes_360.py -- --part 1      (personajes 1..6)
  blender --background --python render_showcase_personajes_360.py -- --part 2      (personajes 7..12)
  blender --background --python render_showcase_personajes_360.py -- --part 3      (personajes 13..18)
  blender --background --python render_showcase_personajes_360.py -- --part 4      (personajes 19..24)
  blender --background --python render_showcase_personajes_360.py -- --part final  (presentación grupal 24 + stitch)
  blender --background --python render_showcase_personajes_360.py -- --part all    (todo en una corrida)
"""

import math
import shutil
import subprocess
import sys
from pathlib import Path
import bpy
import bmesh
import mathutils

HERE = Path(__file__).parent
PROJ = HERE.parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import estudio_showcase as est
import biblioteca_actuacion as act
import cabeza_accesorios as cab
import escena_produccion as esc
import rig_vivo
import produccion_larga as prodl
import validar_camaras as vcam

TMP_DIR = HERE / "_tmp_show_24"


def _overlay_id_card(in_mp4: Path, out_mp4: Path, meta: dict):
    """Superpone identificación discreta usando SOLO datos canónicos oficiales de universo_canon.json."""
    line1 = f"{meta['idx']:02d}. {meta['apodo']}"
    if meta.get("completo"):
        line1 += f"  —  {meta['completo']}"
    line2 = f"Edad: {meta['edad']}   |   ID: {meta['id']}   |   {meta['grupo']}"
    l1 = line1.replace(":", "\\:").replace("'", "")
    l2 = line2.replace(":", "\\:").replace("'", "")
    vf = (
        "drawbox=x=40:y=930:w=880:h=106:color=black@0.66:t=fill,"
        f"drawtext=fontfile='C\\:/Windows/Fonts/arialbd.ttf':text='{l1}':x=64:y=944:fontsize=32:fontcolor=#FFD633,"
        f"drawtext=fontfile='C\\:/Windows/Fonts/arial.ttf':text='{l2}':x=64:y=988:fontsize=22:fontcolor=white"
    )
    subprocess.run([
        "ffmpeg", "-y", "-i", str(in_mp4),
        "-vf", vf, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", str(out_mp4),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def _overlay_simple_banner(in_mp4: Path, out_mp4: Path, title: str, sub: str):
    l1 = title.replace(":", "\\:").replace("'", "")
    l2 = sub.replace(":", "\\:").replace("'", "")
    vf = (
        "drawbox=x=40:y=930:w=960:h=106:color=black@0.66:t=fill,"
        f"drawtext=fontfile='C\\:/Windows/Fonts/arialbd.ttf':text='{l1}':x=64:y=944:fontsize=32:fontcolor=#FFD633,"
        f"drawtext=fontfile='C\\:/Windows/Fonts/arial.ttf':text='{l2}':x=64:y=988:fontsize=22:fontcolor=white"
    )
    subprocess.run([
        "ffmpeg", "-y", "-i", str(in_mp4),
        "-vf", vf, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", str(out_mp4),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def render_character_segment(meta: dict) -> Path:
    """
    Renderiza la presentación individual de 16 s (480 frames @ 30 fps) de un personaje:
      0–2 s   (f 1..60)   : Entrada caminando.
      2–3 s   (f 61..90)  : Parada y postura natural.
      3–9 s   (f 91..270) : Giro completo 360° en plataforma giratoria (cero patinaje).
      9–12 s  (f 271..360): Actuación característica (+ prop calibrado si corresponde).
      12–14.5s(f 361..435): Primer plano elevado de cabeza y accesorios (+ sin gorra si lleva gorra + restauración).
      14.5–16s(f 436..480): Salida caminando.
    """
    TMP_DIR.mkdir(parents=True, exist_ok=True)
    cid = meta["id"]
    sid = f"{meta['idx']:02d}_{cid}"
    out_mp4 = TMP_DIR / f"{sid}.mp4"
    if out_mp4.exists() and out_mp4.stat().st_size > 30000:
        print(f"  [RESUME] {out_mp4.name} ya existe -> reutilizando")
        return out_mp4

    scene, turntable = est.setup_neutral_studio(rx=1920, ry=1080, samples=10, with_turntable=True)
    rig = est.build_single_human(cid, loc=(0, 0, 0), do_rig=True)
    esc.auditar_materiales_y_grafitis(scene)
    bpy.context.view_layer.update()

    # Verificar parentesco de cabeza antes de animar
    head_issues = est.verify_head_parenting(rig)
    if head_issues:
        raise RuntimeError(f"Error de parentesco en {cid}: {head_issues}")

    hw = cab.has_headwear(rig["root"])
    h = est.char_height(rig["root"])
    hc = est.head_center_world(rig["root"])
    mid_z = h * 0.50
    d_body = max(3.6, h * 2.15)
    d_head = max(1.85, h * 0.88)
    sc_z = abs(rig["root"].scale.z) or 1.0

    # Prop característico opcional (visible solo durante la actuación f 271..360 si aplica)
    prop_tipo = meta.get("prop")
    prop_obj = None
    grip = {}
    if prop_tipo:
        prop_obj = rig_vivo.make_prop_mano(prop_tipo, f"ShowProp_{cid}")
        rig_vivo.attach_prop(rig, prop_obj, tipo=prop_tipo)
        grip = rig_vivo.get_grip_pose(prop_tipo)

    cd = bpy.data.cameras.new(f"Cam_{cid}")
    cd.lens = 42.0
    cd.clip_start = 0.15
    cd.clip_end = 200.0
    cam = bpy.data.objects.new(f"Cam_{cid}", cd)
    bpy.context.collection.objects.link(cam)
    scene.camera = cam

    n_frames = 480
    scene.frame_start = 1
    scene.frame_end = n_frames
    perfil = meta.get("perfil")
    act_emo = meta.get("act", "orgullo")

    for f in range(1, n_frames + 1):
        t = (f - 1) / 30.0

        # Visibilidad del prop característico (solo en tramo de actuación 271..360)
        if prop_obj is not None:
            show_p = (271 <= f <= 360)
            for po in [prop_obj] + list(prop_obj.children_recursive):
                po.hide_viewport = not show_p
                po.hide_render = not show_p
                po.keyframe_insert(data_path="hide_viewport", frame=f)
                po.keyframe_insert(data_path="hide_render", frame=f)

        # Control de gorra/sombrero/gorro durante primer plano de cabeza (mostrar peinado completo debajo y restaurar!)
        if hw:
            show_hw = not (392 <= f <= 422)
            cab.set_headwear_visible(rig["root"], visible=show_hw, frame=f)

        # Cámara: cuerpo completo estable vs primer plano elevado de cabeza (361..435)
        if 361 <= f <= 435:
            u_c = (f - 361) / 74.0
            # Suave órbita de -32° a +36° mostrando frente, sienes, coronilla y lateral
            ang = math.radians(-32.0 + 68.0 * act.smoothstep(u_c))
            cam_loc = mathutils.Vector((
                math.sin(ang) * d_head,
                -math.cos(ang) * d_head,
                hc.z + 0.42 * sc_z,
            ))
            cam_tgt = mathutils.Vector((0.0, 0.0, hc.z + 0.09 * sc_z))
            cd.lens = 50.0
        else:
            cam_loc = mathutils.Vector((0.0, -d_body, mid_z + 0.14))
            cam_tgt = mathutils.Vector((0.0, 0.0, mid_z))
            cd.lens = 42.0
        cam.location = cam_loc
        cam.rotation_euler = (cam_tgt - cam_loc).to_track_quat("-Z", "Y").to_euler()
        cam.keyframe_insert(data_path="location", frame=f)
        cam.keyframe_insert(data_path="rotation_euler", frame=f)
        cd.keyframe_insert(data_path="lens", frame=f)

        # Animación corporal de los 6 bloques
        if f <= 60:
            # 0–2 s: Entrada caminando desde izquierda (-3.1 -> 0.0)
            u = act.smoothstep((f - 1) / 59.0)
            x = -3.1 * (1.0 - u)
            dist_w = 3.1 * u
            yaw = (math.pi * 0.5) * (1.0 - act.smoothstep(max(0.0, (u - 0.72) / 0.28)))
            wamp = 0.42 * (1.0 - max(0.0, (u - 0.80) / 0.20))
            turntable.rotation_euler = (0, 0, 0)
            rig_vivo.apply_living_frame(
                rig, f, (x, 0.0, 0.0), yaw,
                breath_t=t, walk_phase=rig_vivo.walk_phase_for_distance(dist_w, sc_z, 0.42), walk_amp=wamp,
                auto_blink=True, mouth_shape="X",
            )
        elif f <= 90:
            # 2–3 s: Se detiene y adopta postura natural con reposo discreto
            u = (f - 61) / 29.0
            turntable.rotation_euler = (0, 0, 0)
            act.apply_acting_transition(
                rig, f, (0.0, 0.0, 0.0), 0.0,
                emocion_from="reposo", emocion_to="escuchar_atento", u=u * 0.35,
                breath_t=t, perfil=perfil, idle_intensity=0.55, auto_blink=True, mouth_override="X",
            )
        elif f <= 270:
            # 3–9 s: Giro uniforme 360° solidario a la plataforma (cero patinaje de pies!)
            u = (f - 91) / 179.0
            rot_z = u * 2.0 * math.pi
            turntable.rotation_euler = (0, 0, rot_z)
            act.apply_acting(
                rig, f, (0.0, 0.0, 0.0), rot_z,
                emocion="reposo", breath_t=t, perfil=perfil,
                idle_intensity=0.35, auto_blink=True, mouth_override="X",
            )
        elif f <= 360:
            # 9–12 s: Actuación característica (transición entrada -> hold -> recuperación)
            turntable.rotation_euler = (0, 0, 0)
            u_a = (f - 271) / 89.0
            env = max(0.0, min(1.0, act.gesture_envelope(u_a, anticipation=0.12, hold_end=0.82)))
            look_t = cam if cid == "ElBrian" else None
            act.apply_acting_transition(
                rig, f, (0.0, 0.0, 0.0), 0.0,
                emocion_from="reposo", emocion_to=act_emo, u=env,
                breath_t=t, style="smooth", perfil=perfil,
                look_target=look_t, head_follow=0.15 if look_t else 0.0,
                idle_intensity=0.55, auto_blink=True, mouth_override="X",
                arm_l_override=grip.get("arm_l"), elbow_l_override=grip.get("elbow_l"),
                arm_r_override=grip.get("arm_r"), elbow_r_override=grip.get("elbow_r"),
            )
        elif f <= 435:
            # 12–14.5 s: Primer plano de cabeza (reposo sereno + parpadeo natural + mirada a cámara)
            turntable.rotation_euler = (0, 0, 0)
            slow_blk = (380 <= f <= 385)
            act.apply_acting(
                rig, f, (0.0, 0.0, 0.0), 0.0,
                emocion="reposo", breath_t=t, perfil=perfil,
                look_target=cam, head_follow=0.12,
                blink_override=slow_blk, idle_intensity=0.25, mouth_override="X",
            )
        else:
            # 14.5–16 s: Salida caminando hacia derecha (0.0 -> +3.3)
            u = act.smoothstep((f - 436) / 44.0)
            x = 3.3 * u
            yaw = (math.pi * 0.5) * act.smoothstep(min(1.0, u / 0.25))
            turntable.rotation_euler = (0, 0, 0)
            rig_vivo.apply_living_frame(
                rig, f, (x, 0.0, 0.0), yaw,
                breath_t=t, walk_phase=rig_vivo.walk_phase_for_distance(x, sc_z, 0.42), walk_amp=0.42,
                auto_blink=True, mouth_shape="X",
            )
        turntable.keyframe_insert(data_path="rotation_euler", frame=f)

    # Validación preventiva de cámara en momentos clave (parada, giro 90/180/270°, actuación, primer plano)
    vcam.validar_camara_toma(
        scene, cam,
        frames=[75, 135, 180, 225, 315, 395, 428],
        subject_objs=[rig],
        shot_name=sid,
        strict=True,
    )

    sdir = TMP_DIR / sid
    sdir.mkdir(exist_ok=True)
    scene.render.filepath = str(sdir / "frame_")
    bpy.ops.render.render(animation=True)

    raw_mp4 = TMP_DIR / f"{sid}_raw.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-framerate", "30",
        "-i", str(sdir / "frame_%04d.png"),
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", str(raw_mp4),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    _overlay_id_card(raw_mp4, out_mp4, meta)
    raw_mp4.unlink(missing_ok=True)
    shutil.rmtree(sdir, ignore_errors=True)
    print(f"OK Personaje 360°: {out_mp4.name}")
    return out_mp4


def render_final_group_sequence() -> Path:
    """Sección 26: Presentación grupal animada progresiva de los 4 grupos (24 personajes juntos con reposo discreto)."""
    TMP_DIR.mkdir(parents=True, exist_ok=True)
    out_mp4 = TMP_DIR / "25_grupal_final.mp4"
    if out_mp4.exists() and out_mp4.stat().st_size > 30000:
        print(f"  [RESUME] {out_mp4.name} ya existe -> reutilizando")
        return out_mp4

    scene, _ = est.setup_neutral_studio(rx=1920, ry=1080, samples=14, with_turntable=False, backdrop_scale=2.4)
    sp = 1.55
    # Tarima discreta para la fila trasera (z=0.85)
    m_step = est._mat("ST_RiserG", (0.60, 0.58, 0.54, 1.0), 0.88)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(12 * sp + 1.8, 1.6, 0.85), verts=bm.verts)
    me = bpy.data.meshes.new("GroupRiser")
    bm.to_mesh(me); bm.free()
    ob_r = bpy.data.objects.new("GroupRiser", me)
    bpy.context.collection.objects.link(ob_r)
    ob_r.location = (0.0, 2.3, 0.425)
    ob_r.data.materials.append(m_step)

    rigs = []
    # Posturas variadas (evitar poses idénticas en todo el elenco!)
    group_emos = ["orgullo", "escuchar_atento", "saludar_vecino", "brazos_cruzados", "reposo", "curiosidad"]
    for i, meta in enumerate(est.CAST_24):
        row = 0 if i < 12 else 1
        col = i if i < 12 else (i - 12)
        x = (col - 5.5) * sp
        y = -0.3 if row == 0 else 2.3
        z = 0.0 if row == 0 else 0.85
        rg = est.build_single_human(meta["id"], loc=(x, y, z), do_rig=True)
        # Asignar grupo de entrada (1..4) para aparición progresiva
        grp_idx = 0 if i < 7 else (1 if i < 14 else (2 if i < 20 else 3))
        rigs.append({"meta": meta, "rig": rg, "base_loc": (x, y, z), "grp": grp_idx, "emo": group_emos[i % len(group_emos)]})

    esc.auditar_materiales_y_grafitis(scene)
    bpy.context.view_layer.update()

    cd = bpy.data.cameras.new("GroupCam")
    cd.lens = 36.0
    cd.clip_start = 0.2
    cd.clip_end = 300.0
    cam = bpy.data.objects.new("GroupCam", cd)
    bpy.context.collection.objects.link(cam)
    scene.camera = cam

    n_frames = 180  # 6.0 s: entrada progresiva de los 4 grupos (0–3.2 s) + toma abierta final (3.2–6.0 s)
    scene.frame_start = 1
    scene.frame_end = n_frames

    for f in range(1, n_frames + 1):
        t = (f - 1) / 30.0
        # Ligero pull-back cinematográfico hasta toma abierta de los 24 juntos
        u_cam = act.smoothstep(min(1.0, t / 4.2))
        dist = 19.0 + 5.0 * u_cam
        cam.location = (0.0, -dist, 3.05 + 0.35 * u_cam)
        cam.rotation_euler = (mathutils.Vector((0.0, 0.9, 1.75)) - cam.location).to_track_quat("-Z", "Y").to_euler()
        cam.keyframe_insert(data_path="location", frame=f)
        cam.keyframe_insert(data_path="rotation_euler", frame=f)

        for idx, it in enumerate(rigs):
            rg = it["rig"]
            bx, by, bz = it["base_loc"]
            t_start = it["grp"] * 0.65
            # Aparición progresiva caminando 1.4 m desde atrás/lado hacia su marca
            if t < t_start:
                for o in [rg["root"]] + list(rg["root"].children_recursive):
                    o.hide_render = True
                    o.hide_viewport = True
                    o.keyframe_insert(data_path="hide_render", frame=f)
                    o.keyframe_insert(data_path="hide_viewport", frame=f)
                continue
            for o in [rg["root"]] + list(rg["root"].children_recursive):
                # Respetar hair_top oculto en personajes con gorra!
                if o.name == f"{rg['root'].name}_hair_top" and cab.has_headwear(rg["root"]):
                    o.hide_render = True
                    o.hide_viewport = True
                else:
                    o.hide_render = False
                    o.hide_viewport = False
                o.keyframe_insert(data_path="hide_render", frame=f)
                o.keyframe_insert(data_path="hide_viewport", frame=f)

            dt = t - t_start
            if dt < 0.75:
                u = act.smoothstep(dt / 0.75)
                y_cur = by + 1.15 * (1.0 - u)
                rig_vivo.apply_living_frame(
                    rg, f, (bx, y_cur, bz), 0.0,
                    breath_t=t, walk_phase=dt * 7.5, walk_amp=0.35 * (1.0 - u),
                    auto_blink=True, mouth_shape="X",
                )
            else:
                act.apply_acting(
                    rg, f, (bx, by, bz), (0.06 if idx % 2 == 0 else -0.06),
                    emocion=it["emo"], breath_t=t, perfil=it["meta"].get("perfil"),
                    idle_intensity=0.52, auto_blink=True, mouth_override="X",
                )

    sdir = TMP_DIR / "25_grupal"
    sdir.mkdir(exist_ok=True)
    scene.render.filepath = str(sdir / "frame_")
    bpy.ops.render.render(animation=True)

    raw_mp4 = TMP_DIR / "25_grupal_raw.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-framerate", "30",
        "-i", str(sdir / "frame_%04d.png"),
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", str(raw_mp4),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    _overlay_simple_banner(raw_mp4, out_mp4, "Elenco Completo — Colonia San Judas del Sur (24 Personajes)", "Escalas canónicas oficiales | Rigs v2.1 verificados 360°")
    raw_mp4.unlink(missing_ok=True)
    shutil.rmtree(sdir, ignore_errors=True)
    print(f"OK Grupal final: {out_mp4.name}")
    return out_mp4


def stitch_all():
    clips = [TMP_DIR / f"{m['idx']:02d}_{m['id']}.mp4" for m in est.CAST_24]
    clips.append(TMP_DIR / "25_grupal_final.mp4")
    missing = [c.name for c in clips if not c.exists()]
    if missing:
        raise FileNotFoundError(f"Faltan clips para ensamblar showcase_personajes_360.mp4: {missing}")
    out_final = PROJ / "showcase_personajes_360.mp4"
    prodl.stitch_episode(clips, out_final)
    print(f"OK! Showcase oficial 360° ensamblado: {out_final}")


if __name__ == "__main__":
    part = "all"
    if "--part" in sys.argv:
        part = sys.argv[sys.argv.index("--part") + 1]

    ranges = {
        "1": est.CAST_24[0:6],
        "2": est.CAST_24[6:12],
        "3": est.CAST_24[12:18],
        "4": est.CAST_24[18:24],
    }
    if part in ranges:
        for m in ranges[part]:
            render_character_segment(m)
    elif part == "final":
        render_final_group_sequence()
        stitch_all()
    elif part == "stitch":
        stitch_all()
    else:
        for m in est.CAST_24:
            render_character_segment(m)
        render_final_group_sequence()
        stitch_all()

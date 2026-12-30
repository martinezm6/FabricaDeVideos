"""
Prueba v2 de estilo en movimiento (6.0 s | 180 frames | 1080x1920 @ 30 fps) en Colonia San Judas del Sur.
Mejoras v2:
  - Valeria camina DE FRENTE (+X con yaw=+pi/2)
  - Encuadres mas abiertos (21mm / 32mm / 34->42mm) para lucir mucho mas la colonia detras
  - 3 camaras separadas con Timeline Markers + Motion Blur cinematografico real (cero artefactos en cortes)
  - Anti-flickering EEVEE Next (32 samples, filter_size 1.8, overscan 6%, sombras estables sin shimmer)
"""

import math
import sys
from pathlib import Path
import bpy
import mathutils

HERE = Path(__file__).parent
TMP_DIR = HERE / "_tmp_prueba_colonia"
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import build_lineup
import colonia_cdmx
import rig_vivo


def smoothstep(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def make_cam(name):
    cdata = bpy.data.cameras.new(name)
    cdata.clip_start = 0.25
    cdata.clip_end = 400.0
    cdata.dof.use_dof = True
    cobj = bpy.data.objects.new(name, cdata)
    bpy.context.collection.objects.link(cobj)
    return cobj


def key_cam(cam, f, loc, tgt, lens, fstop):
    cam.location = mathutils.Vector(loc)
    cam.rotation_euler = (mathutils.Vector(tgt) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    cam.data.dof.focus_distance = (mathutils.Vector(tgt) - cam.location).length
    cam.data.dof.aperture_fstop = fstop
    cam.keyframe_insert(data_path="location", frame=f)
    cam.keyframe_insert(data_path="rotation_euler", frame=f)
    cam.data.keyframe_insert(data_path="lens", frame=f)
    cam.data.dof.keyframe_insert(data_path="focus_distance", frame=f)
    cam.data.dof.keyframe_insert(data_path="aperture_fstop", frame=f)


def main():
    TMP_DIR.mkdir(exist_ok=True)
    for old in TMP_DIR.glob("*.png"):
        old.unlink()

    # 1. Cargar modelos aprobados sin renderizar lineup
    orig_render = bpy.ops.render.render
    bpy.ops.render.render = lambda *a, **kw: None
    try:
        build_lineup.main()
    finally:
        bpy.ops.render.render = orig_render

    keep = {"ElBrian", "ElMike", "LaValeria", "ElKevin"}
    for o in list(bpy.data.objects):
        if o.type == "EMPTY" and o.parent is None and o.name not in keep:
            colonia_cdmx.hide_recursive(o)

    brian = rig_vivo.rig_vivo(bpy.data.objects["ElBrian"])
    mike = rig_vivo.rig_vivo(bpy.data.objects["ElMike"])
    valeria = rig_vivo.rig_vivo(bpy.data.objects["LaValeria"])
    kevin = rig_vivo.rig_vivo(bpy.data.objects["ElKevin"])

    # 2. Construir Colonia San Judas del Sur + LookDev PBR vivo
    colonia_cdmx.build_colonia_cdmx()
    scene = bpy.context.scene
    colonia_cdmx.setup_colonia_lookdev(scene)

    pesero = bpy.data.objects.get("PeseroCDMX")
    taxi = bpy.data.objects.get("TaxiCDMX")
    paloma = bpy.data.objects.get("Paloma")

    # 3. 3 Camaras separadas vinculadas a Timeline Markers (cero motion-blur fantasma en los cortes!)
    cam1 = make_cam("Cam_T1")
    cam2 = make_cam("Cam_T2")
    cam3 = make_cam("Cam_T3")
    scene.camera = cam1
    scene.timeline_markers.clear()
    for m_name, m_frame, m_cam in (("T1", 1, cam1), ("T2", 66, cam2), ("T3", 126, cam3)):
        mk = scene.timeline_markers.new(m_name, frame=m_frame)
        mk.camera = m_cam

    FPS = 30.0
    TOTAL = 180
    scene.frame_start = 1
    scene.frame_end = TOTAL
    scene.render.fps = int(FPS)

    # 4. Animar frame por frame
    for f in range(1, TOTAL + 1):
        t = (f - 1) / FPS

        # --- FONDO VIVO ---
        if pesero:
            pesero.location = (8.5 - t * 2.8, 10.1, -0.14)
            pesero.keyframe_insert(data_path="location", frame=f)
        if taxi:
            taxi.location = (-10.0 + t * 3.2, 4.5, -0.12)
            taxi.keyframe_insert(data_path="location", frame=f)
        if paloma:
            peck = max(0.0, math.sin(t * 7.0)) ** 4
            paloma.location = (-2.65 + math.sin(t * 0.8) * 0.12, 1.45, peck * 0.04)
            paloma.rotation_euler = (peck * 0.35, 0.0, 0.4)
            paloma.keyframe_insert(data_path="location", frame=f)
            paloma.keyframe_insert(data_path="rotation_euler", frame=f)

        # Valeria caminando DE FRENTE hacia +X (yaw = +pi/2 gira -Y hacia +X!)
        rig_vivo.apply_living_frame(
            valeria, f, (-11.0 + t * 1.45, 14.3, 0.0), math.pi * 0.5,
            breath_t=t, walk_phase=t * 7.2, walk_amp=0.38,
            head_rot=(0.02, 0.0, math.sin(t * 2.0) * 0.08),
            blink=(f in (40, 41, 115, 116))
        )
        # Kevin en su casa al fondo mirando curioso
        rig_vivo.apply_living_frame(
            kevin, f, (-9.4, -2.5, 0.0), math.pi + 0.3,
            breath_t=t + 0.6, head_rot=(0.0, 0.0, -0.25 + math.sin(t * 1.5) * 0.12),
            blink=(f in (50, 51, 130, 131))
        )

        # --- ACTING DE BRIAN Y MIKE + CAMARAS ABIERTAS ---
        if f <= 65:
            u = (f - 1) / 64.0
            g1 = smoothstep((f - 8) / 14.0)
            g2 = smoothstep((f - 36) / 12.0)
            b_arm_l = (-0.25 - g1 * 1.05 + g2 * 0.35, -0.18 * g1, 0.0)
            b_arm_r = (-0.20 - g1 * 0.70 - g2 * 0.45, 0.15 * g1, 0.0)
            b_talk = max(0.0, math.sin(t * 16.0) * 0.5 + 0.5) if (6 <= f <= 56) else 0.0
            b_lean = (0.04 - g1 * 0.08, math.sin(t * 3.5) * 0.05, 0.0)
            b_head = (0.06 + math.sin(t * 5.0) * 0.06, 0.05, -0.45 + g2 * 0.12)

            rig_vivo.apply_living_frame(
                brian, f, (-3.65, 0.25, 0.0), -0.45,
                breath_t=t, torso_lean=b_lean, head_rot=b_head,
                arm_l=b_arm_l, arm_r=b_arm_r,
                blink=(f in (28, 29, 30)),
                brow_lift=0.035 * g1,
                talk_open=b_talk * 0.85,
            )

            shake = math.sin((f - 32) * 0.38) * 0.22 if 32 <= f <= 60 else 0.0
            rig_vivo.apply_living_frame(
                mike, f, (-4.90, 0.30, 0.0), 0.52,
                breath_t=t + 0.8,
                torso_lean=(0.03, -0.04, 0.0),
                head_rot=(-0.03, 0.06, 0.25 + shake),
                arm_l=(-0.55, 0.18, 0.0), arm_r=(-0.45, -0.15, 0.0),
                blink=(f in (18, 19, 55, 56)),
                brow_lift=-0.015 if f > 30 else 0.01,
                talk_open=0.0,
            )

            # Camara T1 mas abierta (21mm, mas aire para lucir toda la avenida, tiendas y trafico)
            key_cam(
                cam1, f,
                (-4.28 + math.sin(t * 1.4) * 0.04, -3.92 + u * 0.16, 1.68 + math.cos(t * 1.1) * 0.02),
                (-4.28, 0.35, 1.62),
                lens=21.0, fstop=6.5,
            )

        elif f <= 125:
            u = (f - 66) / 59.0
            point = smoothstep((f - 70) / 10.0) - 0.3 * smoothstep((f - 108) / 12.0)
            laugh = math.sin((f - 82) * 0.75) * 0.08 if 82 <= f <= 116 else 0.0
            m_talk = (0.45 + 0.55 * abs(math.sin(t * 14.0))) if (72 <= f <= 114) else 0.15

            rig_vivo.apply_living_frame(
                mike, f, (-4.90, 0.30, 0.0), 0.65,
                breath_t=t + 0.8,
                torso_lean=(-0.08 * point + laugh, 0.05, 0.0),
                head_rot=(0.05 - laugh * 1.4, -0.05, 0.20),
                arm_l=(-0.35 - 1.05 * point, 0.22 * point, 0.0),
                arm_r=(-0.30 - 0.25 * point, -0.10, 0.0),
                blink=(f in (97, 98, 99)),
                brow_lift=0.04 * point,
                talk_open=m_talk,
            )

            offend = smoothstep((f - 78) / 14.0)
            rig_vivo.apply_living_frame(
                brian, f, (-3.65, 0.25, 0.0), -0.45,
                breath_t=t,
                torso_lean=(0.02 + 0.04 * offend, 0.0, 0.0),
                head_rot=(-0.05 * offend, 0.0, -0.35),
                arm_l=(-0.20, 0.05, 0.0), arm_r=(-0.20, -0.05, 0.0),
                blink=(f in (88, 89)),
                brow_lift=-0.02 * offend,
                talk_open=0.0,
            )

            # Camara T2 mas abierta (32mm): se ve Mike entero de cintura arriba + Brian + fondo del barrio
            key_cam(
                cam2, f,
                (-2.25 + u * 0.14, -2.55, 1.72 + math.sin(t * 1.6) * 0.015),
                (-4.90, 0.30, 1.68),
                lens=32.0, fstop=5.6,
            )

        else:
            u = (f - 126) / 54.0
            turn = smoothstep((f - 128) / 12.0)
            shrug = smoothstep((f - 140) / 10.0)
            smirk = smoothstep((f - 160) / 12.0)

            b_yaw = lerp(-0.45, -0.06, turn)
            b_head_z = lerp(-0.35, 0.04, turn)
            slow_blink = (152 <= f <= 157)
            b_talk = (0.35 + 0.45 * abs(math.sin(t * 13.0))) if (162 <= f <= 176) else 0.0

            rig_vivo.apply_living_frame(
                brian, f, (-3.65, 0.25, 0.0), b_yaw,
                breath_t=t,
                torso_lean=(0.03 * shrug, 0.02, 0.0),
                head_rot=(-0.06 * turn + 0.06 * smirk, 0.05 * shrug, b_head_z),
                arm_l=(-0.25 - 0.45 * shrug, -0.28 * shrug, 0.0),
                arm_r=(-0.25 - 0.45 * shrug, 0.28 * shrug, 0.0),
                blink=slow_blink,
                brow_lift=-0.025 * turn + 0.045 * smirk,
                talk_open=b_talk,
            )

            rig_vivo.apply_living_frame(
                mike, f, (-4.90, 0.30, 0.0), 0.52,
                breath_t=t + 0.8, head_rot=(0.04, 0.0, 0.25),
                arm_l=(-0.35, 0.08, 0.0), arm_r=(-0.25, -0.08, 0.0),
                blink=(f in (165, 166)), talk_open=0.1,
            )

            # Camara T3 mas abierta (34 -> 42mm): plano medio-cerrado expresivo con mucha colonia atras
            key_cam(
                cam3, f,
                (-3.55, -2.95 + u * 0.22, 1.78),
                (-3.65, 0.25, 1.76),
                lens=lerp(34.0, 42.0, smoothstep(u)),
                fstop=5.0,
            )

    # 5. MOTION BLUR CINEMATOGRAFICO + ANTI-FLICKERING EEVEE NEXT
    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920
    scene.render.use_motion_blur = True
    scene.render.motion_blur_shutter = 0.45
    scene.render.filter_size = 1.85  # suaviza lineas finas y elimina shimmer/flickering de fondo

    ee = scene.eevee
    ee.taa_render_samples = 32
    if hasattr(ee, "use_overscan"):
        ee.use_overscan = True
        ee.overscan_size = 6.0
    if hasattr(ee, "use_raytracing"):
        ee.use_raytracing = False  # elimina ruido/flickering de screen-space raytracing en el fondo
    if hasattr(ee, "motion_blur_steps"):
        ee.motion_blur_steps = 4
    if hasattr(ee, "motion_blur_max"):
        ee.motion_blur_max = 24
    if hasattr(ee, "use_shadows"):
        ee.use_shadows = True

    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = str(TMP_DIR / "frame_")
    bpy.ops.render.render(animation=True)
    print(f"OK! 180 frames v2 (motion blur + anti-flicker) renderizados en {TMP_DIR}")


if __name__ == "__main__":
    main()

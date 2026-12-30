"""
Ejecuta TODAS las 5 pruebas de validación obligatorias (Sección 25 del spec):
  - Prueba A : validacion_A_personajes.png (Brian, Kevin, Don Ricardo y Ximena juntos)
               + validacion_A2_7_nuevos.png (los 7 personajes nuevos juntos con rig_vivo)
  - Prueba B : validacion_B_escenario.png (calle de Colonia v3 con horario atardecer)
  - Prueba C : validacion_C_interaccion_tortilleria.png (Brian sosteniendo bolsa de tortillas
               en interior Tortillería La Espiga conversando con Don Toño y mirando a cámara)
  - Prueba D : validacion_D_continuidad_espacial.png (Brian en #205 + Kevin desde #201 hacia La Guadalupana #204)
  - Prueba E : validacion_E_produccion_larga.mp4 (secuencia multi-escena de 3 tomas / 2 escenarios
               ensamblada con produccion_larga.stitch_episode)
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

import build_lineup
import build_nuevos_7_canon as bn7
import colonia_cdmx_v3
import interiores_modulares as intmod
import ambiente_modular as ambmod
import camaras_preset as campre
import biblioteca_actuacion as act
import compositor_mx
import fx_comedia
import rig_vivo
import produccion_larga as prodl
import validar_camaras as vcam


def _setup_look(scene, rx=1080, ry=1920, samples=20):
    eng = bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items
    scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in eng else "BLENDER_EEVEE"
    scene.render.resolution_x = rx
    scene.render.resolution_y = ry
    scene.render.fps = 30
    scene.eevee.taa_render_samples = samples
    try:
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - Punchy"
    except Exception:
        pass
    compositor_mx.setup_compositor_mx(scene, mood="atardecer_cdmx", bloom_strength=0.22, vignette=0.14)


def run_prueba_A():
    """Prueba A: Brian, Kevin, Don Ricardo y Ximena juntos + los 7 personajes nuevos."""
    orig = bpy.ops.render.render
    bpy.ops.render.render = lambda *a, **kw: None
    try:
        build_lineup.main()
    finally:
        bpy.ops.render.render = orig

    # Conservar solo ElBrian y ElKevin para la comparativa directa
    for o in list(bpy.data.objects):
        keep = o.name.startswith(("ElBrian", "ElKevin")) or o.type in ("LIGHT", "CAMERA") or o.name == "Plane"
        if not keep and o.parent is None:
            bpy.data.objects.remove(o, do_unlink=True)

    # Crear los 7 nuevos en la misma escena y riggear TODOS con rig_vivo v2!
    rigs = {
        "ElBrian": rig_vivo.rig_vivo(bpy.data.objects["ElBrian"]),
        "ElKevin": rig_vivo.rig_vivo(bpy.data.objects["ElKevin"]),
    }
    for nm, fn in bn7.BUILDERS_7.items():
        rigs[nm] = rig_vivo.rig_vivo(fn((0, 0, 0)))

    # Guardar temp blend de Brian, Kevin y DonTono ya riggeados para Pruebas C, D y E!
    tmp_blend = HERE / "_tmp_val_cast.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(tmp_blend))

    scene = bpy.context.scene
    _setup_look(scene, 1920, 1080, samples=24)

    # 1. Prueba A: Brian, Kevin, Don Ricardo y Ximena juntos (escala y estilo 100% congruentes)
    for nm, rg in rigs.items():
        rg["root"].location = (80.0, 25.0, 0.0)  # apartar resto completamente fuera de cuadro
    act.apply_acting(rigs["DonRicardo"], 1, (-2.1, 0.0, 0.0), 0.12, emocion="orgullo")
    act.apply_acting(rigs["ElBrian"],    1, (-0.7, 0.0, 0.0), 0.0,  emocion="mirada_camara")
    act.apply_acting(rigs["Ximena"],     1, ( 0.6, 0.0, 0.0), -0.10,emocion="alegria")
    act.apply_acting(rigs["ElKevin"],    1, ( 1.9, 0.0, 0.0), -0.15,emocion="preocupacion")

    cam = campre.make_preset_camera("Cam_A", "plano_abierto", (0.0, 0.0, 1.35), 0.0, lens_override=34.0)
    scene.camera = cam
    out_a = HERE / "validacion_A_personajes.png"
    scene.render.filepath = str(out_a)
    bpy.ops.render.render(write_still=True)
    print(f"OK Prueba A: {out_a}")

    # 2. Prueba A2: Los 7 personajes nuevos juntos mostrando diversidad, accesorios y poses
    rigs["ElBrian"]["root"].location = (80.0, 25.0, 0.0)
    rigs["ElKevin"]["root"].location = (80.0, 25.0, 0.0)
    rigs["ElBrian"]["root"].keyframe_insert(data_path="location", frame=1)
    rigs["ElKevin"]["root"].keyframe_insert(data_path="location", frame=1)
    order7 = [
        ("DonRicardo", "orgullo"), ("Ximena", "alegria"), ("DonTono", "curiosidad"),
        ("DonaMeche", "incredulidad"), ("MaestraVero", "mirada_camara"),
        ("TioRafa", "confianza" if False else "orgullo"), ("SenoraPatricia", "sospecha"),
    ]
    # Anclar props característicos a manos (sin dedos!)
    rig_vivo.attach_prop(rigs["DonaMeche"], rig_vivo.make_prop_mano("bolsa_mandado"), "hand_R")
    rig_vivo.attach_prop(rigs["MaestraVero"], rig_vivo.make_prop_mano("carpeta"), "hand_L")
    rig_vivo.attach_prop(rigs["SenoraPatricia"], rig_vivo.make_prop_mano("cuaderno"), "hand_R")
    for idx, (nm, emo) in enumerate(order7):
        x = (idx - 3.0) * 1.45
        act.apply_acting(rigs[nm], 1, (x, 0.0, 0.0), 0.0, emocion=emo)
    cam2 = campre.make_preset_camera("Cam_A2", "plano_abierto", (0.0, 0.0, 1.35), 0.0, lens_override=26.0)
    cam2.location.y = -9.6
    scene.camera = cam2
    out_a2 = HERE / "validacion_A2_7_nuevos.png"
    scene.render.filepath = str(out_a2)
    bpy.ops.render.render(write_still=True)
    print(f"OK Prueba A2: {out_a2}")
    return tmp_blend


def _rebind_rig(nm):
    root = bpy.data.objects[nm]
    pupils = [bpy.data.objects[f"{nm}_{k}"] for k in ("ePL", "ePR", "epL", "epR") if f"{nm}_{k}" in bpy.data.objects]
    brows = [bpy.data.objects[f"{nm}_{k}"] for k in ("brL", "brR") if f"{nm}_{k}" in bpy.data.objects]
    eyes = [bpy.data.objects[f"{nm}_{k}"] for k in ("eWL", "ePL", "eWR", "ePR", "ewL", "epL", "ewR", "epR") if f"{nm}_{k}" in bpy.data.objects]
    return {
        "root": root,
        "torso": bpy.data.objects[f"{nm}_pTorso"],
        "head": bpy.data.objects[f"{nm}_pHead"],
        "ll": bpy.data.objects[f"{nm}_pLL"], "lr": bpy.data.objects[f"{nm}_pLR"],
        "kl": bpy.data.objects[f"{nm}_pKL"], "kr": bpy.data.objects[f"{nm}_pKR"],
        "al": bpy.data.objects[f"{nm}_pAL"], "ar": bpy.data.objects[f"{nm}_pAR"],
        "el": bpy.data.objects[f"{nm}_pEL"], "er": bpy.data.objects[f"{nm}_pER"],
        "anchors": {
            "hand_L": bpy.data.objects.get(f"{nm}_anchor_hand_L"),
            "hand_R": bpy.data.objects.get(f"{nm}_anchor_hand_R"),
            "back": bpy.data.objects.get(f"{nm}_anchor_back"),
        },
        "eyes": eyes,
        "pupils": pupils,
        "pupil_base": [p.location.copy() for p in pupils],
        "brows": brows,
        "brow_base_z": [b.location.z for b in brows],
        "mouth": bpy.data.objects.get(f"{nm}_m"),
    }


def run_pruebas_B_C_D_E(tmp_blend: Path, only_e: bool = False):
    """Pruebas B (escenario), C (interacción tortillería), D (continuidad espacial) y E (multi-escena)."""
    scene = colonia_cdmx_v3.build_colonia_v3()
    _setup_look(scene, 1080, 1920, samples=20)
    ambmod.aplicar_horario(scene, "atardecer")

    # Anexar ElBrian, ElKevin, DonTono, DonRicardo, Ximena ya riggeados!
    with bpy.data.libraries.load(str(tmp_blend), link=False) as (df, dt):
        dt.objects = [n for n in df.objects if n.startswith(("ElBrian", "ElKevin", "DonTono", "DonRicardo", "Ximena"))]
    for o in dt.objects:
        if o is not None:
            bpy.context.collection.objects.link(o)
    tmp_blend.unlink(missing_ok=True)

    r_brian = _rebind_rig("ElBrian")
    r_kevin = _rebind_rig("ElKevin")
    r_tono  = _rebind_rig("DonTono")
    r_ric   = _rebind_rig("DonRicardo")
    r_xim   = _rebind_rig("Ximena")

    # Apartar DonRicardo y Ximena en zona segura fuera de la toma de calle de Brian/Kevin
    act.apply_acting(r_ric, 1, (-31.5, -4.9, 0.16), math.pi - 0.1, emocion="orgullo")
    act.apply_acting(r_xim, 1, (-29.5, -4.9, 0.16), math.pi + 0.1, emocion="curiosidad")

    # --- PRUEBA B: Escenario Colonia v3 en atardecer cálido (con congruencia visual total) ---
    if not only_e:
        cam_b = bpy.data.objects.new("Cam_B", bpy.data.cameras.new("Cam_B"))
        bpy.context.collection.objects.link(cam_b)
        cam_b.data.lens = 24.0
        cam_b.data.clip_start = 0.25
        cam_b.location = (-28.0, -1.8, 2.15)
        cam_b.rotation_euler = (mathutils.Vector((6.0, 1.5, 2.0)) - cam_b.location).to_track_quat("-Z", "Y").to_euler()
        vcam.validar_camara_toma(scene, cam_b, frames=[1], shot_name="Prueba_B", strict=True)
        scene.camera = cam_b
        out_b = HERE / "validacion_B_escenario.png"
        scene.render.filepath = str(out_b)
        bpy.ops.render.render(write_still=True)
        print(f"OK Prueba B: {out_b}")

    # --- PRUEBA D: Continuidad espacial (#205 Brian + #201 Kevin -> #204 La Guadalupana en acera norte soleada) ---
    act.apply_acting(r_brian, 1, (-13.8, 4.55, 0.16), -0.32, emocion="orgullo")
    act.apply_acting(r_kevin, 1, (-16.0, 4.55, 0.16),  0.35, emocion="preocupacion")
    cam_d = bpy.data.objects.new("Cam_D", bpy.data.cameras.new("Cam_D"))
    bpy.context.collection.objects.link(cam_d)
    cam_d.data.lens = 26.0
    cam_d.data.clip_start = 0.25
    cam_d.data.dof.use_dof = True
    cam_d.data.dof.focus_distance = 5.1
    cam_d.data.dof.aperture_fstop = 5.6
    cam_d.location = (-15.2, -0.55, 1.78)
    cam_d.rotation_euler = (mathutils.Vector((-14.8, 4.55, 1.52)) - cam_d.location).to_track_quat("-Z", "Y").to_euler()
    if not only_e:
        vcam.validar_camara_toma(scene, cam_d, frames=[1], subject_objs=[r_brian, r_kevin], shot_name="Prueba_D", strict=True)
        scene.camera = cam_d
        out_d = HERE / "validacion_D_continuidad_espacial.png"
        scene.render.filepath = str(out_d)
        bpy.ops.render.render(write_still=True)
        print(f"OK Prueba D: {out_d}")

    # --- PRUEBA C: Interacción interior Tortillería La Espiga ---
    # Brian sostiene bolsa de tortillas (anchor_hand_R), conversa con Don Toño y mira directo a cámara!
    int_origin = (200.0, 0.0, 0.0)
    intmod.build_interior("interior_tortilleria", origin=int_origin)
    bag = rig_vivo.make_prop_mano("bolsa_tortillas", "BolsaTortillas_Brian")
    rig_vivo.attach_prop(r_brian, bag, slot="hand_R", offset=(0.0, -0.06, -0.04))

    ix, iy, iz = int_origin
    # Don Toño detrás del mostrador conversando con boca Rhubarb "D" y codos doblados
    act.apply_acting(r_tono, 1, (ix + 0.55, iy + 1.35, iz), 0.15, emocion="curiosidad", mouth_override="D")
    # Brian frente al mostrador sosteniendo su bolsa y mirando a cámara (4ta pared!)
    act.apply_acting(
        r_brian, 1, (ix - 0.72, iy - 0.68, iz), -0.16, emocion="mirada_camara",
        arm_r_override=(-0.75, 0.12, 0.0), elbow_r_override=(-0.95, 0.0, 0.0),
    )
    cam_c = campre.make_preset_camera("Cam_C", "dos_personajes", (ix - 0.10, iy + 0.25, iz + 1.48), 0.0, lens_override=26.0)
    cam_c.location = (ix - 0.20, iy - 3.85, iz + 1.62)
    cam_c.rotation_euler = (mathutils.Vector((ix - 0.08, iy + 0.25, iz + 1.42)) - cam_c.location).to_track_quat("-Z", "Y").to_euler()
    if not only_e:
        vcam.validar_camara_toma(scene, cam_c, frames=[1], subject_objs=[r_brian, r_tono], shot_name="Prueba_C", strict=True)
        scene.camera = cam_c
        out_c = HERE / "validacion_C_interaccion_tortilleria.png"
        scene.render.filepath = str(out_c)
        bpy.ops.render.render(write_still=True)
        print(f"OK Prueba C: {out_c}")

    # --- PRUEBA E: Secuencia multi-escena (3 tomas / 2 escenarios: Exterior -> Interior -> Exterior) ---
    # Renderiza 3 tomas independientes con validación preventiva de cámaras y las concatena con produccion_larga!
    tmp_e = HERE / "_tmp_val_E"
    if tmp_e.exists():
        shutil.rmtree(tmp_e, ignore_errors=True)
    tmp_e.mkdir(parents=True, exist_ok=True)
    scene.eevee.taa_render_samples = 16
    shot_mp4s = []

    def _render_subshot(sid, cam_obj, n_frames, anim_fn, subjects):
        sdir = tmp_e / sid
        sdir.mkdir(exist_ok=True)
        scene.camera = cam_obj
        scene.frame_start = 1
        scene.frame_end = n_frames
        for f in range(1, n_frames + 1):
            anim_fn(f, (f - 1) / 30.0)
        # Validación preventiva OBLIGATORIA antes de renderizar (inicio, cuarto, mitad, tres cuartos y fin)
        check_frames = sorted(set([1, max(1, n_frames // 4), max(1, n_frames // 2), max(1, (3 * n_frames) // 4), n_frames]))
        vcam.validar_camara_toma(
            scene, cam_obj,
            frames=check_frames,
            subject_objs=subjects,
            shot_name=sid,
            strict=True,
        )
        scene.render.filepath = str(sdir / "frame_")
        bpy.ops.render.render(animation=True)
        mp4 = tmp_e / f"{sid}.mp4"
        subprocess.run([
            "ffmpeg", "-y", "-framerate", "30",
            "-i", str(sdir / "frame_%04d.png"),
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", str(mp4),
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        shot_mp4s.append(mp4)

    # Toma E1 (Exterior #205): Brian camina desde su casa saludando a Kevin (aún sin bolsa de tortillas)
    for o in [bag] + list(bag.children_recursive):
        o.hide_render = True
        o.hide_viewport = True

    def _anim_e1(f, t):
        rig_vivo.apply_living_frame(
            r_brian, f, (-13.8 - t * 0.4, 4.55, 0.16), -0.32,
            breath_t=t, walk_phase=t * 7.5, walk_amp=0.45,
            arm_r=(-0.6, 0.1, 0), elbow_r=(-0.9, 0, 0),
        )
        act.apply_listener_reaction(r_kevin, f, (-16.0, 4.55, 0.16), 0.35, t, glance_target_x=0.030)
    _render_subshot("E1_ext", cam_d, 24, _anim_e1, subjects=[r_brian, r_kevin])

    # Toma E2 (Interior Tortillería): Brian ya sostiene su bolsa de tortillas, Don Toño habla (fonemas 2D)
    for o in [bag] + list(bag.children_recursive):
        o.hide_render = False
        o.hide_viewport = False

    shapes_demo = ["X", "B", "D", "E", "C", "A", "D", "F"]
    def _anim_e2(f, t):
        sh = shapes_demo[(f // 3) % len(shapes_demo)]
        act.apply_acting(r_tono, f, (ix + 0.55, iy + 1.35, iz), 0.15, emocion="curiosidad", breath_t=t, mouth_override=sh)
        act.apply_acting(
            r_brian, f, (ix - 0.72, iy - 0.68, iz), -0.16,
            emocion="mirada_camara" if f > 12 else "mirada_reojo", breath_t=t,
            arm_r_override=(-0.75, 0.12, 0.0), elbow_r_override=(-0.95, 0.0, 0.0),
        )
    _render_subshot("E2_int", cam_c, 24, _anim_e2, subjects=[r_brian, r_tono])

    # Toma E3 (Exterior cierre soleado — Brian mirando directo a cámara, incredulidad + pupilas + parpadeo lento!)
    # Acera norte bañada en luz solar cálida de atardecer frente a fachada colorida; cámara en avenida abierta (-Y)
    brian_e3_loc = (-14.2, 4.55, 0.16)
    cam_e3 = campre.make_preset_camera(
        "Cam_E3", "mirada_camara",
        (brian_e3_loc[0], brian_e3_loc[1], 1.72),
        facing_yaw=0.0,
        lens_override=34.0,
    )
    def _anim_e3(f, t):
        # Mantener a Kevin fuera del primer plano (sin empalmarse con Brian)
        act.apply_listener_reaction(r_kevin, f, (-18.6, 4.55, 0.16), 0.25, t, glance_target_x=0.024)
        # Pupilas independientes: frames 1..9 barren de reojo hacia la lente -> 10..30 fijas directo a cámara
        if f <= 9:
            u = (f - 1) / 8.0
            eye_lk = (0.032 * (1.0 - u), 0.008)
        else:
            eye_lk = (0.0, 0.006)
        # Parpadeo lento sostenido 7 frames (f=13..19) manteniendo expresión de incredulidad y cejas arqueadas
        slow_blink = (13 <= f <= 19)
        act.apply_acting(
            r_brian, f, brian_e3_loc, 0.0,
            emocion="incredulidad",
            breath_t=t,
            blink_override=slow_blink,
            eye_look_override=eye_lk,
            brow_lift_override=0.048,
            head_rot_override=(0.04, 0.10, 0.04),
            arm_r_override=(-0.55, 0.08, 0.0),
            elbow_r_override=(-0.82, 0.0, 0.0),
        )
    _render_subshot("E3_cierre", cam_e3, 30, _anim_e3, subjects=[r_brian])

    out_e = HERE / "validacion_E_produccion_larga.mp4"
    prodl.stitch_episode(shot_mp4s, out_e)
    shutil.rmtree(tmp_e, ignore_errors=True)
    print(f"OK Prueba E: {out_e}")


if __name__ == "__main__":
    only_e = "--only-E" in sys.argv
    if only_e:
        # Construir solo el cast riggeado sin re-renderizar A ni A2
        orig = bpy.ops.render.render
        bpy.ops.render.render = lambda *a, **kw: None
        try:
            build_lineup.main()
        finally:
            bpy.ops.render.render = orig
        for o in list(bpy.data.objects):
            keep = o.name.startswith(("ElBrian", "ElKevin")) or o.type in ("LIGHT", "CAMERA") or o.name == "Plane"
            if not keep and o.parent is None:
                bpy.data.objects.remove(o, do_unlink=True)
        rig_vivo.rig_vivo(bpy.data.objects["ElBrian"])
        rig_vivo.rig_vivo(bpy.data.objects["ElKevin"])
        for nm, fn in bn7.BUILDERS_7.items():
            rig_vivo.rig_vivo(fn((0, 0, 0)))
        tb = HERE / "_tmp_val_cast.blend"
        bpy.ops.wm.save_as_mainfile(filepath=str(tb))
        run_pruebas_B_C_D_E(tb, only_e=True)
    else:
        tb = run_prueba_A()
        run_pruebas_B_C_D_E(tb, only_e=False)

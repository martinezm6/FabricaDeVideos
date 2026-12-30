"""
Prueba de Validación F — Optimización Final de Actuación y Calidad Visual ("El Brian")
Genera: personajes/validacion_F_actuacion.mp4 (~17.0 s @ 30 fps, 1080x1920, sin audio)

5 Tomas con continuidad espacial, validador preventivo de cámaras y registro de continuidad:
  Toma 1 (F1_caminata, 3.5 s)              : Brian y Kevin caminan juntos en acera soleada; contacto suelo + ambiente discreto.
  Toma 2 (F2_confianza_incredulidad, 3.5 s): Brian se detiene, gira hacia Kevin y presume; Kevin reacciona secuencialmente con incredulidad.
  Toma 3 (F3_entrada_guadalupana, 3.0 s)   : Ambos entran a La Guadalupana por la puerta batiente (continuidad exterior -> interior).
  Toma 4 (F4_mostrador_lety, 3.5 s)        : Brian frente al mostrador; Doña Lety lo observa y cruza los brazos con perfil propio.
  Toma 5 (F5_objeto_camara, 3.5 s)         : Brian sostiene un refresco (agarre calibrado), mira a Doña Lety, luego directo a cámara + parpadeo lento.
"""

import math
import shutil
import subprocess
import sys
from pathlib import Path
import bpy
import mathutils

HERE = Path(__file__).parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import build_lineup
import build_perros_y_gatos as bpg
import colonia_cdmx_v3
import interiores_modulares as intmod
import ambiente_modular as ambmod
import camaras_preset as campre
import biblioteca_actuacion as act
import escena_produccion as esc
import compositor_mx
import rig_vivo
import rig_animal
import produccion_larga as prodl
import validar_camaras as vcam


def _setup_look(scene, rx=1080, ry=1920, samples=16):
    eng = bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items
    scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in eng else "BLENDER_EEVEE"
    scene.render.resolution_x = rx
    scene.render.resolution_y = ry
    scene.render.fps = 30
    scene.eevee.taa_render_samples = samples
    scene.render.filter_size = 1.85
    scene.render.use_motion_blur = True
    scene.render.motion_blur_shutter = 0.42
    try:
        scene.eevee.overscan_size = 6.0
        scene.eevee.use_raytracing = False
    except Exception:
        pass
    try:
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - Punchy"
    except Exception:
        pass
    compositor_mx.setup_compositor_mx(scene, mood="atardecer_cdmx", bloom_strength=0.22, vignette=0.14)


def _build_cast_blend() -> Path:
    """Construye ElBrian, ElKevin, DonaLety y el perro comunitario Solovino ya riggeados en escena limpia."""
    orig = bpy.ops.render.render
    bpy.ops.render.render = lambda *a, **kw: None
    try:
        build_lineup.main()
    finally:
        bpy.ops.render.render = orig

    keep_prefixes = ("ElBrian", "ElKevin", "DonaLety")
    to_remove = [
        o for o in bpy.data.objects
        if not o.name.startswith(keep_prefixes) and o.type not in ("LIGHT", "CAMERA")
    ]
    for o in to_remove:
        bpy.data.objects.remove(o, do_unlink=True)

    for nm in keep_prefixes:
        rig_vivo.rig_vivo(bpy.data.objects[nm])

    # Agregar perro callejero Solovino para movimiento ambiental discreto con rig_animal
    m_fur = bpg.make_mat("Solo_Fur", (0.64, 0.46, 0.26, 1.0), 0.86)
    m_acc = bpg.make_mat("Solo_Acc", (0.86, 0.78, 0.64, 1.0), 0.86)
    m_nos = bpg.make_mat("Solo_Nos", (0.08, 0.08, 0.09, 1.0), 0.40)
    m_eye = bpg.make_mat("Solo_Eye", (0.05, 0.05, 0.06, 1.0), 0.25)
    bpg.make_perro("Solovino", (0, 0, 0), (0.28, 0.64, 0.26), 0.34, m_fur, m_acc, m_nos, m_eye, ear_style="floppy")
    rig_animal.rig_animal(bpy.data.objects["Solovino"])

    tmp_blend = HERE / "_tmp_valF_cast.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(tmp_blend))
    return tmp_blend


def _rebind_animal(nm: str):
    root = bpy.data.objects[nm]
    legs = {k: bpy.data.objects.get(f"{nm}_pLeg_{k}") for k in ("FL", "FR", "BL", "BR")}
    legs = {k: v for k, v in legs.items() if v is not None}
    return {
        "root": root,
        "name": nm,
        "legs": legs,
        "p_head": bpy.data.objects.get(f"{nm}_pHead"),
        "p_tail": bpy.data.objects.get(f"{nm}_pTail"),
    }


def _clear_action(obj):
    if obj and obj.animation_data:
        obj.animation_data_clear()
    for ch in (obj.children_recursive if obj else []):
        if ch.animation_data:
            ch.animation_data_clear()


def run_validacion_F():
    tmp_blend = _build_cast_blend()

    # 1. Construir colonia v3 + interior La Guadalupana (en origen aislado)
    scene = colonia_cdmx_v3.build_colonia_v3()
    _setup_look(scene, 1080, 1920, samples=16)
    ambmod.aplicar_horario(scene, "atardecer")

    int_origin = (200.0, 0.0, 0.0)
    intmod.build_interior("interior_la_guadalupana", origin=int_origin)
    ix, iy, iz = int_origin

    # Anexar elenco riggeado
    with bpy.data.libraries.load(str(tmp_blend), link=False) as (df, dt):
        dt.objects = [n for n in df.objects if n.startswith(("ElBrian", "ElKevin", "DonaLety", "Solovino"))]
    for o in dt.objects:
        if o is not None:
            bpy.context.collection.objects.link(o)
    tmp_blend.unlink(missing_ok=True)

    r_brian = rig_vivo.rebind_rig("ElBrian")
    r_kevin = rig_vivo.rebind_rig("ElKevin")
    r_lety  = rig_vivo.rebind_rig("DonaLety")
    r_dog   = _rebind_animal("Solovino")

    # Auditoría no destructiva de materiales, ojos y grafitis + luces auxiliares de personaje
    audit_stats = esc.auditar_materiales_y_grafitis(scene)
    print(f"[AUDIT-MAT] {audit_stats}")
    char_lights = esc.setup_char_lighting()

    # Prop refresco para Tomas 4 y 5 (sobre mostrador en Toma 4 -> agarrado por Brian en Toma 5)
    prop_refresco = rig_vivo.make_prop_mano("refresco", "Refresco_Guad")
    surf_cnt = esc.get_furniture_anchor("interior_la_guadalupana", "superficie_mostrador", int_origin)["loc"]
    esc.colocar_sobre_superficie(prop_refresco, surf_cnt, z_half_height=0.095)

    # Registro formal de continuidad entre las 5 tomas
    cont = esc.RegistroContinuidad("Validacion_F_Actuacion")

    tmp_f = HERE / "_tmp_val_F"
    if "--resume" not in sys.argv and tmp_f.exists():
        shutil.rmtree(tmp_f, ignore_errors=True)
    tmp_f.mkdir(parents=True, exist_ok=True)
    shot_mp4s = []

    def _render_shot(sid, cam_obj, n_frames, anim_fn, subjects, check_step=None):
        mp4 = tmp_f / f"{sid}.mp4"
        sdir = tmp_f / sid
        sdir.mkdir(exist_ok=True)
        for rg in (r_brian, r_kevin, r_lety, r_dog):
            _clear_action(rg["root"])
        _clear_action(cam_obj)
        _clear_action(char_lights["fill"])
        _clear_action(char_lights["rim"])

        scene.camera = cam_obj
        scene.frame_start = 1
        scene.frame_end = n_frames
        for f in range(1, n_frames + 1):
            anim_fn(f, (f - 1) / 30.0)

        step = check_step or max(1, n_frames // 5)
        check_frames = sorted(set(list(range(1, n_frames + 1, step)) + [n_frames]))
        vcam.validar_camara_toma(
            scene, cam_obj,
            frames=check_frames,
            subject_objs=subjects,
            shot_name=sid,
            strict=True,
        )
        if mp4.exists() and mp4.stat().st_size > 15000:
            print(f"  [RESUME] Reutilizando {mp4.name} ya validado y renderizado.")
            shot_mp4s.append(mp4)
            return
        scene.render.filepath = str(sdir / "frame_")
        bpy.ops.render.render(animation=True)
        subprocess.run([
            "ffmpeg", "-y", "-framerate", "30",
            "-i", str(sdir / "frame_%04d.png"),
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", str(mp4),
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        shot_mp4s.append(mp4)

    # =========================================================================
    # TOMA 1 (3.5 s = 105 f): Brian y Kevin caminan juntos + contacto suelo + ambiente discreto
    # =========================================================================
    cam_f1 = bpy.data.objects.new("Cam_F1", bpy.data.cameras.new("Cam_F1"))
    bpy.context.collection.objects.link(cam_f1)
    cam_f1.data.lens = 26.0
    cam_f1.data.clip_start = 0.25
    cam_f1.data.clip_end = 450.0
    cam_f1.data.dof.use_dof = True
    cam_f1.data.dof.aperture_fstop = 5.8

    # Doña Lety ya está en su interior esperando (fuera del exterior)
    lety_in = esc.get_furniture_anchor("interior_la_guadalupana", "detras_mostrador", int_origin)
    act.apply_acting(r_lety, 1, lety_in["loc"], lety_in["yaw"], emocion="reposo", perfil="DonaLety", idle_intensity=0.3)

    # Calcular cota real del pavimento de la banqueta norte en zona de caminata
    z_bq = rig_vivo.ground_z_at(scene, -18.0, 4.55, fallback_z=0.16)
    z_dog = rig_vivo.ground_z_at(scene, -18.0, -4.45, fallback_z=0.16)

    def _anim_f1(f, t):
        # Desplazamiento real suave hacia +X completamente despejado (delante del Chevy estacionado en x=-19)
        dist_b = t * 1.10
        dist_k = t * 1.06
        bx = -16.8 + dist_b
        kx = -18.3 + dist_k
        b_loc = (bx, 4.48, z_bq)
        k_loc = (kx, 4.86, z_bq)

        ph_b = rig_vivo.walk_phase_for_distance(dist_b, 1.00, 0.42)
        ph_k = rig_vivo.walk_phase_for_distance(dist_k, 0.86, 0.36)

        # Brian camina confiado mirando ligeramente hacia adelante y de vez en cuando a Kevin
        b_target = r_kevin if (1.4 <= t <= 2.3) else (bx + 5.0, 4.50, 1.80)
        rig_vivo.apply_living_frame(
            r_brian, f, b_loc, math.pi * 0.5 - 0.14,
            breath_t=t, walk_phase=ph_b, walk_amp=0.42,
            torso_lean=(-0.03, 0.0, 0.0),
            look_target=b_target, head_follow=0.22,
            auto_blink=True, mouth_shape="X",
        )
        # Kevin camina al lado mirando a Brian y al camino con paso proporcional a su estatura (0.86)
        k_target = r_brian if (t < 2.4) else (kx + 5.0, 5.2, 1.75)
        rig_vivo.apply_living_frame(
            r_kevin, f, k_loc, math.pi * 0.5 - 0.08,
            breath_t=t, walk_phase=ph_k, walk_amp=0.36,
            torso_lean=(0.04, 0.0, 0.0),
            look_target=k_target, head_follow=0.24,
            auto_blink=True, mouth_shape="X",
        )

        # Seguimiento suave de cámara en carril libre de Av. Insurgentes
        mid_x = 0.5 * (bx + kx)
        cam_loc = mathutils.Vector((mid_x + 2.35, -0.35, 1.82))
        tgt_loc = mathutils.Vector((mid_x + 0.35, 4.65, 1.52))
        cam_f1.location = cam_loc
        cam_f1.rotation_euler = (tgt_loc - cam_loc).to_track_quat("-Z", "Y").to_euler()
        cam_f1.data.dof.focus_distance = (tgt_loc - cam_loc).length
        cam_f1.keyframe_insert(data_path="location", frame=f)
        cam_f1.keyframe_insert(data_path="rotation_euler", frame=f)

        esc.aim_char_lighting(char_lights, (mid_x, 4.65, z_bq), cam_loc, mode="exterior", frame=f)
        esc.animar_ambiente_discreto(
            f, t,
            flags={"papel_picado": True, "arboles": True, "pajaros": True, "cablebus": True, "trafico_lejano": True, "perro_fondo": True},
            perro_rig=r_dog, perro_base_loc=(-17.5, -4.45, z_dog), perro_dir=(1.0, 0.0),
        )

    _render_shot("F1_caminata", cam_f1, 105, _anim_f1, subjects=[r_brian, r_kevin], check_step=15)
    cont.registrar_toma(
        "F1_caminata", "av_insurgentes_ext", "atardecer", "despejado",
        {
            "ElBrian": {"rig": r_brian, "postura": "caminando", "vestimenta": "base", "expresion": "confiado", "mirada": "camino/kevin"},
            "ElKevin": {"rig": r_kevin, "postura": "caminando", "vestimenta": "base", "expresion": "atento", "mirada": "brian"},
        },
    )

    # =========================================================================
    # TOMA 2 (3.5 s = 105 f): Brian se detiene, gira hacia Kevin y presume; Kevin reacciona con incredulidad
    # =========================================================================
    b2_loc = (-14.35, 4.50, z_bq)
    k2_loc = (-16.15, 4.68, z_bq)
    guad_sign_pt = (-14.2, 6.05, 2.35)

    # Posicionar para crear cámara inteligente a dos
    r_brian["root"].location = b2_loc
    r_kevin["root"].location = k2_loc
    cam_f2 = campre.make_framing_camera(
        "Cam_F2", [r_brian, r_kevin], variante="conversacion_dos",
        facing_yaw=0.0, look_room=0.0, dist_override=4.25, lens_override=30.0,
    )

    kevin_seq = [
        (0.0, "escuchar"),
        (0.75, "levantar_ceja"),
        (1.35, "mirar_objeto"),
        (2.05, "cruzar_brazos"),
        (2.70, "incredulidad"),
    ]

    def _anim_f2(f, t):
        # 0.0..0.7s: Brian termina último paso y gira suave hacia Kevin (-pi/2 + 0.38)
        if t < 0.70:
            u_stop = act.smoothstep(t / 0.70)
            bx = -15.10 + 0.75 * u_stop
            byaw = (math.pi * 0.5 - 0.14) * (1.0 - u_stop) + (-math.pi * 0.5 + 0.48) * u_stop
            wamp = 0.34 * (1.0 - u_stop)
            wph = rig_vivo.walk_phase_for_distance(0.75 * u_stop, 1.0, 0.34)
            act.apply_acting_transition(
                r_brian, f, (bx, b2_loc[1], z_bq), byaw,
                emocion_from="reposo", emocion_to="orgullo", u=u_stop,
                breath_t=t, perfil="ElBrian", look_target=r_kevin, head_follow=0.25,
                idle_intensity=0.65, auto_blink=True, walk_phase=wph, walk_amp=wamp,
            )
        elif t < 2.25:
            # 0.7..2.25s: Actuación de confianza/presumir con anticipación y gesto amplio
            u_g = act.gesture_envelope((t - 0.70) / 1.55, anticipation=0.16, hold_end=0.80)
            act.apply_acting_transition(
                r_brian, f, b2_loc, -math.pi * 0.5 + 0.48,
                emocion_from="orgullo", emocion_to="presumir", u=max(0.0, u_g),
                breath_t=t, style="overshoot", perfil="ElBrian",
                look_target=r_kevin, head_follow=0.22,
                idle_intensity=0.72, auto_blink=True,
            )
        else:
            # 2.25..3.5s: Pasa de presumir a esperar respuesta (manos en cintura confiado)
            u_h = min(1.0, (t - 2.25) / 0.55)
            act.apply_acting_transition(
                r_brian, f, b2_loc, -math.pi * 0.5 + 0.48,
                emocion_from="presumir", emocion_to="esperar_respuesta", u=u_h,
                breath_t=t, style="smooth", perfil="ElBrian",
                look_target=r_kevin, head_follow=0.22,
                idle_intensity=0.72, auto_blink=True,
            )

        # Kevin: reacción secuencial intencionada con retraso natural (escuchar -> ceja -> tienda -> cruzar brazos -> incredulidad)
        act.apply_listener_reaction(
            r_kevin, f, k2_loc, math.pi * 0.5 - 0.42, t,
            speaker_target=r_brian, object_target=guad_sign_pt,
            perfil="ElKevin", delay_s=0.25, sequence=kevin_seq, idle_intensity=0.58,
        )

        esc.aim_char_lighting(char_lights, (-15.25, 4.58, z_bq), cam_f2.location, mode="exterior", frame=f)
        esc.animar_ambiente_discreto(
            f, t,
            flags={"papel_picado": True, "arboles": True, "pajaros": True, "cablebus": True, "trafico_lejano": False},
        )

    _render_shot("F2_confianza_incredulidad", cam_f2, 105, _anim_f2, subjects=[r_brian, r_kevin], check_step=20)
    cont.registrar_toma(
        "F2_confianza_incredulidad", "av_insurgentes_ext", "atardecer", "despejado",
        {
            "ElBrian": {"rig": r_brian, "postura": "pie", "vestimenta": "base", "expresion": "presumir", "mirada": "kevin"},
            "ElKevin": {"rig": r_kevin, "postura": "pie", "vestimenta": "base", "expresion": "incredulidad", "mirada": "brian"},
        },
    )

    # =========================================================================
    # TOMA 3 (3.0 s = 90 f): Entrada a La Guadalupana por puerta batiente (continuidad ext -> int)
    # =========================================================================
    cam_f3 = bpy.data.objects.new("Cam_F3", bpy.data.cameras.new("Cam_F3"))
    bpy.context.collection.objects.link(cam_f3)
    cam_f3.data.lens = 22.0
    cam_f3.data.clip_start = 0.25
    cam_f3.data.clip_end = 450.0
    cam_f3.data.dof.use_dof = True
    cam_f3.data.dof.aperture_fstop = 5.6
    # Encuadre interior en diagonal cubriendo puerta batiente, entrada de Brian+Kevin y parte del mostrador
    cam_f3.location = (ix + 2.35, iy - 0.85, iz + 1.80)
    tgt_f3 = mathutils.Vector((ix - 1.65, iy - 1.85, iz + 1.48))
    cam_f3.rotation_euler = (tgt_f3 - cam_f3.location).to_track_quat("-Z", "Y").to_euler()
    cam_f3.data.dof.focus_distance = (tgt_f3 - cam_f3.location).length

    z_int = rig_vivo.ground_z_at(scene, ix - 1.5, iy - 1.5, fallback_z=0.0)

    def _anim_f3(f, t):
        # Puerta se abre suavemente al entrar Brian y se asienta abierta
        door_ang = 52.0 + 36.0 * act.smoothstep(min(1.0, t / 1.15))
        esc.set_door_angle("guad_door_pivot", door_ang, frame=f)

        # Brian entra primero con paso confiado hacia el mostrador
        ub = act.smoothstep(min(1.0, t / 2.4))
        bx = (ix - 1.82) + 1.18 * ub
        by = (iy - 2.25) + 1.62 * ub
        db = math.hypot(1.18 * ub, 1.62 * ub)
        byaw = math.atan2(1.18, -1.62)
        wamp_b = 0.40 * (1.0 - max(0.0, (ub - 0.82) / 0.18))
        rig_vivo.apply_living_frame(
            r_brian, f, (bx, by, z_int), byaw,
            breath_t=t, walk_phase=rig_vivo.walk_phase_for_distance(db, 1.0, 0.40), walk_amp=wamp_b,
            torso_lean=(-0.03, 0.0, 0.0), look_target=r_lety, head_follow=0.22,
            auto_blink=True, mouth_shape="X",
        )

        # Kevin entra detrás con paso prudente (visible desde frame 1 junto al marco de puerta)
        tk = max(0.0, t - 0.30)
        uk = act.smoothstep(min(1.0, tk / 2.35))
        kx = (ix - 2.15) + 0.62 * uk
        ky = (iy - 2.35) + 1.25 * uk
        dk = math.hypot(0.62 * uk, 1.25 * uk)
        kyaw = math.atan2(0.62, -1.25)
        wamp_k = 0.34 * (1.0 - max(0.0, (uk - 0.84) / 0.16))
        rig_vivo.apply_living_frame(
            r_kevin, f, (kx, ky, z_int), kyaw,
            breath_t=t, walk_phase=rig_vivo.walk_phase_for_distance(dk, 0.86, 0.34), walk_amp=wamp_k,
            torso_lean=(0.05, 0.0, 0.0), look_target=r_lety if uk > 0.45 else r_brian, head_follow=0.24,
            auto_blink=True, mouth_shape="X",
        )

        # Doña Lety tras el mostrador los ve entrar con postura serena
        act.apply_acting(
            r_lety, f, lety_in["loc"], lety_in["yaw"],
            emocion="escuchar_atento", breath_t=t, perfil="DonaLety",
            look_target=r_brian, head_follow=0.20, idle_intensity=0.35, auto_blink=True, mouth_override="X",
        )
        esc.aim_char_lighting(char_lights, (ix - 1.25, iy - 1.15, z_int), cam_f3.location, mode="interior", frame=f)

    _render_shot("F3_entrada_guadalupana", cam_f3, 90, _anim_f3, subjects=[r_brian, r_kevin], check_step=18)
    cont.registrar_toma(
        "F3_entrada_guadalupana", "interior_la_guadalupana", "atardecer", "despejado",
        {
            "ElBrian": {"rig": r_brian, "postura": "entrando", "vestimenta": "base", "expresion": "confiado", "mirada": "dona_lety"},
            "ElKevin": {"rig": r_kevin, "postura": "entrando", "vestimenta": "base", "expresion": "cauteloso", "mirada": "dona_lety"},
            "DonaLety": {"rig": r_lety, "postura": "detras_mostrador", "vestimenta": "base", "expresion": "observando", "mirada": "brian"},
        },
        cambios_intencionales={"cambio_ubicacion"},
    )

    # =========================================================================
    # TOMA 4 (3.5 s = 105 f): Mostrador con Doña Lety (escalas, mobiliario, brazos cruzados — cero empalme!)
    # =========================================================================
    b4_loc = (ix - 0.72, iy - 0.45, z_int)
    lety4_loc = (ix + 0.58, iy + 1.48, z_int)
    esc.set_door_angle("guad_door_pivot", 82.0)

    cam_f4 = bpy.data.objects.new("Cam_F4", bpy.data.cameras.new("Cam_F4"))
    bpy.context.collection.objects.link(cam_f4)
    cam_f4.data.lens = 24.0
    cam_f4.data.clip_start = 0.25
    cam_f4.data.clip_end = 450.0
    cam_f4.data.dof.use_dof = True
    cam_f4.data.dof.aperture_fstop = 5.4
    # Encuadre limpio separando a Brian (tercio izq), refresco (centro mostrador) y Doña Lety (tercio der 100% despejada!)
    cam_f4.location = (ix - 0.10, iy - 3.45, iz + 1.66)
    tgt_f4 = mathutils.Vector((ix - 0.12, iy + 0.55, iz + 1.48))
    cam_f4.rotation_euler = (tgt_f4 - cam_f4.location).to_track_quat("-Z", "Y").to_euler()
    cam_f4.data.dof.focus_distance = (tgt_f4 - cam_f4.location).length

    def _anim_f4(f, t):
        # 0.0..0.85s: Brian da últimos dos pasos cortos hacia el mostrador y frena suave
        if t < 0.85:
            u = act.smoothstep(t / 0.85)
            bx = b4_loc[0] - 0.18 * (1.0 - u)
            by = b4_loc[1] - 0.55 * (1.0 - u)
            wamp = 0.28 * (1.0 - u)
            act.apply_acting_transition(
                r_brian, f, (bx, by, z_int), math.pi - 0.78,
                emocion_from="reposo", emocion_to="explicar_idea", u=u,
                breath_t=t, perfil="ElBrian", look_target=r_lety, head_follow=0.20,
                idle_intensity=0.65, auto_blink=True,
                walk_phase=rig_vivo.walk_phase_for_distance(0.74 * u, 1.0, 0.28), walk_amp=wamp,
            )
        else:
            # 0.85..3.5s: Brian señala el refresco en el mostrador con confianza -> espera reacción de Doña Lety
            u_e = min(1.0, (t - 2.2) / 0.55) if t > 2.2 else 0.0
            tgt_b = prop_refresco if (1.0 <= t <= 1.7) else r_lety
            act.apply_acting_transition(
                r_brian, f, b4_loc, math.pi - 0.78,
                emocion_from="explicar_idea", emocion_to="esperar_respuesta", u=u_e,
                breath_t=t, perfil="ElBrian", look_target=tgt_b, head_follow=0.22,
                idle_intensity=0.68, auto_blink=True,
            )

        # Kevin detrás a un lado observando cauteloso
        act.apply_acting(
            r_kevin, f, (ix - 2.25, iy - 1.15, z_int), math.pi - 0.65,
            emocion="mostrar_preocupacion", breath_t=t, perfil="ElKevin",
            look_target=r_lety, head_follow=0.22, idle_intensity=0.50, auto_blink=True, mouth_override="X",
        )

        # Doña Lety (100% despejada a la derecha): observa fijamente a Brian, levanta cejas y cruza los brazos!
        if t < 0.90:
            act.apply_acting(
                r_lety, f, lety4_loc, 0.42,
                emocion="escuchar_atento", breath_t=t, perfil="DonaLety",
                look_target=r_brian, head_follow=0.22, idle_intensity=0.35, auto_blink=True, mouth_override="X",
            )
        elif t < 2.10:
            u_cr = (t - 0.90) / 1.20
            act.apply_acting_transition(
                r_lety, f, lety4_loc, 0.42,
                emocion_from="escuchar_atento", emocion_to="brazos_cruzados", u=u_cr,
                breath_t=t, style="smooth", perfil="DonaLety",
                look_target=r_brian, head_follow=0.22, idle_intensity=0.32, auto_blink=True,
            )
        else:
            u_lk = min(1.0, (t - 2.10) / 0.65)
            act.apply_acting_transition(
                r_lety, f, lety4_loc, 0.42,
                emocion_from="brazos_cruzados", emocion_to="descubrir_mentira", u=u_lk,
                breath_t=t, style="smooth", perfil="DonaLety",
                look_target=r_brian, head_follow=0.20, idle_intensity=0.28, auto_blink=True,
            )

        esc.aim_char_lighting(char_lights, (ix - 0.12, iy + 0.55, z_int), cam_f4.location, mode="interior", frame=f)

    _render_shot("F4_mostrador_lety", cam_f4, 105, _anim_f4, subjects=[r_brian, r_lety], check_step=20)
    cont.registrar_toma(
        "F4_mostrador_lety", "interior_la_guadalupana", "atardecer", "despejado",
        {
            "ElBrian": {"rig": r_brian, "postura": "mostrador", "vestimenta": "base", "expresion": "esperar_respuesta", "mirada": "dona_lety"},
            "ElKevin": {"rig": r_kevin, "postura": "pie", "vestimenta": "base", "expresion": "preocupacion", "mirada": "dona_lety"},
            "DonaLety": {"rig": r_lety, "postura": "detras_mostrador", "vestimenta": "base", "expresion": "brazos_cruzados", "mirada": "brian"},
        },
    )

    # =========================================================================
    # TOMA 5 (3.5 s = 105 f): Brian sostiene el refresco, mira a Doña Lety -> directo a cámara + parpadeo lento
    # =========================================================================
    # Anclar refresco a hand_R con agarre calibrado (cero flotación/clipping!)
    rig_vivo.attach_prop(r_brian, prop_refresco, tipo="refresco")
    grip_ref = rig_vivo.get_grip_pose("refresco")

    b5_loc = (ix - 0.85, iy - 0.52, z_int)
    b5_yaw = -0.18  # 3/4 hacia cámara; Doña Lety despejada al fondo derecho!
    cam_f5 = bpy.data.objects.new("Cam_F5", bpy.data.cameras.new("Cam_F5"))
    bpy.context.collection.objects.link(cam_f5)
    cam_f5.data.lens = 34.0
    cam_f5.data.clip_start = 0.25
    cam_f5.data.clip_end = 450.0
    cam_f5.data.dof.use_dof = True
    cam_f5.data.dof.aperture_fstop = 4.6
    cam_f5.location = (ix - 0.72, iy - 3.15, iz + 1.66)
    tgt_f5 = mathutils.Vector((ix - 0.62, iy - 0.45, iz + 1.62))
    cam_f5.rotation_euler = (tgt_f5 - cam_f5.location).to_track_quat("-Z", "Y").to_euler()
    cam_f5.data.dof.focus_distance = (tgt_f5 - cam_f5.location).length

    def _anim_f5(f, t):
        # Doña Lety detrás del mostrador a la derecha con brazos cruzados mirando fijamente a Brian
        act.apply_acting(
            r_lety, f, (ix + 0.65, iy + 1.48, z_int), 0.36,
            emocion="descubrir_mentira", breath_t=t, perfil="DonaLety",
            look_target=r_brian, head_follow=0.18, idle_intensity=0.25, auto_blink=True, mouth_override="X",
        )
        # Kevin apartado fuera del primer plano
        act.apply_acting(
            r_kevin, f, (ix - 2.35, iy - 1.25, z_int), math.pi - 0.45,
            emocion="mostrar_preocupacion", breath_t=t, perfil="ElKevin",
            look_target=r_lety, idle_intensity=0.45, auto_blink=True, mouth_override="X",
        )

        # Actuación en 3 tiempos de Brian sosteniendo el refresco:
        # 1) 0.0..1.1s: mira de reojo hacia Doña Lety con postura confiada
        # 2) 1.1..2.1s: se le baja la seguridad -> incredulidad girando pupilas y cabeza a cámara
        # 3) 2.1..3.5s: contacto directo con cámara + parpadeo lento (f 74..81) + sostenido final
        slow_blink = (74 <= f <= 81)
        if t < 1.10:
            # Mirando de reojo atrás hacia Doña Lety
            act.apply_acting(
                r_brian, f, b5_loc, b5_yaw,
                emocion="orgullo", breath_t=t, perfil="ElBrian",
                arm_r_override=grip_ref["arm_r"], elbow_r_override=grip_ref["elbow_r"],
                head_rot_override=(0.04, 0.06, -0.34),
                eye_look_override=(-0.030, 0.008),
                brow_lift_override=0.022,
                idle_intensity=0.60, auto_blink=False, blink_override=False, mouth_override="X",
            )
        elif t < 2.10:
            u = act.smoothstep((t - 1.10) / 1.00)
            # Transición suave de orgullo -> incredulidad y giro de mirada hacia la lente
            pa = act.get_pose_dict("orgullo", perfil="ElBrian")
            pb = act.get_pose_dict("incredulidad", perfil="ElBrian")
            p = act.blend_poses(pa, pb, u, style="smooth")
            hx = 0.04 * (1.0 - u) + 0.03 * u
            hy = 0.06 * (1.0 - u) + 0.11 * u
            hz = -0.34 * (1.0 - u) + 0.04 * u
            # Pupilas barren limpiamente de reojo (-0.030) hacia el centro mirando directo a cámara
            ex = -0.030 * (1.0 - u)
            ez = 0.008 * (1.0 - u) + 0.004 * u
            rig_vivo.apply_living_frame(
                r_brian, f, b5_loc, b5_yaw,
                breath_t=t, torso_lean=p["torso_lean"], head_rot=(hx, hy, hz),
                arm_l=p["arm_l"], elbow_l=p["elbow_l"],
                arm_r=grip_ref["arm_r"], elbow_r=grip_ref["elbow_r"],
                eye_look=(ex, ez), blink=False,
                brow_lift=0.022 * (1.0 - u) + 0.048 * u,
                mouth_shape="X", idle_intensity=0.55,
            )
        else:
            # Contacto directo a cámara con incredulidad + parpadeo lento sostenido 8 frames
            act.apply_acting(
                r_brian, f, b5_loc, b5_yaw,
                emocion="incredulidad", breath_t=t, perfil="ElBrian",
                arm_r_override=grip_ref["arm_r"], elbow_r_override=grip_ref["elbow_r"],
                head_rot_override=(0.03, 0.11, 0.04),
                look_target=cam_f5, head_follow=0.0,
                brow_lift_override=0.048,
                blink_override=slow_blink,
                idle_intensity=0.45, auto_blink=False, mouth_override="X",
            )

        esc.aim_char_lighting(char_lights, b5_loc, cam_f5.location, mode="closeup", frame=f)

    _render_shot("F5_objeto_camara", cam_f5, 105, _anim_f5, subjects=[r_brian], check_step=20)
    cont.registrar_toma(
        "F5_objeto_camara", "interior_la_guadalupana", "atardecer", "despejado",
        {
            "ElBrian": {"rig": r_brian, "postura": "mostrador", "vestimenta": "base", "expresion": "incredulidad_cuarta_pared", "mirada": "camara"},
            "DonaLety": {"rig": r_lety, "postura": "detras_mostrador", "vestimenta": "base", "expresion": "brazos_cruzados", "mirada": "brian"},
        },
        cambios_intencionales={"ElBrian_toma_objeto"},
    )

    out_f = HERE / "validacion_F_actuacion.mp4"
    prodl.stitch_episode(shot_mp4s, out_f)
    shutil.rmtree(tmp_f, ignore_errors=True)
    print(f"OK Prueba F completa ({len(shot_mp4s)} tomas, {len(cont.alertas)} alertas continuidad): {out_f}")


if __name__ == "__main__":
    run_validacion_F()
